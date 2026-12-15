# Submission Playbook — PayHaq

**Deadline:** 17 December 2026, 11:59 PM IST
**Target:** submit **16 December 2026**

---

## 1. HackCulture submission fields

| Field | Required | PayHaq |
|---|---|---|
| Briefly describe your idea | Yes | §2 |
| Kaggle link | Yes | https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit |
| Hugging Face link | Yes | https://huggingface.co/j4yop/payhaq-audit-4b |
| Project GitHub | Optional | https://github.com/j4yop/payhaq — public |
| Instagram / LinkedIn / X | Optional | Demo-video post, if accounts are available |
| Additional URL | Optional | Browser demo: https://payhaq-web.vercel.app/app.html |

One submission only; no edits after submission.

---

## 2. Idea description

> **PayHaq — every rupee, your right.**
>
> Indian payslips are hard to verify. Workers cannot easily check whether PF was calculated on the right base, whether ESI should have been deducted, whether professional tax used the correct Karnataka slab, whether overtime was paid at twice the ordinary rate, or whether the wage slip contains the mandatory Form V fields. Payroll software is built for employers; employees have almost no audit tool.
>
> PayHaq reads an Indian payslip and returns a line-by-line audit: the exact rupees owed, the rule that applies, an “ask HR” letter, an evidence pack, and tax-break leads. It is built on a Qwen3.5-4B LoRA model fine-tuned on 2,000 synthetic Karnataka payslips with exact simulator labels. A deterministic rule engine verifies PF, ESI, professional tax, overtime, and Form V, so the model’s extraction is always checked by arithmetic.
>
> On the 30-row out-of-generator adversarial set, the tuned model is at **30/30 valid JSON, numeric-field F1 0.988, finding F1 0.952, MAE ₹3.56, exact total 0.933, and clean FP 0.00**. On the in-generator split it is at finding F1 1.00, and on the 34-row clean control it reports 0 false positives. The 4B proxy was at finding F1 0.00 and clean FP 1.00. The local eval is the evidence; the platform’s 100–0 binary judge chart is reported but not used as the task metric.
>
> **Why it matters:** PF/ESI/PT/TDS errors, minimum-wage violations, and delayed wages are common; the Code on Wages universalises rights but enforcement is complaint-driven. PayHaq gives the worker the first move.
>
> **Stack:** synthetic payroll simulator, deterministic audit engine, Qwen3.5-4B LoRA SFT (3 AutoScientist iterations), Gradio demo, Hugging Face + Kaggle release.
>
> **Links:** [Hugging Face](https://huggingface.co/j4yop/payhaq-audit-4b) · [GitHub](https://github.com/j4yop/payhaq) · [Browser demo](https://payhaq-web.vercel.app/app.html) · [34.6s video](https://github.com/j4yop/payhaq/releases/download/v0.1.0/payhaq-demo.mp4)
>
> **Disclaimer:** PayHaq is an audit assistant, not legal or tax advice. Karnataka-first; verify the current notification.

---

## 3. Demo video

**Cut:** 34.6 seconds, 1280×800, English voiceover (Tara, en-IN).
File: `artifacts/video/payhaq-demo.mp4`.

| Time | Shot | Voiceover |
|---|---|---|
| 0–3s | Title: **PayHaq — Your payslip owes you.** | — |
| 3–10s | PF-error sample; total **₹3,816.00** | “Indian payslips are hard to verify. PF on the wrong base. ESI above the ceiling. Overtime at one times.” |
| 10–16s | Findings table + rule citation | “PayHaq reads the payslip, extracts every line, and audits it against the Karnataka rule pack.” |
| 16–22s | Ask-HR letter + evidence pack | “Three thousand eight hundred sixteen rupees owed, with the exact rule. Download the evidence pack, and the ask-HR letter.” |
| 22–28s | Clean sample + **हिंदी**; no findings | “Switch to Hindi, and a clean payslip reports no findings.” |
| 31.6–34.6s | End card | “PayHaq. Every rupee, your right.” |

The recording script is `scripts/record_demo.mjs`; the title/end cards are rendered from HTML.

---

## 4. Pre-submit checklist

- [x] Tuned eval finished; model card and README tuned rows filled.
- [x] Hugging Face adapter/model card public.
- [x] Kaggle dataset public: https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit
- [x] GitHub repo public; no secrets or PII in history.
- [x] Permanent browser demo tested logged out; PF = ₹3,816, clean = ₹0.
- [x] Video uploaded to the GitHub release; link works.
- [x] Idea description has the headline result and the out-of-generator gap.
- [x] All public links checked (HTTP 200).
- [ ] Submission screenshot saved.
- [ ] Submitted by **16 December**.

---

## 5. Release commands

```bash
cd ~/payhaq
source .venv/bin/activate

# Hugging Face adapter (needs HF_TOKEN in .env or the environment)
python scripts/stage_hf_model.py
python scripts/publish_hf.py \
  --repo-id j4yop/payhaq-audit-4b \
  --adapter-dir artifacts/hf-model \
  --execute

# HF Space (same token)
python scripts/build_space.py
# then upload artifacts/space to the Space repo; see docs/DEPLOY.md
```

Kaggle is published: https://www.kaggle.com/datasets/j4yeeh/payhaq-karnataka-payslip-audit. It contains the LoRA adapter, all five data splits, the model/data cards, the eval harness, and the training metadata. To reproduce the upload, run `python scripts/publish_kaggle.py --execute` (see `docs/KAGGLE.md`).

---

## 6. Post-submission

- [ ] Share the demo on LinkedIn/X, tag Adaption and HackCulture.
- [ ] Add the submission link to the repo README.
- [ ] Keep the HF/Kaggle links stable.
- [ ] Do not edit the submission after the deadline.
