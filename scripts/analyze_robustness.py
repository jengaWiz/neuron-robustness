"""Compute paired per-recording changes from the fixed-model robustness sweep."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.evaluation.paired_changes import paired_changes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("results/robustness/per_recording.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/robustness/paired_changes.csv"))
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    changes = paired_changes(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(changes[0]))
        writer.writeheader()
        writer.writerows(changes)
    print(f"Saved {len(changes)} paired recording-level rows to {args.output}")


if __name__ == "__main__":
    main()
