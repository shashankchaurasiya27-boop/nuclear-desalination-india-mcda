# Table: MCDA Criteria, Weights, Data Sources, and Exclusion Rules

This table summarizes the Multi-Criteria Decision Analysis (MCDA) model parameters used to identify suitable siting zones for nuclear-coupled seawater desalination in India. The model combines a Weighted Linear Combination (WLC) of factors with strict binary constraint masks.

| No. | Layer / Criterion Name | Category | Weight | Data Source | Reclassification & Scoring Logic | Hard Exclusion Cutoff (Constraint) |
| :---: | :--- | :---: | :---: | :--- | :--- | :--- |
| **1** | **Nuclear Proximity** | Technical (Factors) | 30.0% | NPCIL (Operating) & DAE (Proposed Coastal) | Distance to nearest nuclear plant:<br>• $\le 5\text{ km}$: 100 pts<br>• $5 - 10\text{ km}$: 85 pts<br>• $10 - 15\text{ km}$: 65 pts<br>• $15 - 20\text{ km}$: 40 pts<br>• $20 - 25\text{ km}$: 15 pts | Excluded if distance $> 25\text{ km}$ |
| **2** | **Seawater Accessibility** | Technical (Factors) | 25.0% | Natural Earth (1:10m Coastline) | Distance to nearest coastline:<br>• $\le 5\text{ km}$: 100 pts<br>• $5 - 10\text{ km}$: 90 pts<br>• $10 - 20\text{ km}$: 70 pts<br>• $20 - 50\text{ km}$: 40 pts<br>• $50 - 100\text{ km}$: 10 pts | Excluded if distance $> 100\text{ km}$ |
| **3** | **Baseline Water Stress (BWS)** | Environmental (Factors) | 10.0% | WRI Aqueduct Water Risk Atlas (v4.0) | Scaled WRI index ($0$ to $5$):<br>Score = $\text{BWS Score} \times 20$<br>(Higher water stress = higher priority) | None |
| **4** | **Groundwater Depletion (GTD)** | Environmental (Factors) | 10.0% | WRI Aqueduct (NASA GRACE) | Scaled depletion trend ($0$ to $5$):<br>Score = $\text{GTD Score} \times 20$<br>(Higher depletion = higher priority) | None |
| **5** | **Water Demand (Population)** | Socioeconomic (Factors) | 10.0% | WorldPop (2020 1km grid) | Scaled population density:<br>Score = $\text{Density} / 5.0$ (Clipped at 100)<br>($\ge 500\text{ people/km}^2$: 100 pts) | None |
| **6** | **Wasteland Suitability** | Land Use (Factors) | 5.0% | EarthEnv Consensus Land Cover (Class 11) | Percentage prevalence of barren land:<br>Score = $\text{Barren Prevalence}$ ($0 - 100\%$)<br>(Higher wasteland prevalence = higher score) | None |
| **7** | **Elevation** | Topographical (Factors) | 2.5% | WorldClim DEM (30 arc-seconds) | Ground elevation above sea level:<br>• $\le 50\text{ m}$: 100 pts<br>• $50 - 100\text{ m}$: 85 pts<br>• $100 - 250\text{ m}$: 60 pts<br>• $250 - 500\text{ m}$: 30 pts | Excluded if elevation $> 500\text{ m}$ |
| **8** | **Terrain Slope** | Topographical (Factors) | 2.5% | Calculated from WorldClim DEM | Slope gradient in degrees:<br>• $\le 2^\circ$: 100 pts<br>• $2 - 5^\circ$: 85 pts<br>• $5 - 10^\circ$: 60 pts<br>• $10 - 15^\circ$: 30 pts | Excluded if slope $> 15^\circ$ |
| **9** | **Road Network Proximity** | Infrastructure (Factors) | 2.5% | OpenStreetMap / Natural Earth Major Roads | Distance to major roads:<br>• $\le 2\text{ km}$: 100 pts<br>• $2 - 5\text{ km}$: 80 pts<br>• $5 - 10\text{ km}$: 50 pts<br>• $10 - 20\text{ km}$: 20 pts | None |
| **10** | **Port Proximity** | Infrastructure (Factors) | 2.5% | Natural Earth (1:10m Ports) | Distance to major commercial ports:<br>• $\le 10\text{ km}$: 100 pts<br>• $10 - 25\text{ km}$: 80 pts<br>• $25 - 50\text{ km}$: 50 pts<br>• $> 50\text{ km}$: 10 pts | None |
| **11** | **Forest Boundaries** | Land Use (Constraints) | **Mask** | Survey of India / MODIS LULC | Binary constraint: Forest areas = 0 (Excluded) | Excluded if cell intersects designated Forest land |
| **12** | **Protected Areas** | Environmental (Constraints) | **Mask** | PM GatiShakti 2024 / WDPA | Binary constraint: Protected Areas = 0 (Excluded) | Excluded if cell intersects National Parks / Sanctuaries |
| **13** | **Ramsar Wetlands** | Environmental (Constraints) | **Mask** | PM GatiShakti 2024 / RSIS | Binary constraint: Ramsar sites = 0 (Excluded) | Excluded if cell intersects Ramsar wetland |
| **14** | **Coastal Regulation Zone (CRZ)** | Environmental (Constraints) | **Mask** | Calculated (500m Shoreline buffer) | Binary constraint: 500m inland buffer = 0 (Excluded) | Excluded if cell is within 500m of the coastline |
| **15** | **Agricultural Land** | Land Use (Constraints) | **Mask** | EarthEnv Consensus Land Cover (Class 7) | Binary constraint: Cropland prevalence $> 50\% = 0$ | Excluded if cropland prevalence is $> 50\%$ |

---

### Key Formulas:

1. **Analytical Overlay Formula:**
   $$\text{Suitability Score} = \left( \sum_{i=1}^{10} S_i \times W_i \right) \times \prod_{j=11}^{15} C_j$$
   Where $S_i$ is the scaled factor score ($0-100$), $W_i$ is the criteria weight ($\sum W_i = 1.0$), and $C_j$ is the binary constraint mask value ($0$ or $1$).

2. **Cell Size and Projection Standard:**
   - **Spatial Resolution**: 1 km x 1 km (100 hectares per grid cell).
   - **Projected Coordinate System**: `EPSG:7755` (WGS 84 / India Zone 1b).
