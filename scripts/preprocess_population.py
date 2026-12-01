import os
import geopandas as gpd
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.mask import mask

# Define paths
RAW_DIR = os.path.join("data", "raw", "population")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

def process_population():
    raw_tif = os.path.join(RAW_DIR, "ind_pd_2020_1km.tif")
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    out_tif = os.path.join(PROCESSED_DIR, "india_population_projected.tif")
    
    if not os.path.exists(raw_tif):
        print(f"Error: Raw population raster not found at {raw_tif}")
        return
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary not found at {boundary_path}")
        return
        
    print("Loading projected India boundary shapefile for masking...")
    india = gpd.read_file(boundary_path)
    india_geom = [india.geometry.unary_union]
    
    # Target CRS
    dst_crs = 'EPSG:7755'
    
    print("Reprojecting population raster from EPSG:4326 to EPSG:7755...")
    with rasterio.open(raw_tif) as src:
        # Calculate transform and dimensions for the reprojected raster
        transform, width, height = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds
        )
        
        # Setup metadata for the temporary reprojected file
        kwargs = src.meta.copy()
        kwargs.update({
            'crs': dst_crs,
            'transform': transform,
            'width': width,
            'height': height
        })
        
        temp_tif = out_tif + ".tmp.tif"
        with rasterio.open(temp_tif, 'w', **kwargs) as dst:
            reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=dst_crs,
                resampling=Resampling.bilinear
            )
            
    print("Clipping (masking) reprojected population raster to India's exact borders...")
    # Open the temporary reprojected raster and apply the vector boundary mask
    with rasterio.open(temp_tif) as src_temp:
        out_image, out_transform = mask(src_temp, india_geom, crop=True)
        out_meta = src_temp.meta.copy()
        
        # Update metadata for the final clipped raster
        out_meta.update({
            "driver": "GTiff",
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform,
            "nodata": src_temp.nodata if src_temp.nodata is not None else -9999
        })
        
        # Write the final masked raster
        with rasterio.open(out_tif, "w", **out_meta) as dest:
            dest.write(out_image)
            
    # Clean up temporary file
    os.remove(temp_tif)
    print("--- Population Density Preprocessing Complete! ---")
    print(f"Final GeoTIFF saved at: {out_tif}")

if __name__ == "__main__":
    process_population()
