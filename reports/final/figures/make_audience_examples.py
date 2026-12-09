"""Create simple, real-image illustrations for the three-minute class deck."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.evaluation.degradation import degrade_image

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
recording = ROOT / "data/processed/test/neurofinder.02.01"
image = np.load(recording / "image.npy", allow_pickle=False)
mask = np.load(recording / "mask.npy", allow_pickle=False).astype(bool)
window = (slice(112, 304), slice(112, 304))

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.35))
for ax, title in zip(axes, ("Calcium summary image", "Annotated neuron outlines")):
    ax.imshow(image[window], cmap="gray", vmin=0, vmax=0.55, interpolation="nearest")
    if "Annotated" in title:
        ax.contour(mask[window].astype(float), levels=[0.5], colors=["#d00056"], linewidths=1.05)
    ax.set_title(title, fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
fig.tight_layout(pad=1.2)
fig.savefig(HERE / "audience_task.png", dpi=200)
plt.close(fig)

conditions = [
    ("Original", image),
    ("Added noise", degrade_image(image, mode="gaussian_noise", level=0.15,
                                    rng=np.random.default_rng(42))),
    ("Reduced contrast", degrade_image(image, mode="contrast", level=0.2)),
]
fig, axes = plt.subplots(1, 3, figsize=(9, 3.3))
for ax, (title, values) in zip(axes, conditions):
    ax.imshow(values[window], cmap="gray", vmin=0, vmax=0.55, interpolation="nearest")
    ax.set_title(title, fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
fig.tight_layout(pad=1.0)
fig.savefig(HERE / "audience_degradations.png", dpi=200)
plt.close(fig)
