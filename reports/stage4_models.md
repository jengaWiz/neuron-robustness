# Stage 4: Random Forest and U-Net

## Training and selection

All models use the same recording-level manifest and 128-frame mean images from Stage 2. Only the 12 training recordings supplied labeled examples. The three validation recordings selected postprocessing settings; the four test recordings were evaluated after those settings were fixed.

The Random Forest uses seven features per pixel: intensity, Gaussian-smoothed intensities at three scales, local standard deviation, difference of Gaussians, and gradient magnitude. It trained 100 trees with maximum depth 14 and minimum leaf size 5 on 120,000 pixels, balanced between annotated neurons and background within each training recording. The validation-selected probability threshold was 0.7, with connected-component areas 40–500 pixels.

The U-Net has two downsampling levels and a 16-channel first layer. It trained with Adam, BCE plus Dice loss, and 128×128 patches sampled from training images. Half the patches were centered on annotated pixels. Validation soft Dice selected the checkpoint from epoch 14; training stopped after epoch 20. It ran on CPU because PyTorch reported no available MPS device. The validation-selected probability threshold was 0.7, with connected-component areas 60–500 pixels.

Both probability maps undergo the same binary opening, closing, component labeling, and one-to-one scoring code used for the traditional baseline. A predicted region counts as a matched neuron only when its IoU with an annotated ROI is greater than 0.5.

## Clean held-out test results

| Method | Mean neuron F1 | Mean pixel Dice | Matched ROIs | False positives | Missed ROIs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Threshold baseline | **0.1619** | **0.2052** | 107 | 125 | 1,189 |
| Random Forest | 0.0882 | 0.1771 | 61 | 192 | 1,235 |
| U-Net | 0.1307 | 0.1718 | 86 | 91 | 1,210 |

| Test recording | Threshold F1 | Random Forest F1 | U-Net F1 |
| --- | ---: | ---: | ---: |
| `00.10` | 0.0597 | 0.0543 | 0.0665 |
| `00.11` | 0.0726 | 0.0390 | 0.0769 |
| `01.01` | 0.1931 | 0.0898 | 0.1411 |
| `02.01` | 0.3223 | 0.1699 | 0.2383 |

The learned models produce valid unseen-recording predictions, but neither exceeds the traditional baseline on this clean test set under the selected matching rule. All three miss many annotations. This is a limited comparison across four recordings, not a result about noise or contrast robustness. The 128-frame approximation and the `00` group's [anatomical-marker annotations](https://doi.org/10.1073/pnas.1812995116), some of which appear dim in the calcium images, remain important limitations.

## Reproduction

```bash
python -m scripts.train_random_forest
python -m scripts.tune_probability_maps random_forest
python -m scripts.train_unet
python -m scripts.tune_probability_maps unet
python -m scripts.evaluate_learned random_forest --split test
python -m scripts.evaluate_learned unet --split test
```

The selected settings and checkpoint hashes are recorded in `configs/random_forest_selected.yaml` and `configs/unet_selected.yaml`. Checkpoints, training history, probability maps, per-recording metrics, and prediction images are local in `checkpoints/` and `results/`; large generated files are excluded from Git.
