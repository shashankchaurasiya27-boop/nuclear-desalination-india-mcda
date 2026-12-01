# Data Catalog: India Nuclear Desalination Spatial Suitability Model

This document lists all datasets, raw sources, preprocessing steps, and weights used in the final Multi-Criteria Decision Analysis (MCDA) model for mapping nuclear desalination suitability in India.

---

## 1. Study Area & Baseline Layers

### Study Area Boundary (India ADM0)
* **Description:** National outline of India.
* **Source:** [geoBoundaries (IND ADM0)](https://www.geoboundaries.org/)
* **Original Format:** Shapefile (`EPSG:4326`)
* **Processed Format:** Shapefile (`EPSG:7755`) -> `india_boundary_projected.shp`

### Coastline of India
* **Description:** High-resolution vector coastline used to isolate seawater access.
* **Source:** [Natural Earth Physical Coastline (1:10m)](https://www.naturalearthdata.com/)
* **Original Format:** Shapefile (`EPSG:4326`)
* **Processed Format:** Shapefile (`EPSG:7755`) -> `india_coastline.shp` (Buffered by 10km for clipping)

### Rivers & Lakes (Surface Water)
* **Description:** Rivers and lakes centerlines used for local hydrographic mapping.
* **Source:** [Natural Earth Rivers & Lakes (1:10m)](https://www.naturalearthdata.com/)
* **Original Format:** Shapefile (`EPSG:4326`)
* **Processed Format:** Shapefile (`EPSG:7755`) -> `india_rivers.shp` & `india_lakes.shp`

---

## 2. MCDA Criteria Factor Layers (Reclassified 0 - 100)

### Factor 1: Nuclear Proximity (Steam/Power Coupling)
* **Why Needed:** Seawater desalination requires direct steam/electricity coupling from a co-located nuclear plant.
* **Source:** Compiled coordinate list of 7 active and 4 proposed coastal nuclear plants.
* **Processed Format:** GeoTIFF (`EPSG:7755`) -> `india_nuclear_distance.tif` (1 km resolution)
* **MCDA Weight:** **30.0%**
* **Reclassification Rules:** 
  * $0 - 5\text{ km} = 100$
  * $5 - 10\text{ km} = 85$
  * $10 - 15\text{ km} = 65$
  * $15 - 20\text{ km} = 40$
  * $20 - 25\text{ km} = 15$
  * $> 25\text{ km} = 0$ (Hard Exclusion)

### Factor 2: Seawater Accessibility (Coastline Distance)
* **Why Needed:** Direct proximity to seawater minimizes intake pipe length and head pumping costs.
* **Source:** Euclidean Distance Transform (EDT) calculated from `india_coastline.shp`.
* **Processed Format:** GeoTIFF (`EPSG:7755`) -> `india_coastline_distance.tif` (1 km resolution)
* **MCDA Weight:** **25.0%**
* **Reclassification Rules:**
  * $0 - 5\text{ km} = 100$
  * $5 - 10\text{ km} = 90$
  * $10 - 20\text{ km} = 70$
  * $20 - 50\text{ km} = 40$
  * $50 - 100\text{ km} = 10$
  * $> 100\text{ km} = 0$ (Hard Exclusion)

### Factor 3: Baseline Water Stress (BWS)
* **Why Needed:** Prioritizes areas with high baseline water stress (demand exceeding supply).
* **Source:** [WRI Aqueduct 3.0 Water Risk Atlas (2019)](https://www.wri.org/data/aqueduct-global-maps-31-data)
* **Original Format:** GeoPackage (`.gpkg` basins)
* **Processed Format:** Rasterized attributes (`EPSG:7755`) -> `bws_score` column in `india_water_stress_projected.shp`
* **MCDA Weight:** **10.0%**
* **Reclassification Rules:** Linear scaling based on BWS score ($0 - 5$ scale): $\text{Score} = \text{bws\_score} \times 20$

### Factor 4: Groundwater Depletion (GTD)
* **Why Needed:** Identifies regions with collapsing aquifers where desalination is a critical alternative.
* **Source:** WRI Aqueduct 3.0 Water Risk Atlas (2019)
* **Processed Format:** Rasterized attributes (`EPSG:7755`) -> `gtd_score` column in `india_water_stress_projected.shp`
* **MCDA Weight:** **10.0%**
* **Reclassification Rules:** Linear scaling based on GTD score ($0 - 5$ scale): $\text{Score} = \text{gtd\_score} \times 20$

### Factor 5: Water Demand (Population Density)
* **Why Needed:** Proximity to large municipal demand hubs centers.
* **Source:** [WorldPop India 2020 1km Resolution](https://hub.worldpop.org/project/categories?id=3)
* **Original Format:** GeoTIFF (`EPSG:4326`)
* **Processed Format:** Reprojected, resampled, and clipped GeoTIFF (`EPSG:7755`) -> `india_population_projected.tif`
* **MCDA Weight:** **10.0%**
* **Reclassification Rules:** Linear scaling up to 500 people/km²: $\text{Score} = \text{min}(\text{pop\_value} / 5.0, 100.0)$

### Factor 6: Topography - Elevation (DEM)
* **Why Needed:** Higher elevations require excessive pumping energy to lift desalinated water inland.
* **Source:** [WorldClim 2.1 Elevation (30 arc-seconds)](https://www.worldclim.org/data/worldclim21.html)
* **Original Format:** GeoTIFF inside ZIP (`EPSG:4326`)
* **Processed Format:** Clipped in WGS84 and reprojected to 1km grid (`EPSG:7755`) -> `india_dem.tif`
* **MCDA Weight:** **5.0%**
* **Reclassification Rules:**
  * $0 - 50\text{ m} = 100$
  * $50 - 100\text{ m} = 85$
  * $100 - 250\text{ m} = 60$
  * $250 - 500\text{ m} = 30$
  * $> 500\text{ m} = 0$ (Hard Exclusion)

### Factor 7: Topography - Slope
* **Why Needed:** Desalination and nuclear plants require flat lands for heavy industrial foundations.
* **Source:** Calculated from `india_dem.tif` using NumPy central grid gradients in meters.
* **Processed Format:** GeoTIFF (`EPSG:7755`) -> `india_slope.tif`
* **MCDA Weight:** **5.0%**
* **Reclassification Rules:**
  * $0 - 2^\circ = 100$
  * $2 - 5^\circ = 85$
  * $5 - 10^\circ = 60$
  * $10 - 15^\circ = 30$
  * $> 15^\circ = 0$ (Hard Exclusion)

### Factor 8: Infrastructure - Road Network
* **Why Needed:** Accessibility for chemical delivery, construction logistics, and operations.
* **Source:** [Natural Earth Major Roads (1:10m)](https://www.naturalearthdata.com/)
* **Original Format:** Shapefile (`EPSG:4326`)
* **Processed Format:** Shapefile -> EDT Distance GeoTIFF (`EPSG:7755`) -> `india_roads_distance.tif`
* **MCDA Weight:** **2.5%**
* **Reclassification Rules:**
  * $0 - 2\text{ km} = 100$
  * $2 - 5\text{ km} = 80$
  * $5 - 10\text{ km} = 50$
  * $10 - 20\text{ km} = 20$
  * $> 20\text{ km} = 0$

### Factor 9: Infrastructure - Major Ports
* **Why Needed:** Proximity to ports for shipping heavy reactor vessels and desalination modules.
* **Source:** [Natural Earth Shipping Ports (1:10m)](https://www.naturalearthdata.com/)
* **Original Format:** Shapefile (`EPSG:4326`)
* **Processed Format:** Shapefile -> EDT Distance GeoTIFF (`EPSG:7755`) -> `india_ports_distance.tif`
* **MCDA Weight:** **2.5%**
* **Reclassification Rules:**
  * $0 - 10\text{ km} = 100$
  * $10 - 25\text{ km} = 80$
  * $25 - 50\text{ km} = 50$
  * $> 50\text{ km} = 10$

---

## 3. Binary Exclusion Constraints (No-Go Zones = 0, Suitable = 1)

These layers are rasterized and multiplied by the suitability scores. Any cell intersecting these boundaries is assigned a suitability score of **0** (completely unsuitable).

### Exclusion 1: Ramsar Wetlands
* **Source:** [Bharat Maps / Ministry of Environment (MoEFCC)](https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/water/wetlands/Bharatmaps_Parivesh_Ramsar_Wetlands.shp.zip)
* **Processed Format:** Shapefile -> Rasterized mask (`EPSG:7755`) -> `india_ramsar_wetlands.shp`

### Exclusion 2: Protected Areas (National Parks & Sanctuaries)
* **Source:** [PM GatiShakti 2024 via Bharatlas](https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/environment/forests/GatiShakti_Wildlife_Sanctuaries_and_National_Parks.geojson)
* **Processed Format:** Repaired polygon geometry topologies using `make_valid()`, removed degenerate points/lines, rasterized mask -> `india_protected_areas.shp`

### Exclusion 3: Forests Boundaries
* **Source:** [Survey of India (SOI) via Bharatlas](https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/environment/forests/SOI_Forests.parquet)
* **Processed Format:** Extracted 57,000+ forest boundary polygons, repaired topologies with `make_valid()`, rasterized mask -> `india_forests.shp`

---

## 4. Final Output Datasets (EPSG:7755, 1 km Grid)

* **Continuous Raster Index:** `desalination_suitability_index_mcda.tif`
  * Values range from `0` (completely unsuitable/excluded) to `75.17` (highest calculated suitability score in India).
* **Vector Polygon Shapefile:** `desalination_suitability_zones_mcda.shp`
  * Contains extracted polygon zones where suitability $> 0$, matching the raster cells. Attribute field `suitabilit` contains the MCDA score.
