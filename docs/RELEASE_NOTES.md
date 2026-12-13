# PayHaq v0.1.0

**Your payslip owes you.** PayHaq is an India-first payslip auditor: it reads a
Karnataka payslip, extracts the structured fields, and audits PF, ESI,
professional tax, overtime, minimum wage, and Form V. Every finding carries the
exact rupee delta, the rule citation, and an ask-HR letter.

## What is in this release

| Asset | What it is |
|---|---|
| `payhaq-audit-4b-lora-v0.1.0.tar.gz` | PEFT LoRA adapter for Qwen3.5-4B, model card, data card, eval script, training metadata |
| `payhaq-dataset-v0.tar.gz` | 2,000 train rows, 250 dev, 250 in-generator test, 30 adversarial test, 200 clean controls |
| `payhaq-demo.mp4` | 34.6-second demo with voiceover |

## Design

The model **extracts**; the deterministic rule engine **audits**. The model is
never asked to do arithmetic it cannot verify, and the rule engine is never
asked to read a messy layout.

## Results

The Stage 3 baseline is in `docs/GO_NO_GO.md`: the regex parser is perfect on
its own template and fails on the adversarial renderer; the Qwen3-4B proxy
extracts numeric fields at 0.919 F1 on the adversarial split but misses
`pay_date`, so Form V flags clean payslips. The tuned Qwen3.5-4B run completed 3/3 iterations with eval loss `0.0134`.
On the 30-row adversarial set the local MLX eval reports **30/30 valid JSON,
numeric-field F1 0.988, finding F1 0.952, MAE ₹3.56, exact total 0.933,
clean FP 0.00**. The 4B proxy was at finding F1 0.00 and clean FP 1.00.

The platform's `best_win_rate` is `0.0`; it is not used as evidence because the
gold JSON runs to 980 tokens and the platform's generation cap is not exposed.
A low cap truncates every output.

## Quick start

```bash
git clone https://github.com/j4yop/payhaq
cd payhaq
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,demo]"
pytest -q
python -m payhaq.demo.app
```

The public demo uses the deterministic regex extractor; the 4B adapter is for
GPU/MLX inference. Use synthetic samples only.

## Links

- Code: https://github.com/j4yop/payhaq
- Browser demo (permanent): https://payhaq-live.vercel.app/app.html
- Full Gradio demo (temporary): https://47dd965d32b4f8b8f2.gradio.live
- Model card: `docs/MODEL_CARD.md`
- Data card: `docs/DATA_CARD.md`

## Disclaimer

PayHaq is an audit assistant, not a law firm, payroll processor, or tax adviser.
Karnataka-first; verify the current notification before making a claim. The
data is synthetic. Do not upload real payslips with personal data.
