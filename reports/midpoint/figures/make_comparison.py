"""Rebuild the report crop from saved, held-out Neurofinder predictions."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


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

# Fixed crop with both annotated cells and distinct prediction errors.
# The identical held-out pixels are displayed in all five panels.
ROWS, COLS = slice(112, 304), slice(112, 304)
views = [None, MASK, *(labels > 0 for labels in LABELS)]
titles = ["Mean image", "Ground truth", "Threshold", "Random forest", "U-Net"]

fig, axes = plt.subplots(1, 5, figsize=(7.1, 1.85), sharex=True, sharey=True)
for ax, title, view in zip(axes, titles, views):
    ax.imshow(IMAGE[ROWS, COLS], cmap="gray", vmin=0, vmax=0.55, interpolation="nearest")
    if view is not None:
        crop = view[ROWS, COLS]
        ax.contour(crop.astype(float), levels=[0.5], colors=["#d00056"], linewidths=0.75)
    ax.set_title(title, fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_linewidth(0.4)
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.86, wspace=0.05)
fig.savefig(HERE / "clean_comparison.pdf", dpi=200)
fig.savefig(HERE / "clean_comparison.png", dpi=200)
plt.close(fig)
