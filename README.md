# Garhwal Himalaya Landslide Susceptibility Assessment

Code and data compendium for:

> Yadav, S., Kumar, P., & Islam, M. S. (2026). Integrated Multi-Criteria
> Decision-Making Analysis for Sub-District Scale Landslide Susceptibility
> Zonation in the Garhwal Himalaya. *Earth Systems and Environment*.
> https://doi.org/10.1007/s41748-026-01263-8

See `CITATION.cff` for citation details.

## Overview

A sub-district-level (n = 58) landslide susceptibility assessment for the
Garhwal Himalaya region of Uttarakhand, India (~32,366 km², 7 districts),
using a multi-criteria decision-making (MCDM) framework built on the
Analytical Hierarchy Process (AHP).

Nine thematic layers — slope, elevation, aspect, geology, land use/land cover,
soil erosion susceptibility, monsoon rainfall, proximity to roads, and
proximity to rivers — were derived in QGIS, weighted via AHP pairwise
comparison, and combined through a weighted linear combination to produce a
continuous Landslide Susceptibility Index (LSI). The LSI was aggregated to
the sub-district scale using zonal statistics and validated against a
historical inventory of 3,484 landslide locations (Geological Survey of
India, 2013–2020).

**Key results:**
- Slope (0.197), monsoon rainfall (0.174), and geology (0.163) were the most
  influential factors (AHP consistency ratio = 0.01).
- 55% of the 58 sub-districts fall into high-to-very-high susceptibility
  classes, concentrated in Chamoli, Rudraprayag, and Uttarkashi.
- Model validation against the historical landslide inventory yielded an
  AUC of 0.768 (fair predictive performance); the high/very-high classes
  account for 73% of recorded landslides despite covering only 35% of the
  study area (Frequency Ratio = 3.542 in the very-high class).

## A note on how this was actually built

Most of the geospatial workflow (data preparation, reclassification, the
weighted overlay, and zonal statistics) was performed manually in **QGIS**,
not scripted. This repository documents that workflow explicitly — see
`docs/methods_reproducibility.md` for the exact QGIS tools and parameters
used at each stage — rather than presenting it as an automated pipeline it
isn't. Two components were scripted:

- **AHP weight derivation** (`ahp/derive_ahp_weights.py`) — Python,
  reconstructed from the published pairwise comparison matrix.
- **Model validation** (`validation/`) — Python, originally run in Google
  Colab (ROC-AUC and class-based Frequency Ratio analysis).

## Repository structure

```
.
├── qgis_project/
│   ├── garhwal_lsi.qgz              # QGIS project file
│   ├── models/                      # exported Graphical Modeler .model3 files, if any
│   └── processing_history.txt       # exported Processing Toolbox log
├── data/
│   ├── raw/                         # source data — see Table 1 below for download links
│   │   └── landslide_inventory/     # GSI historical landslide points, non-landslide points
│   └── processed/
│       ├── reclassified_layers/     # 9 reclassified rasters + class-break tables
│       └── lsi/
│           └── LSI_Garhwal_final.tif
├── ahp/
│   └── derive_ahp_weights.py        # AHP eigenvector weights + consistency ratio
├── validation/
│   ├── utils.py
│   ├── roc_auc_validation.py        # Fig. 5 — ROC curve / AUC
│   ├── class_based_validation.py    # Table 7 — Frequency Ratio / density
│   └── requirements.txt
├── results/
│   ├── figures/                     # Fig. 1-5 equivalents
│   └── tables/                      # Tables 1, 2, 3, 5, 6, 7
├── docs/
│   └── methods_reproducibility.md   # step-by-step QGIS recipe
├── LICENSE
├── CITATION.cff
└── README.md
```

## Data sources

| Layer | Source | Resolution | Access |
|---|---|---|---|
| DEM / Slope / Elevation / Aspect | NASA DEM | 30 m | [NASA Earthdata](https://www.earthdata.nasa.gov/data/catalog/lpcloud-nasadem-hgt-001) — open |
| Monsoon rainfall (1981–2020) | CHIRPS | ~5 km | [UCSB Climate Hazards Center](https://www.chc.ucsb.edu/data/chirps) — open |
| Land use / land cover | ESA WorldCover | 10 m | [esa-worldcover.org](https://esa-worldcover.org/en/data-access) — CC BY 4.0 |
| Soil erosion susceptibility | NBSS & LUP (ICAR) | vector | [BHOOMI Geoportal](https://bhoomigeoportal-nbsslup.in/) — check dataset-specific terms |
| Geology | Geological Survey of India | vector | [GSI Bhukosh](https://bhukosh.gsi.gov.in/Bhukosh/Public) — check redistribution terms |
| River networks | HydroSHEDS | vector | [hydrosheds.org](https://www.hydrosheds.org/) — open, attribution required |
| Road networks | OpenStreetMap | vector | [Geofabrik (India extract)](https://download.geofabrik.de/asia/india.html) — ODbL, attribution required |
| Historical landslide inventory | Geological Survey of India | point | Not publicly redistributable — contact GSI directly |

Full details, including reclassification thresholds for each layer, are in
Table 2 of the paper and reproduced in `docs/methods_reproducibility.md`.

Raw data files are not stored in this repository — see `data/raw/README.md`
for access instructions and licensing notes per source.

## Reproducing the results

1. **QGIS stage** (data prep through zonal statistics): follow
   `docs/methods_reproducibility.md`, or open `qgis_project/garhwal_lsi.qgz`
   directly.
2. **AHP weights**:
   ```bash
   python ahp/derive_ahp_weights.py
   ```
3. **Validation**:
   ```bash
   pip install -r validation/requirements.txt
   python validation/roc_auc_validation.py
   python validation/class_based_validation.py
   ```

## Data availability

Per the manuscript's data availability statement, all datasets used are
publicly available (see sources above); the compiled dataset is available
from the corresponding author, Md Sariful Islam, upon reasonable request.

## Citation

See `CITATION.cff`, or cite directly:

Yadav, S., Kumar, P., & Islam, M. S. (2026). Integrated Multi-Criteria
Decision-Making Analysis for Sub-District Scale Landslide Susceptibility
Zonation in the Garhwal Himalaya. *Earth Systems and Environment*.
https://doi.org/10.1007/s41748-026-01263-8

## License

MIT — see `LICENSE`. Copyright (c) 2026 Satyender Yadav.

## Contact

Satyender Yadav — ORCID: [0009-0008-9498-3699](https://orcid.org/0009-0008-9498-3699)
