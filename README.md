<p align="center">
  <img src="docs/figures/banner.svg" alt="Nuclear Desalination India — GIS MCDA Banner" width="100%" />
</p>

<h3 align="center"><b>Multi-Criteria Spatial Suitability Mapping for Nuclear-Coupled Seawater Desalination in India</b></h3>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+" /></a>
  <a href="https://qgis.org/"><img src="https://img.shields.io/badge/QGIS-3.x-589632?style=for-the-badge&logo=qgis&logoColor=white" alt="QGIS 3.x" /></a>
  <a href="#-spatial-standard--coordinate-system"><img src="https://img.shields.io/badge/CRS-EPSG%3A7755_(1km)-0F766E?style=for-the-badge" alt="EPSG:7755" /></a>
  <a href="#-mathematical-model--ahp-validation"><img src="https://img.shields.io/badge/AHP_CR-1.05%25_(Consistent)-1D4ED8?style=for-the-badge" alt="AHP CR 1.05%" /></a>
  <a href="#-quick-start--pipeline-execution-guide"><img src="https://img.shields.io/badge/GeoPandas_%26_Rasterio-GIS_Stack-059669?style=for-the-badge" alt="GeoPandas & Rasterio" /></a>
  <a href="#-data-sources--mcda-criteria-catalog"><img src="https://img.shields.io/badge/Water_Stress-WRI_Aqueduct_3.0-0284C7?style=for-the-badge" alt="WRI Aqueduct" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#-executive-summary"><b>🌟 Executive Summary</b></a> •
  <a href="#-gis-mcda-workflow--architecture"><b>⚙️ Pipeline</b></a> •
  <a href="#-mathematical-model--ahp-validation"><b>📐 Mathematical Model</b></a> •
  <a href="#-spatial-sensitivity--exclusion-impact"><b>📊 Sensitivity Analysis</b></a> •
  <a href="#-top-10-candidate-siting-regions"><b>📍 Top 10 Candidates</b></a> •
  <a href="#-visual-map-gallery"><b>🗺️ Map Gallery</b></a> •
  <a href="#-quick-start--pipeline-execution-guide"><b>⚡ Quick Start</b></a>
</p>

> 🌊 **Reproducible National-Scale GIS + Python MCDA Framework**: Evaluates India's entire coastline on a standardized **1 km × 1 km** grid (`EPSG:7755`, WGS 84 / India Zone 1b), fusing **10 weighted technical/environmental/demand factors** with **5 hard regulatory & ecological exclusion masks** (including India's 500 m Coastal Regulation Zone buffer and >50% cropland protection) to pinpoint **485.00 sq km** of conflict-free land and **Top 10 ranked candidate clusters** for nuclear-coupled **RO** and **MED/MSF** desalination.

---

## 📑 Table of Contents

