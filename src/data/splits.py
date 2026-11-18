"""Validate recording-level train, validation, and test membership."""

from __future__ import annotations

import json
from pathlib import Path


SPLIT_NAMES = ("train", "validation", "test")


def load_split_manifest(path: Path) -> dict:
    with path.open(encoding="utf-8") as source:
        manifest = json.load(source)
    if manifest.get("unit") != "recording":
        raise ValueError("Split unit must be recording")
    members = []
    for split in SPLIT_NAMES:
        ids = manifest.get(split)
        if not isinstance(ids, list) or not ids:
            raise ValueError(f"Split {split} must contain recording IDs")
        if any(not isinstance(value, str) or not value.startswith("neurofinder.") for value in ids):
            raise ValueError(f"Split {split} has an invalid recording ID")
        members.extend(ids)
    if len(members) != len(set(members)):
        raise ValueError("A recording appears in more than one split")
    return manifest


def split_for_recording(manifest: dict, recording_id: str) -> str:
    for split in SPLIT_NAMES:
        if recording_id in manifest[split]:
            return split
    raise ValueError(f"Recording {recording_id} is not in the split manifest")
