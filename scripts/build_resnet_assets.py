"""Builds explorers/resnet-layers.html, the ResNet-18 layer explorer in 4.3.1.

It runs torchvision's ResNet-18 (ImageNet weights, and a copy with random weights) on three Arizona chips from
data/az_blockgroups, saves the output of each stage as 8-bit gray sprite sheets, and embeds them in the template as
PNG data URLs, with the network's top five ImageNet guesses for each chip.

Run it from this folder after changing the template or the chips:

    python build_resnet_assets.py

It needs numpy, rasterio, pillow, torch, and torchvision. The ImageNet weights are downloaded on the first run.
"""
import base64
import io
import json
from pathlib import Path

import numpy as np
import rasterio
import torch
import torchvision.models as models
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHIPS = {
    "Sparse, desert edge": "040190019002",
    "Suburban": "040136170023",
    "Dense, urban": "040133198022",
}
STAGES = ["conv1", "maxpool", "layer1", "layer2", "layer3", "layer4"]
COLS = {"conv1": 8, "maxpool": 8, "layer1": 8, "layer2": 16, "layer3": 16, "layer4": 32}
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def png(a, mode=None):
    buf = io.BytesIO()
    Image.fromarray(a, mode).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def chip_rgb(geoid):
    with rasterio.open(ROOT / "data" / "az_blockgroups" / "imagery" / "chips" / f"{geoid}.tif") as src:
        rgb = src.read([1, 2, 3]).astype("float32")
    return np.clip(rgb / 3000, 0, 1)                      # (3, 128, 128), 0 to 1


def stages(net, x):
    """Output of each stage, in the order of STAGES, for a batch of one image."""
    out = {}
    x = net.relu(net.bn1(net.conv1(x))); out["conv1"] = x
    x = net.maxpool(x); out["maxpool"] = x
    for name in ["layer1", "layer2", "layer3", "layer4"]:
        x = getattr(net, name)(x); out[name] = x
    return out, x


def sprite(maps, cols):
    """Tile the channels (sorted by mean activation, strongest first) into one gray image scaled by the layer's 99.5th percentile."""
    c, h, w = maps.shape
    order = np.argsort(-maps.mean(axis=(1, 2)))
    top = np.percentile(maps, 99.5) or 1.0
    scaled = (np.clip(maps[order] / top, 0, 1) * 255).round().astype("uint8")
    rows = int(np.ceil(c / cols))
    sheet = np.zeros((rows * h, cols * w), dtype="uint8")
    for k in range(c):
        r, q = divmod(k, cols)
        sheet[r * h:(r + 1) * h, q * w:(q + 1) * w] = scaled[k]
    avg = maps.mean(axis=0)
    avg8 = (np.clip(avg / (np.percentile(avg, 99.5) or 1.0), 0, 1) * 255).round().astype("uint8")
    return {"c": c, "h": h, "w": w, "cols": cols, "sprite": png(sheet), "avg": png(avg8)}


if __name__ == "__main__":
    weights = models.ResNet18_Weights.IMAGENET1K_V1
    real = models.resnet18(weights=weights).eval()
    torch.manual_seed(0)
    rand = models.resnet18(weights=None).eval()
    cats = weights.meta["categories"]
    images = []
    for name, geoid in CHIPS.items():
        rgb = chip_rgb(geoid)
        x = (torch.from_numpy(rgb)[None] - MEAN) / STD
        entry = {"name": name, "input": png((rgb.transpose(1, 2, 0) * 255).round().astype("uint8"))}
        with torch.no_grad():
            for key, net in [("pre", real), ("rand", rand)]:
                out, last = stages(net, x)
                entry[key] = {s: sprite(out[s][0].numpy(), COLS[s]) for s in STAGES}
            logits = real(x)[0]
        p = logits.softmax(0)
        top = p.topk(5)
        entry["top5"] = [[cats[i], round(float(v), 4)] for v, i in zip(top.values, top.indices)]
        images.append(entry)
        print(name, entry["top5"])
    html = (HERE / "templates" / "resnet-layers.html").read_text()
    html = html.replace("/*__BASE_CSS__*/", (HERE / "templates" / "_base.css").read_text())
    html = html.replace("/*__BRIDGE__*/", (HERE / "templates" / "_bridge.js").read_text())
    html = html.replace("/*__DATA__*/{}", json.dumps(images))
    (ROOT / "explorers" / "resnet-layers.html").write_text(html)
    print("wrote explorers/resnet-layers.html", round(len(html) / 1e6, 2), "MB")
