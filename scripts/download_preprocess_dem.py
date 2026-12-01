import os
import urllib.request
import zipfile
import numpy as np
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.mask import mask
import geopandas as gpd

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
ELEV_RAW_DIR = os.path.join(RAW_DIR, "elevation")

os.makedirs(ELEV_RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

URL = "https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_30s_elev.zip"
ZIP_PATH = os.path.join(ELEV_RAW_DIR, "wc2.1_30s_elev.zip")
GLOBAL_TIF_PATH = os.path.join(ELEV_RAW_DIR, "wc2.1_30s_elev.tif")

def download_and_preprocess_dem():
    # 1. Download WorldClim Elevation ZIP
    if not os.path.exists(GLOBAL_TIF_PATH):
        print(f"Downloading WorldClim elevation raster from {URL}...")
        try:
            req = urllib.request.Request(
                URL, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
            )
            with urllib.request.urlopen(req) as response, open(ZIP_PATH, 'wb') as out_file:
                # Use chunked download because the file is 323 MB
                block_size = 1024 * 1024  # 1 MB
                while True:
                    buffer = response.read(block_size)
                    if not buffer:
                        break
                    out_file.write(buffer)
            print("Download complete.")
        except Exception as e:
            print(f"Error downloading dataset: {e}")
            return

        # 2. Extract ZIP
        print("Extracting ZIP archive...")
        try:
            with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
                zip_ref.extractall(ELEV_RAW_DIR)
            print("Extraction complete.")
            # Clean up zip
            os.remove(ZIP_PATH)
        except Exception as e:
            print(f"Error unzipping file: {e}")
            return
    else:
        print("Global elevation GeoTIFF already exists, skipping download.")

    # 3. Load India Boundary
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary shapefile not found at {boundary_path}")
        return
        
    print("Loading projected India boundary...")
    india_gdf = gpd.read_file(boundary_path)
    india_geom = [geom for geom in india_gdf.geometry]

    # 4. Reproject and Clip the DEM
    dst_crs = "EPSG:7755"
    out_dem_path = os.path.join(PROCESSED_DIR, "india_dem.tif")
    
    print("Clipping global DEM in EPSG:4326 to India boundary...")
    # Reproject India boundary to WGS84 for clipping the global raster
    india_wgs84 = india_gdf.to_crs("EPSG:4326")
    india_geom_wgs84 = [geom for geom in india_wgs84.geometry]
    
    temp_wgs84_path = os.path.join(ELEV_RAW_DIR, "india_dem_wgs84.tif")
    
    with rasterio.open(GLOBAL_TIF_PATH) as src:
        out_image, out_transform = mask(src, india_geom_wgs84, crop=True, nodata=-9999)
        out_meta = src.meta.copy()
        
        out_meta.update({
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform,
            "nodata": -9999
        })
        
        with rasterio.open(temp_wgs84_path, "w", **out_meta) as dest:
            dest.write(out_image)
            
    print("Reprojecting clipped India DEM to EPSG:7755 (1km resolution)...")
    with rasterio.open(temp_wgs84_path) as src:
        # Determine transform for EPSG:7755 using only India's bounds!
        transform, width, height = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds, resolution=(1000, 1000)  # 1km resolution
        )
        
        kwargs = src.meta.copy()
        kwargs.update({
            'crs': dst_crs,
            'transform': transform,
            'width': width,
            'height': height,
            'nodata': -9999
        })
        
        with rasterio.open(out_dem_path, 'w', **kwargs) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=dst_crs,
                    resampling=Resampling.bilinear
                )
                
    # Clean up temp file
    if os.path.exists(temp_wgs84_path):
        os.remove(temp_wgs84_path)
        
    print(f"Projected and clipped India DEM saved to: {out_dem_path}")

    # 5. Calculate Slope from India DEM
    print("Calculating slope from India DEM...")
    out_slope_path = os.path.join(PROCESSED_DIR, "india_slope.tif")
    
    with rasterio.open(out_dem_path) as dem_src:
        dem_data = dem_src.read(1).astype(np.float32)
        transform = dem_src.transform
        nodata = dem_src.nodata
        
        # Grid cell sizes in meters (EPSG:7755 has meters as units)
        dx_size = transform[0]
        dy_size = -transform[4]  # transform[4] is negative pixel height
        
        # Create mask for valid data (where elevation != nodata)
        valid_mask = (dem_data != nodata) & (dem_data > -500)  # Elevation should be above sea level or slightly below
        
        # Calculate gradients
        # Use numpy gradient with actual pixel dimensions in meters
        dy, dx = np.gradient(dem_data, dy_size, dx_size)
        
        # Calculate slope in radians: slope = arctan(sqrt(dz/dx^2 + dz/dy^2))
        slope_rad = np.arctan(np.sqrt(dx**2 + dy**2))
        slope_deg = np.rad2deg(slope_rad)
        
        # Re-apply nodata mask
        slope_deg = np.where(valid_mask, slope_deg, nodata)
        
        # Save Slope raster
        slope_meta = dem_src.meta.copy()
        slope_meta.update({
            "dtype": "float32",
            "nodata": nodata
        })
        
        with rasterio.open(out_slope_path, "w", **slope_meta) as dest:
            dest.write(slope_deg.astype(np.float32), 1)
            
    print(f"Calculated India slope raster saved to: {out_slope_path}")
    print("--- DEM & Slope Preprocessing Complete! ---")

if __name__ == "__main__":
    download_and_preprocess_dem()
