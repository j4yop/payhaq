"""Local Ollama baseline for the PayHaq extraction task.

The model is asked to extract a structured Payslip, not to audit it. The
rule engine audits the extraction. This is the same division of labour as
the fine-tuned model, so the baseline is comparable.
"""

from __future__ import annotations

import json
import urllib.request

from ..eval.metrics import exact_total, field_f1, finding_f1, rupee_mae
from ..rules.audit import audit_payslip
from ..schema import Payslip

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
FIELDS = ["uan", "bank_account_masked", "basic", "da", "gross", "net", "overtime_hours"]


def ollama_generate(prompt: str, model: str, timeout: int = 180, think: bool = False) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "think": think,
        "options": {"temperature": 0, "num_predict": 1024},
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


def evaluate_llm(records: list[dict], model: str, limit: int = 5) -> dict:
    rows = records[:limit]
    pred_types: list[str] = []
    true_types: list[str] = []
    pred_totals: list[float] = []
    true_totals: list[float] = []
    parsed_rows: list = []
    gold_rows: list[dict] = []
    valid = 0
    shape_ok = 0
    clean_rows = 0
    clean_fp = 0

    for row in rows:
        gold = row["meta"]["gold_audit"]
        gold_payslip = row["payslip"]
        true_types.extend(f["error_type"] for f in gold["findings"])
        true_totals.append(float(gold["total_underpayment"]))
        if gold.get("clean"):
            clean_rows += 1

        try:
            raw = ollama_generate(row["prompt"], model, think=False)
            data = extract_json(raw)
            valid += 1
            if all(key in data for key in ("employee", "earnings", "gross", "net")):
                shape_ok += 1
            extracted = Payslip.from_dict(data)
            parsed_rows.append(extracted)
            gold_rows.append(gold_payslip)
            audit = audit_payslip(extracted)
            pred_types.extend(f.error_type for f in audit.findings)
            pred_totals.append(audit.total_underpayment)
            if gold.get("clean") and not audit.clean:
                clean_fp += 1
        except (ValueError, KeyError, TypeError, OSError):
            pred_totals.append(0.0)
            parsed_rows.append(None)
            gold_rows.append(gold_payslip)

    return {
        "model": model,
        "rows": len(rows),
        "json_valid_rate": round(valid / len(rows), 3) if rows else 0.0,
        "payslip_shape_rate": round(shape_ok / len(rows), 3) if rows else 0.0,
        "field_f1": round(field_f1(parsed_rows, gold_rows, FIELDS), 3),
        "finding_f1": round(finding_f1(pred_types, true_types), 3),
        "rupee_mae": round(rupee_mae(pred_totals, true_totals), 2),
        "exact_total": round(exact_total(pred_totals, true_totals), 3),
        "clean_false_positive_rate": round(clean_fp / clean_rows, 3) if clean_rows else 0.0,
    }
