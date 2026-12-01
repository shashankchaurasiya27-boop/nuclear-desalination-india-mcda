# Practical Guide: GIS-Based Multi-Criteria Decision Analysis (MCDA) for Nuclear Desalination

This guide is designed to walk you through the data management, spatial preprocessing, mathematical algorithms, and software workflows required to build a suitability map for Nuclear Desalination in India.

---

## 1. Core Concepts: MCDA in GIS

Multi-Criteria Decision Analysis (MCDA) combines spatial data representing different criteria (factors and constraints) to solve a decision problem (finding the best locations).

### Factors vs. Constraints
* **Constraints (Exclusions)**: Binary layers where a cell is either suitable ($1$) or completely unsuitable ($0$). Examples: Forests, protected areas, national parks, marine reserves, active fault zones. If a cell is $0$ in any constraint layer, its final suitability score becomes $0$ (Excluded).
* **Factors (Suitability Criteria)**: Continuous layers where cells are graded on a scale (e.g., $0$ to $100$ or $0$ to $1$). Examples: Distance to nuclear plants, water stress, population density.

### The MCDA Equation
The standard overlay method is the **Weighted Linear Combination (WLC)** combined with a binary constraint multiplication:

$$S = \left( \sum_{i=1}^{n} w_i x_i \right) \times \prod_{j=1}^{m} c_j$$

Where:
* $S$ = Final suitability score (e.g., $0$ to $100\%$)
* $w_i$ = Relative weight assigned to factor $i$ (sum of all $w_i = 1$)
* $x_i$ = Standardized suitability value of factor $i$ (e.g., $0$ to $100$)
* $c_j$ = Binary value of constraint $j$ ($0$ or $1$)

---

## 2. Coordinate Reference Systems (CRS): The Golden Rule

Before doing any distance-based calculations, you **must** use a projected coordinate system, not a geographic one.
* **Geographic CRS (e.g., EPSG:4326 - WGS 84)**: Measured in decimal degrees. If you run a buffer of "5" on this, QGIS will buffer by 5 degrees (~550 km), not 5 km!
* **Projected CRS (e.g., UTM Zone 43N - EPSG:32643 or India LCC - EPSG:7755)**: Measured in meters. This allows you to calculate distances, areas, and buffers accurately in meters/kilometers.

**Recommended CRS for India-wide analysis:**
* **EPSG:7755 (WGS 84 / India Zone 1b)** or **EPSG:32643 (WGS 84 / UTM Zone 43N)** (covers western/central India; you can also use UTM Zone 44N EPSG:32644 for eastern India, or a custom Lambert Conformal Conic projection that covers the entire country).

---

## 3. Data Processing Workflow

### Step A: Alignment (Preprocessing)
To perform cell-by-cell raster algebra:
1. **Re-project** all layers to your chosen projected CRS (e.g., EPSG:7755).
2. **Clip** all vector and raster layers to the administrative boundary of India.
3. **Resample/Rasterize**: All layers must be converted to raster grids with the **same cell size** (e.g., $1\text{ km} \times 1\text{ km}$ pixels) and **same spatial extent**. If the extents or pixel grids do not align, spatial calculations will fail or align incorrectly.

### Step B: Standardizing Criteria (Reclassification)
Different layers have different units (e.g., population density in people/$\text{km}^2$, distance in km, water stress as an index of 1–5). You must convert them all to a standard scale (e.g., $0$ to $100$):

1. **Distance to Nuclear Plants**:
   * $0\text{ km} \rightarrow 100$
   * $0 - 5\text{ km} \rightarrow 85$
   * $5 - 10\text{ km} \rightarrow 70$
   * $10 - 15\text{ km} \rightarrow 55$
   * $15 - 20\text{ km} \rightarrow 40$
   * $20 - 25\text{ km} \rightarrow 25$
   * $> 25\text{ km} \rightarrow 0$

2. **Distance to Coastline**:
   * Near coast ($0 - 5\text{ km}$) $\rightarrow 100$
   * Moderate ($5 - 20\text{ km}$) $\rightarrow 70$
   * Inland ($> 20\text{ km}$) $\rightarrow 0$ (if desalination plants must be strictly near coastal intakes).

### Step C: Weight Assignment using AHP
The **Analytic Hierarchy Process (AHP)** helps you determine weights objectively through pairwise comparisons rather than guessing them.
1. Create a matrix of your factors.
2. Rate each pair on a scale of $1$ (equally important) to $9$ (extremely more important).
3. Compute the normalized principal eigenvector of the matrix. This vector gives the weights $w_i$.
4. Check the **Consistency Ratio (CR)**. If $\text{CR} < 0.10$, your weight assignments are mathematically consistent.

---

## 4. How to Execute in QGIS (Step-by-Step)

If you prefer a visual GUI interface, QGIS makes this simple:

### 1. Handling Points (e.g., Nuclear Plants)
- Import your plants using **Layer -> Add Layer -> Add Delimited Text Layer** (using your CSV with Lat/Long).
- Save/Export the layer in a projected CRS (e.g., right-click layer -> **Export -> Save Features As** -> Select CRS EPSG:7755).

### 2. Creating Proximity/Distance Rasters
- Go to **Raster -> Analysis -> Proximity (Raster Distance)**.
- Input: Your rasterized nuclear plant layer.
- Output: A continuous distance-to-source raster.

### 3. Reclassifying Rasters
- Use the QGIS Processing Toolbox (Ctrl+Alt+T) and search for **Reclassify by Table**.
- Define your ranges (e.g., $0$ to $5000\text{ m} \rightarrow 85$, $5000$ to $10000\text{ m} \rightarrow 70$, etc.).

### 4. Running the Overlay (Raster Calculator)
- Go to **Raster -> Raster Calculator**.
- Enter your formula using the weights and constraint layers:
  ```text
  ("Nuclear_Proximity@1" * 0.15 + "Water_Stress@1" * 0.25 + "Pop_Density@1" * 0.10) * "Forest_Exclusion@1"
  ```
- This will output a single GeoTIFF file showing suitability from $0$ to $100\%$.

---

## 5. How to Automate in Python

Python is ideal for this because running 20+ layers manually in QGIS is tedious, and if you change a single weight, you have to rerun everything. With Python, you can rerun the whole pipeline in seconds.

### Key Libraries
- `geopandas`: For reading and manipulation of vector data (shapefiles, GeoJSON).
- `shapely`: For geometric operations (calculating distances, intersections).
- `numpy`: For fast grid-based calculations.
- `rasterio`: For reading, writing, and aligning GeoTIFF raster layers.
- `matplotlib`: For generating beautiful plots and visual maps.

We have created a demonstration script in `scripts/nuclear_proximity_analysis.py` to show you exactly how to do this. Read the code comments to see how geometries are projected, distance matrices are calculated, and raster overlays are executed programmatically.
