import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from scripts.inspect_data import load_roi_masks


class TestRoiMasks(unittest.TestCase):
    def test_x_y_coordinates_map_to_row_y_column_x(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([{"coordinates": [[3, 1], [4, 1]]}]))
            masks = load_roi_masks(path, (3, 6))
            self.assertEqual(masks.shape, (1, 3, 6))
            np.testing.assert_array_equal(np.argwhere(masks[0]), [[1, 3], [1, 4]])

    def test_out_of_bounds_coordinate_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([{"coordinates": [[6, 1]]}]))
            with self.assertRaisesRegex(ValueError, "outside"):
                load_roi_masks(path, (3, 6))


if __name__ == "__main__":
    unittest.main()
