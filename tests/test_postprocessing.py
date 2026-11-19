import unittest

import numpy as np

from src.models.postprocessing import components_from_probability


class TestPostprocessing(unittest.TestCase):
    def test_threshold_and_area_filter(self):
        probability = np.zeros((16, 16), dtype=np.float32)
        probability[3:7, 3:7] = 0.9
        probability[12, 12] = 0.9
        labels = components_from_probability(
            probability, threshold=0.5, opening_iterations=0,
            closing_iterations=0, min_area=4, max_area=100,
        )
        self.assertEqual(labels.max(), 1)
        self.assertEqual(np.count_nonzero(labels), 16)
