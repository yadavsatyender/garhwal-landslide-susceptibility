# Data Sources

Raw third-party data is **not stored in this repository**. This documents
where to obtain each source layer, its licence/access terms, and how it was
used. See `docs/methods_reproducibility.md` for how each layer was processed.

## Open / freely downloadable

| Layer | Source | Access | Licence |
|---|---|---|---|
| DEM, Slope, Elevation, Aspect | NASADEM | https://www.earthdata.nasa.gov/data/catalog/lpcloud-nasadem-hgt-001 | Public domain |
| Monsoon rainfall (1981–2020) | CHIRPS | https://www.chc.ucsb.edu/data/chirps | Public domain (CC0-equivalent) |
| Land use / land cover | ESA WorldCover (2021, v200) | https://esa-worldcover.org/en/data-access | CC BY 4.0 — attribution required |
| River networks | HydroSHEDS / HydroRIVERS | https://www.hydrosheds.org/ | Free for scientific/educational/commercial use — attribution required |
| Road networks | OpenStreetMap (via Geofabrik, India extract) | https://download.geofabrik.de/asia/india.html | ODbL 1.0 — attribution + share-alike on derived databases |

## Restricted / request-only

| Layer | Source | Notes |
|---|---|---|
| Soil erosion susceptibility | NBSS & LUP (ICAR) | Available via the [BHOOMI Geoportal](https://bhoomigeoportal-nbsslup.in/); access and redistribution terms vary by product — check the specific dataset page before reuse. |
| Geology, faults | Geological Survey of India (Bhukosh) | Available via [GSI Bhukosh](https://bhukosh.gsi.gov.in/Bhukosh/Public); the portal allows viewing/exploring data online, but downloadable/redistributable access varies by dataset and is not guaranteed to be open. |
| Historical landslide inventory (n = 3,484) | Geological Survey of India | Not publicly redistributable. Contact GSI directly to request access, or reach out to the corresponding author (see main README). |

## What this means for reproducing the analysis

The reclassification thresholds, AHP weights, and validation statistics
reported in the paper (Tables 2, 4, 5, 7) are fully documented and
independently reproducible without needing the restricted raw inputs
yourself — `ahp/derive_ahp_weights.py` reconstructs the AHP weights directly
from the published pairwise matrix. Reproducing the full spatial analysis
(the LSI raster itself) requires obtaining the restricted layers above
through their respective institutions.
