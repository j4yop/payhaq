"""Evaluation metrics for the PayHaq audit.

The headline metrics are finding F1, error-type accuracy, rupee MAE, exact
total match, JSON validity, and false positives on clean payslips.
"""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from ..rules.audit import audit_payslip
from ..schema import Payslip


def _counter(items: list[str]) -> Counter:
    return Counter(items)


def finding_f1(predicted: list[str], actual: list[str]) -> float:
    pred, act = _counter(predicted), _counter(actual)
    tp = sum((pred & act).values())
    fp = sum((pred - act).values())
    fn = sum((act - pred).values())
    if tp == 0:
        return 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def rupee_mae(predicted: list[float], actual: list[float]) -> float:
    if not actual:
        return 0.0
    return sum(abs(p - a) for p, a in zip(predicted, actual)) / len(actual)


def exact_total(predicted: list[float], actual: list[float]) -> float:
    if not actual:
        return 1.0
    return sum(1 for p, a in zip(predicted, actual) if abs(p - a) < 0.5) / len(actual)


def json_valid(text: str) -> bool:
    try:
        json.loads(text)
        return True
    except (TypeError, ValueError):
        return False


def evaluate_records(records: list[dict[str, Any]]) -> dict[str, float]:
    """Evaluate the rule engine as a baseline over generated records."""

    pred_types: list[str] = []
    true_types: list[str] = []
    pred_totals: list[float] = []
    true_totals: list[float] = []
    false_positives = 0
    clean_rows = 0

    for row in records:
        payslip = Payslip.from_dict(row["payslip"])
        expected = json.loads(row["completion"])
        audit = audit_payslip(payslip)
        pred_types.extend(f.error_type for f in audit.findings)
        true_types.extend(f["error_type"] for f in expected["findings"])
        pred_totals.append(audit.total_underpayment)
        true_totals.append(float(expected["total_underpayment"]))
        if expected.get("clean"):
            clean_rows += 1
            if not audit.clean:
                false_positives += 1

    return {
        "rows": float(len(records)),
        "finding_f1": finding_f1(pred_types, true_types),
        "rupee_mae": rupee_mae(pred_totals, true_totals),
        "exact_total": exact_total(pred_totals, true_totals),
        "clean_false_positive_rate": (false_positives / clean_rows) if clean_rows else 0.0,
    }
