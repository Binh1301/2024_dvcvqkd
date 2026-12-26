"""Original positive upper-partial-moment bin integration."""

import numpy as np
from .pdte import partial, survival as sf


def bins(B, d, v, P1, Z, atom, edges):
    """Positive upper partial moments prevent cancellation in high-eta bins."""
    lo = edges[:-1][None, :]
    hi = edges[1:][None, :]
    values = []
    for r in [0.0, 0.5, 1.0, 2.0]:
        pref = d / (d + r) * np.exp(r * np.log(B) + 0.5 * v * r * (r - 1))
        lower = partial(B, d, v, hi, r) - partial(B, d, v, lo, r)
        upper_lo = np.repeat(pref, len(edges) - 1, axis=1)
        if len(edges) > 2:
            upper_lo[:, 1:] = pref * sf(B * np.exp(r * v), d + r, v, lo[:, 1:])
        upper_hi = pref * sf(B * np.exp(r * v), d + r, v, hi)
        with np.errstate(divide="ignore"):
            use_upper = np.log(lo / B) + (0.5 - r) * v >= 0
        difference = np.where(use_upper, upper_lo - upper_hi, lower)
        assert np.all(difference >= 0), "No clipping/renormalization of negative bin masses"
        value = P1 / Z * difference
        if r == 0:
            value[:, 0] += atom.ravel()
        values.append(value)
    return np.stack(values, axis=-1)
