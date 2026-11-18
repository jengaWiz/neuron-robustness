import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import tifffile

from src.data.preprocessing import normalize_summary, prepare_recording


CONFIG = {
    "preprocessing": {
        "projection": "mean",
        "sample_frames": 2,
        "normalization": {
            "method": "per_recording_percentile",
            "lower_percentile": 0,
            "upper_percentile": 100,
        },
    }
}


class TestPreprocessing(unittest.TestCase):
    def test_normalization_uses_fixed_percentile_rule(self):
        image, low, high = normalize_summary(np.array([[0, 2, 4]]), 0, 100)
        np.testing.assert_array_equal(image, [[0, 0.5, 1]])
        self.assertEqual((low, high), (0, 4))

    def test_prepared_mask_matches_roi_and_split(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            recording = root / "raw/neurofinder.00.00"
            (recording / "images").mkdir(parents=True)
            (recording / "regions").mkdir()
            tifffile.imwrite(recording / "images/image00000.tiff", np.array([[0, 2], [4, 6]], dtype=np.uint16))
            tifffile.imwrite(recording / "images/image00001.tiff", np.array([[2, 4], [6, 8]], dtype=np.uint16))
            (recording / "info.json").write_text(json.dumps({"dimensions": [2, 2, 2]}))
            (recording / "regions/regions.json").write_text(json.dumps([{"coordinates": [[1, 0]]}]))

            output = prepare_recording(recording, root / "processed", "train", CONFIG)
            self.assertEqual(output, root / "processed/train/neurofinder.00.00")
            np.testing.assert_allclose(np.load(output / "image.npy"), [[0, 1 / 3], [2 / 3, 1]])
            np.testing.assert_array_equal(np.load(output / "mask.npy"), [[False, False], [True, False]])
            metadata = json.loads((output / "metadata.json").read_text())
            self.assertEqual(metadata["split"], "train")
            self.assertEqual(metadata["sampled_frame_count"], 2)
            self.assertEqual((output / "regions.json").read_bytes(), (recording / "regions/regions.json").read_bytes())
