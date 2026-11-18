"""Non-learning neuron candidates from local brightness and connected components."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy import ndimage as ndi


@dataclass(frozen=True)
class BaselineConfig:
    threshold_percentile: float = 95.0
    signal_sigma: float = 1.0
    background_sigma: float = 12.0
    opening_iterations: int = 1
    closing_iterations: int = 1
    min_area: int = 30
    max_area: int = 500

    def validate(self) -> None:
        if not 0 < self.threshold_percentile < 100:
            raise ValueError("threshold_percentile must be between 0 and 100")
        if not 0 <= self.signal_sigma < self.background_sigma:
            raise ValueError("Require 0 <= signal_sigma < background_sigma")
        if self.opening_iterations < 0 or self.closing_iterations < 0:
            raise ValueError("Morphology iterations cannot be negative")
        if not 0 < self.min_area <= self.max_area:
            raise ValueError("Require 0 < min_area <= max_area")

    def to_dict(self) -> dict:
        return asdict(self)


def predict_components(image: np.ndarray, config: BaselineConfig) -> np.ndarray:
    """Return int32 component labels, with zero reserved for background."""
    config.validate()
    if image.ndim != 2 or not np.isfinite(image).all():
        raise ValueError("Expected a finite 2D grayscale image")

    foreground = ndi.gaussian_filter(image, config.signal_sigma)
    background = ndi.gaussian_filter(image, config.background_sigma)
    signal = foreground - background
    threshold = max(float(np.percentile(signal, config.threshold_percentile)),
                    1e-6 * float(np.max(np.abs(signal))))
    binary = signal > threshold
    structure = ndi.generate_binary_structure(2, 1)
    if config.opening_iterations:
        binary = ndi.binary_opening(binary, structure=structure, iterations=config.opening_iterations)
    if config.closing_iterations:
        binary = ndi.binary_closing(binary, structure=structure, iterations=config.closing_iterations)

    labels, _ = ndi.label(binary, structure=structure)
    areas = np.bincount(labels.ravel())
    keep = (areas >= config.min_area) & (areas <= config.max_area)
    keep[0] = False
    labels, _ = ndi.label(keep[labels], structure=structure)
    return labels.astype(np.int32, copy=False)
