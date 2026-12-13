"""MLX helpers for the PayHaq tuned adapter.

These are imported only when a tuned model is actually used. The 4-bit base is
3 GB and needs Apple Silicon; the public CPU Space keeps the rule-engine path.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import mlx.core as mx
from mlx.utils import tree_flatten
from mlx_lm.tuner.utils import linear_to_lora_layers

TARGET_SUFFIXES = [
    "mlp.down_proj",
    "mlp.gate_proj",
    "mlp.up_proj",
    "self_attn.k_proj",
    "self_attn.o_proj",
    "self_attn.q_proj",
    "self_attn.v_proj",
]
PEFT_PREFIX = "base_model.model.model.language_model."


def attach_adapter(model: Any, adapter_dir: Path) -> int:
    """Attach a PEFT LoRA checkpoint to an MLX text model.

    MLX names the low-rank factors ``lora_a`` (input, rank) and ``lora_b``
    (rank, output); PEFT stores the transposes as ``lora_A`` and ``lora_B``.
    """

    config = json.loads((adapter_dir / "adapter_config.json").read_text(encoding="utf-8"))
    rank = int(config.get("r", 32))
    alpha = float(config.get("lora_alpha", 64))
    text_model = model.model
    linear_to_lora_layers(
        text_model,
        len(text_model.layers),
        {
            "rank": rank,
            "scale": alpha / rank,
            "dropout": 0.0,
            "keys": TARGET_SUFFIXES,
        },
    )

    tensors = mx.load(str(adapter_dir / "adapter_model.safetensors"))
    converted: dict[str, Any] = {}
    for key, value in tensors.items():
        if not key.startswith(PEFT_PREFIX):
            continue
        rest = key[len(PEFT_PREFIX) :]
        if rest.endswith(".lora_A.weight"):
            converted[rest[: -len(".lora_A.weight")] + ".lora_a"] = value.T
        elif rest.endswith(".lora_B.weight"):
            converted[rest[: -len(".lora_B.weight")] + ".lora_b"] = value.T
    if not converted:
        raise ValueError(f"no PEFT LoRA tensors found in {adapter_dir}")
    params = dict(tree_flatten(text_model.parameters()))
    missing = [key for key in converted if key not in params]
    if missing:
        raise ValueError(f"adapter keys do not match the MLX model: {missing[:3]}")
    bad_shape = [
        key
        for key, value in converted.items()
        if tuple(params[key].shape) != tuple(value.shape)
    ]
    if bad_shape:
        raise ValueError(f"adapter shapes do not match the MLX model: {bad_shape[:3]}")
    text_model.load_weights(list(converted.items()), strict=False)
    mx.eval(text_model.parameters())
    return len(converted)


def build_prompt(tokenizer: Any, payslip_text: str, thinking: bool = False) -> str:
    kwargs: dict[str, Any] = {
        "tokenize": False,
        "add_generation_prompt": True,
    }
    if not thinking:
        kwargs["enable_thinking"] = False
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": payslip_text}],
        **kwargs,
    )


def extract_json(text: str) -> dict[str, Any]:
    """Return the first JSON object in a generation, tolerating think blocks."""

    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    start = text.find("{")
    if start == -1:
        raise ValueError("no JSON object in model output")
    try:
        data, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise TypeError("JSON output is not an object")
    return data
