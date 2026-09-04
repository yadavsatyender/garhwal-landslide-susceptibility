"""
AHP Weight Derivation for Landslide Susceptibility Modelling
Garhwal Himalaya, Uttarakhand, India

Computes criteria weights for the nine landslide-conditioning factors used in
the Garhwal study, via the Analytic Hierarchy Process (Saaty, 1980) using the
principal eigenvector method, with consistency ratio (CR) verification
(CR < 0.10 required).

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

import numpy as np

# Nine landslide-conditioning factors used in the Garhwal study, in the order
# used throughout the pairwise comparison matrix below.
FACTORS = [
    "Slope",
    "Monsoon Rainfall",
    "Geology",
    "Proximity to Roads",
    "LULC",
    "Proximity to Rivers",
    "Soil Erosion",
    "Elevation",
    "Aspect",
]

# Pairwise comparison matrix (Saaty's 1-9 fundamental scale).
# Row/column order matches FACTORS above; each row is annotated with the
# factor it represents for readability.
PAIRWISE_MATRIX = np.array([
    [1,   1,   1,   2,   2,   2,   3,   4,   7],  # Slope
    [1,   1,   1,   1,   2,   2,   3,   3,   6],  # Monsoon Rainfall
    [1,   1,   1,   1,   2,   2,   2,   3,   5],  # Geology
    [1/2, 1,   1,   1,   1,   2,   2,   2,   4],  # Proximity to Roads
    [1/2, 1/2, 1/2, 1,   1,   1,   1,   2,   3],  # LULC
    [1/2, 1/2, 1/2, 1/2, 1,   1,   1,   2,   3],  # Proximity to Rivers
    [1/3, 1/3, 1/2, 1/2, 1,   1,   1,   1,   2],  # Soil Erosion
    [1/4, 1/3, 1/3, 1/2, 1/2, 1/2, 1,   1,   2],  # Elevation
    [1/7, 1/6, 1/5, 1/4, 1/3, 1/3, 1/2, 1/2, 1],  # Aspect
], dtype=float)

# Saaty's Random Index (RI) values, used to compute the Consistency Ratio.
RANDOM_INDEX = {1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24,
                7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


def derive_ahp_weights(matrix: np.ndarray) -> tuple[np.ndarray, float, float, float]:
    """
    Derive normalised criteria weights via the principal eigenvector method.

    Parameters
    ----------
    matrix : np.ndarray
        Square pairwise comparison matrix (Saaty scale).

    Returns
    -------
    weights : np.ndarray
        Normalised criteria weights (sum to 1), in the same row order as `matrix`.
    lambda_max : float
        Principal eigenvalue of the comparison matrix.
    ci : float
        Consistency Index.
    cr : float
        Consistency Ratio. Must be < 0.10 for an acceptable judgement matrix.
    """
    n = matrix.shape[0]
    eigvals, eigvecs = np.linalg.eig(matrix)

    idx = np.argmax(eigvals.real)
    lambda_max = float(eigvals[idx].real)
    weights = eigvecs[:, idx].real
    weights = weights / weights.sum()

    ci = (lambda_max - n) / (n - 1)
    ri = RANDOM_INDEX[n]
    cr = ci / ri

    return weights, lambda_max, ci, cr


if __name__ == "__main__":
    weights, lambda_max, ci, cr = derive_ahp_weights(PAIRWISE_MATRIX)

    print("=" * 55)
    print("AHP Weight Derivation - Garhwal Himalaya")
    print("=" * 55)
    print(f"lambda_max            : {lambda_max:.4f}")
    print(f"Consistency Index (CI) : {ci:.4f}")
    print(f"Random Index (RI)      : {RANDOM_INDEX[len(FACTORS)]}")
    print(f"Consistency Ratio (CR) : {cr:.4f}")

    if cr < 0.10:
        print("\n[OK] Matrix is consistent (CR < 0.10)")
    else:
        print("\n[WARNING] Matrix is inconsistent (CR >= 0.10)")

    print("\nCriteria weights (sorted by importance):")
    print("-" * 40)
    for factor, w in sorted(zip(FACTORS, weights), key=lambda x: -x[1]):
        print(f"  {factor:<22} {w:.4f}")
