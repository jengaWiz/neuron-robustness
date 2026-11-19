"""Train a pixel-level Random Forest and save validation probability maps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import sklearn
import yaml

from src.data.splits import load_split_manifest
from src.models.random_forest import (
    FEATURE_NAMES, extract_features, fit_forest, predict_probability, sample_labeled_pixels,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--config", type=Path, default=Path("configs/random_forest.yaml"))
    parser.add_argument("--checkpoint", type=Path, default=Path("checkpoints/random_forest.joblib"))
    parser.add_argument("--results-root", type=Path, default=Path("results/random_forest"))
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    with args.config.open(encoding="utf-8") as source:
        settings = yaml.safe_load(source)["training"]
    rng = np.random.default_rng(settings["seed"])
    sampled_features, sampled_labels = [], []
    sample_counts = {}
    for name in manifest["train"]:
        recording = args.processed_root / "train" / name
        image = np.load(recording / "image.npy", allow_pickle=False)
        mask = np.load(recording / "mask.npy", allow_pickle=False)
        if image.shape != mask.shape:
            raise ValueError(f"Image and mask shapes differ for {name}")
        features, labels = sample_labeled_pixels(
            extract_features(image), mask, settings["pixels_per_class_per_recording"], rng
        )
        sampled_features.append(features)
        sampled_labels.append(labels)
        sample_counts[name] = int(len(labels))
        print(f"Sampled {len(labels)} labeled pixels: {name}", flush=True)

    features = np.concatenate(sampled_features)
    labels = np.concatenate(sampled_labels)
    model = fit_forest(
        features, labels, seed=settings["seed"], trees=settings["trees"],
        max_depth=settings["max_depth"], min_samples_leaf=settings["min_samples_leaf"],
        jobs=settings["jobs"],
    )
    args.checkpoint.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, args.checkpoint, compress=3)
    metadata = {
        "training_recordings": manifest["train"],
        "validation_recordings": manifest["validation"],
        "feature_names": FEATURE_NAMES,
        "training_settings": settings,
        "sample_counts": sample_counts,
        "total_samples": int(len(labels)),
        "positive_samples": int(labels.sum()),
        "scikit_learn_version": sklearn.__version__,
    }
    args.checkpoint.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Trained on {len(labels)} pixels; saved: {args.checkpoint}", flush=True)

    output = args.results_root / "validation"
    output.mkdir(parents=True, exist_ok=True)
    for name in manifest["validation"]:
        image = np.load(args.processed_root / "validation" / name / "image.npy", allow_pickle=False)
        probability = predict_probability(model, image)
        np.save(output / f"{name}-probability.npy", probability)
        print(f"Predicted validation probability: {name}", flush=True)


if __name__ == "__main__":
    main()
