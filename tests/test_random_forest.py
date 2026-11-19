import unittest

import numpy as np

from src.models.random_forest import FEATURE_NAMES, extract_features, sample_labeled_pixels


class TestRandomForestFeatures(unittest.TestCase):
    def test_feature_shape_and_balanced_sampling(self):
        image = np.zeros((16, 16), dtype=np.float32)
        image[4:12, 4:12] = 1
        mask = image > 0
        features = extract_features(image)
        self.assertEqual(features.shape, (256, len(FEATURE_NAMES)))
        self.assertTrue(np.isfinite(features).all())
        sampled, labels = sample_labeled_pixels(features, mask, 20, np.random.default_rng(7))
        self.assertEqual(sampled.shape, (40, len(FEATURE_NAMES)))
        np.testing.assert_array_equal(np.bincount(labels), [20, 20])
