"""Read Neurofinder ROI coordinates and convert them to image masks."""

from __future__ import annotations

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
