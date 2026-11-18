# Robust neuron detection in calcium imaging

CSS 486 term project: compare thresholding, Random Forest, and U-Net as noise rises and contrast falls in Neurofinder recordings.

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
python scripts/inspect_data.py data/raw/neurofinder.00.00 --output results/inspection-00.00.png
python scripts/inspect_data.py data/raw/neurofinder.00.00 --projection mean \
  --output results/inspection-mean-00.00.png
```

The script prints the dimensions, intensity range, ROI count, and annotation coverage. It saves a selected real TIFF frame or the mean of every frame with ROI outlines. Check both PNGs visually before starting preprocessing. Use `--frame-index` to inspect another frame. The labels are recording-wide, so an annotated neuron can be dark in one frame while visible in the mean image.

The ROI JSON pairs index the image as `[row, column]`, as in Neurofinder's own [Python example](https://github.com/codeneuro/neurofinder-datasets/blob/master/example.py). This was checked against a mean image from 128 frames of `neurofinder.00.00`: correctly ordered ROI pixels averaged 305.3 intensity units, compared with 171.3 outside them. Swapping the pair produced an ROI average of 169.7.

Stage 1 was verified with `neurofinder.00.00`: 3,024 frames of `512×512` pixels and 330 annotated ROIs. The corrected outlines match the image coordinates. The generated frame and mean images are local in `results/` and are excluded from Git along with the dataset.

Some ROIs remain dark even in the mean image. This is expected to be a challenging case for intensity-based detection: the `00` group was annotated using anatomical markers, rather than requiring every marked neuron to be bright in the calcium recording ([research analysis](https://doi.org/10.1073/pnas.1812995116)). The inspection image checks coordinate alignment; it does not prove that each annotation is visually obvious in a grayscale projection.

Data, generated images, and model checkpoints are excluded from Git.

## Research controls

- Split by recording, never by frame.
- Fit preprocessing and model settings using training and validation recordings only.
- Keep models and thresholds fixed across degraded test conditions.
- Score all models on identical degraded inputs and unchanged labels.
