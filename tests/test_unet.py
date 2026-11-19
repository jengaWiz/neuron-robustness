import unittest

import numpy as np
import torch

from scripts.train_unet import make_epoch_patches
from src.models.unet import SmallUNet, bce_dice_loss, predict_unet_probability


class TestUNet(unittest.TestCase):
    def test_full_image_probability_restores_nonmultiple_shape(self):
        torch.set_num_threads(2)
        image = np.zeros((34, 30), dtype=np.float32)
        probability = predict_unet_probability(SmallUNet(), image, torch.device("cpu"))
        self.assertEqual(probability.shape, image.shape)
        self.assertTrue(((probability >= 0) & (probability <= 1)).all())

    def test_patch_sampling_and_loss(self):
        image = np.zeros((32, 32), dtype=np.float32)
        mask = np.zeros((32, 32), dtype=bool)
        mask[10:15, 10:15] = True
        images, masks = make_epoch_patches([(image, mask)], 16, 4, np.random.default_rng(4))
        self.assertEqual((images.shape, masks.shape), ((4, 16, 16), (4, 16, 16)))
        self.assertGreater(masks[0].sum(), 0)
        logits = torch.zeros((1, 1, 16, 16), requires_grad=True)
        loss = bce_dice_loss(logits, torch.from_numpy(masks[:1, None]), 3)
        self.assertTrue(torch.isfinite(loss))
        loss.backward()
        self.assertIsNotNone(logits.grad)
