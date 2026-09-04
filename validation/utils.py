"""
Shared raster-sampling utility for LSI model validation.
Garhwal Himalaya, Uttarakhand, India

Reference
---------
Yadav, S., Kumar, P., & Islam, M.S. (2026). Integrated Multi-Criteria
Decision-Making Analysis for Sub-District Scale Landslide Susceptibility
Zonation in the Garhwal Himalaya. Earth Systems and Environment.
https://doi.org/10.1007/s41748-026-01263-8

Copyright (c) 2026 Satyender Yadav
Author: Satyender Yadav
ORCID: https://orcid.org/0009-0008-9498-3699
License: MIT — see LICENSE file in the repository root.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import geopandas as gpd
import numpy as np
import rasterio


def sample_raster_at_points(raster_path: str, points: gpd.GeoDataFrame) -> np.ndarray:
    """
    Sample a single-band raster at a set of point locations.

    Points are reprojected to the raster's CRS before sampling. Points that
    fall outside the raster extent or on a NoData cell are returned as NaN.

    Parameters
    ----------
    raster_path : str
        Path to the single-band raster (e.g. the LSI GeoTIFF).
    points : geopandas.GeoDataFrame
        Point geometries to sample.

    Returns
    -------
    np.ndarray
        Sampled raster values, one per input point, in the same order as `points`.
    """
    with rasterio.open(raster_path) as src:
        pts = points.to_crs(src.crs)
        coords = [(geom.x, geom.y) for geom in pts.geometry]
        values = np.array([v[0] for v in src.sample(coords)], dtype=float)
        if src.nodata is not None:
            values[values == src.nodata] = np.nan
    return values
