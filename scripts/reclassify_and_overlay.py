import os
import sys
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
import geopandas as gpd
from shapely.geometry import box

# Define paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

def reclassify_nuclear(dist_nuclear):
    # Close = high suitability. Must be co-located with nuclear plant (steam/power coupling)
    # Target: 0-25 km buffer
    score = np.zeros_like(dist_nuclear)
    score = np.where(dist_nuclear <= 25000.0, 15.0, score)
    score = np.where(dist_nuclear <= 20000.0, 40.0, score)
    score = np.where(dist_nuclear <= 15000.0, 65.0, score)
    score = np.where(dist_nuclear <= 10000.0, 85.0, score)
    score = np.where(dist_nuclear <= 5000.0, 100.0, score)
    return score

def reclassify_coastline(dist_coast):
    # Close to coast = high suitability (reduces intake pipeline costs & pumping energy)
    score = np.zeros_like(dist_coast)
    score = np.where(dist_coast <= 100000.0, 10.0, score)
    score = np.where(dist_coast <= 50000.0, 40.0, score)
    score = np.where(dist_coast <= 20000.0, 70.0, score)
    score = np.where(dist_coast <= 10000.0, 90.0, score)
    score = np.where(dist_coast <= 5000.0, 100.0, score)
    return score

def reclassify_roads(dist_roads):
    # Transport accessibility
    score = np.zeros_like(dist_roads)
    score = np.where(dist_roads <= 20000.0, 20.0, score)
    score = np.where(dist_roads <= 10000.0, 50.0, score)
    score = np.where(dist_roads <= 5000.0, 80.0, score)
    score = np.where(dist_roads <= 2000.0, 100.0, score)
    return score

def reclassify_ports(dist_ports):
    # Port proximity for large equipment shipping
    score = np.zeros_like(dist_ports)
    score = np.where(dist_ports > 50000.0, 10.0, score)
    score = np.where(dist_ports <= 50000.0, 50.0, score)
    score = np.where(dist_ports <= 25000.0, 80.0, score)
    score = np.where(dist_ports <= 10000.0, 100.0, score)
    return score

def reclassify_dem(dem):
    # Lowlands are highly suitable (reduces static lift pumping head)
    score = np.zeros_like(dem)
    score = np.where(dem <= 500.0, 30.0, score)
    score = np.where(dem <= 250.0, 60.0, score)
    score = np.where(dem <= 100.0, 85.0, score)
    score = np.where(dem <= 50.0, 100.0, score)
    return score

def reclassify_slope(slope):
    # Flat terrain is required for large heavy structures
    score = np.zeros_like(slope)
    score = np.where(slope <= 15.0, 30.0, score)
    score = np.where(slope <= 10.0, 60.0, score)
    score = np.where(slope <= 5.0, 85.0, score)
    score = np.where(slope <= 2.0, 100.0, score)
    return score

