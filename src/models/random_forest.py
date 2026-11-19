"""Pixel-level Random Forest using local image features."""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from sklearn.ensemble import RandomForestClassifier


FEATURE_NAMES = (
    "intensity", "gaussian_1", "gaussian_3", "gaussian_8",
    "local_std_3", "difference_of_gaussians", "gradient_magnitude",
)


def extract_features(image: np.ndarray) -> np.ndarray:
    """Return a (height * width, 7) float32 feature matrix."""
    if image.ndim != 2 or not np.isfinite(image).all():
        raise ValueError("Expected a finite 2D grayscale image")
    image = image.astype(np.float32, copy=False)
    g1 = ndi.gaussian_filter(image, 1)
    g3 = ndi.gaussian_filter(image, 3)
    g8 = ndi.gaussian_filter(image, 8)
    local_std = np.sqrt(np.maximum(ndi.gaussian_filter(image * image, 3) - g3 * g3, 0))
    gx = ndi.sobel(g1, axis=1)
    gy = ndi.sobel(g1, axis=0)
    gradient = np.hypot(gx, gy)
    features = np.stack((image, g1, g3, g8, local_std, g1 - g8, gradient), axis=-1)
    return features.reshape(-1, len(FEATURE_NAMES)).astype(np.float32, copy=False)


def sample_labeled_pixels(
    features: np.ndarray, mask: np.ndarray, count_per_class: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Take equal positive and negative pixels from one recording."""
    if features.shape[0] != mask.size or count_per_class < 1:
        raise ValueError("Features, mask, or sample count are invalid")
    target = mask.ravel().astype(bool)
    positives = np.flatnonzero(target)
    negatives = np.flatnonzero(~target)
    count = min(count_per_class, len(positives), len(negatives))
    if not count:
        raise ValueError("Recording must contain neuron and background pixels")
    indices = np.concatenate((
        rng.choice(positives, count, replace=False),
        rng.choice(negatives, count, replace=False),
    ))
    return features[indices], target[indices].astype(np.uint8)


def fit_forest(features: np.ndarray, labels: np.ndarray, *, seed: int, trees: int, max_depth: int,
               min_samples_leaf: int, jobs: int) -> RandomForestClassifier:
    model = RandomForestClassifier(
        n_estimators=trees,
        max_depth=max_depth,
        min_samples_leaf=min_samples_leaf,
        n_jobs=jobs,
        random_state=seed,
    )
    model.fit(features, labels)
    return model


def predict_probability(model: RandomForestClassifier, image: np.ndarray, chunk_size: int = 65536) -> np.ndarray:
    features = extract_features(image)
    positive_column = int(np.flatnonzero(model.classes_ == 1)[0])
    probabilities = np.empty(len(features), dtype=np.float32)
    for start in range(0, len(features), chunk_size):
        end = min(start + chunk_size, len(features))
        probabilities[start:end] = model.predict_proba(features[start:end])[:, positive_column]
    return probabilities.reshape(image.shape)
