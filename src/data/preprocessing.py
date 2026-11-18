"""Prepare recording-level Neurofinder images and neuron masks."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import tifffile

from src.data.roi_masks import load_roi_masks


def mean_projection(image_paths: list[Path]) -> np.ndarray:
    """Average TIFF frames without loading the full recording into memory."""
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


def normalize_summary(image: np.ndarray, lower: float, upper: float) -> tuple[np.ndarray, float, float]:
    """Apply a fixed per-recording percentile rule, producing float32 [0, 1]."""
    if not 0 <= lower < upper <= 100:
        raise ValueError("Normalization percentiles must satisfy 0 <= lower < upper <= 100")
    low, high = (float(value) for value in np.percentile(image, [lower, upper]))
    if high == low:
        return np.zeros(image.shape, dtype=np.float32), low, high
    normalized = np.clip((image - low) / (high - low), 0, 1).astype(np.float32)
    return normalized, low, high


def prepare_recording(recording: Path, output_root: Path, split: str, config: dict) -> Path:
    """Save a normalized mean image, union mask, original ROIs, and metadata."""
    settings = config["preprocessing"]
    if settings["projection"] != "mean":
        raise ValueError("Only mean projection is implemented")
    normalization = settings["normalization"]
    if normalization["method"] != "per_recording_percentile":
        raise ValueError("Only per_recording_percentile normalization is implemented")

    image_paths = sorted((recording / "images").glob("*.tif*"))
    if not image_paths:
        raise FileNotFoundError(f"No TIFF frames found in {recording / 'images'}")
    info_path = recording / "info.json"
    regions_path = recording / "regions" / "regions.json"
    with info_path.open(encoding="utf-8") as source:
        info = json.load(source)

    expected = info.get("dimensions")
    if not isinstance(expected, list) or len(expected) != 3:
        raise ValueError(f"Missing [height, width, frames] dimensions in {info_path}")
    if len(image_paths) != expected[2]:
        raise ValueError(f"Found {len(image_paths)} frames but metadata expects {expected[2]}")

    summary = mean_projection(image_paths)
    if list(summary.shape) != expected[:2]:
        raise ValueError(f"Image shape {summary.shape} disagrees with metadata {expected[:2]}")
    roi_masks = load_roi_masks(regions_path, summary.shape)
    mask = np.any(roi_masks, axis=0)
    image, low, high = normalize_summary(
        summary, normalization["lower_percentile"], normalization["upper_percentile"]
    )

    output = output_root / split / recording.name
    output.mkdir(parents=True, exist_ok=True)
    np.save(output / "image.npy", image)
    np.save(output / "mask.npy", mask)
    shutil.copyfile(regions_path, output / "regions.json")
    metadata = {
        "recording": recording.name,
        "split": split,
        "source_info": info,
        "frame_count": len(image_paths),
        "image_shape": list(summary.shape),
        "roi_count": int(len(roi_masks)),
        "annotated_pixels": int(mask.sum()),
        "projection": "mean",
        "normalization": {
            **normalization,
            "computed_lower_value": low,
            "computed_upper_value": high,
        },
        "regions_sha256": hashlib.sha256(regions_path.read_bytes()).hexdigest(),
    }
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return output
