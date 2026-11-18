"""Prepare labeled Neurofinder recordings according to a fixed split manifest."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from src.data.preprocessing import prepare_recording
from src.data.splits import SPLIT_NAMES, load_split_manifest, split_for_recording


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--output-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--config", type=Path, default=Path("configs/default.yaml"))
    parser.add_argument("--recording", help="Prepare only one manifest recording")
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    with args.config.open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    if args.recording:
        recording_ids = [args.recording]
        split_for_recording(manifest, args.recording)
    else:
        recording_ids = [name for split in SPLIT_NAMES for name in manifest[split]]

    missing = [name for name in recording_ids if not (args.raw_root / name).is_dir()]
    if missing:
        raise FileNotFoundError(f"Missing extracted recordings: {', '.join(missing)}")

    for name in recording_ids:
        split = split_for_recording(manifest, name)
        output = prepare_recording(args.raw_root / name, args.output_root, split, config)
        print(f"{split}: {name} -> {output}", flush=True)


if __name__ == "__main__":
    main()
