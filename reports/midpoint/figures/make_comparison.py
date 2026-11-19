"""Rebuild the report crop from saved, held-out Neurofinder predictions."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import binary_erosion


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
NAME = "neurofinder.02.01"
PROCESSED = ROOT / "data/processed/test" / NAME
IMAGE = np.load(PROCESSED / "image.npy")
MASK = np.load(PROCESSED / "mask.npy").astype(bool)
LABELS = [
    np.load(ROOT / "results" / method / "clean_test" / f"{NAME}-labels.npy")
    for method in ("baseline", "random_forest", "unet")
]

# Fixed central crop; the identical pixels are displayed in all five panels.
ROWS, COLS = slice(128, 384), slice(128, 384)
views = [None, MASK, *(labels > 0 for labels in LABELS)]
titles = ["Mean image", "Ground truth", "Threshold", "Random forest", "U-Net"]

fig, axes = plt.subplots(1, 5, figsize=(7.1, 1.75), sharex=True, sharey=True)
for ax, title, view in zip(axes, titles, views):
    ax.imshow(IMAGE[ROWS, COLS], cmap="gray", vmin=0, vmax=0.55, interpolation="nearest")
    if view is not None:
        crop = view[ROWS, COLS]
        border = crop & ~binary_erosion(crop)
        overlay = np.zeros((*border.shape, 4), dtype=np.float32)
        overlay[border] = (0.85, 0.0, 0.35, 1.0)
        ax.imshow(overlay, interpolation="nearest")
    ax.set_title(title, fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_linewidth(0.4)
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.86, wspace=0.05)
fig.savefig(HERE / "clean_comparison.pdf", dpi=200)
fig.savefig(HERE / "clean_comparison.png", dpi=200)
plt.close(fig)
