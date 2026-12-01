import os
import math
import numpy as np
import pandas as pd

# Define paths for outputs
RASTER_DIR = os.path.join("outputs", "rasters")
MAP_DIR = os.path.join("outputs", "maps")
os.makedirs(RASTER_DIR, exist_ok=True)
os.makedirs(MAP_DIR, exist_ok=True)

# 1. Input Data
# Existing nuclear power plants in India (provided by user)
NUCLEAR_PLANTS = [
    {"name": "Kudankulam", "state": "Tamil Nadu", "units": 2, "capacity_mw": 2000, "lat": 8.1689, "lon": 77.7126},
    {"name": "Tarapur", "state": "Maharashtra", "units": 4, "capacity_mw": 1400, "lat": 19.8294, "lon": 72.6617},
    {"name": "Rajasthan (RAPS)", "state": "Rajasthan", "units": 6, "capacity_mw": 1180, "lat": 24.8747, "lon": 75.6189},
    {"name": "Kakrapar", "state": "Gujarat", "units": 4, "capacity_mw": 1140, "lat": 21.2384, "lon": 73.3489},
    {"name": "Kaiga", "state": "Karnataka", "units": 4, "capacity_mw": 880, "lat": 14.8653, "lon": 74.4396},
    {"name": "Madras (MAPS)", "state": "Tamil Nadu", "units": 2, "capacity_mw": 440, "lat": 12.5575, "lon": 80.1750},
    {"name": "Narora", "state": "Uttar Pradesh", "units": 2, "capacity_mw": 440, "lat": 28.1560, "lon": 78.4089}
]

# Approximated coastline coordinates of India for demo distance analysis
COASTLINE_POINTS = [
    {"name": "Lakhpat, GJ", "lat": 23.83, "lon": 68.61},
    {"name": "Dwarka, GJ", "lat": 22.24, "lon": 68.97},
    {"name": "Porbandar, GJ", "lat": 21.64, "lon": 69.60},
    {"name": "Diu, DD", "lat": 20.71, "lon": 70.98},
    {"name": "Mumbai, MH", "lat": 18.97, "lon": 72.82},
    {"name": "Ratnagiri, MH", "lat": 16.99, "lon": 73.28},
    {"name": "Panaji, GA", "lat": 15.49, "lon": 73.81},
    {"name": "Mangalore, KA", "lat": 12.87, "lon": 74.84},
    {"name": "Kochi, KL", "lat": 9.93, "lon": 76.27},
    {"name": "Kanyakumari, TN", "lat": 8.08, "lon": 77.54},
    {"name": "Tuticorin, TN", "lat": 8.81, "lon": 78.14},
    {"name": "Chennai, TN", "lat": 13.08, "lon": 80.27},
    {"name": "Nellore, AP", "lat": 14.45, "lon": 80.02},
    {"name": "Machilipatnam, AP", "lat": 16.18, "lon": 81.13},
    {"name": "Visakhapatnam, AP", "lat": 17.68, "lon": 83.22},
    {"name": "Puri, OD", "lat": 19.81, "lon": 85.83},
    {"name": "Balasore, OD", "lat": 21.50, "lon": 86.93},
    {"name": "Kolkata, WB", "lat": 21.80, "lon": 88.30}
]

# 2. Math Utility: Haversine distance for spheres (Great-Circle Distance)
def haversine_distance_grid(lat_grid, lon_grid, lat_target, lon_target):
    """
    Computes distance in km from a target point (lat_target, lon_target)
    to a 2D grid of latitude and longitude coordinates.
    """
    R = 6371.0  # Earth's radius in km
    
    # Convert degrees to radians
    lat1 = np.radians(lat_grid)
    lon1 = np.radians(lon_grid)
    lat2 = np.radians(lat_target)
    lon2 = np.radians(lon_target)
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = np.sin(dlat / 2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2.0)**2
    c = 2.0 * np.arcsin(np.sqrt(a))
    
    return R * c

# 3. Define Grid over India Bounding Box
# Extent of India: Lat 6 to 36 North, Lon 68 to 98 East
MIN_LAT, MAX_LAT = 6.0, 36.0
MIN_LON, MAX_LON = 68.0, 98.0

