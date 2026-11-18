"""Verify prepared images, masks, ROI records, and split assignments."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from src.data.roi_masks import load_roi_masks
from src.data.splits import SPLIT_NAMES, load_split_manifest


def validate_recording(output: Path, expected_split: str) -> None:
    image = np.load(output / "image.npy", allow_pickle=False)
    mask = np.load(output / "mask.npy", allow_pickle=False)
    regions_path = output / "regions.json"
    with (output / "metadata.json").open(encoding="utf-8") as source:
        metadata = json.load(source)

    if image.ndim != 2 or image.dtype != np.float32 or not np.isfinite(image).all():
        raise ValueError(f"Invalid image in {output}")
    if image.min() < 0 or image.max() > 1:
        raise ValueError(f"Image outside [0, 1] in {output}")
    if mask.shape != image.shape or mask.dtype != np.bool_:
        raise ValueError(f"Invalid mask in {output}")
    roi_masks = load_roi_masks(regions_path, image.shape)
    if not np.array_equal(mask, np.any(roi_masks, axis=0)):
        raise ValueError(f"Mask differs from ROI coordinates in {output}")
    if metadata["recording"] != output.name or metadata["split"] != expected_split:
        raise ValueError(f"Split or recording metadata differs in {output}")
    if metadata["roi_count"] != len(roi_masks) or metadata["annotated_pixels"] != int(mask.sum()):
        raise ValueError(f"ROI counts differ in {output}")
    if metadata["image_shape"] != list(image.shape):
        raise ValueError(f"Image shape metadata differs in {output}")
    source_count = metadata["source_info"]["dimensions"][2]
    selected = metadata["sampled_frame_names"]
    expected_names = [f"image{index:05d}.tiff" for index in
                      np.linspace(0, source_count - 1, len(selected), dtype=int)]
    if (metadata["source_frame_count"] != source_count
            or metadata["sampled_frame_count"] != len(selected)
            or selected != expected_names):
        raise ValueError(f"Frame sampling metadata differs in {output}")
    digest = hashlib.sha256(regions_path.read_bytes()).hexdigest()
    if metadata["regions_sha256"] != digest:
        raise ValueError(f"ROI checksum differs in {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    args = parser.parse_args()
    manifest = load_split_manifest(args.manifest)
    for split in SPLIT_NAMES:
        for name in manifest[split]:
            validate_recording(args.output_root / split / name, split)
        print(f"Validated {len(manifest[split])} {split} recordings")
    print("All prepared recordings match ROI coordinates and split metadata")


if __name__ == "__main__":
    main()
