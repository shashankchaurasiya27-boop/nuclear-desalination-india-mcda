import os
import geopandas as gpd

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

def process_aqueduct():
    gpkg_path = os.path.join(
        RAW_DIR, 
        "aqueduct", 
        "Y2019M07D12_Aqueduct30_V01", 
        "baseline", 
        "annual", 
        "y2019m07d11_aqueduct30_annual_v01.gpkg"
    )
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    
    if not os.path.exists(gpkg_path):
        print(f"Error: Raw Aqueduct file not found at {gpkg_path}")
        return
    if not os.path.exists(boundary_path):
        print(f"Error: Projected India boundary not found at {boundary_path}")
        return
        
    print("Loading projected India boundary...")
    india = gpd.read_file(boundary_path)
    
    # Bounding box of India in EPSG:4326 (lat/lon) to optimize the GeoPackage loading
    # Lon: 68.0 to 98.0, Lat: 6.0 to 36.0
    bbox = (68.0, 6.0, 98.0, 36.0)
    
    print("Loading Aqueduct GeoPackage basins intersecting India's bounding box...")
    try:
        # Load the data, filtering by bounding box to speed up the read and save memory
        basins = gpd.read_file(gpkg_path, bbox=bbox)
        print(f"Successfully loaded {len(basins)} basins.")
    except Exception as e:
        print(f"Error loading GeoPackage: {e}")
        return
        
    # Project basins to match India border CRS (EPSG:7755)
    print("Projecting basins to EPSG:7755...")
    basins_proj = basins.to_crs("EPSG:7755")
    
    # Clip basins to India's exact boundary
    print("Clipping water risk basins to India's border...")
    india_water_stress = gpd.clip(basins_proj, india)
    
    # Keep only the columns we need for MCDA:
    # bws_raw: Baseline Water Stress raw value
    # bws_score: Baseline Water Stress score (0 to 5)
    # gtd_raw: Groundwater Table Decline raw value
    # gtd_score: Groundwater Table Decline score (0 to 5)
    columns_to_keep = [
        "string_id", "name_0", "name_1", 
        "bws_raw", "bws_score", 
        "gtd_raw", "gtd_score", 
        "geometry"
    ]
    # Check which columns exist (in case naming conventions vary slightly)
    available_columns = [col for col in columns_to_keep if col in india_water_stress.columns]
    india_water_stress = india_water_stress[available_columns]
    
    # Save the output shapefile
    out_path = os.path.join(PROCESSED_DIR, "india_water_stress_projected.shp")
    print(f"Saving preprocessed dataset to: {out_path}...")
    india_water_stress.to_file(out_path)
    print("--- Water Stress & Groundwater Depletion Preprocessing Complete! ---")

if __name__ == "__main__":
    process_aqueduct()
