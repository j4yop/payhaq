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
  "completion": "{\"findings\": [...], \"total_underpayment\": 0, \"clean\": true, \"summary\": \"...\"}",
  "meta": {"template": "standard", "clean": true, "error_types": [], "total_underpayment": 0, "low_wage": false},
  "payslip": {"employee": {...}, "employer": {...}, "earnings": [...], "deductions": [...], "gross": 0, "net": 0, ...}
}
```

The `payslip` field is the structured gold record; the `completion` is the audit JSON.

## 3. Splits

| Split | Rows | Notes |
|---|---:|---|
| Train | 2,000 | 25% clean |
| Dev | 250 | Error analysis |
| Test (in-generator) | 250 | Same renderer |
| Test (out-of-generator) | 30 | Second renderer / real-redacted |
| Clean control | 200 | False-positive rate |
| Hindi sample | 300–500 | Expand / translated |

## 4. Generation

1. **Profiles:** basic, DA, HRA, special allowance, conveyance, overtime, LOP, zone, skill, TDS, loan.
2. **Payroll calculator:** PF, ESI, Karnataka PT, overtime, net pay.
3. **Error injector:** 0–2 errors per payslip, exact labels and deltas.
4. **Renderer:** standard and compact layouts; English (Hindi sample via Expand).
5. **Audit engine:** produces the gold `completion`.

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
- The Hindi sample is a translation, not a native speaker's rewrite.
- The data is not legal advice.

## 8. Ethical / privacy notes

- No real employee data.
- No PII.
- The demo uses synthetic samples.
- The model card must state that the data is synthetic and the rule pack is Karnataka-only.

## 9. Citation

If you use the data, cite:

> PayHaq Synthetic Payslips v0 (2026). Synthetic Karnataka payslips for payroll-error auditing. GitHub: j4yop/payhaq.
