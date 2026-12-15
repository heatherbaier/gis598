# la_trees

Small files for the labs in chapters 4.2.2 and 4.2.3, cut from a public data set.

**Source.** Yoo, Qi, Ashe-McNally, MacDonald and Wilson (2025), tree canopy data for Boyle Heights and City Terrace, Los Angeles.
Zenodo, doi 10.5281/zenodo.17459767, released under CC BY 4.0. The files here are derived from it, and the changes are listed below.

| File | What it is |
|---|---|
| `BH_practice.tif`, `CT_practice.tif` | 1,920 by 1,920 pixel crops (1,152 m square) of the 2022 NAIP color-infrared images, bands near-infrared, red, green |
| `canopy_practice.shp` | The authors' tree polygons inside the two crops, flattened to 2D and simplified to 5 cm (total area changes by 0.2 percent) |
| `samplegrid.shp` | The authors' sampling grids for both neighborhoods. `Selection` = 1 marks the cells that were labeled |
| `block_groups.geojson` | The 87 Los Angeles County block groups with at least 5 labeled hectares, with 2022 ACS median household income and population |
| `bg_trees.csv` | For each block group, the labeled area, the number of polygons, the canopy area and the area of the polygons' bounding boxes, made from the full polygon files |
| `lst_summer2022.tif` | Median Landsat 8 and 9 land surface temperature, in degrees C, from the scenes in `lst_scenes.txt` (2022-06-15 to 2022-09-03), 30 m, EPSG:32611 |

The code that made each file is in the chapters, in cells that are not run when the book is built.
