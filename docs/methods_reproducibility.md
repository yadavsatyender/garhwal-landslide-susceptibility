# Methods Reproducibility Guide

This documents the QGIS-based workflow used to produce the Landslide Susceptibility Index
(LSI) in Yadav, Kumar & Islam (2026), *Integrated Multi-Criteria Decision-Making Analysis for
Sub-District Scale Landslide Susceptibility Zonation in the Garhwal Himalaya*, Earth Systems
and Environment. https://doi.org/10.1007/s41748-026-01263-8

No custom code was used for the core GIS analysis — all steps below were performed using
QGIS's built-in Processing Toolbox. This document is the reproducibility record in place of a
script. Table/equation numbers reference the published paper.

## Software

- QGIS [version] — record your exact version here
- Plugins used: [list any, e.g. SCP - Semi-Automatic Classification Plugin, if used]

## Step 1 — Data acquisition and standardization

All datasets (see `data/raw/` and Table 1 of the paper) were reprojected to **WGS 84 / UTM
Zone 44N (EPSG:32644)** and resampled to **30 m**.

- QGIS tool: `Raster → Projections → Warp (Reproject)`
- Continuous layers (DEM, rainfall): **bilinear** resampling
- Categorical layers (geology, LULC): **nearest neighbour** resampling
- Distance layers (roads, rivers): `Processing → Proximity (Raster Distance)`, computed in the
  projected CRS for metric accuracy

## Step 2 — Derive terrain layers from the DEM

- `Raster → Analysis → Slope`
- `Raster → Analysis → Aspect`
- Elevation used directly from the DEM

## Step 3 — Reclassify all 9 thematic layers

Each layer was reclassified into 5 ordinal classes (1 = very low, 5 = very high) following the
exact class breaks in **Table 2** of the paper (slope, elevation, aspect, geology, LULC, soil
erosion, monsoon rainfall, proximity to roads, proximity to rivers).

- QGIS tool: `Raster → Raster Analysis → Reclassify by Table`
- The reclassification table for each layer is stored in `data/processed/reclassified_layers/`
  as both the output raster and a CSV of the class-break table used (see Table 2).

## Step 4 — AHP pairwise comparison and weight derivation

The 9×9 pairwise comparison matrix (**Table 4**) was built by expert judgement following
Saaty's (1980) 1–9 scale. Weights were derived via the normalized principal eigenvector method;
consistency was checked via CR = CI / RI (Eq. 2–3), yielding CR = 0.01 (well under the 0.10
threshold).

- This step was done in **[spreadsheet / AHP calculator tool — fill in which]**.
- The full matrix, eigenvector calculation, and CR check are in `ahp/ahp_pairwise_matrix.xlsx`.
- Final weights: see **Table 5** of the paper (slope 0.197, monsoon rainfall 0.174, geology
  0.163, proximity to roads 0.132, LULC 0.093, proximity to rivers 0.086, soil erosion 0.070,
  elevation 0.055, aspect 0.030).

## Step 5 — Weighted linear combination (LSI computation, Eq. 4)

The 9 reclassified, weighted layers were combined using the QGIS **Raster Calculator**:

```
LSI = (0.197 * slope_reclass) + (0.174 * rainfall_reclass) + (0.163 * geology_reclass) +
      (0.132 * roads_reclass) + (0.093 * lulc_reclass) + (0.086 * rivers_reclass) +
      (0.070 * soil_reclass) + (0.055 * elevation_reclass) + (0.030 * aspect_reclass)
```

- QGIS tool: `Raster → Raster Calculator`
- Output: continuous LSI raster, stored in `data/processed/lsi/`

## Step 6 — Classification into susceptibility zones

The continuous LSI raster was classified into 5 categories using **Jenks Natural Breaks**.

- QGIS tool: layer Properties → Symmetry → Graduated → Jenks (Natural Breaks), then
  `Raster → Reclassify by Table` using the resulting breaks to produce a discrete raster.

## Step 7 — Zonal aggregation to sub-district scale

- QGIS tool: `Processing → Zonal Statistics`, using the sub-district boundary vector layer and
  the continuous LSI raster, computing **mean** (primary) and **90th percentile** (P90,
  sensitivity check) per polygon.
- Output table: `results/tables/subdistrict_lsi_zonal_stats.csv`

## Step 8 — Validation (ROC-AUC and Frequency Ratio)

- Historical landslide inventory (n = 3,484, GSI) used as presence points; an equal number of
  pseudo-absence points generated via constrained random sampling outside a 500 m buffer of
  each landslide (Section 2.3.4).
- ROC curve / AUC (Fig. 5) and class-based Frequency Ratio (Eq. 5–6, Table 7) were computed in
  **[tool used — Excel / R / Python / QGIS plugin — fill in which]**.
- Result: AUC = 0.768 (fair performance, per Hosmer et al. thresholds).

## Step 9 — Sensitivity analysis

Three AHP weight-perturbation scenarios (±20% on the three top factors; a weight swap between
geology and monsoon rainfall) were re-run through Steps 5–7 with baseline Jenks thresholds
held constant, to test rank stability (Section 2.3.5, Section 3.4).

---

**Note for anyone reproducing this:** since Steps 1–7 were performed manually through the QGIS
GUI rather than scripted, exact reproduction depends on carefully matching the class-break
tables (Table 2) and weights (Table 5) above. The `qgis_project/` folder's exported Processing
history log (if available) and any `.model3` Graphical Modeler files provide the closest thing
to an exact, re-runnable record of the GUI operations performed.
