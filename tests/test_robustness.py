import unittest

from src.evaluation.robustness import conditions_from_config, summarize_rows


class TestRobustness(unittest.TestCase):
    def test_protocol_has_one_clean_reference_and_repeats_noise(self):
        conditions = conditions_from_config({
            "seed": 486, "noise_repeats": 3,
            "gaussian_noise_sigma": [0, 0.05, 0.1],
            "contrast_factor": [1, 0.5],
        })
        self.assertEqual([(item.mode, item.level, item.repeats) for item in conditions], [
            ("gaussian_noise", 0, 1), ("gaussian_noise", 0.05, 3),
            ("gaussian_noise", 0.1, 3), ("contrast", 1, 1), ("contrast", 0.5, 1),
        ])

    def test_recordings_receive_equal_weight_after_noise_repeats(self):
        rows = []
        for recording, scores in (("a", [0.2, 0.4, 0.6]), ("b", [0.8, 0.8, 0.8])):
            for score in scores:
                rows.append({
                    "model": "baseline", "mode": "gaussian_noise", "level": 0.1,
                    "recording": recording, "instance_f1": score,
                    "instance_recall": score, "pixel_dice": score, "pixel_iou": score,
                })
        result = summarize_rows(rows)[0]
        self.assertAlmostEqual(result["mean_instance_f1"], 0.6)
        self.assertEqual(result["recording_count"], 2)
        self.assertEqual(result["repeats_per_recording"], 3)
