# Data

Files used by the chapters. The chapters read them from this folder, or from this repository on GitHub when a notebook is run somewhere else.

| File | What it is | Where it came from |
|----|----|----|
| `california_housing.csv` | 20,640 California block groups from the 1990 census, with the columns used in chapter 3.1 | A widely shared copy of the 1990 census block group file, rebuilt into the columns of scikit-learn's California housing data by `scripts/prepare_housing.py`. Original data from Pace and Barry (1997). The 207 missing bedroom counts are estimated. |
| `ca_counties.geojson` | The 58 California counties | U.S. Census Bureau cartographic boundary files, cut to California by `scripts/prepare_ca_counties.py`. Public domain. |
| `landsat8_foz_do_iguacu.tif` | A three-band (blue, green and red) crop of a Landsat 8 scene from 2020-05-18 over the Itaipu reservoir and the cities of Foz do Iguaçu and Ciudad del Este | Landsat 8 imagery from the U.S. Geological Survey, which is in the public domain. The bands were taken from the sample data that ship with the GeoWombat package (MIT license) and cropped by `scripts/prepare_landsat_sample.py`. The sample files label the scene as UTM zone 21 north, and the script corrects the label to UTM zone 21 south without resampling any pixel. |
