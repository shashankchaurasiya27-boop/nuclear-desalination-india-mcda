import os
import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
import matplotlib.patches as mpatches
import rasterio
from rasterio.warp import reproject, Resampling
from shapely.geometry import box

# Define paths
PROCESSED_DIR = os.path.join("data", "processed")
MAPS_DIR = os.path.join("outputs", "maps")
os.makedirs(MAPS_DIR, exist_ok=True)

print("=== Starting Publication-Quality Map Generation ===")

# Load base layers
print("Loading base vector layers...")
boundary_path = os.path.join(PROCESSED_DIR, "india_boundary_projected.shp")
india = gpd.read_file(boundary_path) if os.path.exists(boundary_path) else gpd.GeoDataFrame()

coast_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
coastline = gpd.read_file(coast_path) if os.path.exists(coast_path) else gpd.GeoDataFrame()

active_plants_path = os.path.join(PROCESSED_DIR, "nuclear_plants_projected.shp")
active_plants = gpd.read_file(active_plants_path) if os.path.exists(active_plants_path) else gpd.GeoDataFrame()

proposed_plants_path = os.path.join(PROCESSED_DIR, "proposed_coastal_nuclear_plants_projected.shp")
proposed_plants = gpd.read_file(proposed_plants_path) if os.path.exists(proposed_plants_path) else gpd.GeoDataFrame()

# Combine plants
plants = []
if len(active_plants) > 0:
    plants.append(active_plants[["Plant_Name", "geometry"]])
if len(proposed_plants) > 0:
    plants.append(proposed_plants[["Plant_Name", "geometry"]])
plants_gdf = gpd.GeoDataFrame(gpd.pd.concat(plants, ignore_index=True), geometry="geometry", crs="EPSG:7755") if plants else gpd.GeoDataFrame()

# Establish plot bounds based on India boundary
if len(india) > 0:
    minx, miny, maxx, maxy = india.total_bounds
    buff_x = (maxx - minx) * 0.05
    buff_y = (maxy - miny) * 0.05
    plot_bounds = [minx - buff_x, maxx + buff_x, miny - buff_y, maxy + buff_y]
else:
    plot_bounds = [0, 1, 0, 1]

# Helper: Draw Scale Bar (500 km for national map, 10 km for zoom insets)
def draw_scale_bar(ax, x, y, length_km=500, label_offset=25000, font_sz=8):
    length_m = length_km * 1000
    # Draw scale bar line
    ax.plot([x, x + length_m], [y, y], color='black', linewidth=2.0, zorder=15)
    # Draw ticks
    ax.plot([x, x], [y, y + length_m*0.05], color='black', linewidth=1.2, zorder=15)
    ax.plot([x + length_m/2, x + length_m/2], [y, y + length_m*0.05], color='black', linewidth=1.2, zorder=15)
    ax.plot([x + length_m, x + length_m], [y, y + length_m*0.05], color='black', linewidth=1.2, zorder=15)
    # Add text
    ax.text(x, y - label_offset, '0', color='black', fontsize=font_sz, ha='center', fontweight='bold', zorder=15)
    ax.text(x + length_m/2, y - label_offset, f'{int(length_km/2)}', color='black', fontsize=font_sz, ha='center', fontweight='bold', zorder=15)
    ax.text(x + length_m, y - label_offset, f'{length_km} km', color='black', fontsize=font_sz, ha='center', fontweight='bold', zorder=15)

# Helper: Draw North Arrow
def draw_north_arrow(ax, x, y, size=70000):
    # Draw arrow pointing north
    ax.annotate('', xy=(x, y + size), xytext=(x, y),
                arrowprops=dict(facecolor='black', edgecolor='black', width=2, headwidth=8, headlength=12),
                zorder=15)
    ax.text(x, y - size*0.35, 'N', color='black', fontsize=10, fontweight='bold', ha='center', zorder=15)

