"""Evaluate fixed clean-image detectors under controlled test-image degradation."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import yaml

from src.data.splits import load_split_manifest
from src.evaluation.degradation import degrade_image
from src.evaluation.matching import instance_scores
from src.evaluation.metrics import pixel_scores
from src.evaluation.robustness import conditions_from_config, summarize_rows
from src.models.postprocessing import components_from_probability
from src.models.random_forest import predict_probability as predict_forest_probability
from src.models.threshold_baseline import BaselineConfig, predict_components
from src.models.unet import SmallUNet, predict_unet_probability


def load_predictors() -> tuple[dict, dict]:
    """Load validation-selected settings and verify learned checkpoint hashes."""
    with Path("configs/threshold_baseline_selected.yaml").open(encoding="utf-8") as source:
        baseline = yaml.safe_load(source)
    settings = {"baseline": baseline}
    if baseline["selection"]["split"] != "validation":
        raise ValueError("Baseline settings were not selected on validation data")
    baseline_config = BaselineConfig(**baseline["baseline"])
    predictors = {"baseline": lambda image: predict_components(image, baseline_config)}
    match_threshold = baseline["evaluation"]["match_iou_threshold"]

    for name in ("random_forest", "unet"):
        with Path(f"configs/{name}_selected.yaml").open(encoding="utf-8") as source:
            selected = yaml.safe_load(source)
        if selected["model"] != name or selected["selection"]["split"] != "validation":
            raise ValueError(f"{name} settings were not selected on validation data")
        if selected["evaluation"]["match_iou_threshold"] != match_threshold:
            raise ValueError("All methods must use the same ROI-matching IoU threshold")
        checkpoint = Path(selected["checkpoint"])
        actual_hash = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
        if actual_hash != selected["checkpoint_sha256"]:
            raise ValueError(f"{name} checkpoint differs from the selected model")
        settings[name] = selected

        if name == "random_forest":
            forest = joblib.load(checkpoint)
            predictors[name] = lambda image, model=forest, post=selected["postprocessing"]: (
                components_from_probability(predict_forest_probability(model, image), **post)
            )
        else:
            with checkpoint.with_suffix(".json").open(encoding="utf-8") as source:
                metadata = json.load(source)
            torch.set_num_threads(metadata["training_settings"]["cpu_threads"])
            device = torch.device("cpu")
            unet = SmallUNet(metadata["training_settings"]["base_channels"]).to(device)
            unet.load_state_dict(torch.load(checkpoint, map_location=device, weights_only=True))
            unet.eval()
            predictors[name] = lambda image, model=unet, post=selected["postprocessing"]: (
                components_from_probability(predict_unet_probability(model, image, device), **post)
            )
    return predictors, settings


def save_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError("No results to save")
    with path.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot_curves(summaries: list[dict], output: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex="row")
    names = {"baseline": "Threshold", "random_forest": "Random forest", "unet": "U-Net"}
    colors = {"baseline": "#3561a7", "random_forest": "#d17021", "unet": "#287e6c"}
    for row_index, mode in enumerate(("gaussian_noise", "contrast")):
        for column_index, metric in enumerate(("mean_instance_f1", "mean_pixel_dice")):
            ax = axes[row_index, column_index]
            for model in names:
                selected = [row for row in summaries if row["model"] == model and row["mode"] == mode]
                selected.sort(key=lambda row: row["level"], reverse=mode == "contrast")
                x_values = ([1 - row["level"] for row in selected] if mode == "contrast"
                            else [row["level"] for row in selected])
                ax.plot(x_values, [row[metric] for row in selected],
                        marker="o", linewidth=1.8, label=names[model], color=colors[model])
            ax.set_ylabel("Neuron F1" if column_index == 0 else "Pixel Dice")
            ax.set_xlabel("Gaussian noise σ (normalized intensity)" if mode == "gaussian_noise"
                          else "Contrast reduction (1 - factor; 0 = clean)")
            ax.grid(alpha=0.25)
            ax.set_ylim(bottom=0)
    axes[0, 0].legend(frameon=False, fontsize=9)
    fig.suptitle("Fixed-model robustness on four held-out Neurofinder recordings")
    fig.tight_layout()
    fig.savefig(output.with_suffix(".png"), dpi=180)
    fig.savefig(output.with_suffix(".pdf"))
    plt.close(fig)


def plot_examples(examples: list[tuple[str, np.ndarray, np.ndarray, dict]], output: Path) -> None:
    fig, axes = plt.subplots(len(examples), 5, figsize=(10, 2.2 * len(examples)))
    method_names = ("baseline", "random_forest", "unet")
    for row_index, (label, image, truth, predictions) in enumerate(examples):
        views = (None, truth, *(predictions[name] > 0 for name in method_names))
        for column_index, mask in enumerate(views):
            ax = axes[row_index, column_index]
            ax.imshow(image, cmap="gray", vmin=0, vmax=0.55, interpolation="nearest")
            if mask is not None and np.any(mask) and not np.all(mask):
                ax.contour(mask.astype(float), levels=[0.5], colors=["#d00056"], linewidths=0.6)
            ax.set_xticks([])
            ax.set_yticks([])
            if row_index == 0:
                ax.set_title(("Input", "Ground truth", "Threshold", "Random forest", "U-Net")[column_index])
        axes[row_index, 0].set_ylabel(label)
    fig.suptitle("Recording 02.01: real test image with synthetic degradation")
    fig.tight_layout()
    fig.savefig(output.with_suffix(".png"), dpi=160)
    fig.savefig(output.with_suffix(".pdf"))
    plt.close(fig)


def check_clean_anchors(summaries: list[dict], results_root: Path) -> None:
    for model in ("baseline", "random_forest", "unet"):
        saved_path = results_root / model / "clean_test" / "summary.json"
        if not saved_path.exists():
            continue
        saved = json.loads(saved_path.read_text(encoding="utf-8"))
        for mode, level in (("gaussian_noise", 0.0), ("contrast", 1.0)):
            current = next(row for row in summaries if row["model"] == model
                           and row["mode"] == mode and row["level"] == level)
            for current_key, saved_key in (("mean_instance_f1", "mean_instance_f1"),
                                           ("mean_pixel_dice", "mean_pixel_dice")):
                if not np.isclose(current[current_key], saved[saved_key], rtol=0, atol=1e-12):
                    raise ValueError(f"Clean {mode} result differs from saved {model} result")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/robustness.yaml"))
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--results-root", type=Path, default=Path("results"))
    args = parser.parse_args()

    with args.config.open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    conditions = conditions_from_config(config)
    recording_names = load_split_manifest(args.manifest)["test"]
    predictors, selected_settings = load_predictors()
    output = args.results_root / "robustness"
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    examples = {}
    max_noise = max(item.level for item in conditions if item.mode == "gaussian_noise")
    min_contrast = min(item.level for item in conditions if item.mode == "contrast")

    for recording_index, name in enumerate(recording_names):
        recording = args.processed_root / "test" / name
        image = np.load(recording / "image.npy", allow_pickle=False)
        truth = np.load(recording / "mask.npy", allow_pickle=False)
        for condition_index, condition in enumerate(conditions):
            for replicate in range(condition.repeats):
                seed = np.random.SeedSequence([config["seed"], recording_index, condition_index, replicate])
                rng = np.random.default_rng(seed)
                degraded = degrade_image(image, mode=condition.mode, level=condition.level, rng=rng)
                predictions = {model: predictor(degraded) for model, predictor in predictors.items()}
                for model, labels in predictions.items():
                    instance = instance_scores(labels, recording / "regions.json",
                                               selected_settings[model]["evaluation"]["match_iou_threshold"])
                    pixel = pixel_scores(labels > 0, truth)
                    rows.append({
                        "model": model, "mode": condition.mode, "level": condition.level,
                        "replicate": replicate, "recording": name,
                        "instance_f1": instance["instance_f1"],
                        "instance_precision": instance["instance_precision"],
                        "instance_recall": instance["instance_recall"],
                        "pixel_dice": pixel["pixel_dice"], "pixel_iou": pixel["pixel_iou"],
                        "true_positive": instance["true_positive"],
                        "false_positive": instance["false_positive"],
                        "false_negative": instance["false_negative"],
                    })
                if name == "neurofinder.02.01" and replicate == 0:
                    if (condition.mode, condition.level) in (("gaussian_noise", 0.0),
                                                             ("gaussian_noise", max_noise),
                                                             ("contrast", min_contrast)):
                        examples[condition.mode, condition.level] = (degraded, truth, predictions)
            print(f"{name}: {condition.mode}={condition.level:g} complete", flush=True)

    summaries = summarize_rows(rows)
    check_clean_anchors(summaries, args.results_root)
    save_csv(output / "per_recording.csv", rows)
    save_csv(output / "summary.csv", summaries)
    (output / "summary.json").write_text(json.dumps({
        "split": "test",
        "recordings": recording_names,
        "protocol": config,
        "degradation": "Noise is additive Gaussian after normalization; contrast is scaled around each original image median after normalization; outputs are clipped to [0,1] without renormalization.",
        "aggregation": "Average noise repeats within each recording, then average the four recordings equally.",
        "selected_settings": selected_settings,
        "conditions": summaries,
    }, indent=2) + "\n", encoding="utf-8")
    plot_curves(summaries, output / "curves")
    if len(examples) == 3:
        order = (("gaussian_noise", 0.0, "Clean"),
                 ("gaussian_noise", max_noise, f"Noise σ={max_noise:g}"),
                 ("contrast", min_contrast, f"Contrast ×{min_contrast:g}"))
        plot_examples([(label, *examples[mode, level]) for mode, level, label in order],
                      output / "examples_neurofinder_02_01")
    print(f"Saved {len(rows)} per-recording rows and {len(summaries)} summary rows to {output}")


if __name__ == "__main__":
    main()
