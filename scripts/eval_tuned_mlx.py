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
import re
import time
from pathlib import Path
from typing import Any

import mlx.core as mx
from mlx_lm import generate, load
from mlx_lm.tuner.utils import linear_to_lora_layers

from payhaq.eval.metrics import exact_total, field_f1, finding_f1, rupee_mae
from payhaq.rules.audit import audit_payslip
from payhaq.schema import Payslip

ALL_FIELDS = ["basic", "da", "gross", "net", "overtime_hours"]
TARGET_SUFFIXES = [
    "mlp.down_proj",
    "mlp.gate_proj",
    "mlp.up_proj",
    "self_attn.k_proj",
    "self_attn.o_proj",
    "self_attn.q_proj",
    "self_attn.v_proj",
]
PEFT_PREFIX = "base_model.model.model.language_model."


def attach_adapter(model: Any, adapter_dir: Path) -> int:
    """Attach a PEFT LoRA checkpoint to an MLX text model.

    MLX names the low-rank factors ``lora_a`` (input, rank) and ``lora_b``
    (rank, output); PEFT stores the transposes as ``lora_A`` and ``lora_B``.
    """

    config = json.loads((adapter_dir / "adapter_config.json").read_text(encoding="utf-8"))
    rank = int(config.get("r", 32))
    alpha = float(config.get("lora_alpha", 64))
    text_model = model.model
    linear_to_lora_layers(
        text_model,
        len(text_model.layers),
        {
            "rank": rank,
            "scale": alpha / rank,
            "dropout": 0.0,
            "keys": TARGET_SUFFIXES,
        },
    )

    tensors = mx.load(str(adapter_dir / "adapter_model.safetensors"))
    converted: dict[str, Any] = {}
    for key, value in tensors.items():
        if not key.startswith(PEFT_PREFIX):
            continue
        rest = key[len(PEFT_PREFIX) :]
        if rest.endswith(".lora_A.weight"):
            converted[rest[: -len(".lora_A.weight")] + ".lora_a"] = value.T
        elif rest.endswith(".lora_B.weight"):
            converted[rest[: -len(".lora_B.weight")] + ".lora_b"] = value.T
    if not converted:
        raise ValueError(f"no PEFT LoRA tensors found in {adapter_dir}")
    params = dict(text_model.named_parameters())
    missing = [key for key in converted if key not in params]
    if missing:
        raise ValueError(f"adapter keys do not match the MLX model: {missing[:3]}")
    bad_shape = [
        key
        for key, value in converted.items()
        if tuple(params[key].shape) != tuple(value.shape)
    ]
    if bad_shape:
        raise ValueError(f"adapter shapes do not match the MLX model: {bad_shape[:3]}")
    text_model.load_weights(list(converted.items()), strict=False)
    mx.eval(text_model.parameters())
    return len(converted)


def build_prompt(tokenizer: Any, payslip_text: str, thinking: bool = False) -> str:
    kwargs: dict[str, Any] = {
        "tokenize": False,
        "add_generation_prompt": True,
    }
    if not thinking:
        kwargs["enable_thinking"] = False
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": payslip_text}],
        **kwargs,
    )


def extract_json(text: str) -> dict[str, Any]:
    """Return the first JSON object in a generation, tolerating think blocks."""

    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    start = text.find("{")
    if start == -1:
        raise ValueError("no JSON object in model output")
    try:
        data, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise TypeError("JSON output is not an object")
    return data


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
                    temp=0.0,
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
