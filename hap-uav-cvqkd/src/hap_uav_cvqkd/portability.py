"""Measured PE fixture portability; native scientific evaluators are unchanged."""

from __future__ import annotations
import platform
import sys
import numpy as np
from .resources import RESOURCE_ROOT, sha
from .qkd import terminal_key
from .qkd.mission import key_estimates

# Existing native exposure-versus-independent-moment check in qkd/mission.py.
NATIVE_MOMENT_RTOL = 3e-12
NATIVE_MOMENT_ATOL = 2e-10
# Existing validate_accelerator() accepted K_raw error in the original producer.
NATIVE_RATE_ERROR_PER_USE = 2e-10


def pe_fixture_diagnostic() -> dict:
    """Separate platform drift from the exact matched-Windows regression claim.

    The cross-platform allowance is the triangle sum of two pre-existing native
    numerical budgets. It is not tuned to a CI error or a security parameter.
    """
    fixture = RESOURCE_ROOT / "native_regression_fixture.npz"
    with np.load(fixture, allow_pickle=False) as archive:
        bits, estimate, exposure = terminal_key(archive["key_q"], archive["key_actual"])
        reference_exposure = archive["key_exposure"]
        reference_bits = float(archive["key_bits"])
    replay = key_estimates(reference_exposure, [1e8])[0]
    planned_uses = max(estimate["expected_key_symbols"], replay["expected_key_symbols"])
    finite = np.isfinite(exposure) & np.isfinite(reference_exposure)
    denominator = np.abs(reference_exposure)
    relative = np.divide(
        np.abs(exposure - reference_exposure),
        denominator,
        out=np.zeros_like(exposure),
        where=denominator > 0,
    )
    return dict(
        platform=sys.platform,
        python=platform.python_version(),
        fixture_sha256=sha(fixture),
        reference_mode="matched Windows exact" if sys.platform == "win32" else "cross-platform budget",
        exposure_max_absolute_error=float(np.abs(exposure[finite] - reference_exposure[finite]).max()),
        exposure_max_relative_error=float(relative[finite].max()),
        exposure_rtol=2 * NATIVE_MOMENT_RTOL,
        exposure_atol=2 * NATIVE_MOMENT_ATOL,
        key_bits=bits,
        reference_key_bits=reference_bits,
        reference_input_replayed_key_bits=float(replay["PE_key_estimate_bits"]),
        key_absolute_error_bits=abs(bits - reference_bits),
        key_error_budget_bits=2 * NATIVE_RATE_ERROR_PER_USE * planned_uses,
        planned_key_uses=planned_uses,
        PE_counts_match=all(
            estimate[name] == replay[name] for name in ["nonempty_bins", "aborted_PE_bins", "valid_PE_bins"]
        ),
        exposure_within_budget=bool(
            np.allclose(
                exposure,
                reference_exposure,
                rtol=2 * NATIVE_MOMENT_RTOL,
                atol=2 * NATIVE_MOMENT_ATOL,
                equal_nan=True,
            )
        ),
        key_within_budget=abs(bits - reference_bits) <= 2 * NATIVE_RATE_ERROR_PER_USE * planned_uses,
        scientific_source_or_parameters_changed=False,
        scope="Numerical portability only; not a security or source-certification claim",
    )
