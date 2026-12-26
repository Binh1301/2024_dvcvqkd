"""Unchanged IEEE2019 rotary-wing power law and physical references."""

from dataclasses import dataclass, asdict, replace
from functools import cached_property
import numpy as np
from scipy.optimize import minimize_scalar
from hap_uav_cvqkd.cloud.geometry import DemoConfig

DEFAULT_CONFIG = replace(DemoConfig(), energy_j=359640.0)


@dataclass(frozen=True)
class EnergyModel:
    name: str = "IEEE2019_TableI"
    W_N: float = 20.0
    rho_kg_m3: float = 1.225
    R_m: float = 0.4
    A_m2: float = 0.503
    Omega_rad_s: float = 300.0
    U_tip_m_s: float = 120.0
    s: float = 0.05
    d0: float = 0.6
    k: float = 0.1
    delta: float = 0.012

    def __post_init__(self):
        numbers = [v for k, v in asdict(self).items() if k != "name"]
        if not all(np.isfinite(v) and v > 0 for v in numbers):
            raise ValueError("Positive finite physical parameters required; W is Newton")
        if not np.isclose(self.Omega_rad_s * self.R_m, self.U_tip_m_s, rtol=0, atol=1e-12):
            raise ValueError("U_tip must equal Omega*R")

    @property
    def P0(self):
        return self.delta / 8 * self.rho_kg_m3 * self.s * self.A_m2 * self.Omega_rad_s**3 * self.R_m**3

    @property
    def Pi(self):
        return (1 + self.k) * self.W_N**1.5 / np.sqrt(2 * self.rho_kg_m3 * self.A_m2)

    @property
    def v0(self):
        return np.sqrt(self.W_N / (2 * self.rho_kg_m3 * self.A_m2))

    def power(self, speed):
        v = np.asarray(speed, float)
        if not np.isfinite(v).all() or np.any(v < 0):
            raise ValueError("Finite nonnegative airspeed required")
        x = v * v / (2 * self.v0 * self.v0)
        return (
            self.P0 * (1 + 3 * v * v / self.U_tip_m_s**2)
            + self.Pi / np.sqrt(np.sqrt(1 + x * x) + x)
            + 0.5 * self.d0 * self.rho_kg_m3 * self.s * self.A_m2 * v**3
        )

    @cached_property
    def v_me(self):
        return float(
            minimize_scalar(self.power, bounds=(0.0, 35.0), method="bounded", options={"xatol": 1e-11}).x
        )

    @cached_property
    def v_mr(self):
        return float(
            minimize_scalar(
                lambda v: self.power(v) / v, bounds=(1e-5, 100.0), method="bounded", options={"xatol": 1e-11}
            ).x
        )

    def references(self, cfg=DEFAULT_CONFIG):
        endpoints = float(max(self.power(0), self.power(cfg.vmax_m_s)))
        if np.max(self.power(np.linspace(0, cfg.vmax_m_s, 10001))) > endpoints * (1 + 1e-12):
            raise ValueError("Recompute global power maximum for this profile")
        return float(np.sqrt(2) * cfg.side_m), cfg.dt_s * endpoints


IEEE2019 = EnergyModel()


LEGACY2018 = EnergyModel(
    "arXiv2018_legacy_exact_area",
    W_N=100.0,
    R_m=0.5,
    A_m2=np.pi * 0.5**2,
    Omega_rad_s=400.0,
    U_tip_m_s=200.0,
    d0=0.3,
)


def energy_validation(model=IEEE2019, cfg=DEFAULT_CONFIG):
    pmin = float(model.power(model.v_me))
    return dict(
        parameters=asdict(model),
        P0_W=float(model.P0),
        Pi_W=float(model.Pi),
        v0_m_s=float(model.v0),
        P_hover_W=float(model.power(0)),
        V_me_m_s=model.v_me,
        P_min_W=pmin,
        V_mr_m_s=model.v_mr,
        P35_W=float(model.power(35)),
        D_ref_m=model.references(cfg)[0],
        E_ref_J=model.references(cfg)[1],
        max_endurance_s=cfg.energy_j / pmin,
        full_endurance_slots=int(np.floor(cfg.energy_j / (pmin * cfg.dt_s))),
        hover_duration_s=cfg.energy_j / float(model.power(0)),
    )
