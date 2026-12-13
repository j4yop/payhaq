# PayHaq — Product Truth

## What it is

PayHaq is an India-first payslip auditor. A worker pastes a payslip; PayHaq
extracts the structured fields, checks PF, ESI, professional tax, overtime, and
Form V against Karnataka-first rules, and returns the exact rupees owed, the
rule that applies, an ask-HR letter, and an evidence pack.

## Who it is for

Salaried workers in Karnataka who cannot verify their own payslip, and the
advocates, HR reviewers, and legal-aid volunteers who help them. Payroll
software is built for employers; PayHaq is the employee-side audit.

## The one action

**Audit a payslip.** The landing page sends people to the browser audit; the
audit surface returns a finding ledger and a total.

## Surfaces

- **Landing page** (`web/index.html`) — Persuade. Explain the product, show the
  real audit artifact, prove the result, send to the audit.
- **Browser audit** (`web/app.html`) — Operate. Paste or pick a sample, read the
  finding ledger, total, rules, and evidence.
- **Gradio demo** (`src/payhaq/demo/app.py`) — Operate. The full demo with
  Hindi, tax-break leads, evidence pack, and an optional tuned-model extractor.

## Product truth to preserve

- Six core checks: PF wrong base, ESI wrongly deducted, professional tax wrong,
  overtime not 2×, unauthorised deduction, Form V completeness.
- The model extracts; the deterministic rule engine audits. The model is not
  asked to do arithmetic.
- Measured adversarial result: 30/30 valid JSON, numeric-field F1 0.988,
  finding F1 0.952, MAE ₹3.56, exact total 0.933, clean FP 0.00.
- The platform's 100–0 binary judge chart is reported, not hidden; it is not the
  task metric.
- Releasing: Qwen3.5-4B LoRA adapter on Hugging Face, code/data/video on GitHub.
- Synthetic samples only. No real PII. An audit, not legal or tax advice.
- Karnataka-first; the minimum-wage check is illustrative and opt-in.

## Visual assumptions

The user asked for a frontend redesign with no pinned palette or font. PayHaq is
a financial audit for workers, not a generic SaaS. The design world is a **wage
ledger / broadsheet**: warm paper, ink, a serif display voice, safety orange for
the amount owed, deep green for verified/clean, ruled lines, tabular numerals,
and real audit artifacts. No violet, no glass, no gradient text, no eyebrow
labels, no numbered section markers, no stat-card hero.
