# Robust neuron detection in calcium imaging

CSS 486 term project: compare thresholding, Random Forest, and U-Net as noise rises and contrast falls in Neurofinder recordings.

## Stage 1: inspect a labeled recording

Neurofinder's [training recordings](https://github.com/codeneuro/neurofinder#datasets) contain `images/*.tiff`, `regions/regions.json`, and JSON metadata. Download and extract **one training recording** (for example `neurofinder.00.00`) into `data/raw/`. The benchmark test recordings have no public ROI labels, so they cannot be used for this inspection or our held-out scoring.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/inspect_data.py data/raw/neurofinder.00.00 --output results/inspection-00.00.png
```

The script prints the frame dimensions, intensity range, ROI count, and annotation coverage. It saves the selected real TIFF frame with ROI outlines. Check the PNG visually before starting preprocessing. Use `--frame-index` to inspect another frame.

Data, generated images, and model checkpoints are excluded from Git.

## Research controls

- Split by recording, never by frame.
- Fit preprocessing and model settings using training and validation recordings only.
- Keep models and thresholds fixed across degraded test conditions.
- Score all models on identical degraded inputs and unchanged labels.