# Resolution: let's choose 300x300 cells (~10km spacing) for speed and simplicity.
# This can be scaled up to 600x600 or 1200x1200 for higher resolution.
NROWS = 300
NCOLS = 300

# Cell size in degrees
CELLSIZE_LAT = (MAX_LAT - MIN_LAT) / NROWS
CELLSIZE_LON = (MAX_LON - MIN_LON) / NCOLS

print(f"Creating spatial analysis grid of size {NROWS}x{NCOLS} cells...")
print(f"Cell size: {CELLSIZE_LAT:.3f} degrees lat, {CELLSIZE_LON:.3f} degrees lon (~11 km)")

# Generate coordinate arrays
# Rows in GIS rasters usually start from the top-left (maximum latitude) and go down.
lats = np.linspace(MAX_LAT, MIN_LAT, NROWS)
lons = np.linspace(MIN_LON, MAX_LON, NCOLS)
lon_grid, lat_grid = np.meshgrid(lons, lats)

# 4. Proximity to Nuclear Power Plants (Factor 1)
print("Calculating distances to nearest nuclear power plants...")
min_dist_nuclear = np.full((NROWS, NCOLS), np.inf)

for plant in NUCLEAR_PLANTS:
    dist = haversine_distance_grid(lat_grid, lon_grid, plant["lat"], plant["lon"])
    min_dist_nuclear = np.minimum(min_dist_nuclear, dist)

# Standardize Proximity Score (0 to 100) based on user's defined decay weights
# 0 km: 100%
# 0-5 km: 85%
# 5-10 km: 70%
# 10-15 km: 55%
# 15-20 km: 40%
# 20-25 km: 25%
# Beyond 25 km: 0%
nuclear_suitability = np.zeros((NROWS, NCOLS))
nuclear_suitability = np.where(min_dist_nuclear <= 25.0, 25.0, nuclear_suitability)
nuclear_suitability = np.where(min_dist_nuclear <= 20.0, 40.0, nuclear_suitability)
nuclear_suitability = np.where(min_dist_nuclear <= 15.0, 55.0, nuclear_suitability)
nuclear_suitability = np.where(min_dist_nuclear <= 10.0, 70.0, nuclear_suitability)
nuclear_suitability = np.where(min_dist_nuclear <= 5.0, 85.0, nuclear_suitability)
nuclear_suitability = np.where(min_dist_nuclear <= 0.1, 100.0, nuclear_suitability) # Extremely close

# 5. Proximity to Coastline (Factor 2)
print("Calculating distances to nearest coastal access points...")
min_dist_coast = np.full((NROWS, NCOLS), np.inf)

for pt in COASTLINE_POINTS:
    dist = haversine_distance_grid(lat_grid, lon_grid, pt["lat"], pt["lon"])
    min_dist_coast = np.minimum(min_dist_coast, dist)

# Standardize Coastal Proximity Score (0 to 100)
# Desalination plants need ocean water. Proximity is highly desirable.
# 0-5 km: 100
# 5-10 km: 90
# 10-20 km: 70
# 20-50 km: 40
# 50-100 km: 10
# >100 km: 0
coastal_suitability = np.zeros((NROWS, NCOLS))
coastal_suitability = np.where(min_dist_coast <= 100.0, 10.0, coastal_suitability)
coastal_suitability = np.where(min_dist_coast <= 50.0, 40.0, coastal_suitability)
coastal_suitability = np.where(min_dist_coast <= 20.0, 70.0, coastal_suitability)
coastal_suitability = np.where(min_dist_coast <= 10.0, 90.0, coastal_suitability)
coastal_suitability = np.where(min_dist_coast <= 5.0, 100.0, coastal_suitability)

# 6. Constraint Mapping (Exclusion Zone)
# Exclusion Constraint: Desalination plants are not viable beyond 100 km from the ocean.
# 1 = Suitable (within 100km), 0 = Excluded (beyond 100km)
coastal_constraint = np.where(min_dist_coast <= 100.0, 1, 0)

# 7. MCDA Weighted Overlay
# Let's combine the layers:
# Final Score = (Nuclear_Suitability * Weight_N + Coastal_Suitability * Weight_C) * Constraint_C
# Weight for Nuclear Proximity: 60% (Since nuclear thermal coupling is the defining factor)
# Weight for Coastal Proximity: 40% (Since pumping costs increase dramatically with distance)
W_NUCLEAR = 0.60
W_COAST = 0.40

