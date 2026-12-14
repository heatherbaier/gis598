"""Builds explorers/conv-filters.html, the convolution explorer in chapter 4.3.

It cuts two small crops from the Landsat 8 scene in data/, stretches them to 8-bit color, embeds them in
the template as PNG data URLs, and fills in the shared CSS and the page bridge.

Run it from this folder after changing the template or the crops:

    python build_conv_assets.py

It needs numpy, rasterio, and pillow.
"""
import base64
import io
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import transform

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SIZE = 72   # pixels on a side; the explorer draws each pixel as a block

src = rasterio.open(ROOT / "data" / "landsat8_foz_do_iguacu.tif")
raw = src.read().astype("float32")
refl = raw * 0.00002 - 0.1
# Stretch each band between its 2nd and 98th percentile of the whole scene, then order as red, green, blue.
rgb = np.stack([refl[2], refl[1], refl[0]], axis=-1)
lo, hi = np.percentile(rgb, 2), np.percentile(rgb, 98)
rgb8 = (np.clip((rgb - lo) / (hi - lo), 0, 1) * 255).round().astype("uint8")


def crop(lon, lat, dx=0, dy=0):
    x, y = transform("EPSG:4326", src.crs, [lon], [lat])
    r, c = src.index(x[0], y[0])
    r0 = int(np.clip(r - SIZE // 2 + dy, 0, src.height - SIZE))
    c0 = int(np.clip(c - SIZE // 2 + dx, 0, src.width - SIZE))
    return rgb8[r0:r0 + SIZE, c0:c0 + SIZE], (r0, c0)


crops = {
    "City and river": crop(-54.598, -25.512),
    "Farm fields": (rgb8[505:505 + SIZE, 650:650 + SIZE], (505, 650)),
}


def data_url(a):
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


if __name__ == "__main__":
    import json
    images = [{"name": k, "size": SIZE, "src": data_url(v[0])} for k, v in crops.items()]
    html = (HERE / "templates" / "conv-filters.html").read_text()
    html = html.replace("/*__BASE_CSS__*/", (HERE / "templates" / "_base.css").read_text())
    html = html.replace("/*__BRIDGE__*/", (HERE / "templates" / "_bridge.js").read_text())
    html = html.replace("/*__IMAGES__*/[]", json.dumps(images))
    (ROOT / "explorers" / "conv-filters.html").write_text(html)
    for k, v in crops.items():
        print(k, "window (row, col):", v[1])
