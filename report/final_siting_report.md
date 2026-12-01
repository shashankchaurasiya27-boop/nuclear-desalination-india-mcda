# Spatial Suitability Siting Report: Nuclear-Coupled Seawater Desalination in India

This report compiles the spatial modeling results, criteria weights, exclusion constraints, ranked candidate regions, and technical policy recommendations of the Multi-Criteria Decision Analysis (MCDA) siting study for nuclear-coupled seawater desalination facilities along India's coastline.

---

## 1. Executive Summary

### Context and Objective
India is facing severe water stress, driven by a growing population, rapid industrialization, and depleting groundwater reserves. In coastal regions, where groundwater pumping has led to seawater intrusion, large-scale seawater desalination is a critical solution. By coupling desalination plants with nuclear power facilities, we can leverage either electricity (for Reverse Osmosis - RO) or extraction steam (for Multi-Effect Distillation - MED) to produce municipal-scale potable water. This project establishes a Multi-Criteria Decision Analysis (MCDA) framework to identify and rank suitable siting zones that are technically viable, legally compliant, and minimize conflict with agricultural and environmental resources.

### Key Findings & Spatial Sensitivity
The integration of Coastal Regulation Zone (CRZ) buffer regulations and agricultural land protections significantly refined the suitability model, preventing industrial development on productive farmland:
* **Area Reduction**: The total suitable area dropped from **6,845.00 sq km** (baseline) to **485.00 sq km** (final model), representing a **92.91% reduction** in available land.
* **The Cropland Constraint**: Agricultural land exclusion was the single largest driver of change, removing **6,341.00 sq km** of land. This highlights the intense land-use conflict in coastal India, where fertile deltaic plains dominate the shorelines.
* **The CRZ Constraint**: The 500m CRZ buffer excluded **50.00 sq km** of coastal land, ensuring environmental compliance with national coastal protection laws.

### Siting Recommendations (Top 3 Clusters)
Adjacent suitable cells were grouped into contiguous regions (minimum area $\ge 1.0\text{ sq km}$) and ranked by mean suitability score:
* **West Bengal (Proposed Haripur Site)**: Candidates 103 and 102 show the highest suitability scores due to flat terrain, low agricultural conflict, and close proximity to the proposed plant.
* **Maharashtra (Active Tarapur Site)**: Candidate 2 is a large, highly viable **16.0 sq km** zone adjacent to the operating Tarapur Atomic Power Station, providing a direct supply pathway to the Mumbai Metropolitan Region.
* **Tamil Nadu (Active Madras/Kalpakkam Site)**: Candidate 94 represents a highly suitable 3.0 sq km pocket near the Madras Atomic Power Station, ideal for addressing the chronic water deficits of Chennai.

---

## 2. Methodology Flowchart

The following flowchart illustrates the multi-stage GIS spatial processing and Multi-Criteria Decision Analysis (MCDA) workflow used to model nuclear desalination suitability in India:

