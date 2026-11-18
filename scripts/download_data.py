"""Download and extract the labeled recordings in the split manifest."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile

from src.data.splits import SPLIT_NAMES, load_split_manifest


DATASET_ROOT = "https://s3.amazonaws.com/neuro.datasets/challenges/neurofinder"


def is_complete(recording_dir: Path) -> bool:
    info_path = recording_dir / "info.json"
    regions_path = recording_dir / "regions/regions.json"
    if not info_path.is_file() or not regions_path.is_file():
        return False
    with info_path.open(encoding="utf-8") as source:
        dimensions = json.load(source).get("dimensions")
    return (isinstance(dimensions, list) and len(dimensions) == 3
            and len(list((recording_dir / "images").glob("*.tif*"))) == dimensions[2])


def download_recording(name: str, raw_root: Path, remove_archive: bool) -> None:
    recording_dir = raw_root / name
    archive = raw_root / f"{name}.zip"
    if is_complete(recording_dir):
        print(f"Already extracted: {name}", flush=True)
        return

    raw_root.mkdir(parents=True, exist_ok=True)
    url = f"{DATASET_ROOT}/{name}.zip"
    if not archive.is_file():
        subprocess.run(
            ["curl", "-L", "--fail", "--retry", "3", "-C", "-", "-o", str(archive), url],
            check=True,
        )
    with ZipFile(archive) as source:
        for member in source.namelist():
            parts = Path(member).parts
            if not parts or parts[0] != name or ".." in parts:
                raise ValueError(f"Unexpected archive path: {member}")
        source.extractall(raw_root)
    if not is_complete(recording_dir):
        raise ValueError(f"Archive for {name} did not contain a complete labeled recording")
    if remove_archive:
        archive.unlink()
    print(f"Extracted: {name}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--remove-archive", action="store_true", help="Save disk space after extraction")
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    for split in SPLIT_NAMES:
        for name in manifest[split]:
            download_recording(name, args.raw_root, args.remove_archive)


if __name__ == "__main__":
    main()
