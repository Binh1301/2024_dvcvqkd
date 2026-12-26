"""Native PE-limited finite-size estimates; no composable-security claim."""


def terminal_key(q, actual, symbol_rate=1e8):
    """Evaluate the complete mission once; never sum overlapping prefixes."""
    import numpy as np
    from .mission import exposure, key_estimates

    if not np.isfinite(symbol_rate) or symbol_rate <= 0:
        raise ValueError("Positive finite symbol rate required")
    moments = exposure(q, actual)
    estimate = key_estimates(moments, [symbol_rate])[0]
    return float(estimate["PE_key_estimate_bits"]), estimate, moments
