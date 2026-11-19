"""Turn foreground maps into size-filtered neuron candidates."""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi


def components_from_binary(
    binary: np.ndarray,
    *,
    opening_iterations: int,
    closing_iterations: int,
    min_area: int,
    max_area: int,
) -> np.ndarray:
    if binary.ndim != 2 or not 0 < min_area <= max_area:
        raise ValueError("Expected a 2D mask and valid area limits")
    if opening_iterations < 0 or closing_iterations < 0:
        raise ValueError("Morphology iterations cannot be negative")
    binary = np.asarray(binary, dtype=bool)
    structure = ndi.generate_binary_structure(2, 1)
    if opening_iterations:
        binary = ndi.binary_opening(binary, structure=structure, iterations=opening_iterations)
    if closing_iterations:
        binary = ndi.binary_closing(binary, structure=structure, iterations=closing_iterations)
    labels, _ = ndi.label(binary, structure=structure)
    areas = np.bincount(labels.ravel())
    keep = (areas >= min_area) & (areas <= max_area)
    keep[0] = False
    labels, _ = ndi.label(keep[labels], structure=structure)
    return labels.astype(np.int32, copy=False)


def components_from_probability(
    probability: np.ndarray,
    *,
    threshold: float,
    opening_iterations: int,
    closing_iterations: int,
    min_area: int,
    max_area: int,
) -> np.ndarray:
    if probability.ndim != 2 or not np.isfinite(probability).all():
        raise ValueError("Expected a finite 2D probability map")
    if not 0 < threshold < 1:
        raise ValueError("Probability threshold must be between 0 and 1")
    return components_from_binary(
        probability >= threshold,
        opening_iterations=opening_iterations,
        closing_iterations=closing_iterations,
        min_area=min_area,
        max_area=max_area,
    )
