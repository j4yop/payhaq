# PayHaq Rule Pack (Karnataka, v0)

**As of:** 11 December 2026
**Scope:** Karnataka, salaried employees with a payslip. Not legal or tax advice.
**Versioning:** every rule is date-versioned. Keep the old version when a notification changes.

---

## 1. Legal frame

India replaced 29 central labour laws with four Labour Codes, effective **21 November 2025**:

- **Code on Wages, 2019** — subsumes the Payment of Wages Act 1936, Minimum Wages Act 1948, Payment of Bonus Act 1965, and Equal Remuneration Act 1976.
- **Code on Social Security, 2020** — subsumes the EPF Act 1952, ESI Act 1948, Payment of Gratuity Act 1972, Maternity Benefit Act 1961, and others.
- **Industrial Relations Code, 2020**.
- **Occupational Safety, Health and Working Conditions Code, 2020**.

The **Code on Wages (Central) Rules, 2026** were notified on **8 May 2026**. They prescribe **Form V** for wage slips under Section 50(3) read with Rule 52.

**Karnataka anchors:**

- Karnataka Tax on Professions, Trades, Callings and Employments Act, 1976.
- Karnataka Shops and Commercial Establishments Act, 1961 (amended 2026).
- Karnataka minimum wages notification dated **22 May 2026** (81 scheduled employments, 3 zones).
- Karnataka Labour Welfare Fund: employee ₹50/year, employer ₹100/year; 10+ employees from 7 January 2026.
- Income-tax Act, 2025, Section 392 (salary TDS).
- Digital Personal Data Protection Act, 2023.

**Do not cite the old Payment of Wages Act or Minimum Wages Act as the primary law.** They are subsumed by the Code on Wages 2019.

---

## 2. Formulas

### 2.1 Provident Fund (PF)

- Employee: **12% of basic + DA**, capped at **₹25,000/month** from **17 September 2026** (₹15,000 before).
- Employer: 12%, of which 8.33% goes to EPS on wages up to the ceiling.
- Higher wages: only if both sides opt in.
- Source: Code on Social Security, 2020; EPF Scheme; ceiling notification S.O. 5109(E).

```text
pf_wages = min(basic + da, 25000)          # unless both sides opt for higher
employee_pf = 0.12 * pf_wages
employer_pf = 0.12 * pf_wages
```

### 2.2 Employees' State Insurance (ESI)

- Employee: **0.75%** of gross wages.
- Employer: **3.25%**.
- Applies where gross wages are **≤ ₹21,000/month** (**≤ ₹25,000** for a person with a disability).
- Contributions round up to the next rupee.
- Source: Code on Social Security, 2020; ESI rules.

### 2.3 Karnataka professional tax (PT)

- Nil below **₹25,000/month**.
- **₹200/month** at ₹25,000+; **₹300 in February**.
- Annual maximum **₹2,500**.
- PT follows the state where the employee works.
- Source: Karnataka Tax on Professions, Trades, Callings and Employments Act, 1976.

### 2.4 Overtime

- Overtime is paid at **not less than twice the ordinary rate** where the Code on Wages / Karnataka Shops Act applies.
- Karnataka Shops Act: 9 hours/day, 48 hours/week; with overtime up to 10 hours/day; no more than 50 overtime hours in any 3 months.
- Ordinary hourly rate = `(basic + DA) / (days_in_month × 8)`.
- Source: Code on Wages, 2019; Karnataka Shops and Commercial Establishments Act, 1961.

### 2.5 Minimum wage

- Karnataka does not set one state-wide rate. Each scheduled employment has its own rate, zone, and skill category.
- The 22 May 2026 notification covers 81 employments across 3 zones.
- The values in `src/payhaq/rules/minimum_wage.py` are **illustrative** for "Shops and Commercial Establishments." Replace them with the exact notification for the employment you audit.
- Source: Karnataka minimum wages notification dated 22 May 2026.

### 2.6 Form V wage slip

Mandatory fields under Rule 52 of the Code on Wages (Central) Rules, 2026:

- Establishment name and address
- Date of issue; wage period
- Employee name; father's/mother's/spouse's name; designation
- UAN; bank account (masked)
- Wage period; attendance/work done; paid days; LOP days
- Rate of wages: basic, DA, allowances
- Overtime wages (with hours)
- Gross wages
- Deductions: PF, ESI, PT, TDS, others
- Net wages
- Signature of employer/representative

### 2.7 Tax Deducted at Source (TDS)

- Salary TDS under **Section 392 of the Income-tax Act, 2025** (formerly Section 192).
- Based on projected annual income and the old/new regime.
- PayHaq v0 records TDS but does not audit the full projection; the Tax Saver module (optional) handles the estimate.

### 2.8 Labour Welfare Fund (LWF)

- Karnataka: employee **₹50/year**, employer **₹100/year**, due 15 January.
- Coverage: establishments with 10+ employees from 7 January 2026.
- v0 displays LWF as a note; it is not part of the monthly underpayment audit.

---

## 3. Error taxonomy (v0)

| # | `error_type` | What is wrong | Underpayment? | Rule |
|---|---|---|---|---|
| 1 | `pf_wrong_base` | PF calculated on gross instead of basic + DA, or the ceiling is ignored | Yes, if excess PF was deducted | Code on Social Security 2020; PF ceiling ₹25,000 |
| 2 | `esi_wrongly_deducted` | ESI deducted above ₹21,000 gross, or wrong rate | Yes, the excess | Code on Social Security 2020 |
| 3 | `professional_tax_wrong` | Wrong Karnataka slab, wrong state, or PT below the threshold | Yes, if over-deducted | Karnataka PT Act 1976 |
| 4 | `overtime_not_double` | Overtime paid at 1× or 1.5× instead of 2× | Yes | Code on Wages 2019; Karnataka Shops Act 1961 |
| 5 | `unauthorized_deduction` | Uniform, tools, security deposit, excessive fines | Yes | Code on Wages 2019 |
| 6 | `form_v_missing_fields` | Missing UAN, bank account, overtime hours, rates, net pay | No (compliance) | Code on Wages (Central) Rules 2026, Rule 52 |

**v1 candidates (not in the 6-day build unless time):** minimum wage violation, delayed wages, bonus/gratuity, LWF, TDS projection.

---

## 4. Known simplifications

- Minimum wage is checked against **gross** as a conservative proxy; the legal comparison is component-specific.
- TDS is recorded, not fully audited in v0.
- LWF is annual, not monthly.
- The rule pack is Karnataka-only; other states have different PT, minimum wages, and Shops Acts.
- The illustrative minimum-wage table must be replaced with the exact scheduled-employment notification.

---

## 5. Disclaimer

PayHaq is an audit assistant, not a law firm, payroll processor, or tax adviser. The rule pack is date-versioned and may lag a notification. Verify the current law and consult a professional before making a claim. Do not upload real payslips with personal data to the public demo.
