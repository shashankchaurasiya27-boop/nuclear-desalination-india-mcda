# Guide: QGIS Print Layouts for Publication-Quality Maps

This guide provides step-by-step instructions on how to load, style, and compose five publication-quality maps using the final MCDA outputs. These maps are pre-configured to align with the EPSG:7755 coordinate reference system.

---

## Preparation: Set the Project Coordinate System
1. Open QGIS.
2. In the bottom-right corner of the window, click on the **EPSG** code (e.g., EPSG:4326).
3. In the search box, type **`7755`** and select **`WGS 84 / India Zone 1b`**. Click **Apply** and **OK**.
4. This projected coordinate system ensures that distances (meters) and areas are rendered accurately without spatial distortion.

---

## Map 1: Final Suitability Map
This map displays the continuous suitability scores (0–100%) for nuclear desalination across India's coastal regions.

### Symbology & Layer Setup
1. **Load Layers**:
   - Raster: `data/processed/desalination_suitability_index_mcda_v2.tif`
   - Vector: `data/processed/nuclear_plants_projected.shp` and `proposed_coastal_nuclear_plants_projected.shp`
   - Vector: `data/processed/india_boundary_projected.shp`
2. **Style the Suitability Raster**:
   - Double-click `desalination_suitability_index_mcda_v2`. Go to **Symbology**.
   - Set **Render Type** to **Singleband pseudocolor**.
   - Under **Color ramp**, select **`Plasma`** or **`Viridis`**.
   - Under **Mode**, select **Continuous**. Set the minimum value to `0.1` (to hide zero-score pixels) and maximum to `100.0`.
   - Go to the **Transparency** tab. Set the **Global Opacity** to `90%`.
3. **Style the Nuclear Plants**:
   - Double-click the layers. In **Symbology**, choose a **Star** marker.
   - Set the size to `4.0 mm`, color to bright red (`#ff3300`), and stroke to white (`#ffffff`) with a width of `0.4 mm`.
   - Add labels: Go to the **Labels** tab, select **Single Labels**, and set **Value** to `Plant_Name`. Select a bold Sans-Serif font (e.g., Arial, 8pt, white text with a black buffer of 1mm).
4. **Style the India Boundary**:
   - Style as a simple outline with a dark grey color (`#333333`), stroke width of `0.3 mm`, and set fill to transparent.

### Layout setup
1. Go to **Project > New Print Layout...** and name it `Final_Suitability_Map`.
2. Right-click the canvas > **Page Properties...** > set size to **A4** and orientation to **Portrait**.
3. Click **Add Map** button (on the left panel) and drag a box across the canvas.
4. Go to **Item Properties** on the right panel. Set **Scale** to approximately `12,000,000` to center the entire country.
5. **Add Legend**:
   - Click **Add Legend**, place it in a corner.
   - Uncheck **Auto update**. Remove baseline layers (like boundary outlines) to keep only the Suitability Index color bar and the Nuclear Plants marker.
   - Edit the Suitability Index label to "Desalination Suitability (%)".
6. **Add Scale Bar**: Set units to **Kilometers**, choose **Double Box** style, and set segment size to `250 km`.
7. **Add North Arrow**: Place a clean, modern north arrow icon.
8. **Export**: Go to **Layout > Export as Image...**, choose **PNG**, and set the resolution to **300 DPI**.

---

## Map 2: Nuclear Proximity Map
This map highlights the primary technical constraint: the 25 km buffer zones around operating and proposed coastal nuclear plants.

### Symbology & Layer Setup
1. **Load Layers**:
   - Raster: `data/processed/india_nuclear_distance.tif`
   - Vector: `data/processed/nuclear_plants_projected.shp` and `proposed_coastal_nuclear_plants_projected.shp`
   - Vector: `data/processed/india_boundary_projected.shp`
2. **Style the Proximity Raster**:
   - Set **Render Type** to **Singleband pseudocolor**.
   - Select a warm, sequential color ramp (e.g., **`Oranges`** or **`Magma`**).
   - Click **Classify**. Set the values to represent distances in kilometers:
     - 0 to 5,000 m (0–5 km)
     - 5,000 to 10,000 m (5–10 km)
     - 10,000 to 15,000 m (10–15 km)
     - 15,000 to 20,000 m (15–20 km)
     - 20,000 to 25,000 m (20–25 km)
     - Above 25,000 m: Set opacity to `0%` (transparent) to show that these cells are excluded.
3. **Overlay Nuclear Plants**: Symbolize with red/orange star markers (as in Map 1).

### Layout setup
1. Open a new Print Layout named `Nuclear_Proximity_Map`.
2. Insert Map, Legend (labeled "Distance to Nuclear Plant (km)"), Scale Bar, and Title.
3. Export at **300 DPI**.

---

## Map 3: Water Stress Map
This map highlights the environmental drivers of the project: Baseline Water Stress (BWS) and Groundwater Depletion (GTD) in coastal regions.

