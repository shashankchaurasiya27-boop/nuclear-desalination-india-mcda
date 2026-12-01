import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Define paths
PROCESSED_DIR = os.path.join("data", "processed")
RAW_DIR = os.path.join("data", "raw")
OUTPUT_MAP_DIR = os.path.join("outputs", "maps")
os.makedirs(OUTPUT_MAP_DIR, exist_ok=True)

def build_model():
    try:
        import geopandas as gpd
        import rasterio
        from shapely.geometry import box
        from shapely.vectorized import contains
        from pyproj import Transformer
    except ImportError as e:
        print(f"Error importing libraries: {e}")
        print("Please ensure geopandas, rasterio, shapely, and pyproj are installed.")
        return

    print("=== Loading Preprocessed Data Layers ===")
    
    # 1. Load boundary
    boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
    if not os.path.exists(boundary_path):
        print("Error: preprocessed boundary file missing. Run preprocess_data.py first.")
        return
    india = gpd.read_file(boundary_path)
    india_union = india.geometry.unary_union
    
    # 2. Load Nuclear Plants
    plants_path = os.path.join(PROCESSED_DIR, "nuclear_plants_projected.shp")
    plants = gpd.read_file(plants_path)
    
    # 3. Load Coastline
    coastline_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
    coastline = gpd.read_file(coastline_path)
    
    # 4. Load Population Density Raster
    pop_path = os.path.join(RAW_DIR, "population", "ind_pd_2020_1km.tif")
    if not os.path.exists(pop_path):
        print(f"Error: Population raster missing at {pop_path}")
        return
    src_pop = rasterio.open(pop_path)
    pop_data = src_pop.read(1)
    
    print("=== Constructing Spatial Grid ===")
    # Define bounding box in EPSG:7755 (meters)
    minx, miny, maxx, maxy = india.total_bounds
    
    # Resolution: 400x400 grid cells (~7.5 km resolution) for the whole country
    GRID_SIZE = 400
    dx = (maxx - minx) / GRID_SIZE
    dy = (maxy - miny) / GRID_SIZE
    
    x = np.linspace(minx + dx/2, maxx - dx/2, GRID_SIZE)
    y = np.linspace(maxy - dy/2, miny + dy/2, GRID_SIZE)
    xx, yy = np.meshgrid(x, y)
    
    # Flatten grid for fast calculation
    xx_flat = xx.flatten()
    yy_flat = yy.flatten()
    
    # Check if grid cells are inside India
    print("Calculating administrative boundary mask (India landmass)...")
    inside_mask = contains(india_union, xx_flat, yy_flat)
    
    # Convert EPSG:7755 coordinates to EPSG:4326 (lat/long) for population raster sampling
    print("Sampling population density (water demand) raster...")
    transformer = Transformer.from_crs("EPSG:7755", "EPSG:4326", always_xy=True)
    lons, lats = transformer.transform(xx_flat, yy_flat)
    
    # Index into population raster using inverse transform for robust vectorization
    inv_transform = ~src_pop.transform
    cols, rows = inv_transform * (lons, lats)
    pop_rows = np.clip(rows.astype(int), 0, src_pop.height - 1)
    pop_cols = np.clip(cols.astype(int), 0, src_pop.width - 1)
    pop_values = pop_data[pop_rows, pop_cols]
    pop_values = np.where(pop_values < 0, 0.0, pop_values) # handle nodata
    
    # Calculate distance to nearest nuclear plant (in meters)
    print("Calculating distances to nuclear power plants...")
    dist_nuclear = np.full_like(xx_flat, np.inf)
    for idx, pl_row in plants.iterrows():
        d = np.sqrt((xx_flat - pl_row.geometry.x)**2 + (yy_flat - pl_row.geometry.y)**2)
        dist_nuclear = np.minimum(dist_nuclear, d)
        
    # Calculate distance to nearest coastline vertex (in meters)
    print("Calculating distances to coastline...")
    # Extract vertices from coastline LineStrings
    vertices = []
    for geom in coastline.geometry:
        if geom.geom_type == 'LineString':
            vertices.extend(geom.coords)
        elif geom.geom_type == 'MultiLineString':
            for part in geom.geoms:
                vertices.extend(part.coords)
    vertices = np.array(vertices)
    
    # Downsample vertices to 400 points to speed up distance calculations
    if len(vertices) > 400:
        idx = np.linspace(0, len(vertices)-1, 400, dtype=int)
        vertices = vertices[idx]
        
    dist_coast = np.full_like(xx_flat, np.inf)
    for pt in vertices:
        d = np.sqrt((xx_flat - pt[0])**2 + (yy_flat - pt[1])**2)
        dist_coast = np.minimum(dist_coast, d)
        
    print("=== Reclassifying Factors into Suitability Scores (0-100) ===")
    
    # Factor 1: Nuclear Proximity Score (0 to 25 km)
    # 0km=100, 0-5km=85, 5-10km=70, 10-15km=55, 15-20km=40, 20-25km=25, >25km=0
    score_nuclear = np.zeros_like(dist_nuclear)
    score_nuclear = np.where(dist_nuclear <= 25000.0, 25.0, score_nuclear)
    score_nuclear = np.where(dist_nuclear <= 20000.0, 40.0, score_nuclear)
    score_nuclear = np.where(dist_nuclear <= 15000.0, 55.0, score_nuclear)
    score_nuclear = np.where(dist_nuclear <= 10000.0, 70.0, score_nuclear)
    score_nuclear = np.where(dist_nuclear <= 5000.0, 85.0, score_nuclear)
    score_nuclear = np.where(dist_nuclear <= 200.0, 100.0, score_nuclear) # exact site
    
    # Factor 2: Coastal Accessibility Score (0 to 100 km)
    # 0-5km=100, 5-10km=90, 10-20km=70, 20-50km=40, 50-100km=10, >100km=0
    score_coast = np.zeros_like(dist_coast)
    score_coast = np.where(dist_coast <= 100000.0, 10.0, score_coast)
    score_coast = np.where(dist_coast <= 50000.0, 40.0, score_coast)
    score_coast = np.where(dist_coast <= 20000.0, 70.0, score_coast)
    score_coast = np.where(dist_coast <= 10000.0, 90.0, score_coast)
    score_coast = np.where(dist_coast <= 5000.0, 100.0, score_coast)
    
    # Factor 3: Population Demand Score
    # Linear scale from 0 to 500+ people/km2
    score_pop = np.clip(pop_values / 5.0, 0.0, 100.0)
    
    print("=== Applying Constraint Exclusions ===")
    # Constraint 1: Must be inside India
    # Constraint 2: Must be within 25 km of a nuclear plant (thermal/electrical coupling limit)
    # Constraint 3: Must be within 100 km of the coast (seawater intake feasibility limit)
    constraint = inside_mask & (dist_nuclear <= 25000.0) & (dist_coast <= 100000.0)
    
    print("=== Combining Layers (Weighted Linear Combination) ===")
    # Weights: 50% Nuclear, 30% Coastline, 20% Population
    W_NUCLEAR, W_COAST, W_POP = 0.50, 0.30, 0.20
    final_scores_flat = (score_nuclear * W_NUCLEAR + score_coast * W_COAST + score_pop * W_POP) * constraint
    
    # Reshape back to grid
    final_scores = final_scores_flat.reshape(xx.shape)
    
    print("=== Creating Polygon Suitability Layer ===")
    # Extract only cells with suitability > 0
    active_indices = np.where(final_scores_flat > 0)[0]
    
    polygons = []
    suitability_vals = []
    
    for idx in active_indices:
        cx = xx_flat[idx]
        cy = yy_flat[idx]
        # Create a bounding box polygon for this cell
        polygons.append(box(cx - dx/2, cy - dy/2, cx + dx/2, cy + dy/2))
        suitability_vals.append(final_scores_flat[idx])
        
    if len(polygons) > 0:
        gdf_out = gpd.GeoDataFrame({
            "suitability": suitability_vals,
            "geometry": polygons
        }, crs="EPSG:7755")
        
        # Save to shapefile
        out_shp = os.path.join(PROCESSED_DIR, "desalination_suitability_zones.shp")
        gdf_out.to_file(out_shp)
        print(f"Exported final suitability polygons to: {out_shp}")
    else:
        print("Warning: No suitable areas found under current constraints.")
        
    print("=== Plotting Premium Map Image ===")
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(12, 11))
    
    # 1. Plot India landmass boundary (dark background)
    india.plot(ax=ax, color='#1c1c1c', edgecolor='#444444', linewidth=1, label="India Border")
    
    # 2. Plot the suitability zones as a colored mesh
    if len(polygons) > 0:
        # Re-grid scores for visual plotting
        grid_plot = final_scores.copy()
        grid_plot[grid_plot == 0] = np.nan
        
        im = ax.imshow(
            grid_plot, 
            extent=[minx, maxx, miny, maxy], 
            cmap="plasma", 
            vmin=0, 
            vmax=100, 
            zorder=3
        )
        
        # Color bar
        cbar = fig.colorbar(im, ax=ax, shrink=0.6, pad=0.02)
        cbar.set_label("Suitability Score (%)", color="white", fontsize=12)
        cbar.ax.yaxis.set_tick_params(color="white", labelcolor="white")
    
    # 3. Plot Coastline
    coastline.plot(ax=ax, color='#0099ff', linewidth=1, alpha=0.6, zorder=2, label="Coastline")
    
    # 4. Plot Nuclear Plants
    ax.scatter(
        plants.geometry.x, 
        plants.geometry.y, 
        color="#ff3300", 
        marker="*", 
        s=200, 
        edgecolor="white", 
        linewidths=1.5,
        zorder=5, 
        label="Nuclear Power Plants"
    )
    
    # Add text labels for plants
    for idx, row_pl in plants.iterrows():
        ax.text(
            row_pl.geometry.x + 15000, 
            row_pl.geometry.y + 15000, 
            row_pl.Plant_Name, 
            color="white", 
            fontsize=9, 
            fontweight="bold",
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.3", fc="#111111", ec="#444444", alpha=0.7)
        )
        
    ax.set_title("NUCLEAR DESALINATION SUITABILITY ZONES (INDIA)", color="white", fontsize=14, fontweight="bold", pad=20)
    ax.legend(loc="upper right", facecolor="#111111", edgecolor="#444444", labelcolor="white")
    ax.axis("off")
    
    # Save high-res map
    out_map_path = os.path.join(OUTPUT_MAP_DIR, "final_suitability_map.png")
    plt.savefig(out_map_path, dpi=200, bbox_inches="tight", facecolor='#0b0b0b')
    plt.close()
    
    print(f"Successfully generated map preview at: {out_map_path}")
    print("\n=== Suitability Modeling Complete! ===")
    print("Open QGIS and drag 'data/processed/desalination_suitability_zones.shp' in to see the styled layout!")

if __name__ == "__main__":
    build_model()
