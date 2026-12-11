# Submission Playbook — PayHaq

**Deadline:** 17 December 2026, 11:59 PM IST
**Target:** submit **16 December 2026**

---

## 1. HackCulture submission fields

| Field | Required | PayHaq |
|---|---|---|
| Briefly describe your idea | Yes | See §2 |
| Kaggle link | Yes | Model + dataset |
| Hugging Face link | Yes | LoRA + model card |
| Project GitHub | Optional | `github.com/j4yop/payhaq` (make public) |
| Instagram / LinkedIn / X | Optional | Add the demo video post |
| Additional URL | Optional | Demo Space, video |

One submission only; no edits after submission.

---

## 2. Idea description template

> **PayHaq — every rupee, your right.**
>
> Indian payslips are hard to verify. Workers cannot easily check whether PF was calculated on the right base, whether ESI should have been deducted, whether professional tax used the correct Karnataka slab, whether overtime was paid at twice the ordinary rate, or whether the wage slip contains the mandatory Form V fields. Payroll software is built for employers; employees have almost no audit tool.
>
> PayHaq reads an Indian payslip and returns a line-by-line audit: the exact rupees owed, the rule that applies, and an “ask HR” letter. It is built on a 4B LoRA model (Qwen3.5-4B) fine-tuned on 2,000 synthetic Karnataka payslips with exact simulator labels. A deterministic rule engine verifies PF, ESI, professional tax, overtime, and Form V, so the model’s extraction is always checked by arithmetic. The model is evaluated on held-out and out-of-generator payslips, with the gap reported.
>
> **Why it matters:** PF/ESI/PT/TDS errors, minimum-wage violations, and delayed wages are common; the Code on Wages universalises rights but enforcement is complaint-driven. PayHaq gives the worker the first move.
>
> **Stack:** Adaptive Data (Invent/Forge/Blueprint/Expand), AutoScientist (SFT, 2 iterations), Visualize (error coverage), HF + Kaggle open release.
>
> **Links:** [Hugging Face] · [Kaggle] · [GitHub] · [Demo] · [90-sec video]
>
> **Disclaimer:** PayHaq is an audit assistant, not legal or tax advice. Karnataka-first; verify the current notification.

---

## 3. 90-second video script

| Time | Shot | Voiceover |
|---|---|---|
| 0–8s | PayHaq logo + tagline | “Your payslip owes you. PayHaq finds what’s missing.” |
| 8–20s | The problem | “PF on the wrong base. ESI deducted above the ceiling. Overtime paid at 1×. Workers can’t check.” |
| 20–40s | Upload a sample | “Upload a payslip. PayHaq extracts every line.” |
| 40–60s | Findings + total | “₹4,250 owed — PF, overtime, professional tax. Here’s the rule.” |
| 60–75s | Letter | “Here’s the letter to HR. Here’s the evidence pack.” |
| 75–90s | Release | “Open weights on Hugging Face and Kaggle. Karnataka-first. English and Hindi. PayHaq — every rupee, your right.” |

---

## 4. Pre-submit checklist

- [ ] Kaggle link public; model card mirrored.
- [ ] Hugging Face link public; model card complete.
- [ ] GitHub repo public (or the release artifacts are public).
- [ ] Demo Space live; tested logged out.
- [ ] Video uploaded; link works.
- [ ] Idea description has the headline result and the out-of-generator gap.
- [ ] Model card has the eval table.
- [ ] Data card is in the repo.
- [ ] All links tested in an incognito window.
- [ ] Submission screenshot saved.
- [ ] Submitted by **16 December**.

---

## 5. Post-submission

- [ ] Share the demo on LinkedIn/X, tag Adaption and HackCulture.
- [ ] Add the submission link to the repo README.
- [ ] Keep the HF/Kaggle links stable.
- [ ] Do not edit the submission after the deadline.
