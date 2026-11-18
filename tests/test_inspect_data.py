import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import tifffile

from scripts.inspect_data import mean_projection
from src.data.roi_masks import load_roi_masks


class TestRoiMasks(unittest.TestCase):
    def test_coordinates_map_to_row_then_column(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([{"coordinates": [[1, 3], [1, 4]]}]))
            masks = load_roi_masks(path, (3, 6))
            self.assertEqual(masks.shape, (1, 3, 6))
            np.testing.assert_array_equal(np.argwhere(masks[0]), [[1, 3], [1, 4]])

    def test_out_of_bounds_coordinate_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([{"coordinates": [[3, 1]]}]))
            with self.assertRaisesRegex(ValueError, "outside"):
                load_roi_masks(path, (3, 6))

    def test_mean_projection_averages_frames(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "image00000.tiff"
            second = Path(directory) / "image00001.tiff"
            tifffile.imwrite(first, np.array([[0, 2]], dtype=np.uint16))
            tifffile.imwrite(second, np.array([[2, 4]], dtype=np.uint16))
            np.testing.assert_array_equal(mean_projection([first, second]), [[1, 3]])


if __name__ == "__main__":
    unittest.main()
