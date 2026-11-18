import unittest

import numpy as np

from src.models.threshold_baseline import BaselineConfig, predict_components


class TestThresholdBaseline(unittest.TestCase):
    def test_bright_region_becomes_one_component(self):
        image = np.zeros((64, 64), dtype=np.float32)
        image[25:34, 25:34] = 1
        config = BaselineConfig(threshold_percentile=95, min_area=10, max_area=200)
        labels = predict_components(image, config)
        self.assertEqual(labels.dtype, np.int32)
        self.assertEqual(labels.max(), 1)
        self.assertGreater(np.count_nonzero(labels[25:34, 25:34]), 0)

    def test_uniform_image_has_no_candidates(self):
        image = np.zeros((64, 64), dtype=np.float32)
        self.assertFalse(predict_components(image, BaselineConfig()).any())