print("Executing Multi-Criteria Overlay...")
final_suitability = (
    (nuclear_suitability * W_NUCLEAR) + 
    (coastal_suitability * W_COAST)
) * coastal_constraint

# 8. Export to Esri ASCII Grid Rasters (.asc)
# This format is open and readable by any GIS software (including QGIS) without any driver dependencies.
def write_ascii_grid(filename, data, xll, yll, cellsize, nodata=-9999):
    nrows, ncols = data.shape
    filepath = os.path.join(RASTER_DIR, filename)
    with open(filepath, "w") as f:
        f.write(f"ncols         {ncols}\n")
        f.write(f"nrows         {nrows}\n")
        f.write(f"xllcorner     {xll:.6f}\n")
        f.write(f"yllcorner     {yll:.6f}\n")
        f.write(f"cellsize      {cellsize:.6f}\n")
        f.write(f"NODATA_value  {nodata}\n")
        
        # Replace NaNs or Infs with nodata if any
        data_clean = np.where(np.isnan(data) | np.isinf(data), nodata, data)
        
        for row in data_clean:
            f.write(" ".join(map(str, row)) + "\n")
    print(f"Raster exported successfully to: {filepath}")

# Write raw factors, standardized scores, and the final output
write_ascii_grid("nuclear_distance_km.asc", min_dist_nuclear, MIN_LON, MIN_LAT, CELLSIZE_LON)
write_ascii_grid("nuclear_suitability.asc", nuclear_suitability, MIN_LON, MIN_LAT, CELLSIZE_LON)
write_ascii_grid("coastal_suitability.asc", coastal_suitability, MIN_LON, MIN_LAT, CELLSIZE_LON)
write_ascii_grid("final_desalination_suitability.asc", final_suitability, MIN_LON, MIN_LAT, CELLSIZE_LON)

# 9. Optional Preview Plotting using Matplotlib
try:
    import matplotlib.pyplot as plt
    print("Generating preview map image using Matplotlib...")
    
    plt.figure(figsize=(10, 8))
    # Plot final suitability grid
    # Mask out 0 value zones (excluded) for better visual representation
    masked_suitability = np.where(final_suitability > 0, final_suitability, np.nan)
    
    im = plt.imshow(masked_suitability, extent=[MIN_LON, MAX_LON, MIN_LAT, MAX_LAT], cmap="viridis", vmin=0, vmax=100)
    plt.colorbar(im, label="Desalination Suitability Score (%)")
    
    # Plot nuclear plants as red stars
    np_lons = [p["lon"] for p in NUCLEAR_PLANTS]
    np_lats = [p["lat"] for p in NUCLEAR_PLANTS]
    plt.scatter(np_lons, np_lats, color="red", marker="*", s=150, edgecolor="black", label="Nuclear Power Plants")
    
    # Plot coastline approximation points as blue circles
    c_lons = [p["lon"] for p in COASTLINE_POINTS]
    c_lats = [p["lat"] for p in COASTLINE_POINTS]
    plt.scatter(c_lons, c_lats, color="blue", marker="o", s=30, label="Approx. Coastline Points")
    
    plt.title("Nuclear Desalination Suitability Index Preview (India)")
    plt.xlabel("Longitude (°E)")
    plt.ylabel("Latitude (°N)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    
    preview_path = os.path.join(MAP_DIR, "suitability_map_preview.png")
    plt.savefig(preview_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Map preview saved successfully to: {preview_path}")
    
except ImportError:
    print("Matplotlib not detected. Skipping plot generation. (You can install it with: pip install matplotlib)")

print("\n--- Data Management & Analysis Pipeline Complete ---")
print("What to do next:")
print("1. Launch QGIS.")
print("2. Drag and drop 'outputs/rasters/final_desalination_suitability.asc' into QGIS.")
print("3. Add a basemap of India (using QuickMapServices plugin or vector boundary file).")
print("4. Double-click the raster in QGIS -> Symbology -> Render type -> 'Singleband pseudocolor' to apply a beautiful color gradient.")
