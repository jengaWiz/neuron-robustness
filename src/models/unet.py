"""Small 2D U-Net and full-image inference for neuron segmentation."""

from __future__ import annotations

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


class DoubleConv(nn.Module):
    def __init__(self, input_channels: int, output_channels: int):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Conv2d(input_channels, output_channels, 3, padding=1),
            nn.GroupNorm(4, output_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(output_channels, output_channels, 3, padding=1),
            nn.GroupNorm(4, output_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, image: torch.Tensor) -> torch.Tensor:
        return self.layers(image)


class SmallUNet(nn.Module):
    def __init__(self, base_channels: int = 16):
        super().__init__()
        if base_channels < 4 or base_channels % 4:
            raise ValueError("base_channels must be a positive multiple of 4")
        self.encoder1 = DoubleConv(1, base_channels)
        self.encoder2 = DoubleConv(base_channels, base_channels * 2)
        self.bottleneck = DoubleConv(base_channels * 2, base_channels * 4)
        self.up2 = nn.Conv2d(base_channels * 4, base_channels * 2, 1)
        self.decoder2 = DoubleConv(base_channels * 4, base_channels * 2)
        self.up1 = nn.Conv2d(base_channels * 2, base_channels, 1)
        self.decoder1 = DoubleConv(base_channels * 2, base_channels)
        self.output = nn.Conv2d(base_channels, 1, 1)

    def forward(self, image: torch.Tensor) -> torch.Tensor:
        first = self.encoder1(image)
        second = self.encoder2(F.max_pool2d(first, 2))
        center = self.bottleneck(F.max_pool2d(second, 2))
        up = F.interpolate(center, size=second.shape[-2:], mode="bilinear", align_corners=False)
        up = self.decoder2(torch.cat((self.up2(up), second), dim=1))
        up = F.interpolate(up, size=first.shape[-2:], mode="bilinear", align_corners=False)
        up = self.decoder1(torch.cat((self.up1(up), first), dim=1))
        return self.output(up)


def bce_dice_loss(logits: torch.Tensor, truth: torch.Tensor, positive_weight: float) -> torch.Tensor:
    weight = torch.tensor(positive_weight, device=logits.device)
    bce = F.binary_cross_entropy_with_logits(logits, truth, pos_weight=weight)
    probability = torch.sigmoid(logits)
    intersection = (probability * truth).sum(dim=(1, 2, 3))
    denominator = probability.sum(dim=(1, 2, 3)) + truth.sum(dim=(1, 2, 3))
    dice_loss = 1 - ((2 * intersection + 1) / (denominator + 1)).mean()
    return bce + dice_loss


def predict_unet_probability(model: SmallUNet, image: np.ndarray, device: torch.device) -> np.ndarray:
    """Pad to a multiple of four, infer, then restore the original image size."""
    if image.ndim != 2 or not np.isfinite(image).all():
        raise ValueError("Expected a finite 2D grayscale image")
    height, width = image.shape
    tensor = torch.from_numpy(image.astype(np.float32, copy=False))[None, None].to(device)
    tensor = F.pad(tensor, (0, (-width) % 4, 0, (-height) % 4))
    model.eval()
    with torch.no_grad():
        probability = torch.sigmoid(model(tensor))[0, 0, :height, :width]
    return probability.cpu().numpy().astype(np.float32, copy=False)
