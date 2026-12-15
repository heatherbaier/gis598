"""Builds explorers/vit-patches.html and explorers/vit-attention.html, the two vision transformer explorers in 4.4.1.

It reads three of the Arizona chips from data/az_blockgroups (see 4.2.1), converts the red, green and blue bands to
8-bit color, embeds them in the templates as PNG data URLs, and fills in the shared CSS and the page bridge.

Run it from this folder after changing a template or the chips:

    python build_vit_assets.py

It needs numpy, rasterio, and pillow.
"""
import base64
import io
import json
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHIPS = {
    "Sparse, desert edge": "040190019002",
    "Suburban": "040136170023",
    "Dense, urban": "040133198022",
}


def data_url(geoid):
    with rasterio.open(ROOT / "data" / "az_blockgroups" / "imagery" / "chips" / f"{geoid}.tif") as src:
        rgb = src.read([1, 2, 3]).astype("float32")
    a = (np.clip(rgb.transpose(1, 2, 0) / 3000, 0, 1) * 255).round().astype("uint8")
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


if __name__ == "__main__":
    images = [{"name": k, "size": 128, "src": data_url(v)} for k, v in CHIPS.items()]
    for name in ["vit-patches", "vit-attention"]:
        html = (HERE / "templates" / f"{name}.html").read_text()
        html = html.replace("/*__BASE_CSS__*/", (HERE / "templates" / "_base.css").read_text())
        html = html.replace("/*__BRIDGE__*/", (HERE / "templates" / "_bridge.js").read_text())
        html = html.replace("/*__IMAGES__*/[]", json.dumps(images))
        (ROOT / "explorers" / f"{name}.html").write_text(html)
        print("wrote", name)
