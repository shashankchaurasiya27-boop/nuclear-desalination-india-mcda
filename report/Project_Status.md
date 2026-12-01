# Project Status Report: Nuclear Desalination Suitability Mapping (India)

**Date**: June 24, 2026  
**Status**: In Progress (Data Collection & Preprocessing Phase)  
**Tools**: QGIS LTR, Python 3.10  

---

## 1. Project Directory Structure

Your workspace `C:\Users\Pramod\Nuclear_Desalination_India\` contains the following organization:

* **`data/raw/`**: Holds raw global and country-level datasets.
* **`data/processed/`**: Holds cleaned, projected (EPSG:7755 - meters), and clipped India-specific datasets.
* **`scripts/`**: Contains automation scripts (`download_all_data.py`, `preprocess_data.py`, `calculate_ahp.py`, `build_desalination_suitability.py`).
* **`outputs/`**: Holds raster grids (`.asc`) and maps.
* **`report/`**: Holds project guides and status reports.

---

## 2. Current Layer Status

Here is the current state of our datasets:

| Layer Category | Dataset | File Path | Status |
| :--- | :--- | :--- | :--- |
| **Study Area** | India Boundary | `data/processed/india_boundary_projected.shp` | **Preprocessed & Loaded** |
| **Nuclear Suitability** | Existing Power Plants | `data/processed/nuclear_plants_projected.shp` | **Preprocessed & Loaded** |
| **Nuclear Suitability** | Proximity Buffer Rings | `data/processed/nuclear_proximity_rings.shp` | **Created in QGIS (Step 2)** |
| **Seawater Access** | Coastline of India | `data/processed/india_coastline.shp` | **Preprocessed & Loaded** |
| **Seawater Access** | Shipping Ports | `data/processed/india_ports.shp` | **Preprocessed & Loaded** |
| **Water Scarcity** | Rivers (Surface Water) | `data/processed/india_rivers.shp` | **Preprocessed & Loaded** |
| **Water Scarcity** | Lakes (Surface Water) | `data/processed/india_lakes.shp` | **Preprocessed & Loaded** |
| **Water Demand** | Population Density | `data/raw/population/ind_pd_2020_1km.tif` | **Downloaded & Ready** |

---

## 3. What is Active in Your QGIS Project

In your open QGIS Desktop window, you have loaded and styled:
1. **India Boundary** (Base polygon showing India's borders).
2. **Nuclear Plants** (7 points representing Kudankulam, Tarapur, RAPS, Kakrapar, Kaiga, Madras, and Narora).
3. **Coastline** (Line representation of India's ocean boundaries).
4. **Rivers & Lakes** (Water features clipped to India).
5. **Ports** (Shipping ports).
6. **Nuclear Proximity Rings** (5km, 10km, 15km, 20km, and 25km buffer vectors around each nuclear plant).

---

## 4. Remaining Tasks to Complete the Map

### Phase A: Complete the Layer Catalog (Current Focus)
* Add **Proposed Nuclear Sites** to the nuclear suitability index.
* Add **Water Stress Index** (Aqueduct dataset) representing freshwater scarcity.
* Add **Environmental Constraints** (Protected areas, Ramsar wetlands) as no-go zones.
* Add **LULC / Forest Layers** to exclude forested, urban, and high-value agricultural zones.

### Phase B: Spatial Analysis & Scoring (MCDA)
* Calculate distances to the coastline (isolated to 100km max buffer).
* Reclassify all layers (buffers, population density, water stress) into suitability scores ranging from $0 - 100$.
* Construct the **Weighted Linear Combination (WLC)** using the QGIS Raster Calculator.

### Phase C: Presentation
* Apply a color gradient map in QGIS.
* Use the Print Layout designer to add a legend, scale, north arrow, and border grids.
* Export the final high-resolution map.