```mermaid
graph TD
    %% 1. Data Acquisition
    subgraph DA ["1. Data Acquisition (Raw Layers)"]
        A1["Natural Earth Vectors<br>(Coastline, Rivers, Lakes, Ports)"]
        A2["WRI Aqueduct GIS shapefiles<br>(Water Stress & Groundwater Depletion)"]
        A3["WorldPop Raster<br>(Population Density at 1km)"]
        A4["WorldClim Raster<br>(30s DEM)"]
        A5["OpenStreetMap / Natural Earth Vectors<br>(Road Networks)"]
        A6["Administrative shapefiles & CSVs<br>(Borders, Forest Cover, PAs, Nuclear Sites)"]
    end

    %% 2. Preprocessing & Alignment
    subgraph PP ["2. Preprocessing & Grid Alignment"]
        B1["Clip raw global layers to India Boundary"]
        B2["Project all vector & raster data to EPSG:7755 (meters)"]
        B3["Resample Population & Land Cover on-the-fly to 1km master grid"]
        B4["Calculate Elevation Slope in degrees from DEM"]
    end

    %% 3. Spatial Transform & Distance
    subgraph ST ["3. Spatial Distance Transform"]
        C1["Euclidean Distance Transforms (EDT) at 1km resolution:<br>• Nuclear Proximity Distance<br>• Seawater Proximity Distance<br>• Road Network Proximity Distance<br>• Port Proximity Distance"]
    end

    %% 4. Reclassification & Re-scaling
    subgraph RC ["4. Reclassification & Scoring (0-100)"]
        D1["Scoring Factors:<br>• Nuclear Proximity (closer = higher score)<br>• Coastline Proximity (closer = higher score)<br>• Water Stress & Groundwater Depletion (higher stress = higher score)<br>• Population Density (higher density = higher score)<br>• Barren land/Wasteland prevalence (higher prevalence = higher score)<br>• Elevation & Slope (flat/low elevation = higher score)<br>• Roads & Ports proximity (closer = higher score)"]
    end

    %% 5. Binary Constraints
    subgraph BC ["5. Binary Constraint Masking"]
        E1["Constraint Masks (0 = Excluded, 1 = Suitable):<br>• CRZ buffer: within 500m inland from Coastline = 0<br>• Cropland: EarthEnv Class 7 cropland > 50% = 0<br>• Reserved Forests, Protected Areas, Ramsar Sites = 0<br>• Technical: Nuclear dist > 25km OR Coastline dist > 100km = 0<br>• Topographical: Elevation > 500m OR Slope > 15 deg = 0"]
    end

    %% 6. Overlay & Recalculation
    subgraph WO ["6. Weighted Overlay (WLC)"]
        F1["WLC Score Calculation:<br>• Nuclear Proximity (30.0%)<br>• Seawater Access (25.0%)<br>• Baseline Water Stress (10.0%)<br>• Groundwater Depletion (10.0%)<br>• Population Demand (10.0%)<br>• Wasteland Suitability (5.0%)<br>• Elevation (2.5%) & Slope (2.5%)<br>• Roads (2.5%) & Ports (2.5%)"]
        F2["Apply Cumulative Constraint Mask:<br>Final Suitability = WLC Score × Constraints Product"]
    end

    %% 7. Candidate Ranking
    subgraph CR ["7. Siting & Candidate Ranking"]
        G1["Generate Suitability Raster & Zones Shapefile (_mcda_v2)"]
        G2["Dissolve adjacent suitable cells into contiguous polygons"]
        G3["Filter polygons by area threshold (>= 1.0 sq km)"]
        G4["Extract centroid lat/long, nearest plant, and coast distance"]
        G5["Rank candidates by mean suitability score to identify top 10 sites"]
    end

    %% Flow Connections
    DA --> PP
    PP --> ST
    ST --> RC
    RC --> WO
    BC --> WO
    WO --> CR
    
    %% Style definitions
    classDef default fill:#111,stroke:#444,stroke-width:1px,color:#fff;
    classDef subg fill:#1c1c1c,stroke:#333,stroke-width:1.5px,color:#fff;
    class DA,PP,ST,RC,BC,WO,CR subg;
```

---

## 3. Data Catalog and Dataset Sources

This section details the GIS data sources, their original spatial resolutions, administrative publishers, and access years. Standardizing raw source scales and resolutions is critical for ensuring model validity at the national 1 km x 1 km scale.

