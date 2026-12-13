# PayHaq Architecture

## 1. The one diagram

```text
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│ Payslip PDF/IMG │────▶│ Extractor        │────▶│ Payslip schema   │
│ or pasted text  │     │ (4B or regex)    │     │ (validated JSON) │
└─────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                          │
                                                          ▼
                                               ┌────────────────────┐
                                               │ Deterministic      │
                                               │ rule engine        │
                                               │ PF / ESI / PT / OT │
                                               │ / Form V / min wage│
                                               └─────────┬──────────┘
                                                         │
                                                         ▼
                                               ┌────────────────────┐
                                               │ Audit + evidence   │
                                               │ + ask-HR letter    │
                                               └────────────────────┘
```

## 2. Components

| Component | Path | Job |
|---|---|---|
| Schema | `src/payhaq/schema.py` | The contract: `Payslip`, `Line`, `Finding`, `Audit` |
| Rule pack | `src/payhaq/rules/` | PF, ESI, PT, overtime, Form V, audit; optional illustrative minimum wage |
| Simulator | `src/payhaq/simulator/` | Profiles, payroll calculator, error injector, renderer |
| Eval | `src/payhaq/eval/` | F1, numeric-field F1, MAE, exact total, JSON validity, clean FP |
| Baseline | `src/payhaq/baseline/` | Regex parser + local Ollama smoke harness for Stage 3 |
| Demo | `src/payhaq/demo/` | Gradio UI, samples, letter |
| Scripts | `scripts/` | Dataset, samples, AutoScientist, HF publishing |

## 3. Model vs rules

**The model does:**
- read messy layouts,
- extract fields,
- localize likely errors,
- explain the finding in plain language.

**The rules engine does:**
- PF, ESI, PT, overtime, Form V arithmetic (minimum wage is opt-in),
- statutory ceilings,
- the final rupee delta,
- the citation.

This split is deliberate. The model is not asked to do arithmetic it cannot verify; the engine is not asked to read a PDF. The evaluation measures both separately:

- **numeric-field F1** — the model's extraction job,
- **finding F1** — the joint system's job.

## 4. Data flow

1. **Synthetic generation:** profiles → compliant payslip → error injection → rendered text + gold audit.
2. **Adaption:** `prompt` = system prompt + payslip text; `completion` = gold audit JSON.
3. **Training:** Qwen3.5-4B, LoRA, SFT, 3 iterations.
4. **Inference:** model outputs JSON; the rule engine recomputes and reconciles.
5. **Demo:** sample or pasted text → extracted fields → findings → total → letter.
6. **Release:** LoRA on HF, dataset/model on Kaggle, GitHub source, model card.

## 5. Deployment

- **Demo:** Gradio on Hugging Face Spaces (free). The CPU demo uses the deterministic regex extractor; the 4B adapter is released for GPU/inference use.
- **Model:** LoRA adapter on HF; inference with PEFT + MLX/transformers.
- **Fallback:** the rule-engine baseline runs without a model, so the demo never dies.
- **Privacy:** redact the employee name, UAN, and bank account before display; PAN/address are not displayed; do not store uploads; use synthetic samples in the public demo.

## 6. Failure modes

| Failure | Detection | Fallback |
|---|---|---|
| PDF parse fails | Exception / empty fields | Pasted text; pre-loaded samples |
| Model returns invalid JSON | JSON parser | Repair prompt / rule engine |
| Model misses a finding | Eval F1 | Rule engine catches arithmetic errors |
| Out-of-generator gap > 0.20 | Eval table | Report honestly; narrow the claim |
| Credits run out | Balance check | 4B, fewer iterations, no DPO |

## 7. Security and privacy

- No real payslips in the repo or the public demo.
- `.env` is gitignored; keys are never committed.
- PII redaction before display.
- The demo says "not legal advice."
- The model card documents synthetic training data and limitations.