- [🌟 Executive Summary](#-executive-summary)
- [⚙️ GIS MCDA Workflow & Architecture](#-gis-mcda-workflow--architecture)
- [📐 Mathematical Model & AHP Validation](#-mathematical-model--ahp-validation)
  - [Analytic Hierarchy Process (AHP) Consistency Proof](#analytic-hierarchy-process-ahp-consistency-proof)
  - [Weighted Linear Combination (WLC) Formulation](#weighted-linear-combination-wlc-formulation)
- [📋 Data Sources & MCDA Criteria Catalog](#-data-sources--mcda-criteria-catalog)
- [📊 Spatial Sensitivity & Exclusion Impact](#-spatial-sensitivity--exclusion-impact)
- [📍 Top 10 Candidate Siting Regions](#-top-10-candidate-siting-regions)
  - [Primary Coastal Clusters & Engineering Recommendations](#primary-coastal-clusters--engineering-recommendations)
- [🗺️ Visual Map Gallery](#-visual-map-gallery)
- [⚡ Quick Start & Pipeline Execution Guide](#-quick-start--pipeline-execution-guide)
- [📂 Repository Structure & Data Policy](#-repository-structure--data-policy)
- [📄 Reports & Documentation](#-reports--documentation)
- [📜 License](#-license)

---

## 🌟 Executive Summary

India faces acute regional water stress driven by rapid urbanization, industrial expansion, and severe coastal groundwater overdraft and salinity intrusion. Coupling municipal-scale seawater desalination plants with nuclear power facilities provides high-capacity, zero-carbon, baseload energy—either as **electricity for Reverse Osmosis (RO)** or **low-pressure extraction steam for thermal Multi-Effect Distillation (MED) / Multi-Stage Flash (MSF)**.

This repository implements an end-to-end **QGIS + Python Geographic Information System (GIS) Multi-Criteria Decision Analysis (MCDA)** siting engine across India's coastline:

| Dimension | Specification / Verified Finding |
| :--- | :--- |
| **Spatial Resolution & CRS** | **1 km × 1 km** (`100 hectares / cell`) in **`EPSG:7755`** (`WGS 84 / India Zone 1b`) |
| **Nuclear Facility Coverage** | **7 active NPCIL plants** (`Kudankulam`, `Tarapur`, `Rajasthan`, `Kakrapar`, `Kaiga`, `Madras`, `Narora`) + **4 proposed coastal DAE sites** (`Jaitapur`, `Kovvada`, `Chhaya Mithi Virdi`, `Haripur`) |
| **MCDA Overlay Structure** | **10 weighted factor layers** (0–100 standardized score, sum = 100%) × **5 binary exclusion masks** + physical cutoffs |
| **AHP Validation (`calculate_ahp.py`)** | $\lambda_{\max} = 8.1040$, $\text{CI} = 0.0149$, **Consistency Ratio $\text{CR} = 1.05\%$** (`< 10%` threshold) |
| **Baseline vs. Refined Suitable Area** | **`6,845.00 sq km`** (baseline) $\rightarrow$ **`485.00 sq km`** (`v2` refined), a **`-92.91%`** (`-6,360.00 sq km`) reduction |
| **Dominant Land-Use Constraint** | Cropland (`>50%` prevalence) removed **`6,341.00 sq km`**; 500 m CRZ buffer removed **`50.00 sq km`** (`31.00 sq km` overlap) |
| **Top Ranked Cluster (`region_id = 103`)** | **Haripur Coast, West Bengal** — `8.0 sq km` contiguous zone, **73.43% mean suitability** (`8.48 km` from plant, `1.97 km` from coast) |
| **Largest High-Score Zone (`region_id = 2`)** | **Tarapur Coast, Maharashtra** — `16.0 sq km` contiguous zone, **70.68% mean suitability** (`8.47 km` from active TAPS, `2.61 km` from coast) |

---

## ⚙️ GIS MCDA Workflow & Architecture

The spatial pipeline automates data acquisition, CRS reprojection, Euclidean distance transforms, criterion reclassification, constraint masking, sensitivity auditing, polygon dissolution, and publication-grade cartographic rendering:

```mermaid
flowchart TD
    A["1. Data Acquisition (scripts/download_*.py)<br/>Natural Earth, WRI Aqueduct 3.0, WorldPop, WorldClim DEM,<br/>EarthEnv Land Cover, SOI Forests, WDPA/GatiShakti, Ramsar, NPCIL/DAE CSVs"] --> B["2. Preprocessing & Grid Alignment (EPSG:7755)<br/>Clip to India Boundary, Reproject Vectors & Rasters,<br/>Resample to 1 km Master Grid, Derive Terrain Slope"]
    B --> C["3. Spatial Distance Transforms & AHP<br/>Euclidean Distance Grids (Nuclear, Coastline, Roads, Ports)<br/>AHP Pairwise Weight Validation (CR = 1.05%)"]
    C --> D["4. 10-Factor WLC + 5-Constraint Masking<br/>Weighted Linear Combination (0–100) × Binary Exclusion Masks<br/>(Forests, PAs, Ramsar, 500m CRZ, Cropland >50% + Cutoffs)"]
    D --> E["5. Candidate Extraction & Publication Maps<br/>Sensitivity Audit (Before vs. v2), Dissolve Polygons ≥ 1.0 sq km,<br/>Rank Top 10 Regions & Render Maps 1–5 + QGIS .qgz"]
```

---

## 📐 Mathematical Model & AHP Validation

### Analytic Hierarchy Process (AHP) Consistency Proof

Criterion priorities across 8 core decision categories are verified in [`scripts/calculate_ahp.py`](scripts/calculate_ahp.py) via principal-eigenvector extraction over the pairwise comparison matrix:

* **Largest Eigenvalue ($\lambda_{\max}$):** `8.1040`
* **Consistency Index ($\text{CI} = \frac{\lambda_{\max} - n}{n - 1}$):** `0.0149` ($n = 8$, $\text{RI} = 1.41$)
* **Consistency Ratio ($\text{CR} = \frac{\text{CI}}{\text{RI}}$):** **`1.05%`** (`< 10%` threshold $\Rightarrow$ pairwise judgments are mathematically consistent)

### Weighted Linear Combination (WLC) Formulation

In [`scripts/reclassify_and_overlay.py`](scripts/reclassify_and_overlay.py), each 1 km × 1 km grid cell $i$ inside India (`EPSG:7755`) receives a composite suitability score $S_i \in [0, 100]$ computed from standardized factor scores $x_{i,j} \in [0, 100]$ with weights $w_j$ ($\sum_{j=1}^{10} w_j = 1.0$) gated by the cumulative binary exclusion mask $M_{i,k} \in \{0, 1\}$:

$$S_i = \left( \sum_{j=1}^{10} w_j \, x_{i,j} \right) \prod_{k=1}^{5} M_{i,k}$$

> Cells violating physical engineering cutoffs (`nuclear distance > 25 km`, `coast distance > 100 km`, `elevation > 500 m`, or `slope > 15°`) are additionally masked to `0`.

---

## 📋 Data Sources & MCDA Criteria Catalog

### Weighted Factor Layers (10 Layers — Total Weight = 100%)

| # | Criterion Layer | Category | Weight | Data Source | Scoring Logic (0–100) & Cutoff |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **1** | **Nuclear Proximity** | Technical | **`30.0%`** | NPCIL (7 Active) & DAE (4 Coastal Proposed) | `≤5 km`: 100 • `5–10 km`: 85 • `10–15 km`: 65 • `15–20 km`: 40 • `20–25 km`: 15 (`>25 km` excluded) |
| **2** | **Seawater Accessibility** | Technical | **`25.0%`** | Natural Earth (1:10m Coastline) | `≤5 km`: 100 • `5–10 km`: 90 • `10–20 km`: 70 • `20–50 km`: 40 • `50–100 km`: 10 (`>100 km` excluded) |
| **3** | **Baseline Water Stress (BWS)** | Environmental | **`10.0%`** | WRI Aqueduct Water Risk Atlas (v3.0/4.0) | Linear scaling: $\min(\text{BWS} \times 20,\, 100)$ |
| **4** | **Groundwater Depletion (GTD)** | Environmental | **`10.0%`** | WRI Aqueduct / NASA GRACE | Linear scaling: $\min(\text{GTD} \times 20,\, 100)$ |
| **5** | **Water Demand (Population)** | Socioeconomic | **`10.0%`** | WorldPop India (2020, 1 km grid) | $\min(\text{density} / 5.0,\, 100)$ (`≥500 people/km²` = 100 pts) |
| **6** | **Wasteland Suitability** | Land Use | **`5.0%`** | EarthEnv Consensus Land Cover (Class 11) | Direct barren/sparse vegetation prevalence (`0–100%`) |
| **7** | **Elevation** | Topographical | **`2.5%`** | WorldClim v2.1 DEM (30 arc-seconds) | `≤50 m`: 100 • `50–100 m`: 85 • `100–250 m`: 60 • `250–500 m`: 30 (`>500 m` excluded) |
| **8** | **Terrain Slope** | Topographical | **`2.5%`** | Derived from WorldClim DEM | `≤2°`: 100 • `2–5°`: 85 • `5–10°`: 60 • `10–15°`: 30 (`>15°` excluded) |
| **9** | **Road Network Proximity** | Infrastructure | **`2.5%`** | Natural Earth / OpenStreetMap Roads | `≤2 km`: 100 • `2–5 km`: 80 • `5–10 km`: 50 • `10–20 km`: 20 (`>20 km` = 0) |
| **10** | **Port Proximity** | Infrastructure | **`2.5%`** | Natural Earth (1:10m Major Ports) | `≤10 km`: 100 • `10–25 km`: 80 • `25–50 km`: 50 • `>50 km`: 10 |

### Binary Exclusion Constraints (5 Masks — `0 = Excluded`, `1 = Allowed`)

| # | Exclusion Layer | Data Source | Hard Exclusion Rule |
| :---: | :--- | :--- | :--- |
| **11** | **Forest Boundaries** | Survey of India (`SOI_Forests.parquet`) | Any cell intersecting designated forest boundaries = `0` |
| **12** | **Protected Areas** | PM GatiShakti 2024 / WDPA | Any cell intersecting National Parks or Wildlife Sanctuaries = `0` |
| **13** | **Ramsar Wetlands** | Bharatmaps / Parivesh / RSIS | Any cell intersecting designated Ramsar wetlands = `0` |
| **14** | **Coastal Regulation Zone (CRZ)** | Derived 500 m Shoreline Buffer | Any cell within **500 m** inland of `india_coastline.shp` = `0` |
| **15** | **Agricultural Land (Cropland)** | EarthEnv Consensus Land Cover (Class 7) | Any cell with **cropland prevalence `> 50%`** = `0` |

<details>
<summary>⚛️ <b>Nuclear Facility Inputs Included in the Model (7 Active + 8 Proposed Sites)</b></summary>

* **Active NPCIL Plants (`data/raw/nuclear_plants.csv`):** Kudankulam (`2,000 MW`, TN), Tarapur (`1,400 MW`, MH), Rajasthan (`1,180 MW`, RJ), Kakrapar (`1,140 MW`, GJ), Kaiga (`880 MW`, KA), Madras (`440 MW`, TN), Narora (`440 MW`, UP).
* **Proposed DAE Plants (`data/raw/proposed_nuclear_plants.csv`):** Coastal sites (`Jaitapur 9,900 MW`, `Kovvada 6,600 MW`, `Chhaya Mithi Virdi 6,000 MW`, `Haripur 6,000 MW`) and Inland sites (`Bhimpur`, `Gorakhpur`, `Mahi Banswara`, `Chutka`). *(Coastal proposed + active plants drive the coastal siting overlay.)*

</details>

---

## 📊 Spatial Sensitivity & Exclusion Impact

Comparing the baseline overlay against the refined `v2` model in [`scripts/compare_suitability.py`](scripts/compare_suitability.py) (logged in [`data/processed/criteria_impact_report.csv`](data/processed/criteria_impact_report.csv)) reveals that **agricultural land conflict** is the primary spatial bottleneck along India's coasts:

| Metric | Value | Interpretation |
| :--- | :---: | :--- |
| **Suitable Area Before (Baseline)** | `6,845.00 sq km` | Mean suitability: **`55.20%`** |
| **Suitable Area After (`v2` Refined)** | **`485.00 sq km`** | Mean suitability: **`48.72%`** |
| **Net Area Change** | **`-6,360.00 sq km` (`-92.91%`)** | Isolates conflict-free, legally compliant coastal pockets |
| **Excluded by Cropland (`>50%`) Alone** | `6,341.00 sq km` | Protects fertile deltaic & coastal farmland from industrial conversion |
| **Excluded by CRZ 500 m Buffer Alone** | `50.00 sq km` | Enforces India's Coastal Regulation Zone setback |
| **Overlap (Both CRZ & Cropland)** | `31.00 sq km` | Cells violating both shoreline buffer and cropland rules |
| **Average Barren Prevalence in Final Zones** | `2.93%` | `32.00 sq km` of final suitable zones have `>20%` barren land |

```text
                  Cumulative Exclusion Mask Sensitivity
                  
  [Baseline Suitable Area: 6,845.00 sq km | Mean Score: 55.20%]
         │
         ├───► Excluded by Cropland (>50%) alone : 6,341.00 sq km
         ├───► Excluded by 500m CRZ Buffer alone :    50.00 sq km
         ├───► Overlap (Both CRZ & Cropland)     :    31.00 sq km
         │
         └───► [Net Remaining Suitable Area (v2) :   485.00 sq km | Mean Score: 48.72%]
```

---

## 📍 Top 10 Candidate Siting Regions

[`scripts/identify_candidates.py`](scripts/identify_candidates.py) dissolves adjacent suitable cells into contiguous polygons ($\ge 1.0\text{ sq km}$) and ranks them by mean suitability score ([`data/processed/top_10_candidate_regions.csv`](data/processed/top_10_candidate_regions.csv)):

| Rank | Region ID | State | Centroid (Lat, Lon) | Area ($\text{km}^2$) | Mean Score | Max Score | Nearest Nuclear Site (Dist.) | Coast Dist. |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **1** | `103` | West Bengal | `21.6900, 87.7207` | `8.0` | **`73.43%`** | `73.44%` | Haripur (`8.48 km`) | `1.97 km` |
| **2** | `3` | Maharashtra | `19.9040, 72.6851` | `1.0` | **`71.71%`** | `71.71%` | Tarapur (`8.47 km`) | `2.01 km` |
| **3** | `102` | West Bengal | `21.6706, 87.6530` | `14.0` | **`71.70%`** | `74.32%` | Haripur (`8.97 km`) | `2.06 km` |
| **4** | `94` | Tamil Nadu | `12.6516, 80.1972` | `3.0` | **`71.35%`** | `75.48%` | Madras (`10.68 km`) | `1.77 km` |
| **5** | `2` | Maharashtra | `19.8137, 72.7423` | `16.0` | **`70.68%`** | `72.21%` | Tarapur (`8.47 km`) | `2.61 km` |
| **6** | `95` | Tamil Nadu | `12.6787, 80.1973` | `1.0` | **`70.00%`** | `70.00%` | Madras (`13.62 km`) | `3.30 km` |
| **7** | `14` | Maharashtra | `16.5860, 73.3663` | `1.0` | **`68.69%`** | `68.69%` | Jaitapur (`2.70 km`) | `1.23 km` |
| **8** | `15` | Maharashtra | `16.5943, 73.3469` | `1.0` | **`68.57%`** | `68.57%` | Jaitapur (`0.52 km`) | `1.59 km` |
| **9** | `16` | Maharashtra | `16.6134, 73.3650` | `1.0` | **`68.29%`** | `68.66%` | Jaitapur (`2.76 km`) | `0.55 km` |
| **10** | `17` | Maharashtra | `16.6155, 73.3850` | `8.0` | **`66.39%`** | `68.66%` | Jaitapur (`4.71 km`) | `1.55 km` |

### Primary Coastal Clusters & Engineering Recommendations

1. **West Bengal Cluster — Proposed Haripur Site (Ranks 1 & 3; `22.0 sq km` combined):** Flat East Midnapore terrain (`<1.5°` slope) on sandy/saline non-agricultural pockets within `8.5–9.0 km` of Haripur; mitigates coastal aquifer salinity and arsenic contamination.
2. **Maharashtra North Cluster — Active Tarapur Site (Ranks 2 & 5; `17.0 sq km` combined):** Directly adjacent (`8.47 km`) to the operating **1,400 MW** Tarapur Atomic Power Station (TAPS 1–4), ideally positioned to supply the Mumbai Metropolitan Region (MMR) and industrial estates.
3. **Tamil Nadu Cluster — Active Madras/Kalpakkam Site (Ranks 4 & 6; `4.0 sq km` combined):** High baseline water stress (`WRI > 4.0`) near MAPS & PFBR Kalpakkam, peaking at **`75.48%`** single-cell suitability (`region_id = 94`) to augment Chennai's potable water network.
4. **Maharashtra South Cluster — Proposed Jaitapur Site (Ranks 7–10; `11.0 sq km` combined):** Ultra-close coupling (`0.52–4.71 km`) to the proposed 9,900 MW Jaitapur facility (`0.55–1.59 km` from coast).

> **Engineering Coupling & CRZ Directives:**
> * **CRZ Subsurface Intakes:** All candidate footprints sit inland of the **500 m CRZ exclusion buffer** (`0.55–3.30 km` from shoreline); marine intake and brine outfall lines should cross the CRZ via **Horizontal Directional Drilling (HDD)** to avoid disturbing intertidal zones.
> * **Thermal vs. Electrical Coupling:** Sites within **`10 km`** of a nuclear facility (**Haripur, Tarapur, Jaitapur**) support **direct thermal coupling** (low-pressure extraction steam for **MED/MSF**), whereas sites beyond `10 km` (**Madras/Kalpakkam** at `10.68–13.62 km`) favor **electrical coupling driving Reverse Osmosis (RO)** to avoid steam-line thermal losses.

---

## 🗺️ Visual Map Gallery

### Methodology & Core Suitability Outputs

| View | Map Preview & Description |
| :---: | :--- |
| **Methodology Flowchart** | <img src="outputs/methodology_flowchart.png" alt="Methodology Flowchart Diagram" width="100%" /><br/>**End-to-End MCDA Workflow** — Data ingestion, `EPSG:7755` alignment, Euclidean distance transforms, 10-factor WLC, 5-constraint masking, and Top 10 candidate extraction. |
| **Map 1 — Final Suitability** | <img src="map1_final_suitability.png" alt="Final Nuclear Desalination Suitability Map" width="100%" /><br/>**Final Nuclear Desalination Suitability Index (`v2`)** — Valid coastal siting cells (`485.00 sq km`) across India after full regulatory and cropland masking. |
| **Map 2 — Nuclear Proximity** | <img src="map2_nuclear_proximity.png" alt="Nuclear Proximity Map" width="100%" /><br/>**Nuclear Plant Proximity & Co-location Corridors** — 25 km coupling envelopes around active NPCIL and proposed coastal DAE nuclear sites. |

### Water Risk, Constraints & Candidate Zoom Insets

| View | Map Preview & Description |
| :---: | :--- |
| **Map 3 — Water Stress** | <img src="map3_water_stress.png" alt="Water Stress & Groundwater Depletion Map" width="100%" /><br/>**WRI Aqueduct Water Stress & Groundwater Depletion** — Spatial distribution of Baseline Water Stress (`BWS`) and Groundwater Depletion (`GTD`) priorities. |
| **Map 4 — Exclusion Masks** | <img src="map4_constraints.png" alt="Environmental and CRZ Constraints Map" width="100%" /><br/>**Environmental & Land-Use Constraints** — Survey of India forests, WDPA/GatiShakti protected areas, Ramsar wetlands, 500 m CRZ buffer, and `>50%` cropland exclusions. |
| **Map 5 — Top 10 Candidates** | <img src="map5_candidates.png" alt="Top 10 Candidate Regions and Cluster Zoom Insets" width="100%" /><br/>**Top 10 Candidate Regions & Cluster Zoom Insets** — Contiguous ranked polygons (`≥ 1.0 sq km`) across Haripur, Tarapur, Kalpakkam, and Jaitapur. |

---

## ⚡ Quick Start & Pipeline Execution Guide

### 1. Environment Setup

Using `conda` / `mamba` is recommended for geospatial binary dependencies (`GDAL`, `PROJ`, `GEOS`):

```bash
git clone https://github.com/shashankchaurasiya27-boop/nuclear-desalination-india-mcda.git
cd nuclear-desalination-india-mcda

conda create -n nuclear-desalination python=3.11 -y
conda activate nuclear-desalination
conda install -c conda-forge geopandas rasterio shapely pyproj numpy pandas scipy matplotlib pyarrow -y
```

Or via `pip`:

```bash
pip install -r requirements.txt
```

### 2. Run the Reproducible 5-Stage Pipeline

All scripts run from the repository root (`Nuclear_Desalination_India/`):

```bash
# Stage 1: Acquire raw datasets (~2.5 GB total into data/raw/)
python scripts/download_all_data.py
python scripts/download_aqueduct.py
python scripts/download_landcover.py
python scripts/download_roads.py
python scripts/download_worldpop.py
python scripts/download_preprocess_dem.py
python scripts/download_preprocess_forests.py
python scripts/download_preprocess_protected_areas.py
python scripts/download_preprocess_ramsar.py

# Stage 2: Project & align all layers to EPSG:7755 (1 km master grid)
python scripts/preprocess_data.py
python scripts/preprocess_proposed_plants.py
python scripts/preprocess_aqueduct.py
python scripts/preprocess_population.py
python scripts/preprocess_roads.py

# Stage 3: Validate AHP weights & compute Euclidean distance grids
python scripts/calculate_ahp.py
python scripts/nuclear_proximity_analysis.py
python scripts/calculate_distance_grids.py

# Stage 4: Execute WLC overlay (v2) & quantitative sensitivity audit
python scripts/build_desalination_suitability.py
python scripts/reclassify_and_overlay.py
python scripts/compare_suitability.py

# Stage 5: Extract Top 10 candidates & render publication maps
python scripts/identify_candidates.py
python scripts/generate_map_previews.py
python scripts/generate_publication_maps.py
```

### 3. Open in QGIS

After generating the processed rasters/vectors (Stage 4–5), open [`Nuclear_Desalination_MCDA.qgz`](Nuclear_Desalination_MCDA.qgz) directly in **QGIS 3.x** to inspect the layered suitability rasters, nuclear proximity rings, constraint overlays, and candidate polygons interactively.

---

## 📂 Repository Structure & Data Policy

```text
nuclear-desalination-india-mcda/
├── Nuclear_Desalination_MCDA.qgz         # QGIS 3 project workspace
├── README.md                             # Project documentation (this file)
├── LICENSE                               # MIT License
├── requirements.txt                      # Python geospatial dependencies
├── mcda_criteria_summary.md              # Criteria weights, scoring & formulas summary
├── map1_final_suitability.png            # Publication Map 1 (Final Suitability)
├── map2_nuclear_proximity.png            # Publication Map 2 (Nuclear Proximity)
├── map3_water_stress.png                 # Publication Map 3 (Water Stress)
├── map4_constraints.png                  # Publication Map 4 (Exclusion Constraints)
├── map5_candidates.png                   # Publication Map 5 (Top 10 Candidates)
├── docs/
│   └── figures/
│       └── banner.svg                    # Custom hero SVG banner
├── data/
│   ├── raw/
│   │   ├── nuclear_plants.csv            # 7 active NPCIL nuclear stations
│   │   └── proposed_nuclear_plants.csv   # 8 proposed DAE sites (4 coastal, 4 inland)
│   └── processed/
│       ├── criteria_impact_report.csv    # Sensitivity audit metrics (Before vs. v2)
│       ├── top_10_candidate_regions.csv  # Top 10 dissolved candidate regions
│       └── top_10_candidate_regions.*    # Top 10 vector shapefile
├── outputs/
│   ├── methodology_flowchart.png         # Pipeline flowchart image
│   ├── maps/                             # Generated preview & publication map PNGs
│   └── rasters/                          # Lightweight ASCII grid (.asc) exports
├── report/
│   ├── executive_summary.md              # Executive summary
│   ├── final_siting_report.md            # Complete technical siting report
│   ├── final_siting_report.docx          # Formatted Word report
│   ├── results_discussion.md             # Sensitivity & cluster discussion
│   ├── Desalination_MCDA_Data_Catalog.md # Dataset provenance catalog
│   └── ...                               # Guides, layout specs & tracker docs
└── scripts/                              # 23 modular GIS acquisition & MCDA scripts
```

> **Note on Large Geospatial Files (`.gitignore`):** Raw global/national archives (`data/raw/` ~2.5 GB, including WRI Aqueduct `.gpkg`/`.gdb`, WorldClim 30s DEM `326 MB`, `SOI_Forests.parquet` `78 MB`) and heavy intermediate GeoTIFFs/exclusion vectors (`data/processed/*.tif`, `india_forests.shp` `135 MB`) are excluded from Git history to respect GitHub's 100 MB file limit. Every excluded file is fully reproducible via Stage 1–4 scripts above, while all seed CSVs, Top 10 candidate outputs, reports, scripts, and maps are included directly in this repository.

---

## 📄 Reports & Documentation

* **[Final Technical Siting Report (`report/final_siting_report.md`)](report/final_siting_report.md)** & **[Word Document (`report/final_siting_report.docx`)](report/final_siting_report.docx)**
* **[Executive Summary (`report/executive_summary.md`)](report/executive_summary.md)**
* **[Results & Engineering Discussion (`report/results_discussion.md`)](report/results_discussion.md)**
* **[MCDA Criteria Summary (`mcda_criteria_summary.md`)](mcda_criteria_summary.md)**
* **[Dataset Catalog & Provenance (`report/Desalination_MCDA_Data_Catalog.md`)](report/Desalination_MCDA_Data_Catalog.md)**

---

## 📜 License

This project is licensed under the **MIT License** — see [`LICENSE`](LICENSE) for details.
