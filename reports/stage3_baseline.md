# Stage 3: traditional image-processing baseline

## Method

The detector subtracts a broad Gaussian-smoothed background from a lightly smoothed input, thresholds the resulting local-brightness image, applies binary opening and closing, and retains connected components within an area range. Its selected parameters are in `configs/threshold_baseline_selected.yaml`.

I evaluated 45 parameter combinations on the three validation recordings only. The selection metric was mean neuron-level F1, with mean pixel Dice as a tie breaker. The selected configuration uses a 95th-percentile threshold, Gaussian scales 1 and 8 pixels, one opening and closing iteration, and component areas 60–500 pixels. Validation mean neuron F1 was 0.0987 and mean pixel Dice was 0.1403.

Predicted components are matched one-to-one to annotated ROIs when pixel IoU is **greater than 0.5**. Pixel IoU and Dice compare the union of predicted components with the union of ground-truth ROI pixels. Reported means weight each recording equally.

## Clean held-out test results

| Recording | Annotated ROIs | Predicted regions | Matched ROIs | Neuron F1 | Pixel Dice |
| --- | ---: | ---: | ---: | ---: | ---: |
| `00.10` | 415 | 54 | 14 | 0.0597 | 0.1206 |
| `00.11` | 353 | 60 | 15 | 0.0726 | 0.1105 |
| `01.01` | 350 | 54 | 39 | 0.1931 | 0.1994 |
| `02.01` | 178 | 64 | 39 | 0.3223 | 0.3901 |
| **Mean** | — | — | — | **0.1619** | **0.2052** |

Across all four recordings, 107 predictions matched an ROI, 125 predictions were false positives, and 1,189 annotated ROIs were missed. Micro-averaged precision was 0.4612 and recall was 0.0826. The detector therefore has low recall under this matching rule, especially for the `00` group. The test split was evaluated after the validation configuration was fixed.

These are initial clean-image results, not a robustness result. Inputs are means of 128 evenly spaced frames per recording. The `00` group was annotated using anatomical markers ([published analysis](https://doi.org/10.1073/pnas.1812995116)), and some labeled regions appear dim in the calcium image. The result cannot yet support claims about performance under added noise or reduced contrast.

Reproduce the selection and evaluation with:

```bash
python -m scripts.tune_baseline
python -m scripts.evaluate_clean --split validation
python -m scripts.evaluate_clean --split test
```

Generated CSV files, component label arrays, and comparison PNGs are under `results/baseline/` locally and are excluded from Git.
