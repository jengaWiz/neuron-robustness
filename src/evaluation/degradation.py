"""Controlled degradations of already-normalized calcium summary images."""

from __future__ import annotations

import numpy as np


def degrade_image(
    image: np.ndarray,
    *,
    mode: str,
    level: float,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Return a float32 image in [0, 1] without renormalizing after degradation.

    Noise level is the Gaussian standard deviation on the normalized intensity
    scale. Contrast level is a multiplier around the original image median.
    """
    if image.ndim != 2 or not np.isfinite(image).all():
        raise ValueError("Expected a finite 2D summary image")
    if np.min(image) < 0 or np.max(image) > 1:
        raise ValueError("Expected an image already normalized to [0, 1]")
    if not np.isfinite(level) or not 0 <= level <= 1:
        raise ValueError("Degradation level must be finite and in [0, 1]")

    source = image.astype(np.float32, copy=False)
    if mode == "gaussian_noise":
        if level == 0:
            return source.copy()
        if rng is None:
            raise ValueError("A seeded random generator is required for noise")
        noise = rng.normal(0, level, size=source.shape).astype(np.float32)
        degraded = source + noise
    elif mode == "contrast":
        if level == 1:
            return source.copy()
        center = np.median(source).astype(np.float32)
        degraded = center + np.float32(level) * (source - center)
    else:
        raise ValueError(f"Unknown degradation mode: {mode}")
    return np.clip(degraded, 0, 1).astype(np.float32)
