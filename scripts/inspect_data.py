"""Inspect a labeled Neurofinder frame or mean projection with ROI outlines."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def load_roi_masks(regions_path: Path, shape: tuple[int, int]) -> np.ndarray:
    """Return one boolean mask per ROI using Neurofinder's [row, column] order."""
    with regions_path.open(encoding="utf-8") as source:
        regions = json.load(source)
    if not isinstance(regions, list) or not regions:
        raise ValueError(f"Expected a nonempty ROI list in {regions_path}")

    height, width = shape
    masks = np.zeros((len(regions), height, width), dtype=bool)
    for index, region in enumerate(regions):
        coordinates = np.asarray(region.get("coordinates", []))
        if coordinates.ndim != 2 or coordinates.shape[1] != 2 or not len(coordinates):
            raise ValueError(f"ROI {index} has no valid [row, column] coordinates")
        if not np.issubdtype(coordinates.dtype, np.integer):
            raise ValueError(f"ROI {index} coordinates must be integers")
        rows, columns = coordinates[:, 0], coordinates[:, 1]
        if np.any(rows < 0) or np.any(rows >= height) or np.any(columns < 0) or np.any(columns >= width):
            raise ValueError(f"ROI {index} has coordinates outside {width}x{height} frame")
        masks[index, rows, columns] = True
    return masks


def mean_projection(image_paths: list[Path]) -> np.ndarray:
    """Average TIFF frames without loading the entire recording into memory."""
    import tifffile

    total = None
    for path in image_paths:
        frame = tifffile.imread(path)
        if frame.ndim != 2:
            raise ValueError(f"Expected a 2D grayscale frame, got shape {frame.shape} in {path}")
        if total is None:
            total = np.zeros(frame.shape, dtype=np.float64)
        elif frame.shape != total.shape:
            raise ValueError(f"Frame dimensions differ in {path}: {frame.shape} vs {total.shape}")
        total += frame
    if total is None:
        raise ValueError("Cannot project an empty frame list")
    return total / len(image_paths)


def inspect(recording: Path, frame_index: int, output: Path, projection: str = "frame") -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import tifffile

    image_paths = sorted((recording / "images").glob("*.tif*"))
    if not image_paths:
        raise FileNotFoundError(f"No TIFF frames found in {recording / 'images'}")
    if not 0 <= frame_index < len(image_paths):
        raise ValueError(f"Frame index must be between 0 and {len(image_paths) - 1}")

    frame = (mean_projection(image_paths) if projection == "mean"
             else tifffile.imread(image_paths[frame_index]))
    if frame.ndim != 2:
        raise ValueError(f"Expected a 2D grayscale frame, got shape {frame.shape}")
    masks = load_roi_masks(recording / "regions" / "regions.json", frame.shape)

    low, high = np.percentile(frame, [1, 99])
    if low == high:
        low, high = float(np.min(frame)), float(np.max(frame))
    if low == high:
        high = low + 1

    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(frame, cmap="gray", vmin=low, vmax=high, interpolation="nearest")
    for mask in masks:
        ax.contour(mask.astype(float), levels=[0.5], colors="tab:red", linewidths=0.6)
    source_label = f"mean of {len(image_paths)} frames" if projection == "mean" else f"frame {frame_index}"
    ax.set_title(f"{recording.name}: {source_label}, {len(masks)} annotated ROIs")
    ax.set_xlabel("x (pixels)")
    ax.set_ylabel("y (pixels)")
    fig.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180)
    plt.close(fig)

    covered = np.any(masks, axis=0).sum()
    print(f"Recording: {recording.name}")
    print(f"Frames: {len(image_paths)}; displayed: {source_label}")
    print(f"Shape: {frame.shape}; dtype: {frame.dtype}")
    print(f"Intensity range: {np.min(frame)} to {np.max(frame)}")
    print(f"ROIs: {len(masks)}; annotated pixels: {covered}")
    print(f"Saved: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path, help="Extracted labeled Neurofinder recording")
    parser.add_argument("--frame-index", type=int, default=0)
    parser.add_argument("--projection", choices=("frame", "mean"), default="frame")
    parser.add_argument("--output", type=Path, default=Path("results/inspection.png"))
    args = parser.parse_args()
    inspect(args.recording, args.frame_index, args.output, args.projection)


if __name__ == "__main__":
    main()
