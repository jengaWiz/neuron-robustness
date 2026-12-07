"""Render three verified clean-test detection failures from recording 02.01."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from src.evaluation.matching import instance_scores


NAME = "neurofinder.02.01"


def roi_mask(regions: list[dict], index: int, shape: tuple[int, int]) -> np.ndarray:
    mask = np.zeros(shape, dtype=bool)
    coordinates = np.asarray(regions[index]["coordinates"], dtype=int)
    mask[coordinates[:, 0], coordinates[:, 1]] = True
    return mask


def crop_at(row: int, column: int, shape: tuple[int, int], size: int = 96) -> tuple[slice, slice]:
    top = int(np.clip(row - size // 2, 0, shape[0] - size))
    left = int(np.clip(column - size // 2, 0, shape[1] - size))
    return slice(top, top + size), slice(left, left + size)


def draw_outline(ax, mask: np.ndarray, color: str, width: float) -> None:
    if mask.any() and not mask.all():
        ax.contour(mask.astype(float), levels=[0.5], colors=[color], linewidths=width)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--results-root", type=Path, default=Path("results"))
    parser.add_argument("--output", type=Path,
                        default=Path("reports/figures/stage6_failure_examples.png"))
    args = parser.parse_args()
    recording = args.processed_root / "test" / NAME
    image = np.load(recording / "image.npy", allow_pickle=False)
    regions = json.loads((recording / "regions.json").read_text(encoding="utf-8"))
    truth = np.load(recording / "mask.npy", allow_pickle=False).astype(bool)
    labels = {
        model: np.load(args.results_root / model / "clean_test" / f"{NAME}-labels.npy", allow_pickle=False)
        for model in ("random_forest", "unet")
    }
    scores = {model: instance_scores(values, recording / "regions.json", 0.5)
              for model, values in labels.items()}

    missed_roi = 22
    false_positive_component = 34
    merged_component = 38
    matched_rois = {match["roi_index"] for match in scores["unet"]["matches"]}
    matched_forest = {match["component_id"] for match in scores["random_forest"]["matches"]}
    if missed_roi in matched_rois or false_positive_component in matched_forest:
        raise ValueError("Selected miss or false positive no longer has its documented status")
    if np.any(truth & (labels["random_forest"] == false_positive_component)):
        raise ValueError("Selected false-positive component now overlaps an annotated ROI")
    merged_rois = []
    for index, region in enumerate(regions):
        coordinates = np.asarray(region["coordinates"], dtype=int)
        overlap = np.count_nonzero(labels["unet"][coordinates[:, 0], coordinates[:, 1]]
                                   == merged_component) / len(coordinates)
        if overlap >= 0.25:
            merged_rois.append(index)
    if len(merged_rois) < 2:
        raise ValueError("Selected candidate merge no longer covers two ROIs")

    panels = [
        ("Missed ROI (U-Net)", "unet", (221, 213), roi_mask(regions, missed_roi, image.shape)),
        ("False positive (forest)", "random_forest", (251, 235),
         labels["random_forest"] == false_positive_component),
        ("Possible merge (U-Net)", "unet", (311, 253),
         labels["unet"] == merged_component),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.5))
    for ax, (title, model, center, highlighted) in zip(axes, panels):
        window = crop_at(*center, image.shape)
        ax.imshow(image[window], cmap="gray", vmin=0, vmax=0.55, interpolation="nearest")
        draw_outline(ax, truth[window], "#00b7d5", 0.7)
        draw_outline(ax, (labels[model] > 0)[window], "#cc0066", 0.7)
        draw_outline(ax, highlighted[window], "#f0ad00", 1.5)
        ax.set_title(title, fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.legend(handles=[
        Line2D([0], [0], color="#00b7d5", label="Annotated ROI"),
        Line2D([0], [0], color="#cc0066", label="Predicted region"),
        Line2D([0], [0], color="#f0ad00", linewidth=1.5, label="Highlighted case"),
    ], loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=200)
    plt.close(fig)
    print(f"Saved {args.output}; candidate merge covers ROI indices {merged_rois}")


if __name__ == "__main__":
    main()
