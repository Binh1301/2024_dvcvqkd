"""Original exact real-quadrature marginal grouping."""

import numpy as np


def marginal(p, alpha, axis="X"):
    if axis not in ["X", "P"]:
        raise ValueError("Only one real homodyne quadrature is allowed")
    x = 2 * (alpha.real if axis == "X" else alpha.imag)
    levels, inverse = np.unique(x, return_inverse=True)
    return levels, np.bincount(inverse, weights=p)
