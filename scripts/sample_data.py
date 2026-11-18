"""Fetch an evenly spaced TIFF sample from each labeled Neurofinder archive."""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from remotezip import RemoteZip

from scripts.download_data import DATASET_ROOT, is_complete
from src.data.splits import SPLIT_NAMES, load_split_manifest, split_for_recording


def sample_recording(name: str, raw_root: Path, sample_count: int, workers: int) -> None:
    recording = raw_root / name
    if is_complete(recording):
        print(f"Full recording already present: {name}", flush=True)
        return
    sampling_path = recording / "sampling.json"
    if sampling_path.is_file():
        with sampling_path.open(encoding="utf-8") as source:
            existing = json.load(source)
        if (len(existing.get("selected_frames", [])) == sample_count
                and sorted(path.name for path in (recording / "images").glob("*.tiff"))
                == existing["selected_frames"]):
            print(f"Already sampled: {name}", flush=True)
            return

    url = f"{DATASET_ROOT}/{name}.zip"
    with RemoteZip(url) as source:
        prefix = f"{name}/"
        all_images = sorted(path for path in source.namelist() if path.startswith(prefix + "images/")
                            and path.endswith(".tiff"))
        info = json.loads(source.read(prefix + "info.json"))
        if len(all_images) != info["dimensions"][2] or sample_count > len(all_images):
            raise ValueError(f"Unexpected frame count for {name}")
        indices = np.linspace(0, len(all_images) - 1, sample_count, dtype=int)
        selected = [all_images[index] for index in indices]
        expected_names = [f"image{index:05d}.tiff" for index in indices]
        if [Path(path).name for path in selected] != expected_names:
            raise ValueError(f"Unexpected frame naming in {name}")
        regions = source.read(prefix + "regions/regions.json")

    (recording / "images").mkdir(parents=True, exist_ok=True)
    (recording / "regions").mkdir(exist_ok=True)
    (recording / "info.json").write_text(json.dumps(info, indent=2) + "\n")
    (recording / "regions/regions.json").write_bytes(regions)

    def fetch_batch(paths: list[str]) -> None:
        with RemoteZip(url) as source:
            for path in paths:
                destination = recording / "images" / Path(path).name
                if not destination.is_file():
                    destination.write_bytes(source.read(path))

    batches = [selected[offset::workers] for offset in range(workers)]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(fetch_batch, batches))

    actual = sorted(path.name for path in (recording / "images").glob("*.tiff"))
    if actual != expected_names:
        raise ValueError(f"Incomplete or unexpected frame sample in {recording}")
    sampling = {
        "method": "evenly_spaced",
        "source_frame_count": len(all_images),
        "selected_frames": expected_names,
    }
    sampling_path.write_text(json.dumps(sampling, indent=2) + "\n")
    print(f"Sampled {sample_count}/{len(all_images)} frames: {name}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--sample-frames", type=int, default=128)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--recording-workers", type=int, default=3)
    parser.add_argument("--recording", help="Sample one recording from the split manifest")
    args = parser.parse_args()
    if args.sample_frames < 1 or args.workers < 1 or args.recording_workers < 1:
        parser.error("--sample-frames and both worker counts must be positive")

    manifest = load_split_manifest(args.manifest)
    if args.recording:
        split_for_recording(manifest, args.recording)
        names = [args.recording]
    else:
        names = [name for split in SPLIT_NAMES for name in manifest[split]]
    with ThreadPoolExecutor(max_workers=args.recording_workers) as pool:
        list(pool.map(
            lambda name: sample_recording(name, args.raw_root, args.sample_frames, args.workers), names
        ))


if __name__ == "__main__":
    main()
