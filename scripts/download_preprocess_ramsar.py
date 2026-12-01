import os
import urllib.request
import zipfile
import geopandas as gpd

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
RAMSAR_RAW_DIR = os.path.join(RAW_DIR, "ramsar")

os.makedirs(RAMSAR_RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

URL = "https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/water/wetlands/Bharatmaps_Parivesh_Ramsar_Wetlands.shp.zip"
ZIP_PATH = os.path.join(RAMSAR_RAW_DIR, "ramsar_wetlands.zip")

def download_and_preprocess_ramsar():
    # 1. Download Ramsar Wetlands ZIP
    print(f"Downloading Ramsar wetlands from {URL}...")
    try:
        req = urllib.request.Request(
            URL, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req) as response, open(ZIP_PATH, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print("Download complete.")
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        return

    # 2. Extract ZIP
    print("Extracting ZIP archive...")
    try:
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(RAMSAR_RAW_DIR)
        print("Extraction complete.")
    except Exception as e:
        print(f"Error unzipping file: {e}")
        return
        
    # 3. Read shapefile and process
    print("Reading extracted shapefile...")
    # Find the shapefile path in the extracted folder
    shp_file = None
    for root, dirs, files in os.walk(RAMSAR_RAW_DIR):
        for f in files:
            if f.endswith(".shp"):
                shp_file = os.path.join(root, f)
                break
    
    if not shp_file:
        print("Error: No shapefile (.shp) found in the extracted files.")
        return
        
    print(f"Found shapefile: {shp_file}")
    
    # Load India boundary
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary shapefile not found at {boundary_path}")
        return
        
    print("Loading projected India boundary...")
    india = gpd.read_file(boundary_path)
    
    # Load Ramsar shapefile
    ramsar = gpd.read_file(shp_file)
    print(f"Loaded Ramsar shapefile with CRS: {ramsar.crs}")
    
    if ramsar.crs is None:
        ramsar.set_crs("EPSG:4326", inplace=True)
        print("CRS was None, assumed EPSG:4326.")
        
    # Reproject to EPSG:7755
    print("Reprojecting Ramsar wetlands to EPSG:7755...")
    ramsar_proj = ramsar.to_crs("EPSG:7755")
    
    # Clip to India boundary
    print("Clipping wetlands to India's national boundary...")
    ramsar_clipped = gpd.clip(ramsar_proj, india)
    
    # Save output shapefile
    out_path = os.path.join(PROCESSED_DIR, "india_ramsar_wetlands.shp")
    print(f"Saving preprocessed Ramsar wetlands to: {out_path}...")
    ramsar_clipped.to_file(out_path)
    
    # Clean up zip file
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
        
    print("--- Ramsar Wetlands Preprocessing Complete! ---")

if __name__ == "__main__":
    download_and_preprocess_ramsar()