### Baseline Boundary Layers
* **India Administrative Boundary (ADM0):** geoBoundaries ADM0 database (v4.0, 2021). Vector shapefile outline. [Source Link](https://www.geoboundaries.org/)
* **Coastline of India:** Natural Earth Physical Vector Coastline (v5.1, 2022). Scale 1:10,000,000. Used to calculate seawater accessibility. [Source Link](https://www.naturalearthdata.com/)
* **Surface Water Hydrology (Rivers & Lakes):** Natural Earth Hydrographic centerlines (1:10m scale). Used for spatial mapping of surface resources.

### Siting Factors (Weighted overlay parameters)
* **Nuclear Plant Locations:** NPCIL (Nuclear Power Corporation of India Limited, 2024 active plants) and DAE (Department of Atomic Energy, proposed coastal reactors) compiled coordinate database.
* **Baseline Water Stress & Groundwater Depletion:** World Resources Institute (WRI) Aqueduct 3.0 Water Risk Atlas (2019). Rasterized global hydrological basin shapefiles. [Source Link](https://www.wri.org/data/aqueduct-global-maps-31-data)
* **Water Demand (Population Density):** WorldPop Project India (2020). Population count per grid cell at 30 arc-seconds (~1 km) resolution. [Source Link](https://hub.worldpop.org/project/categories?id=3)
* **Terrain Elevation (DEM):** WorldClim 2.1 Elevation Dataset (2020). Elevation in meters at 30 arc-seconds resolution (~1 km grid). [Source Link](https://www.worldclim.org/data/worldclim21.html)
* **Infrastructural Networks (Roads & Ports):** OpenStreetMap (OSM) global major roads and Natural Earth Major Commercial Shipping Ports (1:10m scale).

### Siting Constraints (No-go exclusion layers)
* **Ramsar Wetlands Boundaries:** Ministry of Environment, Forest and Climate Change (MoEFCC) via Bharat Maps (2023). Ecologically sensitive wetlands protected under the Ramsar Convention.
* **Protected Areas (National Parks & Wildlife Sanctuaries):** World Database on Protected Areas (WDPA, 2024) and Ministry of Environment (MoEFCC) via PM GatiShakti administrative portal.
* **Forest Boundaries:** Survey of India (SOI) Forest boundary datasets (2023) representing state-designated reserved and protected forest divisions.
* **Agricultural Cropland Exclusions:** EarthEnv Consensus Land Cover (2016). Class 7 (Cultivated and Managed Vegetation) prevalence grid at 30 arc-seconds. Exclusions are applied to cells where cropland prevalence exceeds 50%. [Source Link](https://www.earthenv.org/landcover)

---

## 4. Results and Discussion (Map Analysis)

### A. Water Stress and Groundwater Depletion Map
The regional water stress analysis highlights the critical baseline municipal water deficits across India's coastlines. Significant water stress (Baseline Water Stress score $>4.0$, representing extremely high stress) and severe groundwater depletion are concentrated along the northwest coast (Gujarat and parts of Maharashtra) and the southeast coast (Tamil Nadu and Andhra Pradesh). These regions correspond directly to highly populated agricultural and industrial corridors where surface water supplies are fully allocated and coastal aquifers suffer from marine salinity intrusion. Siting large-scale nuclear desalination facilities in these stressed pockets directly targets the areas of greatest public and industrial water need, providing a climate-resilient water source to augment municipal reservoirs.

![Map 3: Regional Baseline Water Stress in India](C:/Users/Pramod/.gemini/antigravity/brain/095c3d62-04e5-435c-adcc-fa396c1a01b9/map3_water_stress.png)

### B. Nuclear Proximity Map
The proximity analysis maps the primary technical co-location constraint: the 25 km buffer zones surrounding active and proposed coastal nuclear power plants. Direct coupling (using low-pressure turbine exhaust steam for thermal distillation) is thermodynamically viable only within 10 km due to steam pipeline heat loss. Between 10 and 25 km, electrical coupling via power grid transmission to drive Reverse Osmosis (RO) high-pressure pumps remains technically feasible. Coastal sites beyond 25 km are excluded from the overlay analysis, establishing nuclear-desalination co-location as the dominant spatial constraint. The concentric 0-25 km distance rings around Tarapur, Kakrapar, Madras, Kudankulam, Kaiga, and proposed sites like Jaitapur and Haripur represent the target zones for high-suitability scores.

![Map 2: Nuclear Proximity Co-Location Zones (25 km buffer)](C:/Users/Pramod/.gemini/antigravity/brain/095c3d62-04e5-435c-adcc-fa396c1a01b9/map2_nuclear_proximity.png)

### C. Constraint and Exclusion Map
The constraint analysis demonstrates the cumulative spatial impact of legal, environmental, and physical restrictions on industrial development. Large expanses of coastal land are designated as reserved forests, protected national parks, or ecologically fragile Ramsar wetlands, which are masked out to ensure compliance with environmental preservation laws. The integration of two new layers—the Coastal Regulation Zone (CRZ) 500m inland buffer and agricultural croplands with $>50\%$ prevalence—reduced the total suitable area by **92.91%** (from 6,845 sq km to 485 sq km). The cropland mask was the single most high-impact constraint, removing 6,341 sq km of land. This visualizes the intense land-use conflict in coastal India, where fertile deltaic plains dominate the shorelines, and ensures that the final candidate sites are restricted to low-value, non-conflicting barren zones.

![Map 4: Cumulative Environmental & Regulatory Constraint Map](C:/Users/Pramod/.gemini/antigravity/brain/095c3d62-04e5-435c-adcc-fa396c1a01b9/map4_constraints.png)

### D. Final Siting Suitability Map
The final MCDA suitability map displays the spatial distribution of suitability scores (0–100%) for nuclear desalination across India's coastline. Rather than showing a uniform coast, the map illustrates that suitable zones are restricted to highly concentrated, narrow pockets along the western and southeastern shores. This geographic filtering is the direct result of applying the cumulative binary constraint mask. The remaining suitable pockets (totaling 485 sq km) exhibit scores ranging from 20% to 76%, with the highest scores clustered near nuclear facilities where flat terrain, barren soils, and infrastructure proximity align. This map highlights the rare coastal locations where large-scale nuclear desalination can be implemented with minimal regulatory or social conflict.

![Map 1: Final Nuclear Desalination Suitability Map of India](C:/Users/Pramod/.gemini/antigravity/brain/095c3d62-04e5-435c-adcc-fa396c1a01b9/map1_final_suitability.png)

### E. Top Candidate Regions (Siting Clusters)
By grouping adjacent suitable cells into contiguous polygons (minimum area $\ge 1.0\text{ sq km}$), the model extracted and ranked the top 10 candidate regions. To resolve the visual scaling limitations of a national map, the candidate layout includes three high-resolution local subplots (Insets A, B, and C) centered on the primary regional clusters:
* **West Bengal (Proposed Haripur Site):** Features the highest-scoring candidate sites (Ranks 1 and 3, scores 73.43% and 71.70%), which are located in sandy barren soils.
* **Maharashtra (Active Tarapur Site):** Includes a large, highly viable 16.0 sq km contiguous zone (Rank 5, score 70.68%) immediately adjacent to the operating Tarapur Atomic Power Station.
* **Tamil Nadu (Active Madras/Kalpakkam Site):** Features Candidate 94 (3.0 sq km, score 71.35%) near the Madras Atomic Power Station, highly suitable for supplementing Chennai's urban water grid.

![Map 5: Top Candidate Regions Map (Multi-Panel Zoom-In)](C:/Users/Pramod/.gemini/antigravity/brain/095c3d62-04e5-435c-adcc-fa396c1a01b9/map5_candidates.png)

---

## 5. Candidate Siting Ranking Table

The table below details the top 10 contiguous candidate regions extracted by the spatial model, ranked by their mean suitability score:

| Rank | Region ID | State | Latitude | Longitude | Area (sq km) | Mean Score (%) | Max Score (%) | Nearest Nuclear Plant | Plant Distance (km) | Coast Distance (km) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | 103 | West Bengal | 21.6900 | 87.7207 | 8.0 | 73.43% | 73.44% | Haripur (Proposed) | 8.48 | 1.97 |
| **2** | 3 | Maharashtra | 19.9040 | 72.6851 | 1.0 | 71.71% | 71.71% | Tarapur (Active) | 8.47 | 2.01 |
| **3** | 102 | West Bengal | 21.6706 | 87.6530 | 14.0 | 71.70% | 74.32% | Haripur (Proposed) | 8.97 | 2.06 |
| **4** | 94 | Tamil Nadu | 12.6516 | 80.1972 | 3.0 | 71.35% | 75.48% | Madras (Active) | 10.68 | 1.77 |
| **5** | 2 | Maharashtra | 19.8137 | 72.7423 | 16.0 | 70.68% | 72.21% | Tarapur (Active) | 8.47 | 2.61 |
| **6** | 95 | Tamil Nadu | 12.6787 | 80.1973 | 1.0 | 70.00% | 70.00% | Madras (Active) | 13.62 | 3.30 |
| **7** | 14 | Maharashtra | 16.5860 | 73.3663 | 1.0 | 68.69% | 68.69% | Jaitapur (Proposed) | 2.70 | 1.23 |
| **8** | 15 | Maharashtra | 16.5943 | 73.3469 | 1.0 | 68.57% | 68.57% | Jaitapur (Proposed) | 0.52 | 1.59 |
| **9** | 16 | Maharashtra | 16.6134 | 73.3650 | 1.0 | 68.29% | 68.66% | Jaitapur (Proposed) | 2.76 | 0.55 |
| **10** | 17 | Maharashtra | 16.6155 | 73.3850 | 8.0 | 66.39% | 68.66% | Jaitapur (Proposed) | 4.71 | 1.55 |

---

## 6. Engineering and Siting Recommendations

1. **Prioritize Large Contiguous Sites for Phase 1 Siting:**
   * Direct initial feasibility studies toward Candidate 102 in West Bengal (14.0 sq km) and Candidate 2 in Maharashtra (16.0 sq km). Their large contiguous areas provide ample land buffer for heavy industrial layouts and future thermal storage expansions.
2. **Subsurface Marine Pipeline Design for CRZ Compliance:**
   * Siting processing buildings must occur outside the 500m CRZ limit, but marine water intake and brine outfall channels must traverse this zone. Subsurface pipeline tunneling using Horizontal Directional Drilling (HDD) is strongly recommended to protect shoreline dune systems.
3. **Steam vs. Electrical Coupling Selection:**
   * Deploy direct thermal coupling (low-pressure steam extraction from the steam turbine cycle) to drive Multi-Effect Distillation (MED) or Multi-Stage Flash (MSF) systems for candidates within 10 km (e.g. Candidates 103, 3, 2, 15).
   * Utilize electrical coupling to power Reverse Osmosis (RO) systems for more distant candidates (10-25 km) like Candidate 94 (Tamil Nadu) to avoid thermal pipe transmission losses.

---

## 7. Conclusion

A GIS-based Multi-Criteria Decision Analysis (MCDA) framework was successfully developed to identify and rank suitable locations for nuclear-powered seawater desalination in India. The model incorporated 10 socioeconomic, technical, and topographical factor layers alongside 5 binary environmental and regulatory constraints. 

By integrating Coastal Regulation Zone (CRZ) buffers and agricultural land exclusions, the suitable land area was reduced by **92.91%** to a highly focused **485 sq km**, preventing social conflict over fertile croplands and ensuring legal environmental compliance. The spatial rankings successfully identified three high-suitability coastal clusters located in West Bengal (Haripur), Maharashtra (Tarapur), and Tamil Nadu (Madras/Kalpakkam). Siting facilities in these pre-approved, non-conflicting zones represents a viable path forward for drought-resilient water security in coastal India.

---

## 8. Future Scope

* **Real-time Water Demand Projections:** Incorporate dynamic population growth rates and climate-driven municipal water demand projections for 2050 to evaluate long-term supply deficits.
* **Power Grid Transmission Integration:** Model local electrical grid capacities and substation locations to optimize the transmission of desalinated water via electrical Reverse Osmosis (RO) pumping.
* **Seismic Hazard Analysis:** Overlay active fault lines and Peak Ground Acceleration (PGA) data to exclude high-risk earthquake zones near processing facilities.
* **Detailed Economic Cost Modeling:** Calculate localized capital expenditures (CAPEX) and operating expenditures (OPEX) based on pipeline distance, pumping lift elevation, and local land prices.
* **Climate Change Impacts:** Model future sea-level rise and coastal erosion trends to ensure that candidate sites remain safe from inundation over a 60-year operational life.

---

## 9. Technical Presentation Slides

### Slide 1: Title Slide
* **Title:** Multi-Criteria Siting Analysis for Nuclear-Coupled Seawater Desalination in India
* **Subtitle:** Identifying legally compliant, non-conflicting, and technically viable desalination zones
* **Presenter:** Technical Siting Team

### Slide 2: Problem Statement
* **Key Bullet Points:**
  * India is facing a severe municipal freshwater crisis, with depleted coastal aquifers suffering from marine salinity intrusion.
  * Seawater desalination represents a critical, weather-independent supply option.
  * Nuclear-coupled systems offer a low-carbon energy source, utilizing turbine steam or electricity for desalination.
* **Visual:** WRI Baseline Water Stress Map of India (Map 3).

### Slide 3: Project Objectives
* **Key Bullet Points:**
  * Develop a GIS-based MCDA framework to find optimal sites along India's coastline.
  * Integrate strict environmental regulations (Ramsar, Forests, CRZ) and protect agricultural livelihoods.
  * Rank candidates and identify viable clusters to guide state-level land acquisition.

### Slide 4: Datasets & Projected Coordinate System
* **Key Bullet Points:**
  * Master Grid Projection: EPSG:7755 (WGS 84 / India Zone 1b) to preserve distance and area calculations.
  * Datasets: WorldClim DEM, WRI Aqueduct, WorldPop, PM GatiShakti administrative data, EarthEnv Land Cover classes.
  * Input Resolution: 1 km grid cells.

### Slide 5: MCDA Methodology Flowchart
* **Key Bullet Points:**
  * Euclidean Distance Transforms (EDT) for coastline and nuclear plant buffers.
  * 10 weighted overlay factors (Nuclear Proximity 30%, Seawater Access 25%, Water Stress 10%, etc.).
  * 5 binary constraint masks (Forests, Protected Areas, Wetlands, 500m CRZ, >50% Cropland).
* **Visual:** Methodology Flowchart Diagram.

### Slide 6: Sensitivity Analysis (Before vs. After Exclusions)
* **Key Bullet Points:**
  * Baseline suitable area: 6,845 sq km.
  * Integrating CRZ (50 sq km excluded) and Croplands (6,341 sq km excluded) reduced suitable area to 485 sq km (-92.91%).
  * Siting is successfully restricted to low-value, non-conflicting barren zones.
* **Visual:** Exclusion mask sensitivity chart or Constraint Map (Map 4).

### Slide 7: Siting Results & Top 10 Ranked Candidates
* **Key Bullet Points:**
  * Top candidate is Candidate 103 (West Bengal) with a mean suitability score of 73.43%.
  * Candidate 2 (Maharashtra) represents the largest contiguous pocket (16 sq km, 70.68% score) next to Tarapur.
  * Candidate 94 (Tamil Nadu) is a highly stressed 3 sq km pocket near Chennai.
* **Visual:** Candidate Siting Ranking Table.

### Slide 8: Primary Siting Clusters (Zoomed Views)
* **Key Bullet Points:**
  * West Bengal Cluster (Haripur): Flat, sandy barren soils; ideal for proposed plant coupling.
  * Maharashtra Cluster (Tarapur): High industrial demand corridor, adjacent to active 1400MW nuclear plant.
  * Tamil Nadu Cluster (Madras): Chronically water-stressed region, near established Kalpakkam site.
* **Visual:** Multi-panel Candidate Zoom Map (Map 5).

### Slide 9: Siting and Engineering Recommendations
* **Key Bullet Points:**
  * Direct thermal coupling (MED/MSF) for sites within 10 km (Tarapur and Haripur candidates).
  * Electrical Reverse Osmosis (RO) coupling for sites 10–25 km away (Chennai/Madras candidate).
  * Subsurface Horizontal Directional Drilling (HDD) pipelines to bypass 500m CRZ zones.

### Slide 10: Conclusion & Future Scope
* **Key Bullet Points:**
  * Model successfully identifies 485 sq km of legally compliant, technically viable siting pockets.
  * Future scope: Model grid power capacities, integrate seismic risk maps, and incorporate sea-level rise inundation risks.
