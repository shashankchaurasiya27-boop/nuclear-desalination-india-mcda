import os
import sys
import subprocess
import numpy as np
import rasterio
from rasterio.features import rasterize
import geopandas as gpd

# Define paths
PROCESSED_DIR = os.path.join("data", "processed")

# Ensure scipy is installed for fast Euclidean Distance Transform
try:
    from scipy.ndimage import distance_transform_edt
except ImportError:
    print("scipy not found. Installing scipy inline...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "scipy"])
        from scipy.ndimage import distance_transform_edt
        print("Successfully installed scipy.")
    except Exception as e:
        print(f"Error installing scipy: {e}")
        sys.exit(1)

def generate_distance_raster(vector_gdf, template_src, out_path):
    print(f"Generating distance raster for {os.path.basename(out_path)}...")
    
    # Get metadata from template
    transform = template_src.transform
    width = template_src.width
    height = template_src.height
    nodata = template_src.nodata
    
    # Rasterize vector geometries: set cells containing features to 0, others to 1
    # We want to find distance from 1s to nearest 0
    shapes = [(geom, 0) for geom in vector_gdf.geometry if geom is not None]
    
    if not shapes:
        print("Warning: No valid geometries to rasterize.")
        return
        
    grid = rasterize(
        shapes=shapes,
        out_shape=(height, width),
        transform=transform,
        fill=1,
        all_touched=True,
        dtype=np.uint8
    )
    
    # Calculate Euclidean distance in terms of pixel cells
    # distance_transform_edt calculates distance to nearest 0-valued pixel
    pixel_distances = distance_transform_edt(grid)
    
    # Convert pixel distance to meters
    # In EPSG:7755, each pixel is 1000m x 1000m
    resolution_m = abs(transform[0])  # 1000m
    meter_distances = pixel_distances * resolution_m
    
    # Re-apply India boundary mask (where template has valid elevation data)
    template_data = template_src.read(1)
    meter_distances = np.where(template_data != nodata, meter_distances, nodata)
    
    # Save distance raster
    meta = template_src.meta.copy()
    meta.update({
        "dtype": "float32",
        "nodata": nodata
    })
    
    with rasterio.open(out_path, "w", **meta) as dest:
        dest.write(meter_distances.astype(np.float32), 1)
        
    print(f"Saved distance raster to: {out_path}")

def main():
    template_path = os.path.join(PROCESSED_DIR, "india_dem.tif")
    if not os.path.exists(template_path):
        print(f"Error: Template DEM not found at {template_path}")
        return
        
    # Open template raster
    with rasterio.open(template_path) as template_src:
        # 1. Distance to Coastline
        coast_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
        if os.path.exists(coast_path):
            coast = gpd.read_file(coast_path)
            generate_distance_raster(
                coast, template_src, 
                os.path.join(PROCESSED_DIR, "india_coastline_distance.tif")
            )
        else:
            print("Coastline shapefile not found.")
            
        # 2. Distance to Ports
        ports_path = os.path.join(PROCESSED_DIR, "india_ports.shp")
        if os.path.exists(ports_path):
            ports = gpd.read_file(ports_path)
            generate_distance_raster(
                ports, template_src, 
                os.path.join(PROCESSED_DIR, "india_ports_distance.tif")
            )
        else:
            print("Ports shapefile not found.")
            
        # 3. Distance to Roads
        roads_path = os.path.join(PROCESSED_DIR, "india_roads_projected.shp")
        if os.path.exists(roads_path):
            roads = gpd.read_file(roads_path)
            generate_distance_raster(
                roads, template_src, 
                os.path.join(PROCESSED_DIR, "india_roads_distance.tif")
            )
        else:
            print("Roads shapefile not found.")
            
        # 4. Distance to Nuclear Power Plants (Active & Proposed Coastal)
        plants_path = os.path.join(PROCESSED_DIR, "nuclear_plants_projected.shp")
        proposed_path = os.path.join(PROCESSED_DIR, "proposed_coastal_nuclear_plants_projected.shp")
        
        nuclear_geoms = []
        if os.path.exists(plants_path):
            active = gpd.read_file(plants_path)
            nuclear_geoms.extend(active.geometry.tolist())
        if os.path.exists(proposed_path):
            proposed = gpd.read_file(proposed_path)
            nuclear_geoms.extend(proposed.geometry.tolist())
            
        if nuclear_geoms:
            nuclear_gdf = gpd.GeoDataFrame(geometry=nuclear_geoms, crs="EPSG:7755")
            generate_distance_raster(
                nuclear_gdf, template_src, 
                os.path.join(PROCESSED_DIR, "india_nuclear_distance.tif")
            )
        else:
            print("No nuclear plants datasets found.")
            
    print("\n--- Distance Grids Calculation Complete! ---")

if __name__ == "__main__":
    main()
