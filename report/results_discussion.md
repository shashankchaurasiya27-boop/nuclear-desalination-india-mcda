# Results and Discussion: Spatial Suitability Modeling for Nuclear Desalination in India

This chapter presents the spatial modeling results of the updated Multi-Criteria Decision Analysis (MCDA) workflow for siting nuclear-coupled seawater desalination facilities along the coastline of India. By integrating high-impact criteria—specifically the Coastal Regulation Zone (CRZ) 500m exclusion buffer, agricultural land (cropland) exclusion, and wasteland (barren land) suitability scoring—the model achieves a new level of real-world planning precision.

---

## 1. Spatial Suitability Distribution and Area Recalculation

The baseline MCDA model, which only accounted for nuclear proximity, coastal distance, water stress, population density, forests, protected areas, and terrain limits, identified a total suitable area of **6,845.00 sq km** along the east and west coasts of India. However, the updated model shows a significant reduction in suitable land:

* **Suitable Area After Integration**: **485.00 sq km** (a net reduction of **6,360.00 sq km**, or **-92.91%**).
* **Mean Suitability Score**: Decreased from **55.20%** to **48.72%**.

This sharp decrease in suitable land represents a critical finding for national planning. It indicates that the vast majority of coastal land within 25 km of nuclear plants and 100 km of the coast is either ecologically protected, agricultural, or regulated by coastal zone laws. The remaining 485 sq km represents highly concentrated, non-conflicting pockets that are technically viable, legally compliant, and socially acceptable.

---

## 2. Quantitative Sensitivity Analysis of Individual Exclusions

To understand the drivers of this spatial change, a sensitivity analysis was performed to isolate the impact of each newly integrated layer on the previously suitable land:

```
                  Cumulative Exclusion Mask Sensitivity
                  
  [Before Suitability: 6,845 sq km]
         │
         ├───► Excluded by 500m CRZ Buffer alone: 50.00 sq km
         │
         ├───► Excluded by Cropland >50% alone:   6,341.00 sq km
         │
         ├───► Overlap (Both CRZ & Cropland):    31.00 sq km
         │
         └───► [Net Remaining Suitable Area: 485.00 sq km]
```

### A. The Impact of Coastal Regulation Zone (CRZ) Exclusion
The 500m inland buffer from the High Tide Line (HTL) excluded **50.00 sq km** of land that was otherwise highly suitable due to its immediate proximity to seawater. In terms of engineering, shoreline sites minimize intake pipeline costs and static pumping lift. However, from a regulatory standpoint, the CRZ notifications strictly prohibit new industrial constructions in this fragile coastal ribbon to protect dune systems and prevent pollution. The model successfully restricts development to a buffer zone between $500\text{ m}$ and $100\text{ km}$ from the coastline.

### B. The Dominant Impact of Agricultural Land (Cropland) Exclusion
The exclusion of pixels with $> 50\%$ cropland prevalence removed **6,341.00 sq km** from the suitable area, making it the single most high-impact constraint in the model. 
- **The Land Conflict**: India's coastal plain regions, particularly along the deltaic East Coast (Andhra Pradesh, Tamil Nadu, West Bengal) and the fertile West Coast (Maharashtra, Gujarat), are characterized by intense agricultural cultivation (paddy fields, coconut plantations, orchards). 
- **Planning Implication**: Siting a heavy industrial facility (such as a nuclear-coupled desalination plant) on productive agricultural land leads to land acquisition delays, high resettlement costs, and local social friction. Restricting the suitability model to non-agricultural zones ensures the preservation of local livelihoods and food security.

### C. The Role of Wasteland (Barren Land) Suitability
The integration of Class 11 (Barren/Sparse Vegetation) as a positive factor (5% weight) helped prioritize undeveloped, low-value land.
- Within the final suitable zones, the average barren land prevalence is **2.93%**, with **32.00 sq km** of the final suitable area containing $>20\%$ barren land.
- By assigning a positive score weight to barren land, the model naturally shifts the ranking toward barren soils, reducing land acquisition friction and excavation costs.

---

## 3. Analysis of the Top 10 Candidate Siting Regions

Contiguous suitable grid cells were grouped into distinct spatial polygons (minimum size: 1.0 sq km) to identify candidate regions. These regions were ranked based on their **mean suitability score**:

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

