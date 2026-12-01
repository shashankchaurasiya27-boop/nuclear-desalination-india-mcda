import os
import urllib.request
import geopandas as gpd

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
WILDLIFE_RAW_DIR = os.path.join(RAW_DIR, "protected_areas")

os.makedirs(WILDLIFE_RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

URL = "https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/environment/forests/GatiShakti_Wildlife_Sanctuaries_and_National_Parks.geojson"
GEOJSON_PATH = os.path.join(WILDLIFE_RAW_DIR, "GatiShakti_Wildlife_Sanctuaries_and_National_Parks.geojson")

def download_and_preprocess_protected_areas():
    # 1. Download Protected Areas GeoJSON
    print(f"Downloading Protected Areas dataset from {URL}...")
    try:
        req = urllib.request.Request(
            URL, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req) as response, open(GEOJSON_PATH, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print("Download complete.")
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        return
        
    # 2. Read and process
    print("Reading downloaded GeoJSON...")
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary shapefile not found at {boundary_path}")
        return
        
    print("Loading projected India boundary...")
    india = gpd.read_file(boundary_path)
    
    # Load GeoJSON
    wildlife = gpd.read_file(GEOJSON_PATH)
    print(f"Loaded Protected Areas with CRS: {wildlife.crs}")
    
    if wildlife.crs is None:
        wildlife.set_crs("EPSG:4326", inplace=True)
        print("CRS was None, assumed EPSG:4326.")
        
    # Reproject to EPSG:7755
    print("Reprojecting Protected Areas to EPSG:7755...")
    wildlife_proj = wildlife.to_crs("EPSG:7755")
    
    # Clean invalid geometries to prevent TopologyException during clipping
    print("Cleaning invalid geometries using make_valid...")
    wildlife_proj['geometry'] = wildlife_proj.geometry.make_valid()
    india['geometry'] = india.geometry.make_valid()
    
    # Clip to India boundary
    print("Clipping Protected Areas to India's national boundary...")
    wildlife_clipped = gpd.clip(wildlife_proj, india)
    
    # Filter out non-polygon geometries (LineStrings, Points) resulting from clipping boundary effects
    print("Filtering out non-polygon clipping artifacts...")
    wildlife_clipped = wildlife_clipped[wildlife_clipped.geometry.type.isin(['Polygon', 'MultiPolygon'])]
    
    # Save output shapefile
    out_path = os.path.join(PROCESSED_DIR, "india_protected_areas.shp")
    print(f"Saving preprocessed Protected Areas to: {out_path}...")
    wildlife_clipped.to_file(out_path)
    
    print("--- Protected Areas Preprocessing Complete! ---")

if __name__ == "__main__":
    download_and_preprocess_protected_areas()