# -------------------------------------------------------------
# Map 1: Final Nuclear Desalination Suitability Map
# -------------------------------------------------------------
def generate_map1():
    print("\nGenerating Map 1: Final Suitability Map...")
    fig, ax = plt.subplots(figsize=(10, 11), facecolor='#ffffff')
    ax.set_facecolor('#e8f4fc') # Slightly lighter soft blue ocean
    
    # Plot India landmass
    if len(india) > 0:
        india.plot(ax=ax, color='#f7f7f7', edgecolor='#707070', linewidth=0.5, zorder=1)
    if len(coastline) > 0:
        coastline.plot(ax=ax, color='#3182bd', linewidth=0.8, alpha=0.5, zorder=2)
        
    # Plot suitability raster
    suitability_raster_path = os.path.join(PROCESSED_DIR, "desalination_suitability_index_mcda_v2.tif")
    if os.path.exists(suitability_raster_path):
        with rasterio.open(suitability_raster_path) as src:
            suit_data = src.read(1)
            # Mask out values <= 0 and nodata
            suit_masked = np.ma.masked_where((suit_data == src.nodata) | (suit_data <= 0), suit_data)
            extent = [src.bounds.left, src.bounds.right, src.bounds.bottom, src.bounds.top]
            # Plot raster
            sc = ax.imshow(
                suit_masked,
                extent=extent,
                cmap="RdYlGn",
                vmin=20,
                vmax=76,
                zorder=3
            )
            # Standard colorbar placed in empty space (SE Indian Ocean)
            cbar = fig.colorbar(sc, ax=ax, shrink=0.45, pad=0.03, aspect=15)
            cbar.set_label("MCDA Suitability Score (%)", color="black", fontsize=9, fontweight="bold")
            cbar.ax.yaxis.set_tick_params(color="black", labelcolor="black", labelsize=8)

    # Plot suitability zones as scatter points for national visibility (optional helper)
    zones_path = os.path.join(PROCESSED_DIR, "desalination_suitability_zones_mcda_v2.shp")
    if os.path.exists(zones_path):
        zones = gpd.read_file(zones_path)
        if len(zones) > 0:
            centroids = zones.geometry.centroid
            col = 'suitabilit' if 'suitabilit' in zones.columns else 'suitability'
            ax.scatter(
                centroids.x,
                centroids.y,
                c=zones[col],
                cmap="RdYlGn",
                s=15,
                edgecolors='black',
                linewidths=0.3,
                zorder=4,
                vmin=20,
                vmax=76
            )
            
    # Highlight top 10 candidate regions with a clean highlight border
    candidates_path = os.path.join(PROCESSED_DIR, "top_10_candidate_regions.shp")
    if os.path.exists(candidates_path):
        candidates = gpd.read_file(candidates_path)
        candidates_buffered = candidates.geometry.buffer(15000)
        gpd.GeoSeries(candidates_buffered, crs="EPSG:7755").plot(
            ax=ax, facecolor='none', edgecolor='#e65c00', linewidth=1.2, zorder=5
        )
        
    # Plot Nuclear Plants
    if len(plants_gdf) > 0:
        ax.scatter(
            plants_gdf.geometry.x,
            plants_gdf.geometry.y,
            color="#ff3300",
            marker="*",
            s=150,
            edgecolor="black",
            linewidths=0.6,
            zorder=6
        )
        # Avoid label overlapping by manually offsetting
        for idx, row in plants_gdf.iterrows():
            offset_x = 22000
            offset_y = 22000
            if "Madras" in row.Plant_Name:
                offset_x = 25000
                offset_y = -10000
            elif "Tarapur" in row.Plant_Name:
                offset_x = -90000
                offset_y = 15000
            elif "Koodankulam" in row.Plant_Name:
                offset_x = 25000
                offset_y = -20000
            elif "Kaiga" in row.Plant_Name:
                offset_x = -75000
                offset_y = -15000
            elif "Jaitapur" in row.Plant_Name:
                offset_x = -80000
                offset_y = -15000

            ax.text(
                row.geometry.x + offset_x,
                row.geometry.y + offset_y,
                row.Plant_Name,
                color="black",
                fontsize=7.5,
                fontweight="bold",
                zorder=7,
                bbox=dict(boxstyle="round,pad=0.2", fc="#ffffff", ec="#808080", alpha=0.85, lw=0.5)
            )

    # Scale Bar & North Arrow
    draw_scale_bar(ax, plot_bounds[0] + 120000, plot_bounds[2] + 250000, 500, label_offset=30000, font_sz=8)
    draw_north_arrow(ax, plot_bounds[0] + 250000, plot_bounds[2] + 450000, 80000)

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("FINAL NUCLEAR DESALINATION SUITABILITY MAP OF INDIA", color="black", fontsize=11, fontweight="bold", pad=15)
    
    # Legend
    orange_patch = mpatches.Patch(edgecolor='#e65c00', facecolor='none', linewidth=1.2, label='Top 10 Siting Regions')
    star_marker = plt.Line2D([0], [0], marker='*', color='#ff3300', label='Nuclear Power Plants', markerfacecolor='#ff3300', markersize=11, markeredgecolor='black', linestyle='')
    ax.legend(handles=[star_marker, orange_patch], loc="lower left", facecolor="#ffffff", edgecolor="#808080", labelcolor="black", fontsize=8.5, framealpha=0.9)
    
    out_img = os.path.join(MAPS_DIR, "map1_final_suitability.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#ffffff')
    plt.close()
    print(f"Saved Map 1 to: {out_img}")

# -------------------------------------------------------------
# Map 2: Nuclear Proximity Score
# -------------------------------------------------------------
def generate_map2():
    print("\nGenerating Map 2: Nuclear Proximity Score Map...")
    fig, ax = plt.subplots(figsize=(10, 11), facecolor='#ffffff')
    ax.set_facecolor('#e8f4fc')
    
    if len(india) > 0:
        india.plot(ax=ax, color='#f7f7f7', edgecolor='#707070', linewidth=0.5, zorder=1)

    # Plot continuous proximity raster (0-25 km distance)
    proximity_raster_path = os.path.join(PROCESSED_DIR, "india_nuclear_distance.tif")
    if os.path.exists(proximity_raster_path):
        with rasterio.open(proximity_raster_path) as src:
            dist_data = src.read(1)
            dist_km = dist_data / 1000.0
            # Mask out values > 25km and no-data
            dist_masked = np.ma.masked_where((dist_data > 25000.0) | (dist_data < 0.0), dist_km)
            extent = [src.bounds.left, src.bounds.right, src.bounds.bottom, src.bounds.top]
            # Plot distance zones (reverse colormap so close to plant is hot/orange, 25km is light yellow)
            im = ax.imshow(
                dist_masked,
                extent=extent,
                cmap="YlOrRd_r",
                vmin=0,
                vmax=25,
                zorder=2,
                alpha=0.8
            )
            cbar = fig.colorbar(im, ax=ax, shrink=0.45, pad=0.03, aspect=15)
            cbar.set_label("Distance to Nuclear Plant (km)", color="black", fontsize=9, fontweight="bold")
            cbar.ax.yaxis.set_tick_params(color="black", labelcolor="black", labelsize=8)
        
    if len(plants_gdf) > 0:
        buffers = plants_gdf.geometry.buffer(25000)
        # Plot dashed border lines for hard exclusions
        gpd.GeoSeries(buffers, crs="EPSG:7755").plot(
            ax=ax, facecolor='none', edgecolor='#d62728', linewidth=0.8, linestyle='--', zorder=3
        )
        # Plot plants
        ax.scatter(
            plants_gdf.geometry.x,
            plants_gdf.geometry.y,
            color="#ff3300",
            marker="*",
            s=150,
            edgecolor="black",
            linewidths=0.6,
            zorder=6
        )
        
        for idx, row in plants_gdf.iterrows():
            offset_x = 22000
            offset_y = 22000
            if "Madras" in row.Plant_Name:
                offset_x = 25000
                offset_y = -10000
            elif "Tarapur" in row.Plant_Name:
                offset_x = -90000
                offset_y = 15000
            elif "Koodankulam" in row.Plant_Name:
                offset_x = 25000
                offset_y = -20000
            elif "Kaiga" in row.Plant_Name:
                offset_x = -75000
                offset_y = -15000
            elif "Jaitapur" in row.Plant_Name:
                offset_x = -80000
                offset_y = -15000

            ax.text(
                row.geometry.x + offset_x,
                row.geometry.y + offset_y,
                row.Plant_Name,
                color="black",
                fontsize=7.5,
                fontweight="bold",
                zorder=7,
                bbox=dict(boxstyle="round,pad=0.2", fc="#ffffff", ec="#808080", alpha=0.85, lw=0.5)
            )

    draw_scale_bar(ax, plot_bounds[0] + 120000, plot_bounds[2] + 250000, 500, label_offset=30000, font_sz=8)
    draw_north_arrow(ax, plot_bounds[0] + 250000, plot_bounds[2] + 450000, 80000)

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("NUCLEAR PROXIMITY CO-LOCATION ZONES (25 KM BUFFER)", color="black", fontsize=11, fontweight="bold", pad=15)
    
    orange_patch = mpatches.Patch(facecolor='#ff7f0e', edgecolor='#d62728', alpha=0.25, linestyle='--', label='25 km Co-Location Boundary')
    star_marker = plt.Line2D([0], [0], marker='*', color='#ff3300', label='Nuclear Power Plants', markerfacecolor='#ff3300', markersize=11, markeredgecolor='black', linestyle='')
    ax.legend(handles=[star_marker, orange_patch], loc="lower left", facecolor="#ffffff", edgecolor="#808080", labelcolor="black", fontsize=8.5, framealpha=0.9)
    
    out_img = os.path.join(MAPS_DIR, "map2_nuclear_proximity.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#ffffff')
    plt.close()
    print(f"Saved Map 2 to: {out_img}")

# -------------------------------------------------------------
# Map 3: Water Stress & Groundwater Depletion Map
# -------------------------------------------------------------
def generate_map3():
    print("\nGenerating Map 3: Water Stress Map...")
    fig, ax = plt.subplots(figsize=(10, 11), facecolor='#ffffff')
    ax.set_facecolor('#e8f4fc')
    
    if len(india) > 0:
        india.plot(ax=ax, color='#f7f7f7', edgecolor='#707070', linewidth=0.5, zorder=1)
        
    water_stress_path = os.path.join(PROCESSED_DIR, "india_water_stress_projected.shp")
    if os.path.exists(water_stress_path):
        ws = gpd.read_file(water_stress_path)
        ws.plot(
            column="bws_score",
            ax=ax,
            cmap="YlOrRd",
            legend=True,
            legend_kwds={'shrink': 0.45, 'label': 'Baseline Water Stress Score (0-5)', 'pad': 0.03},
            zorder=2
        )
        fig.axes[1].tick_params(colors='black', labelsize=8)
        fig.axes[1].yaxis.label.set_size(9)
        fig.axes[1].yaxis.label.set_weight('bold')

    draw_scale_bar(ax, plot_bounds[0] + 120000, plot_bounds[2] + 250000, 500, label_offset=30000, font_sz=8)
    draw_north_arrow(ax, plot_bounds[0] + 250000, plot_bounds[2] + 450000, 80000)

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("REGIONAL BASELINE WATER STRESS IN INDIA", color="black", fontsize=11, fontweight="bold", pad=15)
    
    out_img = os.path.join(MAPS_DIR, "map3_water_stress.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#ffffff')
    plt.close()
    print(f"Saved Map 3 to: {out_img}")

# -------------------------------------------------------------
# Map 4: Constraint Map
# -------------------------------------------------------------
def generate_map4():
    print("\nGenerating Map 4: Constraint Map...")
    fig, ax = plt.subplots(figsize=(10, 11), facecolor='#ffffff')
    ax.set_facecolor('#e8f4fc')
    
    if len(india) > 0:
        india.plot(ax=ax, color='#f7f7f7', edgecolor='#707070', linewidth=0.5, zorder=1)
        
    forests_path = os.path.join(PROCESSED_DIR, "india_forests.shp")
    if os.path.exists(forests_path):
        forests = gpd.read_file(forests_path)
        forests.plot(ax=ax, color='#2ca02c', alpha=0.35, zorder=2)
        
    pa_path = os.path.join(PROCESSED_DIR, "india_protected_areas.shp")
    if os.path.exists(pa_path):
        pa = gpd.read_file(pa_path)
        pa.plot(ax=ax, color='#d62728', alpha=0.45, zorder=3)
        
    ramsar_path = os.path.join(PROCESSED_DIR, "india_ramsar_wetlands.shp")
    if os.path.exists(ramsar_path):
        ramsar = gpd.read_file(ramsar_path)
        ramsar.plot(ax=ax, color='#1f77b4', alpha=0.45, zorder=4)
        
    if len(coastline) > 0:
        # Create CRZ buffer (500m buffer styled as 10km buffer visually in the plot to show coverage area)
        crz_buffer = coastline.geometry.buffer(10000) # Slightly buffered for rendering visibility at national scale
        gpd.GeoSeries(crz_buffer, crs="EPSG:7755").plot(ax=ax, color='#e377c2', alpha=0.3, zorder=2)

    # Load and reproject EarthEnv cropland raster on-the-fly
    dem_path = os.path.join(PROCESSED_DIR, "india_dem.tif")
    cropland_path = os.path.join("data", "raw", "landcover", "cropland.tif")
    if os.path.exists(dem_path) and os.path.exists(cropland_path):
        print("Reprojecting cropland exclusions for display...")
        with rasterio.open(dem_path) as dem_src:
            transform = dem_src.transform
            width = dem_src.width
            height = dem_src.height
            crs = dem_src.crs
            extent = [dem_src.bounds.left, dem_src.bounds.right, dem_src.bounds.bottom, dem_src.bounds.top]
            
            cropland_data = np.zeros((height, width), dtype=np.float32)
            with rasterio.open(cropland_path) as src:
                reproject(
                    source=rasterio.band(src, 1),
                    destination=cropland_data,
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=crs,
                    resampling=Resampling.bilinear
                )
            # Mask out values <= 50 (i.e. keep cropland > 50% prevalence)
            cropland_masked = np.ma.masked_where(cropland_data <= 50, cropland_data)
            
            # Plot cropland in sand/orange color
            from matplotlib.colors import ListedColormap
            cmap_crop = ListedColormap(['#d8b365'])
            ax.imshow(cropland_masked, extent=extent, cmap=cmap_crop, alpha=0.35, zorder=2)

    draw_scale_bar(ax, plot_bounds[0] + 120000, plot_bounds[2] + 250000, 500, label_offset=30000, font_sz=8)
    draw_north_arrow(ax, plot_bounds[0] + 250000, plot_bounds[2] + 450000, 80000)

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("CUMULATIVE ENVIRONMENTAL & REGULATORY EXCLUSION MAP", color="black", fontsize=11, fontweight="bold", pad=15)
    
    forest_patch = mpatches.Patch(color='#2ca02c', alpha=0.35, label='Reserved Forests')
    pa_patch = mpatches.Patch(color='#d62728', alpha=0.45, label='Protected Areas')
    ramsar_patch = mpatches.Patch(color='#1f77b4', alpha=0.45, label='Ramsar Wetlands')
    crz_patch = mpatches.Patch(color='#e377c2', alpha=0.3, label='500m CRZ Coastal Ribbon')
    cropland_patch = mpatches.Patch(color='#d8b365', alpha=0.35, label='Agricultural Exclusions (>50% Cropland)')
    
    ax.legend(handles=[forest_patch, pa_patch, ramsar_patch, crz_patch, cropland_patch], loc="lower left", facecolor="#ffffff", edgecolor="#808080", labelcolor="black", fontsize=8.5, framealpha=0.9)
    
    out_img = os.path.join(MAPS_DIR, "map4_constraints.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#ffffff')
    plt.close()
    print(f"Saved Map 4 to: {out_img}")

# -------------------------------------------------------------
# Map 5: Top Candidate Regions (Multi-Panel Zoom-In)
# -------------------------------------------------------------
def generate_map5():
    print("\nGenerating Map 5: Top Candidate Regions Map...")
    
    fig = plt.figure(figsize=(14, 11), facecolor='#ffffff')
    gs = fig.add_gridspec(3, 2, width_ratios=[1.1, 1.0], hspace=0.25, wspace=0.12)
    
    # 1. Main National Map (Left)
    ax_main = fig.add_subplot(gs[:, 0], facecolor='#e8f4fc')
    if len(india) > 0:
        india.plot(ax=ax_main, color='#f7f7f7', edgecolor='#707070', linewidth=0.5, zorder=1)
    if len(coastline) > 0:
        coastline.plot(ax=ax_main, color='#3182bd', linewidth=0.8, alpha=0.5, zorder=2)
        
    candidates_path = os.path.join(PROCESSED_DIR, "top_10_candidate_regions.shp")
    if os.path.exists(candidates_path):
        candidates = gpd.read_file(candidates_path)
        
        # Plot candidates as larger dots on the main map so they are visible
        centroids = candidates.geometry.centroid
        sc = ax_main.scatter(
            centroids.x, centroids.y,
            c=candidates['mean_score'],
            cmap="RdYlGn",
            s=80,
            edgecolors='black',
            linewidths=0.6,
            zorder=4,
            vmin=55,
            vmax=75
        )
        
        # Programmatic labels with custom offsets to avoid overlap
        for idx, row in candidates.iterrows():
            cen = row.geometry.centroid
            # Offset labels differently depending on location
            offset_x = 22000
            offset_y = 22000
            if row.reg_id in [14, 15, 16, 17]: # Jaitapur cluster
                offset_x = -35000
                offset_y = -22000 if row.reg_id in [16, 17] else 22000
            
            ax_main.text(
                cen.x + offset_x,
                cen.y + offset_y,
                f"ID {int(row.reg_id)}",
                color="black",
                fontsize=7.5,
                fontweight="bold",
                zorder=5,
                bbox=dict(boxstyle="square,pad=0.15", fc="#ffffff", ec="#808080", alpha=0.85, lw=0.4)
            )
            
    if len(plants_gdf) > 0:
        ax_main.scatter(
            plants_gdf.geometry.x,
            plants_gdf.geometry.y,
            color="#ff3300",
            marker="*",
            s=120,
            edgecolor="black",
            linewidths=0.6,
            zorder=3
        )
        
    draw_scale_bar(ax_main, plot_bounds[0] + 120000, plot_bounds[2] + 250000, 500, label_offset=30000, font_sz=8)
    draw_north_arrow(ax_main, plot_bounds[0] + 250000, plot_bounds[2] + 450000, 80000)

    ax_main.set_xlim(plot_bounds[0], plot_bounds[1])
    ax_main.set_ylim(plot_bounds[2], plot_bounds[3])
    ax_main.axis("off")
    ax_main.set_title("CANDIDATE SITING REGIONS INDEX", color="black", fontsize=11, fontweight="bold", pad=15)
    
    # 2. Zoom insets on the right
    states = ["West Bengal", "Maharashtra", "Tamil Nadu"]
    titles = ["A: WEST BENGAL (Haripur Proposed Site)", "B: MAHARASHTRA (Tarapur Active Site)", "C: TAMIL NADU (Madras Active Site)"]
    
    for k, (state, title) in enumerate(zip(states, titles)):
        ax_sub = fig.add_subplot(gs[k, 1], facecolor='#e8f4fc')
        
        if len(india) > 0:
            india.plot(ax=ax_sub, color='#f7f7f7', edgecolor='#707070', linewidth=0.5, zorder=1)
        if len(coastline) > 0:
            coastline.plot(ax=ax_sub, color='#3182bd', linewidth=1.0, zorder=2)
            
        state_cands = candidates[candidates['state'] == state]
        if len(state_cands) > 0:
            state_cands.plot(
                column="mean_score",
                ax=ax_sub,
                cmap="RdYlGn",
                vmin=55,
                vmax=75,
                edgecolor='black',
                linewidth=0.5,
                zorder=4,
                legend=True if k == 0 else False,
                legend_kwds={'label': 'Mean Suitability (%)', 'shrink': 0.75, 'pad': 0.02} if k == 0 else None
            )
            
            # Label plant
            state_plants = plants_gdf[plants_gdf['geometry'].apply(lambda g: any(g.distance(cg) < 40000 for cg in state_cands.geometry))]
            if len(state_plants) > 0:
                ax_sub.scatter(
                    state_plants.geometry.x,
                    state_plants.geometry.y,
                    color="#ff3300",
                    marker="*",
                    s=150,
                    edgecolor="black",
                    linewidths=0.6,
                    zorder=5
                )
                for idx, row in state_plants.iterrows():
                    ax_sub.text(
                        row.geometry.x + 2000,
                        row.geometry.y + 2000,
                        row.Plant_Name,
                        color="black",
                        fontsize=7,
                        fontweight="bold",
                        zorder=6,
                        bbox=dict(boxstyle="round,pad=0.15", fc="#ffffff", ec="#808080", alpha=0.85, lw=0.4)
                    )
            
            # Zoom to candidates with buffer
            minx, miny, maxx, maxy = state_cands.total_bounds
            cx = (minx + maxx)/2.0
            cy = (miny + maxy)/2.0
            size_x = max(maxx - minx, 20000) * 1.5
            size_y = max(maxy - miny, 20000) * 1.5
            
            ax_sub.set_xlim(cx - size_x/2.0, cx + size_x/2.0)
            ax_sub.set_ylim(cy - size_y/2.0, cy + size_y/2.0)
            
            # Add scale bar for each subplot (local zoom scale - 10 km)
            # Position scale bar at bottom left of inset box
            sb_x = cx - size_x/2.0 + size_x * 0.1
            sb_y = cy - size_y/2.0 + size_y * 0.1
            draw_scale_bar(ax_sub, sb_x, sb_y, 10, label_offset=1200, font_sz=7)
            
        ax_sub.axis("off")
        ax_sub.set_title(title, color="black", fontsize=9, fontweight="bold", pad=8)
        
        # Style colorbar label and tick text size
        if k == 0 and len(fig.axes) > 4:
            fig.axes[4].tick_params(colors='black', labelsize=7)
            fig.axes[4].yaxis.label.set_color('black')
            fig.axes[4].yaxis.label.set_size(8)
            fig.axes[4].yaxis.label.set_weight('bold')

    out_img = os.path.join(MAPS_DIR, "map5_candidates.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#ffffff')
    plt.close()
    print(f"Saved Map 5 to: {out_img}")

if __name__ == "__main__":
    generate_map1()
    generate_map2()
    generate_map3()
    generate_map4()
    generate_map5()
    print("\n=== All Publication-Quality Maps Generated Successfully! ===")