## 4. Discussion of Primary Siting Clusters

The top candidates are grouped into three coastal clusters. Each cluster has unique geographical, technical, and socio-economic characteristics:

### A. The West Bengal Cluster (Proposed Haripur Site) - Ranks 1 and 3
- **Geographic Profile**: Located along the East Midnapore coast of West Bengal, near the proposed Haripur nuclear power plant site. 
- **Strengths**: Candidates 103 (8.0 sq km) and 102 (14.0 sq km) show the highest mean suitability scores in the country (**73.43%** and **71.70%**). These regions have a flat topography (average slope $< 1.5^\circ$), low elevations, and are located within 10 km of the proposed steam/power coupling source.
- **Water stress context**: Although West Bengal receives high seasonal monsoon rainfall, its coastal aquifers suffer from high salinity and arsenic contamination. Developing a large desalination facility here would provide a secure, drought-resilient potable water source for regional municipal networks.
- **Siting feasibility**: These candidates consist of sandy barren pockets and saline flats, minimizing conflict with regional agricultural land.

### B. The Maharashtra Cluster (Active Tarapur Site) - Ranks 2 and 5
- **Geographic Profile**: Located in the Palghar district of Maharashtra, surrounding the active Tarapur Atomic Power Station (TAPS 1-4).
- **Strengths**: Tarapur represents an active nuclear facility with 1,400 MW operating capacity. Candidate 2 is a large **16.0 sq km** contiguous zone with a mean suitability score of **70.68%** and a maximum score of **72.21%**. It is located at an average distance of 8.47 km from the plant and 2.61 km from the shoreline.
- **Demand context**: This cluster is located close to the highly industrialized Mumbai-Pune corridor and the expanding Mumbai Metropolitan Region (MMR). The water demand for industrial estates (MIDC) and urban municipal supplies is exceptionally high, and groundwater is heavily depleted.
- **Feasibility**: Siting a plant in this industrial corridor aligns well with existing transmission lines, road networks, and heavy machinery shipping ports.

### C. The Tamil Nadu Cluster (Active Madras/Kalpakkam Site) - Ranks 4 and 6
- **Geographic Profile**: Located in the Chengalpattu district of Tamil Nadu, near the Madras Atomic Power Station (MAPS) and the Prototype Fast Breeder Reactor (PFBR) at Kalpakkam.
- **Strengths**: Candidate 94 (3.0 sq km) and Candidate 95 (1.0 sq km) are located within 11–14 km of the nuclear facility, with a high mean suitability score of **71.35%**.
- **Water stress context**: Tamil Nadu is one of the most water-stressed states in India, characterized by high baseline water stress (WRI score > 4.0) and severe coastal groundwater overdraft. Chennai already relies on existing desalination plants (Minjur, Nemmeli). Developing a large-scale nuclear-coupled facility at Kalpakkam would significantly scale up water supply to Chennai and adjacent industrial hubs.
- **Feasibility**: This region consists of coastal sand dunes and barren scrublands, avoiding agricultural land conflicts.

---

## 5. Engineering and Siting Recommendations

1. **Prioritize West Bengal and Maharashtra Clusters**:
   - The large contiguous sizes of Candidate 102 in West Bengal (14.0 sq km) and Candidate 2 in Maharashtra (16.0 sq km) provide ample land for both the industrial desalination structures and future expansion.
2. **Design Intakes Beyond the 500m CRZ Buffer**:
   - While the processing facility itself must be built outside the 500m CRZ exclusion boundary, the marine intake and outfall pipelines must cross this zone. Pipelines must be designed as subsurface tunnels (horizontal directional drilling) to minimize ecological disruption to the intertidal zone.
3. **Steam and Electrical Coupling Optimization**:
   - For candidates within 10 km (e.g., Candidates 103, 3, 2, 15, and 16), direct thermal coupling (using low-pressure extraction steam from the turbine cycle to drive Multi-Effect Distillation (MED) or Multi-Stage Flash (MSF) plants) is highly recommended. 
   - For candidates further away (10 to 25 km), electrical coupling to drive Reverse Osmosis (RO) high-pressure pumps is the only viable thermodynamic option due to thermal piping losses.
