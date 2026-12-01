import os
import geopandas as gpd

# Define paths
RAW_DIR = os.path.join("data", "raw", "roads")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

def process_roads():
    raw_shp = os.path.join(RAW_DIR, "ne_10m_roads.shp")
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    out_shp = os.path.join(PROCESSED_DIR, "india_roads_projected.shp")
    
    if not os.path.exists(raw_shp):
        print(f"Error: Raw roads shapefile not found at {raw_shp}")
        return
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary not found at {boundary_path}")
        return
        
    print("Loading projected India boundary shapefile...")
    india = gpd.read_file(boundary_path)
    
    print("Loading global roads shapefile (this may take a few seconds)...")
    roads = gpd.read_file(raw_shp)
    print(f"Loaded {len(roads)} global road segments.")
    
    # Project roads to EPSG:7755
    print("Projecting roads to EPSG:7755...")
    roads_proj = roads.to_crs("EPSG:7755")
    
    # Clip roads using India's boundary
    print("Clipping roads to India's borders...")
    india_roads = gpd.clip(roads_proj, india)
    print(f"Clipped to {len(india_roads)} India road segments.")
    
    # Save the output shapefile
    print(f"Saving preprocessed roads to: {out_shp}...")
    india_roads.to_file(out_shp)
    print("--- Road Network Preprocessing Complete! ---")

if __name__ == "__main__":
    process_roads()
