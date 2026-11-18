"""Select one threshold baseline configuration using validation recordings only."""

from __future__ import annotations

import argparse
import csv
import itertools
from pathlib import Path

import numpy as np
import yaml

from src.data.splits import load_split_manifest
from src.evaluation.matching import instance_scores
from src.evaluation.metrics import pixel_scores
from src.models.threshold_baseline import BaselineConfig, predict_components


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--grid", type=Path, default=Path("configs/baseline_grid.yaml"))
    parser.add_argument("--output", type=Path, default=Path("configs/threshold_baseline_selected.yaml"))
    parser.add_argument("--grid-results", type=Path, default=Path("results/baseline/validation_grid.csv"))
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    with args.grid.open(encoding="utf-8") as source:
        specification = yaml.safe_load(source)
    threshold = float(specification["evaluation"]["match_iou_threshold"])
    if specification["selection"] != {"primary_metric": "mean_instance_f1", "tie_breaker": "mean_pixel_dice"}:
        raise ValueError("Unsupported selection rule")

    samples = []
    for name in manifest["validation"]:
        path = args.processed_root / "validation" / name
        samples.append((
            name,
            np.load(path / "image.npy", allow_pickle=False),
            np.load(path / "mask.npy", allow_pickle=False),
            path / "regions.json",
        ))

    grid = specification["baseline"]
    variable_names = [key for key, value in grid.items() if isinstance(value, list)]
    fixed = {key: value for key, value in grid.items() if not isinstance(value, list)}
    rows = []
    for values in itertools.product(*(grid[key] for key in variable_names)):
        config = BaselineConfig(**fixed, **dict(zip(variable_names, values)))
        per_recording = []
        for name, image, mask, regions_path in samples:
            labels = predict_components(image, config)
            instance = instance_scores(labels, regions_path, threshold)
            pixel = pixel_scores(labels > 0, mask)
            per_recording.append((instance["instance_f1"], pixel["pixel_dice"]))
        rows.append({
            **config.to_dict(),
            "mean_instance_f1": float(np.mean([item[0] for item in per_recording])),
            "mean_pixel_dice": float(np.mean([item[1] for item in per_recording])),
        })

    best = max(rows, key=lambda row: (row["mean_instance_f1"], row["mean_pixel_dice"]))
    args.grid_results.parent.mkdir(parents=True, exist_ok=True)
    with args.grid_results.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    selected = {
        "baseline": {key: best[key] for key in BaselineConfig.__dataclass_fields__},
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
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(yaml.safe_dump(selected, sort_keys=False), encoding="utf-8")
    print(f"Evaluated {len(rows)} candidates on {len(samples)} validation recordings")
    print(f"Selected: {selected['baseline']}")
    print(f"Mean validation instance F1: {best['mean_instance_f1']:.4f}")
    print(f"Mean validation pixel Dice: {best['mean_pixel_dice']:.4f}")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
