import os
import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
import rasterio
from shapely.geometry import box
import matplotlib.patches as mpatches

# Define paths
PROCESSED_DIR = os.path.join("data", "processed")
RAW_DIR = os.path.join("data", "raw")
MAPS_DIR = os.path.join("outputs", "maps")
os.makedirs(MAPS_DIR, exist_ok=True)

print("=== Starting Premium Map Previews Generation (v2) ===")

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

# -------------------------------------------------------------
# Map 1: Final Nuclear Desalination Suitability Map
# -------------------------------------------------------------
def generate_map1():
    print("\nGenerating Map 1: Final Suitability Map...")
    fig, ax = plt.subplots(figsize=(10, 12), facecolor='#0f0f14')
    ax.set_facecolor('#0f0f14')
    
    # Plot India base
    if len(india) > 0:
        india.plot(ax=ax, color='#181822', edgecolor='#2d2d3d', linewidth=0.8, zorder=1)
    if len(coastline) > 0:
        coastline.plot(ax=ax, color='#1a3a5a', linewidth=1, alpha=0.5, zorder=2)
        
    # Load Suitability Zones vector to plot them as visible points (centroids) at the country scale
    zones_path = os.path.join(PROCESSED_DIR, "desalination_suitability_zones_mcda_v2.shp")
    if os.path.exists(zones_path):
        zones = gpd.read_file(zones_path)
        if len(zones) > 0:
            # We plot the centroids of the suitability grid cells as points with a larger size
            # so they are clearly visible at the national scale.
            centroids = zones.geometry.centroid
            sc = ax.scatter(
                centroids.x,
                centroids.y,
                c=zones['suitabilit'],
                cmap="RdYlGn",
                s=20, # marker size
                edgecolors='none',
                zorder=4,
                vmin=0,
                vmax=100
            )
            cbar = fig.colorbar(sc, ax=ax, shrink=0.5, pad=0.02)
            cbar.set_label("Suitability Score (%)", color="white", fontsize=10)
            cbar.ax.yaxis.set_tick_params(color="white", labelcolor="white")
            
    # Highlight top 10 candidate regions
    candidates_path = os.path.join(PROCESSED_DIR, "top_10_candidate_regions.shp")
    if os.path.exists(candidates_path):
        candidates = gpd.read_file(candidates_path)
        # Buffer candidates slightly for visibility on national map
        candidates_buffered = candidates.geometry.buffer(10000)
        gpd.GeoSeries(candidates_buffered, crs="EPSG:7755").plot(
            ax=ax, facecolor='none', edgecolor='#ffff00', linewidth=1.2, zorder=5, label="Top 10 Candidates"
        )
        
    # Plot Nuclear Plants
    if len(plants_gdf) > 0:
        ax.scatter(
            plants_gdf.geometry.x,
            plants_gdf.geometry.y,
            color="#ff3300",
            marker="*",
            s=180,
            edgecolor="white",
            linewidths=1.0,
            zorder=6,
            label="Nuclear Plants"
        )
        for idx, row in plants_gdf.iterrows():
            ax.text(
                row.geometry.x + 15000,
                row.geometry.y + 15000,
                row.Plant_Name,
                color="white",
                fontsize=8,
                zorder=7,
                bbox=dict(boxstyle="round,pad=0.2", fc="#0f0f14", ec="#2d2d3d", alpha=0.8)
            )

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("FINAL NUCLEAR DESALINATION SUITABILITY MAP OF INDIA", color="white", fontsize=12, fontweight="bold", pad=15)
    
    # Custom legend
    yellow_patch = mpatches.Patch(edgecolor='#ffff00', facecolor='none', linewidth=1.5, label='Top 10 Siting Regions')
    star_marker = plt.Line2D([0], [0], marker='*', color='#ff3300', label='Nuclear Power Plants', markerfacecolor='#ff3300', markersize=12, markeredgecolor='white', linestyle='')
    ax.legend(handles=[star_marker, yellow_patch], loc="lower left", facecolor="#181822", edgecolor="#2d2d3d", labelcolor="white", fontsize=9)
    
    out_img = os.path.join(MAPS_DIR, "map1_final_suitability.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#0f0f14')
    plt.close()
    print(f"Saved Map 1 to: {out_img}")

# -------------------------------------------------------------
# Map 2: Nuclear Proximity Score
# -------------------------------------------------------------
def generate_map2():
    print("\nGenerating Map 2: Nuclear Proximity Score Map...")
    fig, ax = plt.subplots(figsize=(10, 12), facecolor='#0f0f14')
    ax.set_facecolor('#0f0f14')
    
    if len(india) > 0:
        india.plot(ax=ax, color='#181822', edgecolor='#2d2d3d', linewidth=0.8, zorder=1)
        
    # Render actual 25 km vector buffer circles around nuclear plants
    if len(plants_gdf) > 0:
        print("Rendering 25 km buffer zones around nuclear plants...")
        buffers = plants_gdf.geometry.buffer(25000)
        
        # Plot filled buffer zones
        gpd.GeoSeries(buffers, crs="EPSG:7755").plot(
            ax=ax, facecolor='#ff5500', edgecolor='#ff5500', alpha=0.15, zorder=2, label="25 km Buffer"
        )
        # Plot dashed border lines for the buffer zones
        gpd.GeoSeries(buffers, crs="EPSG:7755").plot(
            ax=ax, facecolor='none', edgecolor='#ff3300', linewidth=1.0, linestyle='--', zorder=3
        )
        
        # Plot plants
        ax.scatter(
            plants_gdf.geometry.x,
            plants_gdf.geometry.y,
            color="#ff3300",
            marker="*",
            s=180,
            edgecolor="white",
            linewidths=1.0,
            zorder=6,
            label="Nuclear Plants"
        )
        
        for idx, row in plants_gdf.iterrows():
            ax.text(
                row.geometry.x + 15000,
                row.geometry.y + 15000,
                row.Plant_Name,
                color="white",
                fontsize=8,
                zorder=7,
                bbox=dict(boxstyle="round,pad=0.2", fc="#0f0f14", ec="#2d2d3d", alpha=0.8)
            )

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("NUCLEAR PROXIMITY CO-LOCATION ZONES (25 KM BUFFER)", color="white", fontsize=12, fontweight="bold", pad=15)
    
    # Custom legend
    orange_patch = mpatches.Patch(facecolor='#ff5500', edgecolor='#ff3300', alpha=0.3, linestyle='--', label='25 km Thermal Coupling Zone')
    ax.legend(handles=[orange_patch], loc="lower left", facecolor="#181822", edgecolor="#2d2d3d", labelcolor="white", fontsize=9)
    
    out_img = os.path.join(MAPS_DIR, "map2_nuclear_proximity.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#0f0f14')
    plt.close()
    print(f"Saved Map 2 to: {out_img}")

# -------------------------------------------------------------
# Map 3: Water Stress & Groundwater Depletion Map
# -------------------------------------------------------------
def generate_map3():
    print("\nGenerating Map 3: Water Stress Map...")
    fig, ax = plt.subplots(figsize=(10, 12), facecolor='#0f0f14')
    ax.set_facecolor('#0f0f14')
    
    if len(india) > 0:
        india.plot(ax=ax, color='#181822', edgecolor='#2d2d3d', linewidth=0.8, zorder=1)
        
    water_stress_path = os.path.join(PROCESSED_DIR, "india_water_stress_projected.shp")
    if os.path.exists(water_stress_path):
        ws = gpd.read_file(water_stress_path)
        ws.plot(
            column="bws_score",
            ax=ax,
            cmap="YlOrRd",
            legend=True,
            legend_kwds={'shrink': 0.5, 'label': 'Baseline Water Stress Score (0-5)'},
            zorder=2
        )
        fig.axes[1].tick_params(colors='white')
        fig.axes[1].yaxis.label.set_color('white')

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("REGIONAL BASELINE WATER STRESS IN INDIA", color="white", fontsize=12, fontweight="bold", pad=15)
    
    out_img = os.path.join(MAPS_DIR, "map3_water_stress.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#0f0f14')
    plt.close()
    print(f"Saved Map 3 to: {out_img}")

# -------------------------------------------------------------
# Map 4: Constraint Map
# -------------------------------------------------------------
def generate_map4():
    print("\nGenerating Map 4: Constraint Map...")
    fig, ax = plt.subplots(figsize=(10, 12), facecolor='#0f0f14')
    ax.set_facecolor('#0f0f14')
    
    if len(india) > 0:
        india.plot(ax=ax, color='#181822', edgecolor='#2d2d3d', linewidth=0.8, zorder=1)
        
    # Plot Forests (Green)
    forests_path = os.path.join(PROCESSED_DIR, "india_forests.shp")
    if os.path.exists(forests_path):
        forests = gpd.read_file(forests_path)
        forests.plot(ax=ax, color='#2d7f34', alpha=0.5, zorder=2)
        
    # Plot Protected Areas (Red)
    pa_path = os.path.join(PROCESSED_DIR, "india_protected_areas.shp")
    if os.path.exists(pa_path):
        pa = gpd.read_file(pa_path)
        pa.plot(ax=ax, color='#d62728', alpha=0.6, zorder=3)
        
    # Plot Ramsar Wetlands (Blue)
    ramsar_path = os.path.join(PROCESSED_DIR, "india_ramsar_wetlands.shp")
    if os.path.exists(ramsar_path):
        ramsar = gpd.read_file(ramsar_path)
        ramsar.plot(ax=ax, color='#1f77b4', alpha=0.6, zorder=4)
        
    # Plot CRZ 500m inland buffer (Pink)
    if len(coastline) > 0:
        crz_buffer = coastline.geometry.buffer(15000) # Buffer slightly exaggerated for country-scale visibility
        gpd.GeoSeries(crz_buffer, crs="EPSG:7755").plot(ax=ax, color='#e377c2', alpha=0.4, zorder=2)

    ax.set_xlim(plot_bounds[0], plot_bounds[1])
    ax.set_ylim(plot_bounds[2], plot_bounds[3])
    ax.axis("off")
    ax.set_title("CUMULATIVE ENVIRONMENTAL & REGULATORY CONSTRAINT MAP", color="white", fontsize=12, fontweight="bold", pad=15)
    
    forest_patch = mpatches.Patch(color='#2d7f34', alpha=0.5, label='Reserved Forests')
    pa_patch = mpatches.Patch(color='#d62728', alpha=0.6, label='Protected Areas')
    ramsar_patch = mpatches.Patch(color='#1f77b4', alpha=0.6, label='Ramsar Wetlands')
    crz_patch = mpatches.Patch(color='#e377c2', alpha=0.4, label='CRZ Buffer Zone')
    
    ax.legend(handles=[forest_patch, pa_patch, ramsar_patch, crz_patch], loc="lower left", facecolor="#181822", edgecolor="#2d2d3d", labelcolor="white", fontsize=9)
    
    out_img = os.path.join(MAPS_DIR, "map4_constraints.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#0f0f14')
    plt.close()
    print(f"Saved Map 4 to: {out_img}")

# -------------------------------------------------------------
# Map 5: Top Candidate Regions (Multi-Panel Zoom-In)
# -------------------------------------------------------------
def generate_map5():
    print("\nGenerating Map 5: Top Candidate Regions (Multi-Panel)...")
    
    # Create a 2x3 layout: left panel is India (spans 2 rows), right panels are local zooms
    fig = plt.figure(figsize=(15, 12), facecolor='#0f0f14')
    
    gs = fig.add_gridspec(3, 2, width_ratios=[1.2, 1.0], hspace=0.3, wspace=0.1)
    
    # 1. Main National Map (Left)
    ax_main = fig.add_subplot(gs[:, 0], facecolor='#0f0f14')
    if len(india) > 0:
        india.plot(ax=ax_main, color='#181822', edgecolor='#2d2d3d', linewidth=0.8, zorder=1)
    if len(coastline) > 0:
        coastline.plot(ax=ax_main, color='#1a3a5a', linewidth=1, alpha=0.5, zorder=2)
        
    candidates_path = os.path.join(PROCESSED_DIR, "top_10_candidate_regions.shp")
    if os.path.exists(candidates_path):
        candidates = gpd.read_file(candidates_path)
        
        # Plot candidates as dots on the main map so they are visible
        centroids = candidates.geometry.centroid
        ax_main.scatter(
            centroids.x, centroids.y,
            c=candidates['mean_score'],
            cmap="RdYlGn",
            s=80,
            edgecolors='yellow',
            linewidths=1.0,
            zorder=4
        )
        
        # Add labels
        for idx, row in candidates.iterrows():
            cen = row.geometry.centroid
            ax_main.text(
                cen.x + 20000,
                cen.y + 20000,
                str(int(row.reg_id)),
                color="yellow",
                fontsize=9,
                fontweight="bold",
                zorder=5
            )
            
    if len(plants_gdf) > 0:
        ax_main.scatter(
            plants_gdf.geometry.x,
            plants_gdf.geometry.y,
            color="#ff3300",
            marker="*",
            s=120,
            edgecolor="white",
            zorder=3
        )
        
    ax_main.set_xlim(plot_bounds[0], plot_bounds[1])
    ax_main.set_ylim(plot_bounds[2], plot_bounds[3])
    ax_main.axis("off")
    ax_main.set_title("CANDIDATE SITING REGIONS INDEX", color="white", fontsize=12, fontweight="bold", pad=15)
    
    # 2. Zoom insets on the right
    states = ["West Bengal", "Maharashtra", "Tamil Nadu"]
    titles = ["A: WEST BENGAL (Haripur Site)", "B: MAHARASHTRA (Tarapur Site)", "C: TAMIL NADU (Madras Site)"]
    
    for k, (state, title) in enumerate(zip(states, titles)):
        ax_sub = fig.add_subplot(gs[k, 1], facecolor='#0f0f14')
        
        if len(india) > 0:
            india.plot(ax=ax_sub, color='#181822', edgecolor='#2d2d3d', linewidth=0.8, zorder=1)
        if len(coastline) > 0:
            coastline.plot(ax=ax_sub, color='#0099ff', linewidth=1.5, alpha=0.6, zorder=2)
            
        # Plot candidates for this state, colored by mean suitability
        state_cands = candidates[candidates['state'] == state]
        if len(state_cands) > 0:
            state_cands.plot(
                column="mean_score",
                ax=ax_sub,
                cmap="RdYlGn",
                vmin=55,
                vmax=75,
                edgecolor='#ffff00',
                linewidth=1.5,
                zorder=4,
                legend=True if k == 0 else False,
                legend_kwds={'label': 'Mean Suitability (%)', 'shrink': 0.8} if k == 0 else None
            )
            
            # Label plant
            state_plants = plants_gdf[plants_gdf['geometry'].apply(lambda g: any(g.distance(cg) < 30000 for cg in state_cands.geometry))]
            if len(state_plants) > 0:
                ax_sub.scatter(
                    state_plants.geometry.x,
                    state_plants.geometry.y,
                    color="#ff3300",
                    marker="*",
                    s=180,
                    edgecolor="white",
                    zorder=5
                )
                for idx, row in state_plants.iterrows():
                    ax_sub.text(
                        row.geometry.x + 1000,
                        row.geometry.y + 1000,
                        row.Plant_Name,
                        color="white",
                        fontsize=8,
                        zorder=6,
                        bbox=dict(boxstyle="round,pad=0.1", fc="#0f0f14", ec="#2d2d3d", alpha=0.8)
                    )
            
            # Zoom to candidates with buffer
            minx, miny, maxx, maxy = state_cands.total_bounds
            # Buffer by 15 km (15000m)
            ax_sub.set_xlim(minx - 15000, maxx + 15000)
            ax_sub.set_ylim(miny - 15000, maxy + 15000)
            
        ax_sub.axis("off")
        ax_sub.set_title(title, color="white", fontsize=10, fontweight="bold", pad=10)
        
        # Style colorbar if present
        if k == 0 and len(fig.axes) > 4:
            fig.axes[4].tick_params(colors='white')
            fig.axes[4].yaxis.label.set_color('white')

    out_img = os.path.join(MAPS_DIR, "map5_candidates.png")
    plt.savefig(out_img, dpi=300, bbox_inches="tight", facecolor='#0f0f14')
    plt.close()
    print(f"Saved Map 5 to: {out_img}")

if __name__ == "__main__":
    generate_map1()
    generate_map2()
    generate_map3()
    generate_map4()
    generate_map5()
    print("\n=== All Map Previews Generated Successfully! ===")
