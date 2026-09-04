"""
Class-Based Validation of the Landslide Susceptibility Index (LSI)
Garhwal Himalaya, Uttarakhand, India

Classifies the continuous LSI raster into five susceptibility classes using
Jenks natural breaks, overlays the historical landslide inventory, and
computes landslide density and Frequency Ratio (FR) per class, following
Section 2.3.4 (Eq. 5-6) and Table 7 of the manuscript.

Note: the input LSI raster is assumed to already be clipped/masked to the
study area boundary (produced upstream in QGIS); this script does not
perform that clipping itself.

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

import argparse
from pathlib import Path

import geopandas as gpd
import mapclassify
import numpy as np
import pandas as pd
import rasterio

CLASS_NAMES = {1: "Very Low", 2: "Low", 3: "Moderate", 4: "High", 5: "Very High"}
RANDOM_SEED = 42
JENKS_SAMPLE_SIZE = 100_000


def classify_raster_jenks(raster_data: np.ndarray, nodata: float | None, n_classes: int = 5):
    """
    Classify a continuous raster into n_classes using Jenks natural breaks.

    Breaks are computed from a random sample of up to JENKS_SAMPLE_SIZE valid
    pixels for computational efficiency, then applied to the full raster.

    Returns
    -------
    classified : np.ndarray
        Raster of class labels (1..n_classes), with 0 marking NoData cells.
    breaks : np.ndarray
        The Jenks break values used for classification.
    """
    rng = np.random.default_rng(RANDOM_SEED)

    valid = raster_data[raster_data != nodata] if nodata is not None else raster_data.flatten()
    sample_size = min(JENKS_SAMPLE_SIZE, len(valid))
    sample = rng.choice(valid, size=sample_size, replace=False)

    breaks = mapclassify.NaturalBreaks(sample, k=n_classes).bins
    classified = np.digitize(raster_data, breaks, right=True) + 1
    if nodata is not None:
        classified[raster_data == nodata] = 0

    return classified, breaks


def extract_point_classes(classified_raster: np.ndarray, points: gpd.GeoDataFrame, crs, transform) -> list[int]:
    """Look up the classified LSI value at each landslide point location."""
    pts = points.to_crs(crs)
    rows, cols = rasterio.transform.rowcol(transform, pts.geometry.x, pts.geometry.y)

    classes = []
    for r, c in zip(rows, cols):
        try:
            classes.append(int(classified_raster[r, c]))
        except IndexError:
            classes.append(0)  # point falls outside the raster extent
    return classes


def compute_class_validation_table(classified_raster: np.ndarray, pixel_area_m2: float,
                                    points: gpd.GeoDataFrame) -> pd.DataFrame:
    """
    Build the class-based validation table: area, landslide count/%, density, and
    Frequency Ratio (FR) per susceptibility class.

    FR = % landslides in class / % area of class (Eq. 6). FR > 1 indicates a
    higher-than-random concentration of landslides within that class.
    """
    valid_points = points[points["lsi_class"] != 0]
    total_landslides = len(valid_points)

    unique, counts = np.unique(classified_raster[classified_raster != 0], return_counts=True)
    pixel_counts = dict(zip(unique, counts))

    rows = []
    for cls in range(1, 6):
        n_landslides = int((valid_points["lsi_class"] == cls).sum())
        area_km2 = (pixel_counts.get(cls, 0) * pixel_area_m2) / 1e6
        density = n_landslides / area_km2 if area_km2 > 0 else 0.0

        rows.append({
            "Susceptibility Class": CLASS_NAMES[cls],
            "Area (km2)": round(area_km2, 2),
            "Landslide Count": n_landslides,
            "Landslide %": round((n_landslides / total_landslides) * 100, 2) if total_landslides else 0.0,
            "Density (pts/km2)": round(density, 4),
        })

    table = pd.DataFrame(rows)
    table["Area %"] = round((table["Area (km2)"] / table["Area (km2)"].sum()) * 100, 2)
    table["Frequency Ratio"] = round(table["Landslide %"] / table["Area %"], 3)
    return table


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Class-based validation (Frequency Ratio) of the LSI model.")
    parser.add_argument("--raster", default="data/processed/lsi/LSI_Garhwal_final.tif",
                         help="Path to the final LSI raster.")
    parser.add_argument("--landslides", default="data/raw/landslide_inventory/landslides.geojson",
                         help="Path to landslide presence points.")
    parser.add_argument("--output-csv", default="results/tables/class_based_validation.csv",
                         help="Path to save the resulting validation table.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    points = gpd.read_file(args.landslides)

    with rasterio.open(args.raster) as src:
        raster_data = src.read(1)
        classified, breaks = classify_raster_jenks(raster_data, src.nodata)
        print(f"Jenks classification thresholds: {breaks}")

        points["lsi_class"] = extract_point_classes(classified, points, src.crs, src.transform)
        pixel_area_m2 = src.res[0] * src.res[1]

    table = compute_class_validation_table(classified, pixel_area_m2, points)
    print("\nClass-Based Validation and Frequency Ratio Analysis")
    print(table.to_string(index=False))

    Path(args.output_csv).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output_csv, index=False)
    print(f"\nSaved to {args.output_csv}")


if __name__ == "__main__":
    main()
