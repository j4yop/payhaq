"""Evaluate the PayHaq LoRA adapter on Apple Silicon with MLX.

The adapter is a PEFT LoRA checkpoint trained on ``Qwen/Qwen3.5-4B``. This
script loads the 4-bit MLX build of that base model, attaches the adapter,
generates one payslip JSON per eval row, and audits the extraction with the
deterministic rule engine. It never reads the gold payslip to build a prompt.

Example:

    python scripts/eval_tuned_mlx.py \
        --data data/test_in.jsonl data/test_out.jsonl data/clean_control.jsonl \
        --limit 80

The report is written to ``artifacts/tuned_eval.json`` and every raw generation
to ``artifacts/tuned_eval_raw.jsonl`` so a partial run is still inspectable.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import mlx.core as mx
from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

from payhaq.eval.metrics import exact_total, field_f1, finding_f1, rupee_mae
from payhaq.eval.mlx import attach_adapter, build_prompt, extract_json
from payhaq.rules.audit import audit_payslip
from payhaq.schema import Payslip

ALL_FIELDS = ["basic", "da", "gross", "net", "overtime_hours"]


def load_rows(path: Path, limit: int, stride: int) -> list[dict[str, Any]]:
    rows = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    rows = rows[:: max(stride, 1)]
    if limit > 0:
        rows = rows[:limit]
    return rows


def evaluate_rows(
    records: list[dict[str, Any]],
    model: Any,
    tokenizer: Any,
    max_tokens: int,
    raw_out: Path,
    thinking: bool = False,
) -> dict[str, float]:
    pred_types: list[str] = []
    true_types: list[str] = []
    pred_totals: list[float] = []
    true_totals: list[float] = []
    parsed_rows: list[Any] = []
    gold_rows: list[dict[str, Any]] = []
    valid = 0
    shape_ok = 0
    pay_date_ok = 0
    clean_rows = 0
    clean_fp = 0
    started = time.time()

    raw_out.parent.mkdir(parents=True, exist_ok=True)
    with raw_out.open("w", encoding="utf-8") as handle:
        for index, row in enumerate(records, start=1):
            gold = row["meta"]["gold_audit"]
            gold_payslip = row["payslip"]
            true_types.extend(f["error_type"] for f in gold["findings"])
            true_totals.append(float(gold["total_underpayment"]))
            if gold.get("clean"):
                clean_rows += 1

            prompt = build_prompt(tokenizer, row["prompt"], thinking=thinking)
            try:
                raw = generate(
                    model,
                    tokenizer,
                    prompt=prompt,
                    max_tokens=max_tokens,
                    sampler=make_sampler(temp=0.0),
                    verbose=False,
                )
            except Exception as exc:  # noqa: BLE001 - keep the eval going
                raw = ""
                error = f"generate: {type(exc).__name__}: {exc}"
            else:
                error = None

            audit = None
            extracted = None
            try:
                data = extract_json(raw)
                valid += 1
                if all(key in data for key in ("employee", "earnings", "gross", "net")):
                    shape_ok += 1
                extracted = Payslip.from_dict(data)
                audit = audit_payslip(extracted)
                if extracted.pay_date == str(gold_payslip.get("pay_date", "")):
                    pay_date_ok += 1
                pred_types.extend(f.error_type for f in audit.findings)
                pred_totals.append(audit.total_underpayment)
                if gold.get("clean") and not audit.clean:
                    clean_fp += 1
            except (ValueError, KeyError, TypeError) as exc:
                if error is None:
                    error = f"{type(exc).__name__}: {exc}"
                pred_totals.append(0.0)
            parsed_rows.append(extracted)
            gold_rows.append(gold_payslip)

            handle.write(
                json.dumps(
                    {
                        "id": row.get("id"),
                        "index": index,
                        "valid": extracted is not None,
                        "error": error,
                        "raw": raw,
                        "audit": audit.to_dict() if audit else None,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
            mx.clear_cache()
            if index % 10 == 0 or index == len(records):
                elapsed = time.time() - started
                print(
                    f"  {index}/{len(records)} rows, {elapsed / index:.1f}s/row, "
                    f"{valid} valid JSON",
                    flush=True,
                )

    return {
        "rows": float(len(records)),
        "json_valid_rate": valid / len(records) if records else 0.0,
        "payslip_shape_rate": shape_ok / len(records) if records else 0.0,
        "pay_date_accuracy": pay_date_ok / len(records) if records else 0.0,
        "field_f1": field_f1(parsed_rows, gold_rows, ALL_FIELDS),
        "finding_f1": finding_f1(pred_types, true_types),
        "rupee_mae": rupee_mae(pred_totals, true_totals),
        "exact_total": exact_total(pred_totals, true_totals),
        "clean_false_positive_rate": (clean_fp / clean_rows) if clean_rows else 0.0,
        "seconds": time.time() - started,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("artifacts/models/qwen3.5-4b-mlx-4bit"),
        help="Local MLX model directory.",
    )
    parser.add_argument(
        "--adapter",
        type=Path,
        default=Path("artifacts/best-checkpoint"),
        help="PEFT adapter directory.",
    )
    parser.add_argument(
        "--data",
        nargs="+",
        type=Path,
        default=[
            Path("data/test_in.jsonl"),
            Path("data/test_out.jsonl"),
            Path("data/clean_control.jsonl"),
        ],
    )
    parser.add_argument("--limit", type=int, default=0, help="Rows per split; 0 means all.")
    parser.add_argument("--stride", type=int, default=1, help="Take every Nth row first.")
    parser.add_argument("--max-tokens", type=int, default=1100)
    parser.add_argument(
        "--thinking",
        action="store_true",
        help="Use Qwen's default thinking prompt instead of an empty think block.",
    )
    parser.add_argument("--no-adapter", action="store_true", help="Evaluate the base model.")
    parser.add_argument("--out", type=Path, default=Path("artifacts/tuned_eval.json"))
    parser.add_argument(
        "--raw-out",
        type=Path,
        default=Path("artifacts/tuned_eval_raw.jsonl"),
    )
    args = parser.parse_args()

    print(f"loading {args.model} ...", flush=True)
    model, tokenizer = load(str(args.model))
    # The chat turn ends with <|im_end|> (248046); the text config also lists
    # <|endoftext|> (248044). Stop on both so the model does not ramble past
    # the JSON.
    tokenizer.eos_token_ids = set(tokenizer.eos_token_ids) | {248044}
    if not args.no_adapter:
        count = attach_adapter(model, args.adapter)
        print(f"attached {count} LoRA tensors from {args.adapter}", flush=True)

    reports = []
    for path in args.data:
        if not path.exists():
            print(f"skip missing {path}", flush=True)
            continue
        rows = load_rows(path, args.limit, args.stride)
        print(f"evaluating {path} ({len(rows)} rows) ...", flush=True)
        raw_path = args.raw_out.with_name(f"{args.raw_out.stem}_{path.stem}.jsonl")
        report = evaluate_rows(
            rows,
            model,
            tokenizer,
            args.max_tokens,
            raw_path,
            thinking=args.thinking,
        )
        report["path"] = str(path)
        report["adapter"] = None if args.no_adapter else str(args.adapter)
        reports.append(report)
        print(json.dumps(report, indent=2), flush=True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(reports, indent=2), encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
