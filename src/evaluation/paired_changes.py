"""Pair degraded metrics with each recording's own clean reference."""

from __future__ import annotations

from collections import defaultdict

import numpy as np


def paired_changes(rows: list[dict]) -> list[dict]:
    """Average replicates first; retain recording-level absolute and relative changes."""
    metrics = ("instance_f1", "pixel_dice")
    grouped: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["model"], row["mode"], float(row["level"]), row["recording"]].append(row)
    means = {
        key: {metric: float(np.mean([float(row[metric]) for row in items])) for metric in metrics}
        for key, items in grouped.items()
    }
    output = []
    for (model, mode, level, recording), current in means.items():
        clean_level = 0.0 if mode == "gaussian_noise" else 1.0
        clean = means.get((model, mode, clean_level, recording))
        if clean is None:
            raise ValueError(f"Missing clean reference for {model}, {mode}, {recording}")
        result = {"model": model, "mode": mode, "level": level, "recording": recording,
                  "replicates": len(grouped[model, mode, level, recording])}
        for metric in metrics:
            result[f"clean_{metric}"] = clean[metric]
            result[f"degraded_{metric}"] = current[metric]
            result[f"delta_{metric}"] = current[metric] - clean[metric]
            result[f"relative_{metric}"] = ((current[metric] - clean[metric]) / clean[metric]
                                             if clean[metric] > 0 else None)
        output.append(result)
    return sorted(output, key=lambda row: (row["model"], row["mode"], row["level"], row["recording"]))
