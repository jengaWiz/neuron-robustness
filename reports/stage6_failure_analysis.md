# Stage 6: Paired robustness and detection failures

## Paired recording changes

Each degraded score is compared with the **same recording and method** at the clean setting. For Gaussian noise, the three seeded repeats are averaged within a recording before the difference is taken; the contrast conditions are deterministic. The [120 paired rows](stage6_paired_changes.csv) include the clean score, degraded score, absolute change, and relative change for neuron F1 and pixel Dice. Four recordings, three methods, and ten mode/severity combinations produce 120 rows. Relative changes are descriptive only because clean scores are small.

| Strongest tested condition | Method | Mean Δ neuron F1 | Recordings with lower F1 | Mean Δ pixel Dice | Recordings with lower Dice |
| --- | --- | ---: | ---: | ---: | ---: |
| Gaussian noise σ = 0.15 | Threshold | −0.0043 | 2/4 | −0.0250 | 4/4 |
| Gaussian noise σ = 0.15 | Random forest | +0.0047 | 1/4 | −0.0273 | 4/4 |
| Gaussian noise σ = 0.15 | U-Net | −0.0005 | 2/4 | −0.0125 | 4/4 |
| Contrast factor = 0.2 | Threshold | 0 | 0/4 | 0 | 0/4 |
| Contrast factor = 0.2 | Random forest | −0.0871 | 4/4 | −0.1724 | 4/4 |
| Contrast factor = 0.2 | U-Net | −0.0592 | 4/4 | −0.0844 | 4/4 |

Pixel overlap decreases on every recording for all three methods at the strongest noise level, even where strict matched-neuron F1 happens to rise. Noise can change both true-positive and false-positive counts, and strict IoU matching is discontinuous near 0.5; the small forest F1 gain is therefore not a general improvement. At contrast factor 0.2, the forest and U-Net lose F1 on every test recording. The baseline is exactly invariant to this isolated positive affine contrast scaling because its Gaussian difference and percentile threshold scale together. This should not be extrapolated to dim images with an independent noise floor.

## Real clean-image examples

The [failure gallery](figures/stage6_failure_examples.png) uses saved clean predictions for held-out `neurofinder.02.01`. Cyan outlines are annotation unions, magenta outlines are predicted components, and orange identifies the case under discussion. The left panel highlights annotated ROI 22, missed by U-Net under one-to-one IoU > 0.5 matching. The middle panel highlights random-forest component 34, which has **zero pixel overlap** with annotated ROI pixels and is an unambiguous false positive relative to these labels. The right panel highlights U-Net component 38, which covers at least 25% of each of annotated ROIs 110 and 111. It is a **possible merge**, not a confirmed biological interpretation; the display and overlap rule do not establish why those two annotations are joined.

These are deliberately illustrative examples, not an estimate of the frequency of each error type. The missed ROI is visually faint in this sampled-frame mean, but this single crop does not establish that contrast caused the miss. We did not retune the detector on test cases. Next work could audit more recordings and examine temporal information, combined contrast plus noise, and region-splitting choices using training/validation data before any new held-out evaluation.

## Reproduce

With the prepared labeled data, clean predictions, and Stage 5 robustness output present:

```bash
python -m scripts.analyze_robustness --output reports/stage6_paired_changes.csv
python -m scripts.plot_failure_cases
```

The plotting script verifies that the selected miss and false positive are unmatched, that the false positive has no annotated pixel overlap, and that the possible merge covers at least two annotated ROIs. The exact same IoU > 0.5 one-to-one matching routine used for clean and degraded evaluation supplies the match status.
