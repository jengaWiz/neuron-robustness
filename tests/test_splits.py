import json
import tempfile
import unittest
from pathlib import Path

from src.data.splits import load_split_manifest, split_for_recording


MANIFEST = Path(__file__).resolve().parents[1] / "data/splits/neurofinder_v1.json"


class TestSplits(unittest.TestCase):
    def test_recording_splits_are_disjoint_and_complete(self):
        manifest = load_split_manifest(MANIFEST)
        self.assertEqual([len(manifest[s]) for s in ("train", "validation", "test")], [12, 3, 4])
        self.assertEqual(split_for_recording(manifest, "neurofinder.00.00"), "train")
        self.assertEqual(split_for_recording(manifest, "neurofinder.02.01"), "test")

    def test_duplicate_recording_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "splits.json"
            path.write_text(json.dumps({
                "unit": "recording", "train": ["neurofinder.00.00"],
                "validation": ["neurofinder.00.00"], "test": ["neurofinder.00.01"]
            }))
            with self.assertRaisesRegex(ValueError, "more than one"):
                load_split_manifest(path)
