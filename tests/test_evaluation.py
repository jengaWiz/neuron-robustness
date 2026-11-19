import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.evaluation.matching import instance_scores
from src.evaluation.metrics import pixel_scores


class TestEvaluation(unittest.TestCase):
    def test_pixel_scores(self):
        predicted = np.array([[1, 1], [0, 0]])
        truth = np.array([[1, 0], [1, 0]])
        scores = pixel_scores(predicted, truth)
        self.assertAlmostEqual(scores["pixel_iou"], 1 / 3)
        self.assertAlmostEqual(scores["pixel_dice"], 0.5)

    def test_one_to_one_region_matching(self):
        labels = np.zeros((4, 6), dtype=np.int32)
        labels[0:2, 0:2] = 1
        labels[2:4, 4:6] = 2
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([
                {"coordinates": [[0, 0], [0, 1], [1, 0], [1, 1]]},
                {"coordinates": [[2, 4], [2, 5], [3, 4], [3, 5]]},
            ]))
            result = instance_scores(labels, path)
            self.assertEqual(result["true_positive"], 2)
            self.assertEqual(result["instance_f1"], 1.0)

    def test_unmatched_component_is_false_positive(self):
        labels = np.zeros((4, 6), dtype=np.int32)
        labels[0:2, 0:2] = 1
        labels[2:4, 4:6] = 2
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([{"coordinates": [[0, 0], [0, 1], [1, 0], [1, 1]]}]))
            result = instance_scores(labels, path)
            self.assertEqual((result["true_positive"], result["false_positive"], result["false_negative"]), (1, 1, 0))

    def test_one_prediction_cannot_match_two_rois(self):
        labels = np.zeros((4, 4), dtype=np.int32)
        labels[1:3, 1:3] = 1
        coordinates = [[1, 1], [1, 2], [2, 1], [2, 2]]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([
                {"coordinates": coordinates}, {"coordinates": coordinates}
            ]))
            result = instance_scores(labels, path)
            self.assertEqual((result["true_positive"], result["false_negative"]), (1, 1))

    def test_iou_must_be_strictly_greater_than_threshold(self):
        labels = np.zeros((2, 2), dtype=np.int32)
        labels[0, 0] = 1
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "regions.json"
            path.write_text(json.dumps([{"coordinates": [[0, 0], [0, 1]]}]))
            self.assertEqual(instance_scores(labels, path, 0.5)["true_positive"], 0)
            self.assertEqual(instance_scores(labels, path, 0.49)["true_positive"], 1)
