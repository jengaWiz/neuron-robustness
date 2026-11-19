"""Train a small U-Net on patches and save validation probability maps."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import torch
import yaml

from src.data.splits import load_split_manifest
from src.models.unet import SmallUNet, bce_dice_loss, predict_unet_probability


def make_epoch_patches(
    recordings: list[tuple[np.ndarray, np.ndarray]], patch_size: int,
    patches_per_recording: int, rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    images, masks = [], []
    for image, mask in recordings:
        height, width = image.shape
        if height < patch_size or width < patch_size:
            raise ValueError("Patch size exceeds recording dimensions")
        positives = np.argwhere(mask)
        if not len(positives):
            raise ValueError("Training recording has no annotated pixels")
        for index in range(patches_per_recording):
            if index < patches_per_recording // 2:
                row, column = positives[rng.integers(len(positives))]
                top = int(np.clip(row - patch_size // 2, 0, height - patch_size))
                left = int(np.clip(column - patch_size // 2, 0, width - patch_size))
            else:
                top = int(rng.integers(0, height - patch_size + 1))
                left = int(rng.integers(0, width - patch_size + 1))
            images.append(image[top:top + patch_size, left:left + patch_size])
            masks.append(mask[top:top + patch_size, left:left + patch_size])
    return np.stack(images).astype(np.float32), np.stack(masks).astype(np.float32)


def soft_dice(probability: np.ndarray, mask: np.ndarray) -> float:
    intersection = float(np.sum(probability * mask))
    denominator = float(np.sum(probability) + np.sum(mask))
    return (2 * intersection + 1) / (denominator + 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed-root", type=Path, default=Path("data/processed"))
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/neurofinder_v1.json"))
    parser.add_argument("--config", type=Path, default=Path("configs/unet.yaml"))
    parser.add_argument("--checkpoint", type=Path, default=Path("checkpoints/unet_best.pt"))
    parser.add_argument("--results-root", type=Path, default=Path("results/unet"))
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    args = parser.parse_args()

    manifest = load_split_manifest(args.manifest)
    with args.config.open(encoding="utf-8") as source:
        settings = yaml.safe_load(source)["training"]
    torch.manual_seed(settings["seed"])
    rng = np.random.default_rng(settings["seed"])
    device_name = ("mps" if torch.backends.mps.is_available() else "cpu") if args.device == "auto" else args.device
    if device_name == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS is unavailable on this machine")
    device = torch.device(device_name)
    if device_name == "cpu":
        torch.set_num_threads(settings["cpu_threads"])
    print(f"Training U-Net on {device}", flush=True)

    def load_split(split: str) -> list[tuple[np.ndarray, np.ndarray]]:
        samples = []
        for name in manifest[split]:
            path = args.processed_root / split / name
            image = np.load(path / "image.npy", allow_pickle=False)
            mask = np.load(path / "mask.npy", allow_pickle=False)
            if image.shape != mask.shape:
                raise ValueError(f"Image and mask shapes differ for {name}")
            samples.append((image, mask))
        return samples

    train_samples = load_split("train")
    validation_samples = load_split("validation")
    model = SmallUNet(settings["base_channels"]).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=settings["learning_rate"])
    args.checkpoint.parent.mkdir(parents=True, exist_ok=True)
    args.results_root.mkdir(parents=True, exist_ok=True)

    history = []
    best_score, best_epoch, stale_epochs = -1.0, 0, 0
    for epoch in range(1, settings["epoch_limit"] + 1):
        patches, labels = make_epoch_patches(
            train_samples, settings["patch_size"], settings["patches_per_recording"], rng
        )
        order = rng.permutation(len(patches))
        model.train()
        losses = []
        for start in range(0, len(order), settings["batch_size"]):
            batch = order[start:start + settings["batch_size"]]
            images = torch.from_numpy(patches[batch, None]).to(device)
            truth = torch.from_numpy(labels[batch, None]).to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            loss = bce_dice_loss(logits, truth, settings["positive_weight"])
            loss.backward()
            optimizer.step()
            losses.append(float(loss.detach().cpu()))

        validation_scores = [
            soft_dice(predict_unet_probability(model, image, device), mask)
            for image, mask in validation_samples
        ]
        score = float(np.mean(validation_scores))
        row = {"epoch": epoch, "train_loss": float(np.mean(losses)), "validation_soft_dice": score}
        history.append(row)
        print(f"Epoch {epoch:02d}: loss={row['train_loss']:.4f}, validation soft Dice={score:.4f}", flush=True)
        if score > best_score + 1e-4:
            best_score, best_epoch, stale_epochs = score, epoch, 0
            torch.save(model.state_dict(), args.checkpoint)
        else:
            stale_epochs += 1
        if stale_epochs >= settings["early_stopping_patience"]:
            print(f"Early stopping after {stale_epochs} epochs without improvement", flush=True)
            break

    with (args.results_root / "training_history.csv").open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)
    metadata = {
        "training_recordings": manifest["train"],
        "validation_recordings": manifest["validation"],
        "training_settings": settings,
        "best_epoch": best_epoch,
        "best_validation_soft_dice": best_score,
        "device": device_name,
        "torch_version": str(torch.__version__),
    }
    args.checkpoint.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
    model.load_state_dict(torch.load(args.checkpoint, map_location=device, weights_only=True))
    output = args.results_root / "validation"
    output.mkdir(exist_ok=True)
    for name, (image, _) in zip(manifest["validation"], validation_samples):
        np.save(output / f"{name}-probability.npy", predict_unet_probability(model, image, device))
        print(f"Predicted validation probability: {name}", flush=True)
    print(f"Saved best U-Net checkpoint from epoch {best_epoch}: {args.checkpoint}")


if __name__ == "__main__":
    main()
