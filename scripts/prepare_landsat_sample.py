"""Writes data/landsat8_foz_do_iguacu.tif, a three-band crop of a Landsat 8 scene, for chapter 2.3.

    python prepare_landsat_sample.py band_folder ../data/landsat8_foz_do_iguacu.tif

The scene is Landsat 8 path 224, row 78, acquired on 2020-05-18, over the Itaipu reservoir and the
cities of Foz do Iguacu (Brazil) and Ciudad del Este (Paraguay). Landsat data from the U.S. Geological
Survey are in the public domain. The three single-band files (B2, B3 and B4, 30 meter pixels) were
taken from the sample data that ship with the GeoWombat package (MIT license).

The crop keeps the original pixel size. The sample files label the scene as UTM zone 21 north
(EPSG:32621), with negative northings, even though the scene lies south of the equator. The correct label
is UTM zone 21 south (EPSG:32721). The two differ only by a false northing of 10,000,000 meters, so the
script moves the northings up by that amount and relabels the file. No pixel is resampled.
The bands are saved as blue, green and red, in that order, with 0 as the no-data value.
"""
import sys
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from rasterio.windows import Window

folder, out = sys.argv[1], sys.argv[2]
prefix = "LC08_L1TP_224078_20200518_20200518_01_RT_"
window = Window(col_off=450, row_off=950, width=800, height=900)

bands, profile = [], None
for b in ("B2", "B3", "B4"):
    with rasterio.open(f"{folder}/{prefix}{b}.TIF") as src:
        bands.append(src.read(1, window=window))
        profile = src.profile
        transform = src.window_transform(window) * Affine.translation(0, 0)
transform = Affine(transform.a, transform.b, transform.c, transform.d, transform.e, transform.f + 10_000_000)
profile.update(count=3, width=window.width, height=window.height, transform=transform, crs=CRS.from_epsg(32721),
               nodata=0, compress="lzw", predictor=2, dtype="uint16")
with rasterio.open(out, "w", **profile) as dst:
    dst.write(np.stack(bands))
    for i, name in enumerate(("blue", "green", "red"), start=1):
        dst.set_band_description(i, name)
    dst.update_tags(SOURCE="Landsat 8 OLI, scene LC08_L1TP_224078_20200518_01_RT", ACQUIRED="2020-05-18")
print("wrote", out)
