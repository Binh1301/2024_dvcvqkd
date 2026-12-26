"""Exact archived Fixed-MB source and original quadrature initialization.

C,w are retained evidence, not recomputed or newly certified here.
"""

import math
import hashlib
import numpy as np
from scipy.special import roots_hermitenorm
from hap_uav_cvqkd.resources import RESOURCE_ROOT, read, sha, verify_resources
from .marginal import marginal


class FixedSource:
    """Provide the original receiver's source/marginal/GH attributes."""

    def __init__(self):
        verify_resources()
        self.s = dict(read(RESOURCE_ROOT / "qkd/experiment_config.json")["selected_source"])
        evidence = read(RESOURCE_ROOT / "source_evidence.json")
        if (
            sha(RESOURCE_ROOT / "source_evidence.json") != self.s["source_sha256"]
            or any(evidence[k] != self.s[k] for k in ["C", "w", "ensemble_hash"])
            or evidence["V_A_hex"] != self.s["VA_hex"]
        ):
            raise ValueError("Original source payload/configuration identity mismatch")
        with np.load(RESOURCE_ROOT / "source_arrays.npz", allow_pickle=False) as archive:
            self.s.update(p=archive["p"], alpha=archive["alpha"])
        identity = read(RESOURCE_ROOT / "source_array_identity.json")
        for name, key in [("p", "PMF_sha256"), ("alpha", "alpha_sha256")]:
            if hashlib.sha256(self.s[name].tobytes()).hexdigest() != identity[key]:
                raise ValueError("Original source array identity mismatch")
        self.levels, self.p = marginal(self.s["p"], self.s["alpha"])
        self.nodes = {
            o: (lambda n, w: (n, w / math.sqrt(2 * math.pi)))(*roots_hermitenorm(o)) for o in [64, 128]
        }
