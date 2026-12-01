import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon
from pyproj import Transformer

PROCESSED_DIR = os.path.join("data", "processed")

def identify_candidates():
    print("=== Identifying Candidate Siting Regions ===")
    
    # 1. Load Suitability Zones (Individual cells)
    zones_path = os.path.join(PROCESSED_DIR, "desalination_suitability_zones_mcda_v2.shp")
    if not os.path.exists(zones_path):
        print(f"Error: Suitability zones shapefile missing at {zones_path}")
        return
        
    gdf = gpd.read_file(zones_path)
    if len(gdf) == 0:
        print("No suitable zones found in the shapefile.")
        return
        
    print(f"Loaded {len(gdf)} suitable grid cells. Dissolving adjacent cells into contiguous regions...")
    
    # 2. Dissolve adjacent cells
    merged = gdf.geometry.unary_union
    if isinstance(merged, MultiPolygon):
        candidate_geoms = list(merged.geoms)
    elif isinstance(merged, Polygon):
        candidate_geoms = [merged]
    else:
        print("Error: Merged geometries do not form Polygons or MultiPolygons.")
        return
        
    print(f"Identified {len(candidate_geoms)} contiguous candidate regions. Analyzing each region...")
    
    # 3. Load Nuclear Plants (Active & Proposed Coastal)
    active_path = os.path.join(PROCESSED_DIR, "nuclear_plants_projected.shp")
    proposed_path = os.path.join(PROCESSED_DIR, "proposed_coastal_nuclear_plants_projected.shp")
    
    active_plants = gpd.read_file(active_path) if os.path.exists(active_path) else gpd.GeoDataFrame()
    proposed_plants = gpd.read_file(proposed_path) if os.path.exists(proposed_path) else gpd.GeoDataFrame()
    
    # Combine plants for proximity analysis
    all_plants = []
    if len(active_plants) > 0:
        all_plants.append(active_plants[["Plant_Name", "State", "geometry"]])
    if len(proposed_plants) > 0:
        all_plants.append(proposed_plants[["Plant_Name", "State", "geometry"]])
        
    if all_plants:
        plants_gdf = pd.concat(all_plants, ignore_index=True)
        plants_gdf = gpd.GeoDataFrame(plants_gdf, geometry="geometry", crs="EPSG:7755")
    else:
        print("Warning: No nuclear plants layers found.")
        plants_gdf = gpd.GeoDataFrame()
        
    # 4. Load Coastline for precise distance calculation
    coast_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
    if os.path.exists(coast_path):
        coast_gdf = gpd.read_file(coast_path)
        coast_union = coast_gdf.geometry.unary_union
    else:
        print("Warning: Coastline shapefile missing.")
        coast_union = None
        
    # 5. Extract statistics for each candidate region
    candidates_list = []
    transformer = Transformer.from_crs("EPSG:7755", "EPSG:4326", always_xy=True)
    
    spatial_index = gdf.sindex
    
    for i, geom in enumerate(candidate_geoms):
        area_km2 = geom.area / 1e6
        
        # Filter out tiny slivers (e.g. less than 1 sq km)
        if area_km2 < 1.0:
            continue
            
        centroid = geom.centroid
        lon, lat = transformer.transform(centroid.x, centroid.y)
        
        # Find intersecting grid cells to calculate scores
        intersecting_indices = spatial_index.query(geom, predicate="intersects")
        intersecting_cells = gdf.iloc[intersecting_indices]
        
        col_name = "suitabilit" if "suitabilit" in gdf.columns else "suitability"
        mean_score = float(intersecting_cells[col_name].mean())
        max_score = float(intersecting_cells[col_name].max())
        
        # Find nearest nuclear plant
        nearest_plant_name = "N/A"
        nearest_plant_state = "Unknown"
        min_plant_dist_km = np.inf
        
        if len(plants_gdf) > 0:
            distances = plants_gdf.geometry.distance(centroid)
            min_idx = distances.idxmin()
            nearest_plant_name = plants_gdf.loc[min_idx, "Plant_Name"]
            nearest_plant_state = plants_gdf.loc[min_idx, "State"]
            min_plant_dist_km = float(distances.loc[min_idx] / 1000.0)
            
        # Find distance to coastline
        coast_dist_km = 0.0
        if coast_union is not None:
            coast_dist_km = float(centroid.distance(coast_union) / 1000.0)
            
        candidates_list.append({
            "region_id": i + 1,
            "state": nearest_plant_state,
            "latitude": lat,
            "longitude": lon,
            "area_km2": area_km2,
            "mean_score": mean_score,
            "max_score": max_score,
            "nearest_plant": nearest_plant_name,
            "plant_dist_km": min_plant_dist_km,
            "coast_dist_km": coast_dist_km,
            "geometry": geom
        })
        
    if not candidates_list:
        print("No candidates met the minimum area threshold (1.0 sq km).")
        return
        
    candidates_df = pd.DataFrame(candidates_list)
    
    # Rank by mean suitability score
    candidates_df = candidates_df.sort_values(by="mean_score", ascending=False).reset_index(drop=True)
    
    # Select top 10
    top_10 = candidates_df.head(10)
    
    print("\n--- TOP 10 CANDIDATE REGIONS ---")
    print(top_10[["state", "latitude", "longitude", "area_km2", "mean_score", "nearest_plant", "coast_dist_km"]])
    
    # Save candidates to a CSV report
    out_csv = os.path.join(PROCESSED_DIR, "top_10_candidate_regions.csv")
    top_10.drop(columns=["geometry"]).to_csv(out_csv, index=False)
    print(f"\nSaved Top 10 Candidates summary to: {out_csv}")
    
    # Save the geometries of the top 10 candidates to a shapefile
    top_10_gdf = gpd.GeoDataFrame(top_10, geometry="geometry", crs="EPSG:7755")
    # Simplify fields for shapefile format limits
    top_10_gdf_shp = top_10_gdf.rename(columns={
        "region_id": "reg_id",
        "area_km2": "area_km2",
        "mean_score": "mean_score",
        "max_score": "max_score",
        "nearest_plant": "near_plant",
        "plant_dist_km": "plt_dst_km",
        "coast_dist_km": "cst_dst_km"
    })
    out_shp = os.path.join(PROCESSED_DIR, "top_10_candidate_regions.shp")
    top_10_gdf_shp.to_file(out_shp)
    print(f"Saved Top 10 Candidates spatial layers to: {out_shp}")

if __name__ == "__main__":
    identify_candidates()
