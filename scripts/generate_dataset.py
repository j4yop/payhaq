"""Wrapper around the PayHaq simulator for dataset generation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from payhaq.simulator.generate import TEMPLATES, generate_dataset


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=2000)
    parser.add_argument("--out", type=Path, default=Path("data/train.jsonl"))
    parser.add_argument("--clean-out", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--template", choices=TEMPLATES, default="standard")
    parser.add_argument("--noisy-variant", choices=["train", "test"], default="train")
    parser.add_argument("--id-prefix", default="payhaq")
    parser.add_argument("--split-name", default="train")
    parser.add_argument("--clean-rate", type=float, default=0.25)
    args = parser.parse_args()

    stats = generate_dataset(
        args.rows,
        args.out,
        args.clean_out,
        seed=args.seed,
        template=args.template,
        clean_rate=args.clean_rate,
        noisy_variant=args.noisy_variant,
        id_prefix=args.id_prefix,
        split_name=args.split_name,
    )
    print(json.dumps(stats, indent=2))
    print(f"wrote {args.out}")
    if args.clean_out:
        print(f"wrote {args.clean_out}")


if __name__ == "__main__":
    main()
