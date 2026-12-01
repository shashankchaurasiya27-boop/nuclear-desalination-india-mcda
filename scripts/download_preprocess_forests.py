import os
import urllib.request
import sys
import subprocess

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
FOREST_RAW_DIR = os.path.join(RAW_DIR, "forests")

os.makedirs(FOREST_RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

URL = "https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/environment/forests/SOI_Forests.parquet"
PARQUET_PATH = os.path.join(FOREST_RAW_DIR, "SOI_Forests.parquet")

def download_and_preprocess_forests():
    # 1. Download Forest Parquet
    print(f"Downloading Forest boundaries from {URL}...")
    try:
        req = urllib.request.Request(
            URL, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req) as response, open(PARQUET_PATH, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print("Download complete.")
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        return

    # 2. Check for geopandas and pyarrow
    try:
        import geopandas as gpd
    except ImportError:
        print("Error: geopandas is not installed.")
        return

    try:
        import pyarrow
    except ImportError:
        print("pyarrow not found. Installing pyarrow inline...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyarrow"])
            import pyarrow
            print("Successfully installed pyarrow.")
        except Exception as e:
            print(f"Error installing pyarrow: {e}")
            return
            
    # 3. Read and process
    print("Reading downloaded Parquet...")
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary shapefile not found at {boundary_path}")
        return
        
    print("Loading projected India boundary...")
    india = gpd.read_file(boundary_path)
    
    # Load Parquet
    forests = gpd.read_parquet(PARQUET_PATH)
    print(f"Loaded Forests with CRS: {forests.crs}")
    
    if forests.crs is None:
        forests.set_crs("EPSG:4326", inplace=True)
        print("CRS was None, assumed EPSG:4326.")
        
    # Reproject to EPSG:7755
    print("Reprojecting Forests to EPSG:7755...")
    forests_proj = forests.to_crs("EPSG:7755")
    
    # Clean invalid geometries to prevent TopologyException during clipping
    print("Cleaning invalid geometries using make_valid...")
    forests_proj['geometry'] = forests_proj.geometry.make_valid()
    india['geometry'] = india.geometry.make_valid()
    
    # Clip to India boundary
    print("Clipping Forests to India's national boundary...")
    forests_clipped = gpd.clip(forests_proj, india)
    
    # Filter out non-polygon geometries (LineStrings, Points) resulting from clipping boundary effects
    print("Filtering out non-polygon clipping artifacts...")
    forests_clipped = forests_clipped[forests_clipped.geometry.type.isin(['Polygon', 'MultiPolygon'])]
    
    # Save output shapefile
    out_path = os.path.join(PROCESSED_DIR, "india_forests.shp")
    print(f"Saving preprocessed Forests to: {out_path}...")
    forests_clipped.to_file(out_path)
    
    print("--- Forests Preprocessing Complete! ---")

if __name__ == "__main__":
    download_and_preprocess_forests()
