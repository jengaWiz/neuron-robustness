# Robust neuron detection in calcium imaging

CSS 486 term project: compare thresholding, Random Forest, and U-Net as noise rises and contrast falls in Neurofinder recordings.

This repository contains code, experiment settings, report figures, and aggregate metrics. The Neurofinder recordings, processed images, model checkpoints, and full local result artifacts are excluded. Download the public benchmark data and run the documented stages to reproduce them.

## Stage 1: inspect a labeled recording

Neurofinder's [training recordings](https://github.com/codeneuro/neurofinder#datasets) contain `images/*.tiff`, `regions/regions.json`, and JSON metadata. Download and extract **one training recording** (for example `neurofinder.00.00`) into `data/raw/`. The benchmark test recordings have no public ROI labels, so they cannot be used for this inspection or our held-out scoring.

```bash
mkdir -p data/raw
curl -L --fail -o data/raw/neurofinder.00.00.zip \
  https://s3.amazonaws.com/neuro.datasets/challenges/neurofinder/neurofinder.00.00.zip
unzip -q data/raw/neurofinder.00.00.zip -d data/raw
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.inspect_data data/raw/neurofinder.00.00 --output results/inspection-00.00.png
python -m scripts.inspect_data data/raw/neurofinder.00.00 --projection mean \
  --output results/inspection-mean-00.00.png
```

The script prints the dimensions, intensity range, ROI count, and annotation coverage. It saves a selected real TIFF frame or the mean of every frame with ROI outlines. Check both PNGs visually before starting preprocessing. Use `--frame-index` to inspect another frame. The labels are recording-wide, so an annotated neuron can be dark in one frame while visible in the mean image.

The ROI JSON pairs index the image as `[row, column]`, as in Neurofinder's own [Python example](https://github.com/codeneuro/neurofinder-datasets/blob/master/example.py). This was checked against a mean image from 128 frames of `neurofinder.00.00`: correctly ordered ROI pixels averaged 305.3 intensity units, compared with 171.3 outside them. Swapping the pair produced an ROI average of 169.7.

Stage 1 was verified with `neurofinder.00.00`: 3,024 frames of `512×512` pixels and 330 annotated ROIs. The corrected outlines match the image coordinates. The generated frame and mean images are local in `results/` and are excluded from Git along with the dataset.

Some ROIs remain dark even in the mean image. This is expected to be a challenging case for intensity-based detection: the `00` group was annotated using anatomical markers, rather than requiring every marked neuron to be bright in the calcium recording ([research analysis](https://doi.org/10.1073/pnas.1812995116)). The inspection image checks coordinate alignment; it does not prove that each annotation is visually obvious in a grayscale projection.

Data, generated images, and model checkpoints are excluded from Git.

## Stage 2: prepare images and masks

The committed [recording split manifest](data/splits/neurofinder_v1.json) assigns all 19 labeled recordings to training (12), validation (3), or test (4). Each recording appears once. To verify the pipeline with the already downloaded recording, run:

```bash
python -m scripts.prepare_data --recording neurofinder.00.00
```

For the full 19-recording set, run `python -m scripts.sample_data`, then `python -m scripts.prepare_data`, then `python -m scripts.validate_data`. The sampling script reads selected members from the official ZIP archives without downloading every TIFF. [configs/default.yaml](configs/default.yaml) fixes the input to 128 evenly spaced frames per recording. This is an **approximate temporal mean**, and the selected frame names are recorded in both raw and processed metadata. To work from every frame instead, run `python -m scripts.download_data --remove-archive` before preparation and set `sample_frames: all` in the config.

The preparation script checks the source frame count and image dimensions, computes the sampled temporal mean, and saves `image.npy` (float32, 0–1), `mask.npy` (binary union of ROIs), the original `regions.json`, and `metadata.json` under `data/processed/<split>/<recording>/`. The validation script checks every image, mask, ROI coordinate, and split assignment. The original ROI records remain available for later neuron-level matching.

The normalization rule in [configs/default.yaml](configs/default.yaml) clips each mean image at its 1st and 99th percentiles. It is a fixed per-recording rule, with no learned parameters. The computed intensity bounds are saved in each metadata file. Future noise and contrast changes must be applied **after** normalization and must not trigger another normalization step.

Stage 2 has been run and validated locally for all 19 labeled recordings: 12 train, 3 validation, and 4 test, containing 6,974 annotated ROIs in total. All 19 processed masks exactly match their saved ROI coordinates. `neurofinder.03.00` is 498×490 pixels; the others are 512×512, so later model code must handle differing image sizes. These results use the fixed 128-frame sample, not a mean over every source frame. Rare calcium transients may be missed by that sample, and the limitation should be reported with the experiment.

## Stage 3: threshold baseline

Run `python -m scripts.tune_baseline` to choose parameters on validation recordings, then `python -m scripts.evaluate_clean --split test` to evaluate the fixed choice on held-out recordings. The detector uses local brightness, morphology, and connected components. [The Stage 3 report](reports/stage3_baseline.md) records the selected settings, matching rule, and measured clean-image results. Test mean neuron F1 is 0.1619 and mean pixel Dice is 0.2052.

## Stage 4: learned models

Train and evaluate the two learned methods with `python -m scripts.train_random_forest`, `python -m scripts.tune_probability_maps random_forest`, `python -m scripts.train_unet`, `python -m scripts.tune_probability_maps unet`, and `python -m scripts.evaluate_learned <model> --split test`. The [Stage 4 report](reports/stage4_models.md) records training settings, validation selection, and clean test results. The Random Forest reached mean neuron F1 0.0882 and U-Net reached 0.1307 on the four held-out recordings.

## Research controls

- Split by recording, never by frame.
- Fit preprocessing and model settings using training and validation recordings only.
- Keep models and thresholds fixed across degraded test conditions.
- Score all models on identical degraded inputs and unchanged labels.

## Stage 5: robustness evaluation

Run `python -m scripts.evaluate_robustness` after the clean evaluations above. The script applies the fixed [noise and contrast protocol](configs/robustness.yaml) to normalized test summaries, checks that the zero-degradation results reproduce the clean test scores, and writes metrics, curves, and example images under `results/robustness/`. No model is retrained or retuned. [The Stage 5 report](reports/stage5_robustness.md) contains the verified results and their limitations; [the curves](reports/figures/stage5_robustness_curves.png) and metric CSVs are committed so the findings are visible without redistributing raw recordings or model checkpoints.

## Stage 6: paired changes and failure cases

Run `python -m scripts.analyze_robustness` to compare each degraded score with the same recording's clean score. The [paired analysis](reports/stage6_failure_analysis.md) includes all 120 recording-level changes and a [gallery of real detection errors](reports/figures/stage6_failure_examples.png). Recreate the gallery with `python -m scripts.plot_failure_cases` after the clean predictions are saved. The gallery script checks its selected cases against the same one-to-one IoU matching used for the metrics.

## Stage 7: final deliverables

The final ACM paper and presentation are in [reports/final](reports/final). All core experiment stages now have working code, recorded findings, and documented reproduction commands. Raw recordings and trained checkpoints remain local; the public repository contains the fixed protocol, source, aggregate results, and final deliverables.