### Symbology & Layer Setup
1. **Load Layers**:
   - Vector: `data/processed/india_water_stress_projected.shp`
   - Vector: `data/processed/india_boundary_projected.shp`
2. **Style the Water Stress Shapefile**:
   - Double-click `india_water_stress_projected`. Go to **Symbology**.
   - Select **Graduated** from the top dropdown.
   - Set **Value** to `bws_score` (Baseline Water Stress).
   - Select a color ramp from light yellow to deep red (e.g., **`Reds`** or **`YlOrRd`**).
   - Change **Classes** to `5`. Label the classes:
     - 0 – 1: Low (< 10%)
     - 1 – 2: Low-Medium (10–20%)
     - 2 – 3: Medium-High (20–40%)
     - 3 – 4: High (40–80%)
     - 4 – 5: Extremely High (> 80%)
   - Click **Classify** and **Apply**.
3. **Visualizing Groundwater Depletion**:
   - To show both drivers, duplicate the layer and set **Value** to `gtd_score` (Groundwater Depletion). Use a different color ramp (e.g., **`Blues`**) or print them side-by-side in a multi-map layout.

### Layout setup
1. Open a new Print Layout named `Water_Stress_Map`.
2. Style the legend clearly showing WRI categories (Low to Extremely High).
3. Export at **300 DPI**.

---

## Map 4: Constraint Map (No-Go Exclusion Zones)
This map illustrates the cumulative boundaries of all physical and regulatory restrictions (Forests, Protected Areas, Ramsar wetlands, CRZ buffer, and Croplands).

### Symbology & Layer Setup
1. **Load Layers**:
   - Vector: `data/processed/india_forests.shp` (color: `#2d7f34`, opacity: 70%, labeled "Reserved Forests")
   - Vector: `data/processed/india_protected_areas.shp` (color: `#d62728`, opacity: 80%, labeled "National Parks & Sanctuaries")
   - Vector: `data/processed/india_ramsar_wetlands.shp` (color: `#1f77b4`, opacity: 80%, labeled "Ramsar Wetlands")
   - Calculated CRZ Buffer: `data/processed/india_coastline.shp` styled with a `500m` buffer style or shown as a buffer overlay (color: `#e377c2`, opacity: 80%, labeled "500m CRZ Buffer").
   - Cropland raster: `data/raw/landcover/cropland.tif` reclassified using singleband pseudocolor (values $>50$ styled in solid orange/grey to represent excluded agricultural land).
2. **Apply Combined Mask**:
   - Create a layer group called "Exclusion Zones".
   - Adjust transparency so the overlapping exclusions appear as a dark, cumulative "no-go" area along the coast.

### Layout setup
1. Open a new Print Layout named `Constraint_Map`.
2. Add a clear, multi-categorical legend showing the colors for Forest, Protected Area, Ramsar Site, CRZ Buffer, and Croplands.
3. Export at **300 DPI**.

---

## Map 5: Candidate Regions Map (Top 10 Sites)
This map zooms into the top 10 contiguous candidate regions identified by the model, showing their spatial geometries and suitability scores.

### Symbology & Layer Setup
1. **Load Layers**:
   - Vector: `data/processed/top_10_candidate_regions.shp`
   - Vector: `data/processed/nuclear_plants_projected.shp` and `proposed_coastal_nuclear_plants_projected.shp`
   - Vector: `data/processed/india_boundary_projected.shp`
   - Raster: Add a high-resolution base satellite layer (like Google Satellite or Esri Satellite) using the **QuickMapServices** QGIS plugin.
2. **Style the Candidates**:
   - Double-click `top_10_candidate_regions`. Go to **Symbology**.
   - Select **Graduated**. Set **Value** to `mean_score`.
   - Use the **`Viridis`** or **`Plasma`** color ramp.
   - Click **Classify** and **Apply**.
   - Add Labels: Set **Labels** to **Single Labels**. Set **Value** to `reg_id` or `near_plant` to display the ID and the associated nuclear plant.
3. **Format Candidate Boundaries**:
   - Set the stroke/border color of the candidate polygons to a bold yellow (`#ffff00`) with a stroke width of `0.6 mm` to make them stand out on top of the dark satellite imagery.

### Layout setup
1. Open a new Print Layout named `Candidate_Regions_Map`.
2. Place a main map window showing the entire coastline of India with dots highlighting the top 10 sites.
3. **Insert Detail Map Views (Insets)**:
   - Use the **Map Themes** feature in QGIS to create zoomed-in detail windows for the three main clusters:
     - **Inset A**: East Midnapore coast, West Bengal (Haripur cluster).
     - **Inset B**: Palghar coast, Maharashtra (Tarapur cluster).
     - **Inset C**: Chengalpattu coast, Tamil Nadu (Madras/Kalpakkam cluster).
4. Add scale bars to each inset map.
5. Export at **300 DPI**.
