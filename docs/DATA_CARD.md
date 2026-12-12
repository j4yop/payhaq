# Data Card — PayHaq Synthetic Payslips v0

**Version:** 0.1.0
**Generated:** December 2026
**Synthetic:** yes — no real employees, no real payslips, no PII.
**Scope:** Karnataka, salaried employees, six error types.
**License:** CC BY 4.0 for the generated data; MIT for the code.

---

## 1. Purpose

Train and evaluate a model that reads an Indian payslip, extracts its fields, and localizes payroll errors so a deterministic rule engine can compute the rupee underpayment.

## 2. Schema

Each JSONL row:

```json
{
  "id": "payhaq-000001",
  "prompt": "You are PayHaq... PAYSLIP ... AUDIT JSON",
  "completion": "{\"employee\": {...}, \"employer\": {...}, \"earnings\": [...], \"deductions\": [...], \"gross\": 0, \"net\": 0, ...}",
  "meta": {"template": "standard", "split": "train_std", "clean": true, "error_types": [], "total_underpayment": 0, "gold_audit": {...}},
  "payslip": {"employee": {...}, "employer": {...}, "earnings": [...], "deductions": [...], "gross": 0, "net": 0, ...}
}
```

The `completion` is the structured Payslip extraction target; `meta.gold_audit` is the audit; `payslip` is the gold structured record.

## 3. Splits

| Split | Rows | Notes |
|---|---:|---|
| Train | 2,000 | 1,400 standard + 300 independent + 300 noisy (`train` variant) |
| Dev | 250 | Standard renderer; error analysis |
| Test (in-generator) | 250 | Standard renderer |
| Test (out-of-generator) | 30 | Adversarial layout from `simulator/adversarial.py`; never used in training |
| Clean control | 200 | False-positive rate |
| Hindi sample | deferred | v0 has no Hindi training rows; the demo localizes the UI only |

### Generated v0 stats

| Metric | Value |
|---|---:|
| Train rows | 2,000 |
| Train clean | 531 (26.6%) |
| Train error rows | 1,469 |
| PF wrong base | 215 |
| Overtime not 2× | 252 |
| Professional tax wrong | 270 |
| ESI wrongly deducted | 233 |
| Form V missing | 222 |
| Unauthorised deduction | 277 |
| Mean rupee owed (error rows) | ₹888.94 |
| Validation errors | 0 |

`form_v_missing_fields` is a compliance finding with a zero rupee delta; the mean rupee figure excludes it from the headline.

**Out-of-generator note:** `test_out` uses a **separate adversarial renderer** (`simulator/adversarial.py`) with a totals-first layout, different labels, and a different amount format; it is never used in training. It is still synthetic, so it tests renderer generalization, not real-world OCR. Replace it with real/redacted payslips before a production claim.

## 4. Generation

1. **Profiles:** basic, DA, HRA, special allowance, conveyance, overtime, LOP, zone, skill, TDS, loan.
2. **Payroll calculator:** PF, ESI, Karnataka PT, overtime, net pay.
3. **Error injector:** 0–2 errors per payslip, exact labels and deltas.
4. **Renderer:** standard and compact layouts; English only in v0.
5. **Audit engine:** produces `meta.gold_audit` for evaluation; the model's `completion` is the extraction, not the audit.

## 5. Labels

Deterministic. The label comes from the simulator's state and the rule engine, not an LLM judge. Every finding has an exact `error_type`, `expected`, `actual`, `delta`, `rule`, and `evidence`.

## 6. Coverage

- PF wrong base
- ESI wrongly deducted
- Karnataka professional tax wrong
- Overtime not 2×
- Unauthorised deduction
- Form V missing fields

**Not covered in v0:** minimum wage violation, delayed wages, bonus/gratuity, LWF, full TDS projection, other states.

## 7. Known limitations

- The minimum-wage table is **illustrative** for "Shops and Commercial Establishments"; replace it with the exact 22 May 2026 notification.
- TDS is recorded, not fully audited.
- The payslip layouts are synthetic; real ADP/Zoho/Keka/greytHR layouts may differ.
- v0 has no Hindi training rows; do not claim Hindi extraction. The demo UI is localized.
- The data is not legal advice.

## 8. Ethical / privacy notes

- No real employee data.
- No PII.
- The demo uses synthetic samples.
- The model card must state that the data is synthetic and the rule pack is Karnataka-only.

## 9. Citation

If you use the data, cite:

> PayHaq Synthetic Payslips v0 (2026). Synthetic Karnataka payslips for payroll-error auditing. GitHub: j4yop/payhaq.
