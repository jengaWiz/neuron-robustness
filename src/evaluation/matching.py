"""One-to-one IoU matching between predicted components and ROI annotations."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment


def instance_scores(labels: np.ndarray, regions_path: Path, iou_threshold: float = 0.5) -> dict:
    """Match predicted component IDs to ROI pixels using IoU > threshold."""
    if labels.ndim != 2 or not np.issubdtype(labels.dtype, np.integer) or np.any(labels < 0):
        raise ValueError("Expected a nonnegative 2D integer label image")
    if not 0 <= iou_threshold < 1:
        raise ValueError("iou_threshold must be in [0, 1)")
    with regions_path.open(encoding="utf-8") as source:
        regions = json.load(source)

    component_ids = np.unique(labels)
    component_ids = component_ids[component_ids != 0]
    component_areas = np.bincount(labels.ravel())
    component_index = {int(component_id): index for index, component_id in enumerate(component_ids)}
    overlaps = np.zeros((len(regions), len(component_ids)), dtype=np.float64)

    height, width = labels.shape
    for roi_index, region in enumerate(regions):
        coordinates = np.asarray(region["coordinates"], dtype=np.int64)
        if coordinates.ndim != 2 or coordinates.shape[1] != 2:
            raise ValueError(f"Invalid coordinates for ROI {roi_index}")
        coordinates = np.unique(coordinates, axis=0)
        rows, columns = coordinates[:, 0], coordinates[:, 1]
        if np.any(rows < 0) or np.any(rows >= height) or np.any(columns < 0) or np.any(columns >= width):
            raise ValueError(f"ROI {roi_index} is outside the label image")
        ids, intersections = np.unique(labels[rows, columns], return_counts=True)
        for component_id, intersection in zip(ids, intersections):
            if component_id == 0:
                continue
            area = component_areas[component_id]
            union = len(coordinates) + area - intersection
            overlaps[roi_index, component_index[int(component_id)]] = intersection / union

    matches = []
    if overlaps.size:
        valid = overlaps > iou_threshold
        weights = np.where(valid, 1 + overlaps, 0)
        roi_indices, pred_indices = linear_sum_assignment(weights, maximize=True)
        matches = [
            {"roi_index": int(roi), "component_id": int(component_ids[pred]), "iou": float(overlaps[roi, pred])}
            for roi, pred in zip(roi_indices, pred_indices) if valid[roi, pred]
        ]
    true_positive = len(matches)
    false_positive = len(component_ids) - true_positive
    false_negative = len(regions) - true_positive
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "instance_precision": precision,
        "instance_recall": recall,
        "instance_f1": f1,
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "predicted_count": len(component_ids),
        "ground_truth_count": len(regions),
        "matches": matches,
    }
