import unittest

import numpy as np

from src.evaluation.degradation import degrade_image


class TestDegradation(unittest.TestCase):
    def setUp(self):
        self.image = np.array([[0.1, 0.3], [0.7, 0.9]], dtype=np.float32)

    def test_identity_conditions_preserve_clean_image(self):
        for mode, level in (("gaussian_noise", 0), ("contrast", 1)):
            output = degrade_image(self.image, mode=mode, level=level)
            np.testing.assert_array_equal(output, self.image)
            self.assertIsNot(output, self.image)

    def test_seeded_noise_is_reproducible_and_bounded(self):
        a = degrade_image(self.image, mode="gaussian_noise", level=0.2,
                          rng=np.random.default_rng(486))
        b = degrade_image(self.image, mode="gaussian_noise", level=0.2,
                          rng=np.random.default_rng(486))
        np.testing.assert_array_equal(a, b)
        self.assertTrue(np.all((a >= 0) & (a <= 1)))
        self.assertFalse(np.array_equal(a, self.image))

    def test_contrast_scales_about_unchanged_median(self):
        output = degrade_image(self.image, mode="contrast", level=0.5)
        expected = np.float32(0.5) + np.float32(0.5) * (self.image - np.float32(0.5))
        np.testing.assert_allclose(output, expected)
        self.assertLess(np.ptp(output), np.ptp(self.image))

    def test_noise_requires_seeded_generator(self):
        with self.assertRaises(ValueError):
            degrade_image(self.image, mode="gaussian_noise", level=0.1)
