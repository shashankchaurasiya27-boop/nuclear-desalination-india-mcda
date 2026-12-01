import os
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
import geopandas as gpd

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

def analyze_comparison():
    before_path = os.path.join(PROCESSED_DIR, "desalination_suitability_index_mcda.tif")
    after_path = os.path.join(PROCESSED_DIR, "desalination_suitability_index_mcda_v2.tif")
    
    if not os.path.exists(before_path):
        print(f"Error: Baseline suitability raster missing at {before_path}")
        return
        
    if not os.path.exists(after_path):
        print(f"Error: Recalculated suitability raster missing at {after_path}")
        return
        
    print("=== Loading Suitability Rasters ===")
    
    with rasterio.open(before_path) as src_before, rasterio.open(after_path) as src_after:
        before_data = src_before.read(1)
        after_data = src_after.read(1)
        nodata = src_before.nodata
        transform = src_before.transform
        width = src_before.width
        height = src_before.height
        meta = src_before.meta.copy()
        
        # Grid properties
        pixel_area_km2 = (transform[0] * abs(transform[4])) / 1e6 # in km2 (should be 1.0)
        
        # Valid study area mask (inside India)
        dem_path = os.path.join(PROCESSED_DIR, "india_dem.tif")
        with rasterio.open(dem_path) as dem_src:
            dem_data = dem_src.read(1)
        inside_india = (dem_data != nodata) & (dem_data > -500.0)
        
        # Suitable areas (suitability > 0)
        suitable_before = (before_data > 0.0) & (before_data != nodata)
        suitable_after = (after_data > 0.0) & (after_data != nodata)
        
        area_before_km2 = np.sum(suitable_before) * pixel_area_km2
        area_after_km2 = np.sum(suitable_after) * pixel_area_km2
        area_change_km2 = area_after_km2 - area_before_km2
        pct_change = (area_change_km2 / area_before_km2) * 100.0 if area_before_km2 > 0 else 0.0
        
        print("\n=== Overall Suitability Map Comparison (Before vs After) ===")
        print(f"Suitable Area Before: {area_before_km2:,.2f} sq km")
        print(f"Suitable Area After:  {area_after_km2:,.2f} sq km")
        print(f"Change in Area:       {area_change_km2:,.2f} sq km ({pct_change:+.2f}%)")
        
        # Mean suitability score of suitable cells
        mean_before = np.mean(before_data[suitable_before]) if np.any(suitable_before) else 0.0
        mean_after = np.mean(after_data[suitable_after]) if np.any(suitable_after) else 0.0
        print(f"Mean Suitability Score Before: {mean_before:.2f}%")
        print(f"Mean Suitability Score After:  {mean_after:.2f}%")
        
        # Quantify spatial differences
        diff = np.zeros_like(before_data)
        diff[inside_india] = after_data[inside_india] - before_data[inside_india]
        
        increased = (diff > 0.1) & inside_india
        decreased = (diff < -0.1) & inside_india
        excluded_now = suitable_before & ~suitable_after
        
        print(f"Area with increased suitability: {np.sum(increased) * pixel_area_km2:,.2f} sq km")
        print(f"Area with decreased suitability: {np.sum(decreased) * pixel_area_km2:,.2f} sq km")
        print(f"Area completely excluded now:    {np.sum(excluded_now) * pixel_area_km2:,.2f} sq km")
        
        # Save a difference raster for visualization in QGIS
        diff_path = os.path.join(PROCESSED_DIR, "suitability_difference.tif")
        meta.update(dtype="float32", nodata=-9999.0)
        diff_out = np.where(inside_india, diff, -9999.0)
        with rasterio.open(diff_path, "w", **meta) as dest:
            dest.write(diff_out.astype(np.float32), 1)
        print(f"Saved suitability difference raster to: {diff_path}")
        
        # 2. Quantify layers impact separately
        print("\n=== Quantifying Impact of Individual Layers ===")
        
        # A. CRZ Buffer (500m buffer from coastline)
        crz_mask = np.ones((height, width), dtype=np.uint8)
        coastline_path = os.path.join(PROCESSED_DIR, "india_coastline.shp")
        if os.path.exists(coastline_path):
            coastline_gdf = gpd.read_file(coastline_path)
            crz_buffer = coastline_gdf.geometry.buffer(500)
            crz_mask = rasterize(
                [(geom, 0) for geom in crz_buffer if geom is not None and not geom.is_empty],
                out_shape=(height, width), transform=transform, fill=1, dtype=np.uint8
            )
        
        # B. Cropland Exclusion (>50% cropland)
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
        crop_mask = np.where(cropland_data > 50.0, 0, 1).astype(np.uint8)
        
        # C. Wasteland Suitability (Barren Land prevalence)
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
        
        # Quantify exclusions on the "before" suitable area
        crz_excluded = suitable_before & (crz_mask == 0)
        crop_excluded = suitable_before & (crop_mask == 0)
        both_excluded = suitable_before & (crz_mask == 0) & (crop_mask == 0)
        
        crz_excluded_area = np.sum(crz_excluded) * pixel_area_km2
        crop_excluded_area = np.sum(crop_excluded) * pixel_area_km2
        both_excluded_area = np.sum(both_excluded) * pixel_area_km2
        total_excluded_area = np.sum(excluded_now) * pixel_area_km2
        
        print(f"1. Coastal Regulation Zone (CRZ) Impact:")
        print(f"   - Excluded area: {crz_excluded_area:,.2f} sq km of previously suitable land")
        print(f"2. Agricultural Land Exclusion Impact:")
        print(f"   - Excluded area: {crop_excluded_area:,.2f} sq km of previously suitable land")
        print(f"3. Combined Exclusions Overlap:")
        print(f"   - Excluded by both CRZ & Cropland: {both_excluded_area:,.2f} sq km")
        print(f"   - Net area lost to exclusions: {total_excluded_area:,.2f} sq km")
        
        # Wasteland suitability impact
        # How many of the remaining suitable cells received a wasteland suitability score > 20%?
        suitable_wasteland = suitable_after & (barren_data > 20.0)
        wasteland_cells_area = np.sum(suitable_wasteland) * pixel_area_km2
        avg_barren_prevalence = np.mean(barren_data[suitable_after]) if np.any(suitable_after) else 0.0
        
        print(f"4. Wasteland Suitability (Barren Land) Impact:")
        print(f"   - Average barren land prevalence in suitable zones: {avg_barren_prevalence:.2f}%")
        print(f"   - Area of suitable zones with >20% barren prevalence: {wasteland_cells_area:,.2f} sq km")
        
        # Save a CSV of these metrics
        report_path = os.path.join(PROCESSED_DIR, "criteria_impact_report.csv")
        metrics = pd.DataFrame([{
            "Metric": "Suitable Area Before (sq km)", "Value": area_before_km2
        }, {
            "Metric": "Suitable Area After (sq km)", "Value": area_after_km2
        }, {
            "Metric": "Area Change (sq km)", "Value": area_change_km2
        }, {
            "Metric": "Mean Suitability Before (%)", "Value": mean_before
        }, {
            "Metric": "Mean Suitability After (%)", "Value": mean_after
        }, {
            "Metric": "Excluded by CRZ (sq km)", "Value": crz_excluded_area
        }, {
            "Metric": "Excluded by Cropland (sq km)", "Value": crop_excluded_area
        }, {
            "Metric": "Excluded by Both (sq km)", "Value": both_excluded_area
        }, {
            "Metric": "Average Barren Prevalence in Suitable Zones (%)", "Value": avg_barren_prevalence
        }])
        metrics.to_csv(report_path, index=False)
        print(f"\nSaved detailed criteria impact report to: {report_path}")

if __name__ == "__main__":
    analyze_comparison()
