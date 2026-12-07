import unittest

from src.evaluation.paired_changes import paired_changes


class TestPairedChanges(unittest.TestCase):
    def test_repeats_are_averaged_before_clean_comparison(self):
        rows = [
            {"model": "unet", "mode": "gaussian_noise", "level": 0,
             "recording": "a", "instance_f1": 0.4, "pixel_dice": 0.6},
            {"model": "unet", "mode": "gaussian_noise", "level": 0.1,
             "recording": "a", "instance_f1": 0.1, "pixel_dice": 0.3},
            {"model": "unet", "mode": "gaussian_noise", "level": 0.1,
             "recording": "a", "instance_f1": 0.3, "pixel_dice": 0.5},
        ]
        result = next(row for row in paired_changes(rows) if row["level"] == 0.1)
        self.assertAlmostEqual(result["degraded_instance_f1"], 0.2)
        self.assertAlmostEqual(result["delta_instance_f1"], -0.2)
        self.assertAlmostEqual(result["relative_pixel_dice"], -1 / 3)
        self.assertEqual(result["replicates"], 2)

    def test_missing_clean_reference_is_rejected(self):
        rows = [{"model": "unet", "mode": "contrast", "level": 0.5,
                 "recording": "a", "instance_f1": 0.1, "pixel_dice": 0.2}]
        with self.assertRaises(ValueError):
            paired_changes(rows)
