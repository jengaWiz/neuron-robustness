"""Binary segmentation metrics for union neuron masks."""

from __future__ import annotations

import numpy as np


def pixel_scores(predicted: np.ndarray, truth: np.ndarray) -> dict[str, float]:
    if predicted.shape != truth.shape:
        raise ValueError("Prediction and truth shapes differ")
    predicted = np.asarray(predicted, dtype=bool)
    truth = np.asarray(truth, dtype=bool)
    intersection = int(np.count_nonzero(predicted & truth))
    predicted_count = int(np.count_nonzero(predicted))
    truth_count = int(np.count_nonzero(truth))
    union = predicted_count + truth_count - intersection
    return {
        "pixel_iou": intersection / union if union else 1.0,
        "pixel_dice": 2 * intersection / (predicted_count + truth_count)
        if predicted_count + truth_count else 1.0,
    }
