"""Protocol validation and recording-balanced robustness summaries."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Condition:
    mode: str
    level: float
    repeats: int


def conditions_from_config(config: dict) -> list[Condition]:
    """Require an ordered severity grid with one clean reference per curve."""
    seed = config.get("seed")
    repeats = config.get("noise_repeats")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats < 1:
        raise ValueError("noise_repeats must be a positive integer")
    noise = [float(value) for value in config["gaussian_noise_sigma"]]
    contrast = [float(value) for value in config["contrast_factor"]]
    if not noise or noise[0] != 0 or any(not np.isfinite(x) or not 0 <= x <= 1 for x in noise):
        raise ValueError("Gaussian noise levels must start at 0 and lie in [0, 1]")
    if any(a >= b for a, b in zip(noise, noise[1:])):
        raise ValueError("Gaussian noise levels must increase strictly")
    if not contrast or contrast[0] != 1 or any(not np.isfinite(x) or not 0 <= x <= 1 for x in contrast):
        raise ValueError("Contrast factors must start at 1 and lie in [0, 1]")
    if any(a <= b for a, b in zip(contrast, contrast[1:])):
        raise ValueError("Contrast factors must decrease strictly")
    return (
        [Condition("gaussian_noise", level, 1 if level == 0 else repeats) for level in noise]
        + [Condition("contrast", level, 1) for level in contrast]
    )


def summarize_rows(rows: list[dict]) -> list[dict]:
    """Average repeats within each recording, then average recordings equally."""
    measures = ("instance_f1", "instance_recall", "pixel_dice", "pixel_iou")
    groups: dict[tuple, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["model"], row["mode"], row["level"]][row["recording"]].append(row)

    summaries = []
    for (model, mode, level), recording_rows in groups.items():
        summary = {
            "model": model,
            "mode": mode,
            "level": level,
            "recording_count": len(recording_rows),
            "repeats_per_recording": len(next(iter(recording_rows.values()))),
        }
        expected_repeats = summary["repeats_per_recording"]
        if any(len(items) != expected_repeats for items in recording_rows.values()):
            raise ValueError("Unequal replicate counts across recordings")
        for measure in measures:
            per_recording = [np.mean([row[measure] for row in items]) for items in recording_rows.values()]
            summary[f"mean_{measure}"] = float(np.mean(per_recording))
            summary[f"sd_recording_{measure}"] = float(np.std(per_recording, ddof=1)) if len(per_recording) > 1 else 0.0
        summaries.append(summary)
    return sorted(summaries, key=lambda row: (row["model"], row["mode"], row["level"]))
