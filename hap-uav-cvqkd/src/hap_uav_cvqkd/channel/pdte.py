"""Original truncated total optical PDTE including AoA atom; no fitted replacement."""

import math
import numpy as np
from scipy.integrate import quad
from scipy.special import erf, ndtr, log_ndtr, erfcx
from hap_uav_cvqkd.resources import RESOURCE_ROOT, read

OUT = RESOURCE_ROOT / "channel"
POWERS = (0.5, 1.0, 2.0)


def derive(D):
    p = read(OUT / "experiment_config.json")["target_profile"]
    D = np.asarray(D, float)
    h0 = p["h_uav_km"] * 1000
    h1 = p["h_hap_km"] * 1000
    H = h1 - h0
    L = np.hypot(H, D)
    sec = L / H
    lam = p["wavelength_m"]
    k = 2 * math.pi / lam
    w0 = 2 * lam / (math.pi * p["divergence_full_urad"] * 1e-6)
    assert p["F0"] == "Infinity" and p["rho_x_m"] == p["rho_y_m"] == 0
    wind = p["wind_m_s"]
    ground = p["Cn2_ground"]
    cn = lambda h: (
        0.00594 * (wind / 27) ** 2 * (1e-5 * h) ** 10 * math.exp(-h / 1000)
        + 2.7e-16 * math.exp(-h / 1500)
        + ground * math.exp(-h / 100)
    )
    knots = [h0, 2000, 5000, 10000, h1]
    integrate = lambda f: sum(
        quad(f, a, b, epsabs=1e-25, epsrel=2e-13)[0] for a, b in zip(knots[:-1], knots[1:])
    )
    mu = integrate(lambda h: cn(h) * ((h - h0) / H) ** (5 / 3))
    rv = 2.25 * k ** (7 / 6) * integrate(lambda h: cn(h) * (h - h0) ** (5 / 6))
    wL = np.hypot(w0, lam * L / (math.pi * w0))
    Gd = 4.35 * (2 * L / (k * wL * wL)) ** (5 / 6) * k ** (7 / 6) * H ** (5 / 6) * sec ** (11 / 6) * mu
    w = wL * np.sqrt(1 + Gd)
    a = p["Dr_m"] / 2
    nu = math.sqrt(math.pi) * a / (math.sqrt(2) * w)
    A0 = erf(nu) ** 2
    weq2 = w * w * math.sqrt(math.pi) * erf(nu) / (2 * nu * np.exp(-nu * nu))
    sigma = np.hypot(p["sigma_h_m"], L * p["jitter_urad"] * 1e-6)
    P0 = math.exp(-(p["FOV_half_rad"] ** 2) / (2 * p["sigma_AoA_rad"] ** 2))
    P1 = 1 - P0
    atm = p["tau_zen"] ** sec
    return dict(
        D_m=D,
        L_m=L,
        zenith_rad=np.arctan2(D, H),
        w0_m=np.full_like(D, w0),
        wL_m=wL,
        w_eff_m=w,
        Gd=Gd,
        w_eq_m=np.sqrt(weq2),
        sigma_axis_m=sigma,
        A0=A0,
        B=atm * A0,
        d=weq2 / (4 * sigma * sigma),
        v=rv * sec ** (11 / 6),
        eta_atm=atm,
        P0=np.full_like(D, P0),
        P1=np.full_like(D, P1),
    )


def partial(B, d, v, x, power=0.0):
    """E[X^r 1{X<=x}], X=B exp(N(-v/2,v))*Beta(d,1); no atom."""
    B, d, v, x = np.broadcast_arrays(B, d, v, x)
    r = power
    positive = x > 0
    lx = np.full_like(x, -np.inf)
    np.log(x, out=lx, where=positive)
    y = lx - np.log(B)
    a = (y + (0.5 - r) * v) / np.sqrt(v)
    z = (y + (0.5 + d) * v) / np.sqrt(v)
    l2 = (d + r) * y + 0.5 * v * (d + r) * (d - r + 1) + log_ndtr(-z)
    value = np.exp(
        np.log(d / (d + r)) + r * np.log(B) + 0.5 * v * r * (r - 1) + np.logaddexp(log_ndtr(a), l2)
    )
    return np.where(positive, value, 0.0)


def density(B, d, v, x):
    B, d, v, x = np.broadcast_arrays(B, d, v, x)
    lx = np.full_like(x, -np.inf)
    np.log(x, out=lx, where=x > 0)
    z = (lx - np.log(B) + (0.5 + d) * v) / np.sqrt(v)
    value = np.exp(np.log(d) - d * np.log(B) + 0.5 * v * (d * d + d) + (d - 1) * lx + log_ndtr(-z))
    return np.where(x > 0, value, 0.0)


def survival(B, d, v, x=1.0):
    B, d, v, x = np.broadcast_arrays(B, d, v, x)
    assert np.all(x > 0)
    A = (np.log(x / B) + v / 2) / np.sqrt(v)
    b = d * np.sqrt(v)
    result = np.empty_like(A)
    pos = A >= 0
    result[pos] = ndtr(-A[pos]) - 0.5 * np.exp(-(A[pos] ** 2) / 2) * erfcx((A[pos] + b[pos]) / math.sqrt(2))
    result[~pos] = 1 - partial(B[~pos], d[~pos], v[~pos], x[~pos])
    return result


def moments(g):
    tail = g["P1"] * survival(g["B"], g["d"], g["v"])
    Z = 1 - tail
    raw = np.stack(
        [
            g["P1"] * g["d"] / (g["d"] + r) * np.exp(r * np.log(g["B"]) + 0.5 * g["v"] * r * (r - 1))
            for r in POWERS
        ],
        axis=-1,
    )
    trunc = np.stack([g["P1"] * partial(g["B"], g["d"], g["v"], 1.0, r) / Z for r in POWERS], axis=-1)
    return dict(
        tail=tail,
        Z=Z,
        raw=raw,
        trunc=trunc,
        atom=g["P0"] / Z,
        continuous_mass=g["P1"] * (1 - survival(g["B"], g["d"], g["v"])) / Z,
    )