def main():
    print("=== Multi-Criteria Decision Analysis (MCDA) Suitability Overlay (v2) ===")
    
    # 1. Open Master DEM to establish grid properties
    dem_path = os.path.join(PROCESSED_DIR, "india_dem.tif")
    if not os.path.exists(dem_path):
        print(f"Error: DEM raster missing at {dem_path}")
        return
        
    with rasterio.open(dem_path) as dem_src:
        transform = dem_src.transform
        width = dem_src.width
        height = dem_src.height
        nodata = dem_src.nodata
        meta = dem_src.meta.copy()
        
        # Load raw raster data arrays
        print("Loading raster factor layers...")
        dem_data = dem_src.read(1)
        
        slope_path = os.path.join(PROCESSED_DIR, "india_slope.tif")
        with rasterio.open(slope_path) as src:
            slope_data = src.read(1)
            
        pop_path = os.path.join(PROCESSED_DIR, "india_population_projected.tif")
        pop_data = np.zeros((height, width), dtype=np.float32)
        with rasterio.open(pop_path) as src:
            reproject(
                source=rasterio.band(src, 1),
                destination=pop_data,
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=meta['crs'],
                resampling=Resampling.bilinear
            )
            
        # Load distance rasters
        dist_nuclear_path = os.path.join(PROCESSED_DIR, "india_nuclear_distance.tif")
        with rasterio.open(dist_nuclear_path) as src:
            dist_nuclear = src.read(1)
            
        dist_coast_path = os.path.join(PROCESSED_DIR, "india_coastline_distance.tif")
        with rasterio.open(dist_coast_path) as src:
            dist_coast = src.read(1)
            
        dist_roads_path = os.path.join(PROCESSED_DIR, "india_roads_distance.tif")
        with rasterio.open(dist_roads_path) as src:
            dist_roads = src.read(1)
            
        dist_ports_path = os.path.join(PROCESSED_DIR, "india_ports_distance.tif")
        with rasterio.open(dist_ports_path) as src:
            dist_ports = src.read(1)

        # 2. Load and reproject EarthEnv cropland and barren land rasters
        print("Loading and reprojecting cropland and barren land layers...")
        cropland_path = os.path.join(RAW_DIR, "landcover", "cropland.tif")
        cropland_data = np.zeros((height, width), dtype=np.float32)
        if os.path.exists(cropland_path):
            with rasterio.open(cropland_path) as src:
                reproject(
                    source=rasterio.band(src, 1),
                    destination=cropland_data,
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=meta['crs'],
                    resampling=Resampling.bilinear
                )
        else:
            print(f"Error: Cropland raster missing at {cropland_path}")
            return
            
        barren_path = os.path.join(RAW_DIR, "landcover", "barren.tif")
        barren_data = np.zeros((height, width), dtype=np.float32)
        if os.path.exists(barren_path):
            with rasterio.open(barren_path) as src:
                reproject(
                    source=rasterio.band(src, 1),
                    destination=barren_data,
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=meta['crs'],
                    resampling=Resampling.bilinear
                )
        else:
            print(f"Error: Barren raster missing at {barren_path}")
            return

        # 3. Rasterize vector layers and build exclusion masks
        print("Rasterizing exclusion masks (Forests, Protected Areas, Ramsar wetlands)...")
        # Initialize masks: 1 = Suitable, 0 = Excluded
        forest_mask = np.ones((height, width), dtype=np.uint8)
        forests_path = os.path.join(PROCESSED_DIR, "india_forests.shp")
        if os.path.exists(forests_path):
            forests = gpd.read_file(forests_path)
            forest_mask = rasterize(
                [(geom, 0) for geom in forests.geometry if geom is not None],
                out_shape=(height, width), transform=transform, fill=1, dtype=np.uint8
            )
            
        pa_mask = np.ones((height, width), dtype=np.uint8)
        pa_path = os.path.join(PROCESSED_DIR, "india_protected_areas.shp")
        if os.path.exists(pa_path):
            pa = gpd.read_file(pa_path)
            pa_mask = rasterize(
                [(geom, 0) for geom in pa.geometry if geom is not None],
                out_shape=(height, width), transform=transform, fill=1, dtype=np.uint8
            )
            
        ramsar_mask = np.ones((height, width), dtype=np.uint8)
        ramsar_path = os.path.join(PROCESSED_DIR, "india_ramsar_wetlands.shp")
        if os.path.exists(ramsar_path):
            ramsar = gpd.read_file(ramsar_path)
            ramsar_mask = rasterize(
                [(geom, 0) for geom in ramsar.geometry if geom is not None],
                out_shape=(height, width), transform=transform, fill=1, dtype=np.uint8
            )
            
        # 4. Rasterize CRZ 500m inland buffer exclusion mask
        print("Rasterizing CRZ exclusion mask (500m coastline buffer)...")
        crz_mask = np.ones((height, width), dtype=np.uint8)
        coastline_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
        if os.path.exists(coastline_path):
            coastline_gdf = gpd.read_file(coastline_path)
            crz_buffer = coastline_gdf.geometry.buffer(500)
            crz_mask = rasterize(
                [(geom, 0) for geom in crz_buffer if geom is not None and not geom.is_empty],
                out_shape=(height, width), transform=transform, fill=1, dtype=np.uint8
            )
        else:
            print("Warning: Coastline shapefile not found, skipping CRZ mask.")

        # 5. Create cropland exclusion mask (exclude cells with > 50% cropland prevalence)
        print("Building agricultural land exclusion mask (cropland > 50%)...")
        crop_mask = np.where(cropland_data > 50.0, 0, 1).astype(np.uint8)

        print("Rasterizing water stress and groundwater attributes...")
        bws_raster = np.zeros((height, width), dtype=np.float32)
        gtd_raster = np.zeros((height, width), dtype=np.float32)
        
        water_stress_path = os.path.join(PROCESSED_DIR, "india_water_stress_projected.shp")
        if os.path.exists(water_stress_path):
            ws = gpd.read_file(water_stress_path)
            bws_shapes = [(geom, float(val)) for geom, val in zip(ws.geometry, ws.bws_score) if geom is not None and not np.isnan(val)]
            bws_raster = rasterize(bws_shapes, out_shape=(height, width), transform=transform, fill=0.0, dtype=np.float32)
            
            gtd_shapes = [(geom, float(val)) for geom, val in zip(ws.geometry, ws.gtd_score) if geom is not None and not np.isnan(val)]
            gtd_raster = rasterize(gtd_shapes, out_shape=(height, width), transform=transform, fill=0.0, dtype=np.float32)

        # 6. Calculate Reclassified Scores (0-100)
        print("Reclassifying and scoring criteria...")
        s_nuclear = reclassify_nuclear(dist_nuclear)
        s_coast = reclassify_coastline(dist_coast)
        s_roads = reclassify_roads(dist_roads)
        s_ports = reclassify_ports(dist_ports)
        s_dem = reclassify_dem(dem_data)
        s_slope = reclassify_slope(slope_data)
        
        # Water Scarcity Scores (bws_score & gtd_score are 0 to 5)
        s_bws = np.clip(bws_raster * 20.0, 0.0, 100.0)
        s_gtd = np.clip(gtd_raster * 20.0, 0.0, 100.0)
        
        # Water Demand Score (Population density)
        valid_pop = np.where(pop_data != nodata, pop_data, 0.0)
        s_pop = np.clip(valid_pop / 5.0, 0.0, 100.0)
        
        # Wasteland Suitability Score (direct percentage barren land 0-100)
        s_wasteland = np.clip(barren_data, 0.0, 100.0)

        # 7. Define Exclusion Mask (Constraints)
        print("Constructing final constraint masks...")
        inside_india = (dem_data != nodata) & (dem_data > -500.0)
        physical_limits = (dist_nuclear <= 25000.0) & (dist_coast <= 100000.0) & (dem_data <= 500.0) & (slope_data <= 15.0)
        
        exclusion_mask = (
            inside_india & 
            physical_limits & 
            (forest_mask == 1) & 
            (pa_mask == 1) & 
            (ramsar_mask == 1) & 
            (crz_mask == 1) & 
            (crop_mask == 1)
        )

        # 8. Weighted Linear Combination (WLC)
        # Weights:
        # - Nuclear Proximity: 30% (dominant)
        # - Seawater Access: 25% (critical)
        # - Baseline Water Stress: 10%
        # - Groundwater Depletion: 10%
        # - Population Demand: 10%
        # - Wasteland Suitability: 5% (NEW)
        # - Elevation: 2.5% (reduced from 5%)
        # - Slope: 2.5% (reduced from 5%)
        # - Roads proximity: 2.5%
        # - Ports proximity: 2.5%
        print("Calculating suitability index (WLC overlay with updated weights)...")
        wlc_score = (
            s_nuclear   * 0.30 +
            s_coast     * 0.25 +
            s_bws       * 0.10 +
            s_gtd       * 0.10 +
            s_pop       * 0.10 +
            s_wasteland * 0.05 +
            s_dem       * 0.025 +
            s_slope     * 0.025 +
            s_roads     * 0.025 +
            s_ports     * 0.025
        )
        
        # Apply binary constraint mask
        suitability_index = np.where(exclusion_mask, wlc_score, 0.0)
        suitability_index = np.where(inside_india, suitability_index, nodata)

        # 9. Save final raster with _v2 suffix to avoid QGIS file locking
        out_raster_path = os.path.join(PROCESSED_DIR, "desalination_suitability_index_mcda_v2.tif")
        meta.update({
            "dtype": "float32",
            "nodata": nodata
        })
        with rasterio.open(out_raster_path, "w", **meta) as dest:
            dest.write(suitability_index.astype(np.float32), 1)
        print(f"Saved final suitability index raster to: {out_raster_path}")

        # 10. Generate Vector Polygons for QGIS loading
        print("Generating suitability polygon vectors...")
        x = np.linspace(transform[2] + transform[0]/2, transform[2] + transform[0]*width - transform[0]/2, width)
        y = np.linspace(transform[5] + transform[4]/2, transform[5] + transform[4]*height - transform[4]/2, height)
        xx, yy = np.meshgrid(x, y)
        
        xx_flat = xx.flatten()
        yy_flat = yy.flatten()
        scores_flat = suitability_index.flatten()
        
        # Keep only cells where suitability is valid and greater than 0
        valid_indices = np.where((scores_flat > 0.0) & (scores_flat != nodata))[0]
        
        polygons = []
        suitability_values = []
        dx = abs(transform[0])
        dy = abs(transform[4])
        
        for idx in valid_indices:
            cx = xx_flat[idx]
            cy = yy_flat[idx]
            polygons.append(box(cx - dx/2, cy - dy/2, cx + dx/2, cy + dy/2))
            suitability_values.append(float(scores_flat[idx]))
            
        out_shp_path = os.path.join(PROCESSED_DIR, "desalination_suitability_zones_mcda_v2.shp")
        if len(polygons) > 0:
            gdf_out = gpd.GeoDataFrame({
                "suitability": suitability_values,
                "geometry": polygons
            }, crs="EPSG:7755")
            
            # Save to shapefile
            gdf_out.to_file(out_shp_path)
            print(f"Saved suitability polygon zones to: {out_shp_path}")
        else:
            print("Warning: No suitable areas found under current constraints.")

    print("\n--- Final MCDA Suitability Analysis Complete! ---")
    print(f"Files created/updated in data/processed/:")
    print(f" 1. Raster Index: {os.path.basename(out_raster_path)}")
    print(f" 2. Vector Shapefile: {os.path.basename(out_shp_path)}")

if __name__ == "__main__":
    main()
