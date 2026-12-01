# Methodology Flowchart: MCDA Spatial Workflow

This flowchart illustrates the multi-stage GIS spatial processing and Multi-Criteria Decision Analysis (MCDA) workflow used to model nuclear desalination suitability in India.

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
