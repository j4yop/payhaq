# Host the PayHaq demo permanently

The Gradio **share** link (`*.gradio.live`) is temporary: it lasts up to a week and
only while the process runs on this Mac. Judges need a stable URL, so the app has
to run on a host that stays up.

The app is a normal Gradio/Python process. It binds whatever the host provides:
`PORT`, `GRADIO_SERVER_PORT`, or `PAYHAQ_PORT`, and `0.0.0.0` for
`GRADIO_SERVER_NAME`.

| Option | URL | Cost | Tuned model? | Credential needed |
|---|---|---|---|---|
| Render (full Gradio UI) | one-click from the repo | Free tier (sleeps when idle) | No | Render account |
| **Hugging Face Spaces** | `https://huggingface.co/spaces/j4yop/payhaq-demo` | **PRO required** (402 on free) | No | HF PRO |
| Render | `https://payhaq-demo.onrender.com` | Free tier (sleeps when idle) | No | Render account |
| Railway / Fly.io | custom | Small | No | account |
| **Vercel static demo** (live now) | `https://payhaq.vercel.app/app.html` | Free | No (rules only) | none |
| Vercel landing page | `https://payhaq.vercel.app` | Free | Never | none |

The **permanent** public demo is the Vercel/Pyodide build: the Python rule engine
runs client-side, so there is no server to sleep or expire. The full Gradio UI
(Hindi summary, evidence pack, tuned-model toggle) needs a server; Render is the
free option. The tuned 4B extractor needs Apple Silicon/MLX or a GPU, so no
free CPU host runs it. The adapter is released on Hugging Face
and in the GitHub release.

## 1. Hugging Face Space (recommended)

1. Create a **write** token at <https://huggingface.co/settings/tokens>.
2. Add it locally: `HF_TOKEN=hf_...` in `~/payhaq/.env` (never commit it).
3. Then:

```bash
cd ~/payhaq
source .venv/bin/activate
python scripts/build_space.py
python - <<'PY'
import os
from pathlib import Path
from huggingface_hub import HfApi

for line in Path(".env").read_text().splitlines():
    if line.startswith("HF_TOKEN="):
        os.environ["HF_TOKEN"] = line.split("=", 1)[1].strip()

api = HfApi()
repo_id = "j4yop/payhaq-demo"
api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="gradio", exist_ok=True)
api.upload_folder(repo_id=repo_id, repo_type="space", folder_path="artifacts/space",
                  commit_message="PayHaq demo v0.1.0")
print(f"https://huggingface.co/spaces/{repo_id}")
PY
```

The Space builds `artifacts/space` (app, package, samples). It does not include the
3 GB model.

## 2. Render (free permanent app)

The repo has a `render.yaml` blueprint and a one-click button in the README:

**https://render.com/deploy?repo=https://github.com/j4yop/payhaq**

Sign in to Render, approve the Blueprint, and it builds `pip install -e ".[demo]"` and starts `python -m payhaq.demo.app`. The free instance sleeps after idle; the first request takes ~30–60 s to wake.

Or create a Web Service manually with:

- Build: `pip install -e ".[demo]"`
- Start: `python -m payhaq.demo.app`
- Env: `GRADIO_SERVER_NAME=0.0.0.0`, `GRADIO_ANALYTICS_ENABLED=False`

## 3. Docker (any host)

```bash
docker build -t payhaq .
docker run -p 7860:7860 payhaq
```

`Dockerfile` installs the package plus the demo extra and exposes port 7860.

## 4. Vercel static demo (live now)

**https://payhaq.vercel.app/app.html**

This is the permanent, no-server demo. `web/app.html` loads Pyodide, unpacks
`web/pyhaq.zip`, and runs the same parser + rule engine in the browser. It is a
**standalone Vercel project deployed from a copy outside the Git repo**, so a
GitHub push cannot overwrite it.

To update it:

```bash
rm -rf /tmp/payhaq-deploy
cp -R ~/payhaq/web /tmp/payhaq-deploy
cd /tmp/payhaq-deploy
vercel link --project payhaq --yes
vercel deploy --prod --yes
```

The canonical project is `payhaq`, aliased to **https://payhaq.vercel.app**.
`payhaq-web.vercel.app` is a legacy mirror of the same build; do not deploy new
work there. Verify the alias with `vercel alias ls`.

## Verify after deploy

**Browser demo (permanent):**

- Open `https://payhaq.vercel.app/app.html` logged out.
- PF sample: **₹3,816.00**, one finding.
- Clean sample: **₹0.00**, no finding.
- Overtime sample: **₹1,100.00**, one finding.
- Type a synthetic payslip: it parses and audits locally.

**Full Gradio demo (temporary):**

- Clean + **हिंदी**: no finding.
- Tax-break leads under the findings.
- Download the evidence pack.
- Tuned-model toggle (Apple Silicon).
