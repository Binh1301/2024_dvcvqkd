"""Frozen LTR-EACEG V1 research software; PE-limited estimates only."""

import os

# Match the native runner's single-thread defaults before numerical imports.
for _name in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ.setdefault(_name, "1")

__version__ = "0.1.0rc1"
