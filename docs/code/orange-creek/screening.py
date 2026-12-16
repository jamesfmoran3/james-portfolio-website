"""Orange Creek wetland screening, reconstructed from the documented workflow.

Install numpy scipy rasterio. Run with Python 3.10+:
python screening.py scores very_high.tif nwi.tif results

scores/ holds the five scored GeoTIFFs listed below (values 1–5).
Supply the original Very High classification as a binary mask (1 = selected).
For nwi.tif use 1 where the cell center is in NWI wetlands or waters, 0 outside.
All seven inputs must share the same 30 m NAD83 / UTM 17N grid, clipped to the
watershed. Use NoData for excluded cells. Output polygons are in EPSG:26917.
"""
import argparse
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import shapes
from scipy import ndimage

WEIGHTS = {
    "score_hydric_fixed": 35,
    "score_wetland_distance_fixed": 25,
    "score_stream_distance": 15,
    "score_slope_fixed": 15,
    "score_landcover": 10,
}
ACRE_M2 = 4046.8564224


def run(scores, very_high, nwi, output):
    with rasterio.open(scores / "score_hydric_fixed.tif") as src:
        grid, crs, size = src.transform, src.crs, src.shape
    if crs != rasterio.crs.CRS.from_epsg(26917) or not np.allclose(
        [grid.a, grid.b, grid.d, grid.e], [30, 0, 0, -30]
    ):
        raise ValueError("Expected a north-up 30 m grid in EPSG:26917")

    def read(path, valid):
        with rasterio.open(path) as src:
            if src.shape != size or src.crs != crs or not grid.almost_equals(src.transform):
                raise ValueError(f"Grid mismatch in {path}")
            a = src.read(1, masked=True).astype(float).filled(np.nan)
        if not np.all(np.isnan(a) | np.isin(a, valid)):
            raise ValueError(f"Unexpected values in {path}")
        return a

    raw = sum(read(scores / f"{name}.tif", range(1, 6)) * weight
              for name, weight in WEIGHTS.items()) / 100
    selected = (np.isfinite(raw) & (read(very_high, [0, 1]) == 1)
                & (read(nwi, [0, 1]) == 0))
    groups, count = ndimage.label(selected, structure=ndimage.generate_binary_structure(2, 1))
    cells = np.bincount(groups.ravel(), minlength=count + 1)
    acres = cells * abs(grid.a * grid.e) / ACRE_M2
    totals = np.bincount(groups[selected], weights=raw[selected], minlength=count + 1)
    ids = [i for i in range(1, count + 1) if acres[i] >= 5]
    ids.sort(key=lambda i: (-cells[i], -totals[i] / cells[i], i))
    ranks = np.zeros(count + 1, dtype="int32")
    ranks[ids] = np.arange(1, len(ids) + 1)
    zones = ranks[groups]

    output.mkdir(parents=True, exist_ok=True)
    for path, data, nodata in [("suitability.tif", raw.astype("float32"), np.nan),
                               ("priority_rank.tif", zones, 0)]:
        with rasterio.open(output / path, "w", driver="GTiff", height=size[0],
                           width=size[1], count=1, dtype=data.dtype, crs=crs,
                           transform=grid, nodata=nodata, compress="deflate") as dst:
            dst.write(data, 1)

    import json
    # Esri JSON preserves projected coordinates for import with JSON To Features.
    features = []
    for shape, value in shapes(zones, mask=zones > 0, transform=grid, connectivity=4):
        rank = int(value)
        i = ids[rank - 1]
        rings = shape["coordinates"]
        for j, ring in enumerate(rings):
            signed = sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(ring, ring[1:]))
            if (signed > 0) == (j == 0):
                ring.reverse()
        features.append({"geometry": {"rings": rings}, "attributes": {
            "RankID": rank, "Acres": float(acres[i]), "MeanScore": float(totals[i]/cells[i])}})
    features.sort(key=lambda f: f["attributes"]["RankID"])
    layer = {"geometryType": "esriGeometryPolygon", "spatialReference": {"wkid": 26917},
             "fields": [{"name": key, "alias": key, "type": "esriFieldType" + kind}
                        for key, kind in [("RankID", "Integer"), ("Acres", "Double"),
                                          ("MeanScore", "Double")]], "features": features}
    (output / "priority_zones.json").write_text(json.dumps(layer), encoding="utf-8")
    print(f"{len(ids)} zones covering {acres[ids].sum():,.1f} acres")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for arg in ["scores", "very_high", "nwi", "output"]:
        parser.add_argument(arg, type=Path)
    run(**vars(parser.parse_args()))
