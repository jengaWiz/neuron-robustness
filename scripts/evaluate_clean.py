"""Evaluate the selected threshold baseline on clean held-out recordings."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml

from src.data.splits import load_split_manifest
from src.evaluation.matching import instance_scores
from src.evaluation.metrics import pixel_scores
from src.models.threshold_baseline import BaselineConfig, predict_components


def save_comparison(
    image: np.ndarray, truth: np.ndarray, labels: np.ndarray, output: Path,
    prediction_title: str = "Threshold predictions",
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), sharex=True, sharey=True)
    for ax, mask, color, title in (
        (axes[0], truth, "lime", "Annotated neurons"),
        (axes[1], labels > 0, "tab:orange", prediction_title),
    ):
        ax.imshow(image, cmap="gray", vmin=0, vmax=1, interpolation="nearest")
        if mask.any() and not mask.all():
            ax.contour(mask.astype(float), levels=[0.5], colors=color, linewidths=0.5)
        ax.set_title(title)
        ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("validation", "test"), default="test")
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--config", type=Path, default=Path("configs/threshold_baseline_selected.yaml"))
    parser.add_argument("--results-root", type=Path, default=Path("results/baseline"))
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    with args.config.open(encoding="utf-8") as source:
        selected = yaml.safe_load(source)
    if selected["selection"]["split"] != "validation":
        raise ValueError("The baseline configuration must be selected on validation data")
    config = BaselineConfig(**selected["baseline"])
    threshold = float(selected["evaluation"]["match_iou_threshold"])
    output = args.results_root / f"clean_{args.split}"
    output.mkdir(parents=True, exist_ok=True)

    rows = []
    for name in manifest[args.split]:
        recording = args.processed_root / args.split / name
        image = np.load(recording / "image.npy", allow_pickle=False)
        truth = np.load(recording / "mask.npy", allow_pickle=False)
        labels = predict_components(image, config)
        instance = instance_scores(labels, recording / "regions.json", threshold)
        pixel = pixel_scores(labels > 0, truth)
        row = {"recording": name, **pixel, **{key: value for key, value in instance.items() if key != "matches"}}
        rows.append(row)
        np.save(output / f"{name}-labels.npy", labels)
        (output / f"{name}-matches.json").write_text(json.dumps(instance["matches"], indent=2) + "\n")
        save_comparison(image, truth, labels, output / f"{name}-comparison.png")
        print(f"{name}: F1={instance['instance_f1']:.4f}, Dice={pixel['pixel_dice']:.4f}")

    with (output / "per_recording.csv").open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    totals = {key: sum(row[key] for row in rows) for key in ("true_positive", "false_positive", "false_negative")}
    precision_denominator = totals["true_positive"] + totals["false_positive"]
    recall_denominator = totals["true_positive"] + totals["false_negative"]
    micro_precision = totals["true_positive"] / precision_denominator if precision_denominator else 0.0
    micro_recall = totals["true_positive"] / recall_denominator if recall_denominator else 0.0
    summary = {
        "split": args.split,
        "recordings": manifest[args.split],
        "baseline": config.to_dict(),
        "match_iou_threshold": threshold,
        "mean_instance_f1": float(np.mean([row["instance_f1"] for row in rows])),
        "mean_pixel_iou": float(np.mean([row["pixel_iou"] for row in rows])),
        "mean_pixel_dice": float(np.mean([row["pixel_dice"] for row in rows])),
        "micro_instance_precision": micro_precision,
        "micro_instance_recall": micro_recall,
        "micro_instance_f1": 2 * micro_precision * micro_recall / (micro_precision + micro_recall)
        if micro_precision + micro_recall else 0.0,
        **totals,
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Mean {args.split} F1={summary['mean_instance_f1']:.4f}, Dice={summary['mean_pixel_dice']:.4f}")
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
