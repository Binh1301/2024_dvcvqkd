"""Unchanged receiver-consistent Gaussian regression PE; not a composable proof."""

import math, time
from types import SimpleNamespace
import numpy as np
from scipy.special import ndtri, xlogy, logsumexp
from .source import FixedSource

f = SimpleNamespace(old=lambda: SimpleNamespace(FastFixedMB=FixedSource))

BRANCHES = ["DM_FixedMB_homodyne", "GM_ideal_heterodyne_effective"]


EPS_CASES = ["A_paper_per_PE", "B_mission_union_budget"]


def entropy(nu):
    occupation = (nu - 1) / 2
    assert np.all(occupation >= 0), "Nonphysical spectrum; no clipping allowed"
    return (xlogy(occupation + 1, occupation + 1) - xlogy(occupation, occupation)) / math.log(2)


def bounds(t, N, m, branch, epsilon_case, axis=-1):
    """One quadrature per PE symbol; union split between two one-sided bounds.

    Expected fractional m is an exploratory proxy, never an observed sample size.
    Empty bins are identified before rates; B allocates over every nonempty bin,
    not over bins selected after inspecting a favorable rate.
    """
    t, N, m = np.broadcast_arrays(t, N, m)
    active = m > 0
    used = np.sum(active, axis=axis, keepdims=True)
    per = (
        np.full(t.shape, 1e-10)
        if epsilon_case == 0
        else np.divide(1e-10, used, out=np.zeros_like(t), where=used > 0)
    )
    per = np.where(active, per, 0.0)
    tail = per / 2
    z = np.full(t.shape, np.nan)
    z[active] = -ndtri(tail[active])
    baseline = 1.0 if branch == 0 else 2.0
    sigma = baseline + N
    Tmin = np.full(t.shape, np.nan)
    smax = np.full(t.shape, np.nan)
    Tmin[active] = np.sqrt(t[active]) - z[active] * np.sqrt(sigma[active] / (m[active] * 1.6249995399703647))
    smax[active] = sigma[active] * (1 + z[active] * np.sqrt(2 / m[active]))
    valid = active & (Tmin > 0)
    tw = np.full(t.shape, np.nan)
    tw[active] = np.maximum(0, Tmin[active]) ** 2
    Nw = smax - baseline
    xi = np.full(t.shape, np.nan)
    np.divide(Nw, tw, out=xi, where=valid)
    assert np.all(tw[active] <= t[active] + 1e-14) and np.all(Nw[active] >= N[active] - 1e-14)
    return dict(
        active=active,
        valid=valid,
        abort=active & ~valid,
        epsilon_cluster=per,
        epsilon_bound=tail,
        z=z,
        sigma2=sigma,
        Tmin=Tmin,
        sigma2_max=smax,
        t_WC=tw,
        N_WC=Nw,
        xi_WC=xi,
    )


class Receiver:
    """Same Eq14 source/entropy quadrature, with explicit t,N receiver parameters.

    The DM expressions are the existing Fixed-MB algebra with no source fitting;
    canonical components and homodyne_mi independently validate the adapter.
    GM is a separate ideal-heterodyne effective-channel reference.
    """

    def __init__(self):
        self.legacy = f.old()
        self.base = self.legacy.FastFixedMB()
        self.s = self.base.s
        self.evaluations = 0
        self.max_GH_error = 0.0
        self.last = time.perf_counter()

    def evaluate(self, pairs, branch):
        pairs = np.atleast_2d(np.asarray(pairs, float))
        t, N = pairs.T
        VA = self.s["VA"]
        a = 1 + VA
        b = 1 + t * VA + N
        assert np.isfinite(pairs).all() and (t > 0).all() and (t <= 1).all() and (N >= 0).all()
        z = (
            (2 * np.sqrt(t) * self.s["C"] - np.sqrt(2 * N * self.s["w"]))
            if branch == 0
            else np.sqrt(t * VA * (VA + 2))
        )
        delta = a * a + b * b - 2 * z * z
        det = (a * b - z * z) ** 2
        disc = (a - b) ** 2 * ((a + b) ** 2 - 4 * z * z)
        assert np.all(disc >= 0)
        l1sq = (delta + np.sqrt(disc)) / 2
        l2sq = det / l1sq
        nu3 = np.sqrt(a * (a - z * z / b)) if branch == 0 else a - z * z / (b + 1)
        nu = np.array([np.sqrt(l1sq), np.sqrt(l2sq), nu3])
        chi = entropy(nu)[0] + entropy(nu)[1] - entropy(nu)[2]
        if branch == 0:
            variance = 1 + N
            Vout = variance + t * VA
            means = np.sqrt(t)[:, None] * self.base.levels
            values = []
            for order in [64, 128]:
                nodes, weights = self.base.nodes[order]
                y = np.sqrt(Vout)[:, None] * nodes[None, :]
                logp = logsumexp(
                    np.log(self.base.p)[None, None, :]
                    - 0.5 * (y[:, :, None] - means[:, None, :]) ** 2 / variance[:, None, None],
                    axis=2,
                )
                logp -= 0.5 * np.log(2 * math.pi * variance)[:, None]
                logr = logp + 0.5 * nodes[None, :] ** 2 + 0.5 * np.log(2 * math.pi * Vout)[:, None]
                correction = np.sum(weights[None, :] * np.exp(logr) * logr, axis=1) / math.log(2)
                values.append(0.5 * np.log1p(t * VA / variance) / math.log(2) - correction)
            error = np.abs(values[1] - values[0])
            assert np.max(error) < 2e-10
            self.max_GH_error = max(self.max_GH_error, float(error.max()))
            mi = values[1]
        else:
            mi = np.log1p(t * VA / (2 + N)) / math.log(2)
            error = np.zeros_like(t)
        raw = 0.95 * mi - chi
        assert np.isfinite(raw).all() and np.min(chi) > -2e-12 and np.min(mi) > -2e-12
        self.evaluations += len(pairs)
        return np.column_stack([mi, chi, raw, error])

    def rates(self, t, N, valid, branch):
        result = np.full((*t.shape, 4), np.nan)
        if not np.any(valid):
            return result
        pairs, inverse = np.unique(np.c_[t[valid], N[valid]], axis=0, return_inverse=True)
        rr = np.empty((len(pairs), 4))
        for start in range(0, len(pairs), 512):
            rr[start : start + 512] = self.evaluate(pairs[start : start + 512], branch)
            if time.perf_counter() - self.last > 25:
                print(
                    BRANCHES[branch],
                    "exact t,N pairs",
                    min(start + 512, len(pairs)),
                    "/",
                    len(pairs),
                    flush=True,
                )
                self.last = time.perf_counter()
        result[valid] = rr[inverse]
        return result


def totals(n, rate, valid):
    contributions = np.zeros_like(n)
    contributions[valid] = n[valid] * rate[valid]
    return np.stack([contributions.sum(-1), np.maximum(0, contributions).sum(-1)], axis=-1)
