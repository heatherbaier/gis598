"""Builds explorers/resnet-layers.html, the ResNet-18 layer explorer in 4.3.1.

It needs the output of train_ucmerced_resnet.py (a ResNet-18 fine-tuned on UC Merced, plus the 128 x 128 images and
the numbers of the held-out images). It runs the network on six held-out images, saves the output of each stage as an
8-bit gray sprite sheet, saves the kernel weights, and embeds everything in the template.

Run it from this folder after changing the template:

    python build_resnet_assets.py out_dir

It needs numpy, pillow, torch, and torchvision.
"""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torchvision.models as models
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WANT = ["airplane", "baseballdiamond", "denseresidential", "freeway", "golfcourse", "harbor"]
STAGES = ["conv1", "maxpool", "layer1", "layer2", "layer3", "layer4"]
COLS = {"conv1": 8, "maxpool": 8, "layer1": 8, "layer2": 16, "layer3": 16, "layer4": 32}
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
TOP_IN = 6     # input maps shown for each kernel in layer1 to layer4


def png(a):
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def stages(net, x):
    out = {}
    x = net.relu(net.bn1(net.conv1(x))); out["conv1"] = x
    x = net.maxpool(x); out["maxpool"] = x
    for name in ["layer1", "layer2", "layer3", "layer4"]:
        x = getattr(net, name)(x); out[name] = x
    return out


def sprite(maps, cols):
    """Tile the channels (strongest average activation first) into one gray image, scaled by the stage's 99.5th percentile."""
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
    return {"c": c, "h": h, "w": w, "cols": cols, "sprite": png(sheet), "avg": png(avg8), "order": order.tolist()}


def kernels(net):
    """conv1: all 64 kernels (3 bands x 7 x 7). layer1 to layer4: for each output channel of the last convolution in the
    stage, the TOP_IN input channels with the largest absolute weights and their 3 x 3 kernels."""
    k = {"conv1": [np.round(w, 3).reshape(-1).tolist() for w in net.conv1.weight.detach().numpy()]}
    for name in ["layer1", "layer2", "layer3", "layer4"]:
        w = getattr(net, name)[1].conv2.weight.detach().numpy()         # (out, in, 3, 3)
        entries = []
        for out in w:
            idx = np.argsort(-np.abs(out).sum(axis=(1, 2)))[:TOP_IN]
            entries.append({"in": idx.tolist(), "w": [np.round(out[i], 3).reshape(-1).tolist() for i in idx]})
        k[name] = entries
    return k


if __name__ == "__main__":
    out = Path(sys.argv[1])
    meta = json.load(open(out / "meta.json"))
    x_all, y_all = np.load(out / "images128.npy"), np.load(out / "labels.npy")
    names = meta["names"]
    net = models.resnet18(weights=None)
    net.fc = nn.Linear(512, 21)
    net.load_state_dict(torch.load(out / "resnet18_ucmerced.pt"))
    net.eval()
    images = []
    for want in WANT:
        c = names.index(want)
        for i in meta["held_out"]:
            if y_all[i] != c:
                continue
            x = (torch.from_numpy(x_all[i]).permute(2, 0, 1)[None].float() / 255 - MEAN) / STD
            with torch.no_grad():
                st = stages(net, x)
                p = net(x)[0].softmax(0)
            if int(p.argmax()) != c or float(p.max()) < 0.9:
                continue
            top = p.topk(5)
            images.append({"name": want, "input": png(x_all[i]), "top5": [[names[j], round(float(v), 4)] for v, j in zip(top.values, top.indices)],
                           "stages": {s: sprite(st[s][0].numpy(), COLS[s]) for s in STAGES}})
            print(want, images[-1]["top5"][:2])
            break
    data = {"images": images, "kernels": kernels(net), "accuracy": meta["accuracy"]}
    html = (HERE / "templates" / "resnet-layers.html").read_text()
    html = html.replace("/*__BASE_CSS__*/", (HERE / "templates" / "_base.css").read_text())
    html = html.replace("/*__BRIDGE__*/", (HERE / "templates" / "_bridge.js").read_text())
    html = html.replace("/*__DATA__*/{}", json.dumps(data))
    (ROOT / "explorers" / "resnet-layers.html").write_text(html)
    print("wrote explorers/resnet-layers.html", round(len(html) / 1e6, 2), "MB")
