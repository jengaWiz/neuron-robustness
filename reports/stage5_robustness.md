# Stage 5: Controlled noise and contrast evaluation

## Protocol

The three clean-image methods were **not retrained**. The same four held-out Neurofinder recordings and unchanged ROI annotations were used at every severity. Input images were the previously saved 128-frame normalized summaries. Degradation was applied after normalization; images were clipped to `[0, 1]` and were not renormalized. The selected random-forest and U-Net probability thresholds remained 0.7. The baseline retained its 95th-percentile threshold **rule** (so its numerical threshold can vary by image). Each method retained its validation-selected component area range. All methods used one-to-one ROI matching with IoU strictly greater than 0.5.

- **Gaussian noise:** independent additive draws with standard deviation `0, 0.03, 0.06, 0.10, 0.15` on normalized pixel intensity. Each nonzero level used three seeded draws per recording. The clean level used one.
- **Contrast:** multiply each image's deviation from its original median by `1.0, 0.8, 0.6, 0.4, 0.2`. These are deterministic transforms, so each level used one evaluation per recording.
- **Aggregation:** for nonzero noise, average the three draws within each recording, then average the four recording scores equally. Contrast and clean scores are four-recording means. The accompanying CSV also reports standard deviation across recordings, not a confidence interval.

The [full summary](stage5_robustness_summary.csv), [per-recording and replicate metrics](stage5_robustness_per_recording.csv), and [degradation curves](figures/stage5_robustness_curves.png) are committed. The script also saves synthetic example visualizations locally under `results/robustness/`.

## Findings

| Condition | Threshold F1 / Dice | Random forest F1 / Dice | U-Net F1 / Dice |
| --- | ---: | ---: | ---: |
| Clean | 0.1619 / 0.2052 | 0.0882 / 0.1771 | 0.1307 / 0.1718 |
| Gaussian noise σ = 0.15 | 0.1577 / 0.1801 | 0.0929 / 0.1497 | 0.1302 / 0.1593 |
| Contrast factor = 0.2 | 0.1619 / 0.2052 | 0.0012 / 0.0047 | 0.0715 / 0.0875 |

With increasing Gaussian noise, mean pixel Dice falls for all three methods. Mean neuron F1 changes much less and is not monotonic for the forest; at these already low detection rates, a small F1 increase should not be interpreted as improved segmentation. The threshold baseline remains the highest-F1 method at each tested noise level.

Reduced contrast strongly degrades the random forest and, at lower factors, the U-Net. The baseline's masks and scores are unchanged at every positive contrast factor tested. This is an expected **invariance of this synthetic transform and algorithm**, not evidence that the baseline will withstand real low-contrast recordings: scaling image intensities around a constant also scales its Gaussian-difference signal and its percentile threshold by the same factor. The fixed percentile rule selects the same pixels, after which morphology and area filtering return the same components. Real contrast loss often occurs with noise and other image changes that this isolated transform does not model.

## Limits and next analysis

Only four labeled recordings are held out, and baseline F1 already varies considerably by recording. These curves describe this fixed 128-frame-summary protocol, not general microscope robustness. Three draws sample only a small part of the Gaussian-noise variability. Additive independent Gaussian noise does not reproduce motion, neuropil contamination, or signal-dependent sensor noise. The contrast experiment changes signal and background together, without preserving an independent noise floor; a combined contrast-plus-noise experiment would test a different and potentially more realistic condition.

The next analysis should inspect missed and merged ROIs at high severity, report paired per-recording score changes, and decide whether any improvement is warranted. Any new model or threshold choice must use training/validation recordings; the held-out test recordings must remain for final evaluation.

## Reproduce

After preparing the data, training the two models, and selecting their settings as described in the main README:

```bash
python -m scripts.evaluate_clean --split test
python -m scripts.evaluate_learned random_forest --split test
python -m scripts.evaluate_learned unet --split test
python -m scripts.evaluate_robustness
```

`configs/robustness.yaml` fixes the severity grid and seed. The robustness evaluator checks checkpoint hashes and reproduces both saved clean-image anchors before writing its summaries, chart, and example images. The run completed 216 per-recording/model/condition rows and 30 aggregate rows without retraining. The original clean F1 and Dice values matched to numerical precision.
