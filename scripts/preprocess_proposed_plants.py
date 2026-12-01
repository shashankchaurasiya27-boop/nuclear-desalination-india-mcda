import os
import pandas as pd
import geopandas as gpd

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

def process_proposed_plants():
    csv_path = os.path.join(RAW_DIR, "proposed_nuclear_plants.csv")
    if not os.path.exists(csv_path):
        print(f"Error: Raw CSV not found at {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    
    # Convert to GeoDataFrame (WGS84 lat/lon)
    gdf = gpd.GeoDataFrame(
        df, 
        geometry=gpd.points_from_xy(df.Longitude, df.Latitude),
        crs="EPSG:4326"
    )
    
    # Project to EPSG:7755 (India Zone 1b)
    gdf_proj = gdf.to_crs("EPSG:7755")
    
    # Save all proposed plants
    out_path = os.path.join(PROCESSED_DIR, "proposed_nuclear_plants_projected.shp")
    gdf_proj.to_file(out_path)
    print(f"Projected shapefile saved successfully to: {out_path}")
    
    # Save ONLY coastal proposed plants (for seawater desalination)
    gdf_coastal = gdf_proj[gdf_proj['Type'] == 'Coastal']
    coastal_out_path = os.path.join(PROCESSED_DIR, "proposed_coastal_nuclear_plants_projected.shp")
    gdf_coastal.to_file(coastal_out_path)
    print(f"Clipped coastal-only proposed plants shapefile saved to: {coastal_out_path}")

if __name__ == "__main__":
    process_proposed_plants()
