"""Fine-tunes ResNet-18 (ImageNet weights) on the UC Merced Land Use dataset, for the layer explorer in 4.3.1.

The dataset has 2,100 aerial images (256 x 256 pixels, 1 foot resolution, red/green/blue) in 21 land use classes,
100 per class. This script shrinks each image to 128 x 128, holds out 20 percent of each class, trains for a few
epochs on the rest, and saves the weights, the class names, the held-out image numbers, and the held-out accuracy.

Usage (the parquet file comes from huggingface.co/datasets/blanchon/UC_Merced):

    python -I train_ucmerced_resnet.py ucm.parquet out_dir

It needs numpy, pillow, pyarrow, torch, and torchvision.
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import torch
import torch.nn as nn
import torchvision.models as models
from PIL import Image

NAMES = ["agricultural", "airplane", "baseballdiamond", "beach", "buildings", "chaparral", "denseresidential", "forest",
         "freeway", "golfcourse", "harbor", "intersection", "mediumresidential", "mobilehomepark", "overpass",
         "parkinglot", "river", "runway", "sparseresidential", "storagetanks", "tenniscourt"]
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def load(path):
    t = pq.read_table(path).to_pydict()
    x = np.stack([np.asarray(Image.open(io.BytesIO(d["bytes"])).convert("RGB").resize((128, 128), Image.BOX)) for d in t["image"]])
    return x, np.array(t["label"]), [d["path"] for d in t["image"]]


def batches(x, y, size, shuffle, rng):
    idx = rng.permutation(len(x)) if shuffle else np.arange(len(x))
    for i in range(0, len(x), size):
        j = idx[i:i + size]
        xb = torch.from_numpy(x[j]).permute(0, 3, 1, 2).float() / 255
        if shuffle:
            if rng.random() < 0.5:
                xb = xb.flip(3)
            xb = torch.rot90(xb, int(rng.integers(4)), dims=(2, 3))
        yield (xb - MEAN) / STD, torch.from_numpy(y[j])


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    x, y, paths = load(src)
    rng = np.random.default_rng(0)
    held = np.concatenate([rng.permutation(np.where(y == c)[0])[:20] for c in range(21)])
    is_val = np.zeros(len(y), bool); is_val[held] = True
    torch.manual_seed(0)
    net = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    net.fc = nn.Linear(512, 21)
    opt = torch.optim.AdamW(net.parameters(), lr=3e-4, weight_decay=1e-2)
    for epoch in range(8):
        net.train()
        for xb, yb in batches(x[~is_val], y[~is_val], 32, True, rng):
            opt.zero_grad()
            nn.functional.cross_entropy(net(xb), yb).backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            pred = torch.cat([net(xb).argmax(1) for xb, _ in batches(x[is_val], y[is_val], 64, False, rng)]).numpy()
        acc = float((pred == y[is_val]).mean())
        print(f"epoch {epoch + 1}: held-out accuracy {acc:.3f}", flush=True)
    torch.save(net.state_dict(), out / "resnet18_ucmerced.pt")
    json.dump({"names": NAMES, "held_out": held.tolist(), "accuracy": acc}, open(out / "meta.json", "w"))
    np.save(out / "images128.npy", x[:])
    np.save(out / "labels.npy", y)
