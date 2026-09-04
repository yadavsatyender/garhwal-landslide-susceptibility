"""
ROC-AUC Validation of the Landslide Susceptibility Index (LSI)
Garhwal Himalaya, Uttarakhand, India

Evaluates the predictive performance of the LSI model against a historical
landslide inventory and an equal-sized set of pseudo-absence (non-landslide)
points sampled outside a 500 m buffer of mapped landslides, following the
validation procedure described in Section 2.3.4 of the manuscript.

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
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import auc, roc_curve

from utils import sample_raster_at_points


def load_validation_points(landslide_path: str, non_landslide_path: str) -> gpd.GeoDataFrame:
    """Load presence/absence points and assign binary labels (1 = landslide, 0 = non-landslide)."""
    landslides = gpd.read_file(landslide_path)
    non_landslides = gpd.read_file(non_landslide_path)

    landslides["label"] = 1
    non_landslides["label"] = 0

    return pd.concat([landslides, non_landslides], ignore_index=True)


def compute_roc_auc(points: gpd.GeoDataFrame, raster_path: str):
    """
    Sample the LSI raster at each validation point and compute the ROC curve and AUC.

    Points with no valid raster value (outside the study area extent, or NoData)
    are dropped before scoring.
    """
    points = points.copy()
    points["lsi_value"] = sample_raster_at_points(raster_path, points)

    before = len(points)
    points = points.dropna(subset=["lsi_value"])
    dropped = before - len(points)
    if dropped:
        print(f"Dropped {dropped} point(s) with no valid raster value.")

    fpr, tpr, thresholds = roc_curve(points["label"], points["lsi_value"])
    roc_auc = auc(fpr, tpr)
    return fpr, tpr, thresholds, roc_auc


def plot_roc_curve(fpr, tpr, roc_auc: float, output_path: str | None = None) -> None:
    """Plot the ROC curve and optionally save it to disk."""
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color="darkorange", lw=2.5, label=f"LSI Model (AUC = {roc_auc:.3f})")
    plt.plot([0, 1], [0, 1], color="navy", lw=1.5, linestyle="--", label="Random Classifier")
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel("False Positive Rate (1 - Specificity)")
    plt.ylabel("True Positive Rate (Sensitivity)")
    plt.title("ROC Curve - Landslide Susceptibility Index (LSI)")
    plt.legend(loc="lower right")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300)
        print(f"Figure saved to {output_path}")
    plt.show()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ROC-AUC validation of the LSI model.")
    parser.add_argument("--raster", default="data/processed/lsi/LSI_Garhwal_final.tif",
                         help="Path to the final LSI raster.")
    parser.add_argument("--landslides", default="data/raw/landslide_inventory/landslides.geojson",
                         help="Path to landslide presence points.")
    parser.add_argument("--non-landslides", default="data/raw/landslide_inventory/non_landslides.geojson",
                         help="Path to pseudo-absence points.")
    parser.add_argument("--output-figure", default="results/figures/roc_curve.png",
                         help="Path to save the ROC curve figure.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    points = load_validation_points(args.landslides, args.non_landslides)
    print(f"Loaded {len(points)} validation points "
          f"({(points['label'] == 1).sum()} landslide, {(points['label'] == 0).sum()} non-landslide).")

    fpr, tpr, thresholds, roc_auc = compute_roc_auc(points, args.raster)
    print(f"AUC = {roc_auc:.3f}")

    Path(args.output_figure).parent.mkdir(parents=True, exist_ok=True)
    plot_roc_curve(fpr, tpr, roc_auc, output_path=args.output_figure)


if __name__ == "__main__":
    main()
