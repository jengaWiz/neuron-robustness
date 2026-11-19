"""Select probability threshold and component size using validation data only."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
from pathlib import Path

import numpy as np
import yaml

from src.data.splits import load_split_manifest
from src.evaluation.matching import instance_scores
from src.evaluation.metrics import pixel_scores
from src.models.postprocessing import components_from_probability


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("random_forest", "unet"))
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--results-root", type=Path, default=Path("results"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--grid", type=Path, default=Path("configs/learned_postprocessing_grid.yaml"))
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    with args.grid.open(encoding="utf-8") as source:
        specification = yaml.safe_load(source)
    threshold = float(specification["evaluation"]["match_iou_threshold"])
    grid = specification["postprocessing"]
    variable_names = [key for key, value in grid.items() if isinstance(value, list)]
    fixed = {key: value for key, value in grid.items() if not isinstance(value, list)}

    samples = []
    for name in manifest["validation"]:
        recording = args.processed_root / "validation" / name
        probability_path = args.results_root / args.model / "validation" / f"{name}-probability.npy"
        samples.append((
            np.load(probability_path, allow_pickle=False),
            np.load(recording / "mask.npy", allow_pickle=False),
            recording / "regions.json",
        ))
    rows = []
    for values in itertools.product(*(grid[key] for key in variable_names)):
        settings = {**fixed, **dict(zip(variable_names, values))}
        per_recording = []
        for probability, mask, regions_path in samples:
            labels = components_from_probability(probability, **settings)
            instance = instance_scores(labels, regions_path, threshold)
            pixel = pixel_scores(labels > 0, mask)
            per_recording.append((instance["instance_f1"], pixel["pixel_dice"]))
        rows.append({
            **settings,
            "mean_instance_f1": float(np.mean([value[0] for value in per_recording])),
            "mean_pixel_dice": float(np.mean([value[1] for value in per_recording])),
        })

    best = max(rows, key=lambda row: (row["mean_instance_f1"], row["mean_pixel_dice"]))
    output = args.results_root / args.model / "validation_grid.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    checkpoint = Path("checkpoints/random_forest.joblib" if args.model == "random_forest" else "checkpoints/unet_best.pt")
    selected = {
        "model": args.model,
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
        "postprocessing": {key: best[key] for key in grid},
        "evaluation": {"match_iou_threshold": threshold},
        "selection": {
            "split": "validation",
            "recordings": manifest["validation"],
            "metric": "mean_instance_f1",
            "tie_breaker": "mean_pixel_dice",
            "mean_instance_f1": best["mean_instance_f1"],
            "mean_pixel_dice": best["mean_pixel_dice"],
            "candidates_evaluated": len(rows),
        },
    }
    selected_path = Path(f"configs/{args.model}_selected.yaml")
    selected_path.write_text(yaml.safe_dump(selected, sort_keys=False), encoding="utf-8")
    print(f"Evaluated {len(rows)} {args.model} settings on validation recordings")
    print(f"Selected: {selected['postprocessing']}")
    print(f"Mean validation F1={best['mean_instance_f1']:.4f}, Dice={best['mean_pixel_dice']:.4f}")
    print(f"Saved: {selected_path}")


if __name__ == "__main__":
    main()
