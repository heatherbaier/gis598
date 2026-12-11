"""Writes data/ca_counties.geojson, the 58 California counties, from a file of US county
boundaries (the Census Bureau cartographic boundary files, as repackaged in
https://github.com/plotly/datasets/blob/master/geojson-counties-fips.json).

    python prepare_ca_counties.py geojson-counties-fips.json ../data/ca_counties.geojson

Coordinates are rounded to four decimals (about 10 meters) to keep the file small.
CENSUSAREA is the land area of the county in square miles.
"""
import json
import sys

def round_coords(c):
    return [round(c[0], 4), round(c[1], 4)] if isinstance(c[0], (int, float)) else [round_coords(x) for x in c]

src = json.load(open(sys.argv[1]))
keep = [f for f in src["features"] if f["properties"]["STATE"] == "06"]
for f in keep:
    f["geometry"]["coordinates"] = round_coords(f["geometry"]["coordinates"])
keep.sort(key=lambda f: f["properties"]["NAME"])
json.dump({"type": "FeatureCollection", "features": keep}, open(sys.argv[2], "w"), separators=(",", ":"))
print(len(keep), "counties")
