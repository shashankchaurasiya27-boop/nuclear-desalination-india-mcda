import os
import pandas as pd

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

def preprocess():
    try:
        import geopandas as gpd
        from shapely.geometry import Point
    except ImportError:
        print("ERROR: geopandas or shapely is not installed yet.")
        print("Please wait for the background pip installation to finish and try again.")
        return

    print("--- Starting Spatial Preprocessing ---")

    # 1. Load India boundary and project it
    print("\nLoading and projecting India Boundary...")
    boundary_path = os.path.join(RAW_DIR, "geoBoundaries-IND-ADM0-all", "geoBoundaries-IND-ADM0.shp")
    if not os.path.exists(boundary_path):
        print(f"Error: Boundary file not found at {boundary_path}")
        return
        
    india_boundary = gpd.read_file(boundary_path)
    # Project to EPSG:7755 (WGS 84 / India Zone 1b) for accurate meter-based spatial analysis
    india_boundary_proj = india_boundary.to_crs("EPSG:7755")
    
    # Save projected boundary
    india_boundary_proj_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    india_boundary_proj.to_file(india_boundary_proj_path)
    print(f"Saved projected boundary to: {india_boundary_proj_path}")

    # 2. Process Nuclear Plants CSV into projected Shapefile
    print("\nProcessing Nuclear Power Plants...")
    csv_path = os.path.join(RAW_DIR, "nuclear_plants.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        gdf_plants = gpd.GeoDataFrame(
            df, 
            geometry=gpd.points_from_xy(df.Longitude, df.Latitude),
            crs="EPSG:4326"
        )
        gdf_plants_proj = gdf_plants.to_crs("EPSG:7755")
        plants_path = os.path.join(PROCESSED_DIR, "nuclear_plants_projected.shp")
        gdf_plants_proj.to_file(plants_path)
        print(f"Saved projected nuclear plants to: {plants_path}")
    else:
        print("Nuclear plants CSV not found.")

    # 3. Clip Global Coastline to India
    print("\nClipping Coastline...")
    coastline_path = os.path.join(RAW_DIR, "coastline", "ne_10m_coastline.shp")
    if os.path.exists(coastline_path):
        coastline = gpd.read_file(coastline_path)
        coastline_proj = coastline.to_crs("EPSG:7755")
        
        # Buffer India by 10km (10000m) to make sure we clip the coastline without edge artifacts
        india_buffered = india_boundary_proj.geometry.buffer(10000)
        india_coastline = gpd.clip(coastline_proj, india_buffered)
        
        coast_out_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
        india_coastline.to_file(coast_out_path)
        print(f"Saved clipped coastline to: {coast_out_path}")
    else:
        print("Coastline shapefile not found.")

    # 4. Clip Global Rivers
    print("\nClipping Rivers...")
    rivers_path = os.path.join(RAW_DIR, "rivers", "ne_10m_rivers_lake_centerlines.shp")
    if os.path.exists(rivers_path):
        rivers = gpd.read_file(rivers_path)
        rivers_proj = rivers.to_crs("EPSG:7755")
        india_rivers = gpd.clip(rivers_proj, india_boundary_proj)
        
        rivers_out_path = os.path.join(PROCESSED_DIR, "india_rivers.shp")
        india_rivers.to_file(rivers_out_path)
        print(f"Saved clipped rivers to: {rivers_out_path}")
    else:
        print("Rivers shapefile not found.")

    # 5. Clip Global Lakes
    print("\nClipping Lakes...")
    lakes_path = os.path.join(RAW_DIR, "lakes", "ne_10m_lakes.shp")
    if os.path.exists(lakes_path):
        lakes = gpd.read_file(lakes_path)
        lakes_proj = lakes.to_crs("EPSG:7755")
        india_lakes = gpd.clip(lakes_proj, india_boundary_proj)
        
        lakes_out_path = os.path.join(PROCESSED_DIR, "india_lakes.shp")
        india_lakes.to_file(lakes_out_path)
        print(f"Saved clipped lakes to: {lakes_out_path}")
    else:
        print("Lakes shapefile not found.")

    # 6. Clip Global Ports
    print("\nClipping Ports...")
    ports_path = os.path.join(RAW_DIR, "ports", "ne_10m_ports.shp")
    if os.path.exists(ports_path):
        ports = gpd.read_file(ports_path)
        ports_proj = ports.to_crs("EPSG:7755")
        india_ports = gpd.clip(ports_proj, india_boundary_proj)
        
        ports_out_path = os.path.join(PROCESSED_DIR, "india_ports.shp")
        india_ports.to_file(ports_out_path)
        print(f"Saved clipped ports to: {ports_out_path}")
    else:
        print("Ports shapefile not found.")

    print("\n--- Spatial Preprocessing Complete! ---")
    print("All processed layers are available in outputs/processed/")

if __name__ == "__main__":
    preprocess()
