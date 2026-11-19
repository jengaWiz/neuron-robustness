"""Evaluate a fixed Random Forest or U-Net on clean held-out recordings."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import torch
import yaml

from scripts.evaluate_clean import save_comparison
from src.data.splits import load_split_manifest
from src.evaluation.matching import instance_scores
from src.evaluation.metrics import pixel_scores
from src.models.postprocessing import components_from_probability
from src.models.random_forest import predict_probability as predict_forest_probability
from src.models.unet import SmallUNet, predict_unet_probability


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("random_forest", "unet"))
    parser.add_argument("--split", choices=("validation", "test"), default="test")
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--results-root", type=Path, default=Path("results"))
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    selected_path = Path(f"configs/{args.model}_selected.yaml")
    with selected_path.open(encoding="utf-8") as source:
        selected = yaml.safe_load(source)
    if selected["model"] != args.model or selected["selection"]["split"] != "validation":
        raise ValueError("Model configuration was not selected on validation data")
    checkpoint = Path(selected["checkpoint"])
    if hashlib.sha256(checkpoint.read_bytes()).hexdigest() != selected["checkpoint_sha256"]:
        raise ValueError("Checkpoint differs from the validation-selected model")

    if args.model == "random_forest":
        model = joblib.load(checkpoint)
        predictor = lambda image: predict_forest_probability(model, image)
    else:
        with checkpoint.with_suffix(".json").open(encoding="utf-8") as source:
            metadata = json.load(source)
        torch.set_num_threads(metadata["training_settings"]["cpu_threads"])
        device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
        model = SmallUNet(metadata["training_settings"]["base_channels"]).to(device)
        model.load_state_dict(torch.load(checkpoint, map_location=device, weights_only=True))
        predictor = lambda image: predict_unet_probability(model, image, device)

    output = args.results_root / args.model / f"clean_{args.split}"
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in manifest[args.split]:
        recording = args.processed_root / args.split / name
        image = np.load(recording / "image.npy", allow_pickle=False)
        truth = np.load(recording / "mask.npy", allow_pickle=False)
        probability = predictor(image)
        labels = components_from_probability(probability, **selected["postprocessing"])
        instance = instance_scores(labels, recording / "regions.json", selected["evaluation"]["match_iou_threshold"])
        pixel = pixel_scores(labels > 0, truth)
        row = {"recording": name, **pixel, **{key: value for key, value in instance.items() if key != "matches"}}
        rows.append(row)
        np.save(output / f"{name}-probability.npy", probability)
        np.save(output / f"{name}-labels.npy", labels)
        (output / f"{name}-matches.json").write_text(json.dumps(instance["matches"], indent=2) + "\n")
        title = "Random Forest predictions" if args.model == "random_forest" else "U-Net predictions"
        save_comparison(image, truth, labels, output / f"{name}-comparison.png", title)
        print(f"{name}: F1={instance['instance_f1']:.4f}, Dice={pixel['pixel_dice']:.4f}", flush=True)

    with (output / "per_recording.csv").open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    totals = {key: sum(row[key] for row in rows) for key in ("true_positive", "false_positive", "false_negative")}
    precision_denominator = totals["true_positive"] + totals["false_positive"]
    recall_denominator = totals["true_positive"] + totals["false_negative"]
    precision = totals["true_positive"] / precision_denominator if precision_denominator else 0.0
    recall = totals["true_positive"] / recall_denominator if recall_denominator else 0.0
    summary = {
        "model": args.model,
        "split": args.split,
        "recordings": manifest[args.split],
        "checkpoint_sha256": selected["checkpoint_sha256"],
        "postprocessing": selected["postprocessing"],
        "match_iou_threshold": selected["evaluation"]["match_iou_threshold"],
        "mean_instance_f1": float(np.mean([row["instance_f1"] for row in rows])),
        "mean_pixel_iou": float(np.mean([row["pixel_iou"] for row in rows])),
        "mean_pixel_dice": float(np.mean([row["pixel_dice"] for row in rows])),
        "micro_instance_precision": precision,
        "micro_instance_recall": recall,
        "micro_instance_f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        **totals,
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Mean {args.split} F1={summary['mean_instance_f1']:.4f}, Dice={summary['mean_pixel_dice']:.4f}")
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
