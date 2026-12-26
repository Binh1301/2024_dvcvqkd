"""Original complete-prefix exposure and mission-union PE key calculation."""

import numpy as np
from functools import lru_cache
from hap_uav_cvqkd.resources import RESOURCE_ROOT, read, config
from hap_uav_cvqkd.channel import pdte
from hap_uav_cvqkd.channel.binning import bins
from . import receivers

CFG = config()
PE_DIR = RESOURCE_ROOT / "qkd"


@lru_cache(maxsize=1)
def backend():
    return pdte, bins, receivers, receivers.Receiver()


def exposure(q, actual):
    """Exact per-position native-slot law; no radial interpolation or cross-seed pooling."""
    pdte, bins, _, _ = backend()
    clear = q[1:][actual[1:] == 0]
    result = np.zeros((100, 4))
    if not len(clear):
        return result
    distances, counts = np.unique(
        np.linalg.norm(clear - np.asarray(CFG.center_xy), axis=1), return_counts=True
    )
    g = pdte.derive(distances)
    g.update(pdte.moments(g))
    edges = np.linspace(0, 1, 101)
    for start in range(0, len(distances), 256):
        stop = start + 256
        arrays = [g[n][start:stop, None] for n in ["B", "d", "v", "P1", "Z", "atom"]]
        result += np.einsum("i,ijr->jr", counts[start:stop] * CFG.dt_s, bins(*arrays, edges))
    assert np.isfinite(result).all() and np.all(result >= 0)
    assert abs(result[:, 0].sum() - len(clear) * CFG.dt_s) < 2e-9
    # Sum of bin moments must agree with the independent whole-channel moments.
    np.testing.assert_allclose(
        result[:, 1:].sum(0), np.sum(g["trunc"] * counts[:, None], axis=0) * CFG.dt_s, rtol=3e-12, atol=2e-10
    )
    return result


def key_estimates(exposure_moments, rates):
    """Unchanged Fixed-MB homodyne regression PE, mission-union epsilon=1e-10."""
    _, _, receivers, engine = backend()
    cfg = read(PE_DIR / "experiment_config.json")
    mass = exposure_moments[:, 0]
    active = mass > 0
    mh = np.full(100, np.nan)
    m1 = mh.copy()
    mh[active] = exposure_moments[active, 1] / mass[active]
    m1[active] = exposure_moments[active, 2] / mass[active]
    t = mh**2
    N = cfg["selected_source"]["VA"] * (m1 - t) + cfg["xi_ch"] * m1 + cfg["xi_det"]
    nominal = engine.rates(t, N, active, 0)
    outputs = []
    for fs in rates:
        n = 0.8 * fs * mass
        m = 0.2 * fs * mass
        bounds = receivers.bounds(t, N, m, 0, 1)
        wc = engine.rates(bounds["t_WC"], bounds["N_WC"], bounds["valid"], 0)
        asym = receivers.totals(n, nominal[:, 2], active)
        pe = receivers.totals(n, wc[:, 2], bounds["valid"])
        assert np.isfinite(asym).all() and np.isfinite(pe).all()
        assert abs(n.sum() + m.sum() - fs * mass.sum()) < max(0.005, fs * mass.sum() * 1e-14)
        budget = 2 * float(bounds["epsilon_bound"].sum())
        assert abs(budget - (1e-10 if active.any() else 0)) < 1e-22
        assert pe[1] <= asym[1] + max(1e-4, asym[1] * 1e-12)
        if bounds["valid"].any():
            assert np.isfinite(wc[bounds["valid"]]).all()
        outputs.append(
            dict(
                fs_symbols_s=fs,
                J=100,
                PE_fraction=0.2,
                epsilon_case="B_mission_union_budget",
                epsilon_PE_used=budget,
                PE_key_estimate_bits=float(pe[1]),
                PE_signed_bits=float(pe[0]),
                asymptotic_positive_key_bits=float(asym[1]),
                asymptotic_signed_bits=float(asym[0]),
                expected_PE_symbols=float(m.sum()),
                expected_key_symbols=float(n.sum()),
                nonempty_bins=int(active.sum()),
                aborted_PE_bins=int(bounds["abort"].sum()),
                valid_PE_bins=int(bounds["valid"].sum()),
                physical_label="PE-limited finite-size key estimate",
                observed_integer_symbols=False,
                composable_security_ready=False,
            )
        )
    return outputs
