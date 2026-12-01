import os
import rasterio

PROCESSED_DIR = os.path.join("data", "processed")

rasters = [
    "india_dem.tif",
    "india_slope.tif",
    "india_population_projected.tif",
    "india_coastline_distance.tif",
    "india_ports_distance.tif",
    "india_roads_distance.tif",
    "india_nuclear_distance.tif"
]

print("=== Raster Shapes Check ===")
for r in rasters:
    path = os.path.join(PROCESSED_DIR, r)
    if os.path.exists(path):
        with rasterio.open(path) as src:
            print(f"File: {r}")
            print(f"  Shape: {src.shape}")
            print(f"  CRS: {src.crs}")
            print(f"  Bounds: {src.bounds}")
            print(f"  Transform: {src.transform}")
    else:
        print(f"File: {r} (MISSING)")
