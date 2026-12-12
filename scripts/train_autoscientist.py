"""Launch a PayHaq AutoScientist SFT run.

Dry run by default. Pass --execute only after the dataset is uploaded and
the credit estimate has been reviewed.

Example:
    python scripts/train_autoscientist.py \
      --dataset-id dataset_xxx \
      --model Qwen/Qwen3.5-4B \
      --iterations 2 \
      --target-win-rate 0.70
"""

from __future__ import annotations

import argparse
import json
import os


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--model", default="Qwen/Qwen3.5-4B")
    parser.add_argument("--iterations", type=int, default=2)
    parser.add_argument("--target-win-rate", type=float, default=0.70)
    parser.add_argument("--wait", action="store_true", help="Block until the run completes")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    if not 1 <= args.iterations <= 5:
        raise SystemExit("--iterations must be between 1 and 5")
    if not 0.5 < args.target_win_rate <= 1.0:
        raise SystemExit("--target-win-rate must be greater than 0.5 and at most 1.0")

    request = {
        "dataset_id": args.dataset_id,
        "model": args.model,
        "training_method": "instruction",
        "max_iterations": args.iterations,
        "target_win_rate": args.target_win_rate,
    }
    print("AutoScientist request:")
    print(json.dumps(request, indent=2))

    if not args.execute:
        print("\nDry run. Add --execute to launch after reviewing the estimate.")
        return

    if not os.environ.get("ADAPTION_API_KEY"):
        raise SystemExit("Set ADAPTION_API_KEY in the environment or .env first.")

    try:
        from adaption import Adaption
    except ImportError as exc:
        raise SystemExit("Install the Adaption SDK: pip install adaption") from exc

    client = Adaption()
    run = client.autoscientist.create(**request)
    print(f"Launched run {run.id} (status: {run.status})")

    if args.wait:
        run = client.autoscientist.wait_for_completion(run.id)
        print(
            f"Finished: status={run.status} "
            f"iterations={run.iterations_completed}/{run.max_iterations} "
            f"best_win_rate={run.best_win_rate} "
            f"download_available={run.download_available}"
        )
    else:
        print("Track it in the Adaption app; do not launch a second run until this one finishes.")


if __name__ == "__main__":
    main()
