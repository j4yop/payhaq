"""Optional MLX extraction path for the local demo.

The model is loaded lazily: the public CPU Space and the default demo never
import MLX. The local demo shows a "Tuned Qwen3.5-4B (slow)" option when the
4-bit base and the PEFT adapter are present.
"""

from __future__ import annotations

from pathlib import Path

from ..eval.mlx import attach_adapter, build_prompt, extract_json
from ..schema import Payslip

ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = ROOT / "artifacts" / "models" / "qwen3.5-4b-mlx-4bit"
ADAPTER_DIR = ROOT / "artifacts" / "best-checkpoint"

_ENGINE: TunedExtractor | None = None


def available() -> bool:
    return (MODEL_DIR / "model.safetensors").exists() and (
        ADAPTER_DIR / "adapter_model.safetensors"
    ).exists()


class TunedExtractor:
    def __init__(self, model_dir: Path = MODEL_DIR, adapter_dir: Path = ADAPTER_DIR):
        from mlx_lm import generate, load
        from mlx_lm.sample_utils import make_sampler

        self.model, self.tokenizer = load(str(model_dir))
        # <|im_end|> is the chat turn end; add <|endoftext|> as a second stop.
        self.tokenizer.eos_token_ids = set(self.tokenizer.eos_token_ids) | {248044}
        attach_adapter(self.model, adapter_dir)
        self._generate = generate
        self._sampler = make_sampler(temp=0.0)

    def extract(self, payslip_text: str, max_tokens: int = 1050) -> Payslip:
        prompt = build_prompt(self.tokenizer, payslip_text, thinking=False)
        raw = self._generate(
            self.model,
            self.tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            sampler=self._sampler,
            verbose=False,
        )
        return Payslip.from_dict(extract_json(raw))


def get_extractor() -> TunedExtractor:
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = TunedExtractor()
    return _ENGINE
