# Executive Summary: Spatial Suitability Mapping for Nuclear Desalination in India

### 1. Context and Objective
India is facing severe water stress, driven by a growing population, rapid industrialization, and depleting groundwater reserves. In coastal regions, where groundwater pumping has led to seawater intrusion, large-scale seawater desalination is a critical solution. 

By coupling desalination plants with nuclear power facilities, we can leverage either electricity (for Reverse Osmosis - RO) or extraction steam (for Multi-Effect Distillation - MED) to produce municipal-scale potable water. This project establishes a Multi-Criteria Decision Analysis (MCDA) framework to identify and rank suitable siting zones that are technically viable, legally compliant, and minimize conflict with agricultural and environmental resources.

---

### 2. Methodology
The spatial model utilizes a projected **1 km x 1 km grid** in the local Projected Coordinate Reference System **`WGS 84 / India Zone 1b (EPSG:7755)`**. The model combines a Weighted Linear Combination (WLC) overlay of factors with strict binary constraint masks:

* **Weighted Factor Layers (10 layers)**: Nuclear Proximity (30%), Seawater Access (25%), Baseline Water Stress (10%), Groundwater Depletion (10%), Population Demand (10%), Wasteland Suitability (5%), Elevation (2.5%), Slope (2.5%), Road Proximity (2.5%), and Port Proximity (2.5%).
* **Binary Exclusion Constraints (5 layers)**: Reserved Forests, Protected Areas (WDPA), Ramsar Wetlands, Coastal Regulation Zone (CRZ) 500m inland shoreline buffer, and Agricultural Land (Croplands $> 50\%$ prevalence).

---

### 3. Key Findings & Spatial Sensitivity
The integration of CRZ buffer regulations and agricultural land protections significantly refined the suitability model, preventing industrial development on productive farmland:

* **Area Reduction**: The total suitable area dropped from **6,845.00 sq km** (baseline) to **485.00 sq km** (final model), representing a **92.91% reduction** in available land.
* **The Cropland Constraint**: Agricultural land exclusion was the single largest driver of change, removing **6,341.00 sq km** of land. This highlights the intense land-use conflict in coastal India, where fertile deltaic plains dominate the shorelines.
* **The CRZ Constraint**: The 500m CRZ buffer excluded **50.00 sq km** of coastal land, ensuring environmental compliance with national coastal protection laws.

---

### 4. Siting Recommendations (Top 3 Clusters)
Adjacent suitable cells were grouped into contiguous regions (minimum area $\ge 1.0\text{ sq km}$) and ranked by mean suitability score:

```
                            TOP SITING CLUSTERS
                            
      ┌───────────────────────┬───────────────────────┬───────────────────────┐
      │   West Bengal Coast   │   Maharashtra Coast   │   Tamil Nadu Coast    │
      │   (Haripur Cluster)   │   (Tarapur Cluster)   │   (Madras Cluster)    │
      ├───────────────────────┼───────────────────────┼───────────────────────┤
      │ • Rank 1: 8.0 sq km   │ • Rank 2: 1.0 sq km   │ • Rank 4: 3.0 sq km   │
      │   (73.43% score)      │   (71.71% score)      │   (71.35% score)      │
      │ • Rank 3: 14.0 sq km  │ • Rank 5: 16.0 sq km  │ • Rank 6: 1.0 sq km   │
      │   (71.70% score)      │   (70.68% score)      │   (70.00% score)      │
      ├───────────────────────┼───────────────────────┼───────────────────────┤
      │ Flat sandy soils;     │ High industrial demand│ Severe water stress;  │
      │ proposed co-location  │ near Mumbai corridor; │ established nuclear   │
      │ with Haripur plant.   │ active power coupling.│ site at Kalpakkam.    │
      └───────────────────────┴───────────────────────┴───────────────────────┘
```

* **West Bengal (Proposed Haripur Site)**: Candidates 103 and 102 show the highest suitability scores due to flat terrain, low agricultural conflict, and close proximity to the proposed plant.
* **Maharashtra (Active Tarapur Site)**: Candidate 2 is a large, highly viable **16.0 sq km** zone adjacent to the operating Tarapur Atomic Power Station, providing a direct supply pathway to the Mumbai Metropolitan Region.
* **Tamil Nadu (Active Madras/Kalpakkam Site)**: Candidate 94 represents a highly suitable 3.0 sq km pocket near the Madras Atomic Power Station, ideal for addressing the chronic water deficits of Chennai.

---

### 5. Policy and Implementation Directives
1. **Focus on Pre-Approved Pockets**: Direct feasibility studies and land acquisition efforts toward the identified 485 sq km of non-agricultural, non-forested zones to accelerate approvals.
2. **Subsurface Pipeline Design**: Mandate horizontal directional drilling (HDD) for intake/outfall marine pipelines to cross the 500m CRZ zone without disrupting the coastal environment.
3. **Optimized Energy Coupling**: Deploy direct thermal coupling (low-pressure steam extraction) for sites within 10 km (e.g. Tarapur and Haripur candidates) to maximize thermodynamic efficiency, and Reverse Osmosis (RO) for more distant candidates.
