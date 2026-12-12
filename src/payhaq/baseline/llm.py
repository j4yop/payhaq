"""Local Ollama baseline for the PayHaq extraction task.

This is a smoke baseline, not the final 4B model. It calls a local Ollama
model with JSON mode and compares its audit to the gold completion. Use it
to verify the harness and to get a lower-bound LLM number before spending
Adaption credits.
"""

from __future__ import annotations

import json
import urllib.request

from ..eval.metrics import exact_total, finding_f1, rupee_mae

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"


def ollama_generate(prompt: str, model: str, timeout: int = 180) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0, "num_predict": 512},
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    return body.get("response", "")


def extract_json(text: str) -> dict:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("no JSON object in model output")
    return json.loads(text[start : end + 1])


def evaluate_llm(records: list[dict], model: str, limit: int = 10) -> dict:
    rows = records[:limit]
    pred_types: list[str] = []
    true_types: list[str] = []
    pred_totals: list[float] = []
    true_totals: list[float] = []
    valid = 0
    parse_ok = 0
    clean_rows = 0
    clean_fp = 0

    for row in rows:
        gold = json.loads(row["completion"])
        true_types.extend(f["error_type"] for f in gold["findings"])
        true_totals.append(float(gold["total_underpayment"]))
        if gold.get("clean"):
            clean_rows += 1

        try:
            raw = ollama_generate(row["prompt"], model)
            audit = extract_json(raw)
            valid += 1
            if isinstance(audit, dict) and "findings" in audit:
                parse_ok += 1
                pred_types.extend(f.get("error_type", "UNKNOWN") for f in audit["findings"])
                pred_totals.append(float(audit.get("total_underpayment", 0)))
                if gold.get("clean") and not audit.get("clean", False):
                    clean_fp += 1
            else:
                pred_totals.append(0.0)
        except (ValueError, KeyError, TypeError, OSError):
            pred_totals.append(0.0)

    return {
        "model": model,
        "rows": len(rows),
        "json_valid_rate": round(valid / len(rows), 3) if rows else 0.0,
        "audit_shape_rate": round(parse_ok / len(rows), 3) if rows else 0.0,
        "finding_f1": round(finding_f1(pred_types, true_types), 3),
        "rupee_mae": round(rupee_mae(pred_totals, true_totals), 2),
        "exact_total": round(exact_total(pred_totals, true_totals), 3),
        "clean_false_positive_rate": round(clean_fp / clean_rows, 3) if clean_rows else 0.0,
    }
