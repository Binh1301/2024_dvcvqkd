"""Native blockage episode and animation-censoring fixtures."""

import numpy as np


def episodes(actual, steps, energy):
    b = np.asarray(actual)
    K = len(b) - 1
    out = []
    n = 0
    while n <= K:
        if b[n] == 0:
            n += 1
            continue
        s = n
        while n <= K and b[n] == 1:
            n += 1
        recovered = n <= K
        out.append(
            dict(
                start=s,
                end=n - 1,
                active_blocked_s=max(0, n - max(1, s)),
                left_truncated=s == 0,
                recovered=recovered,
                right_censored=not recovered,
                recovery=n if recovered else None,
                delay_s=n - s if recovered else None,
                travel_to_recovery_m=float(steps[s:n].sum()) if recovered else None,
                energy_to_recovery_j=float(energy[s:n].sum()) if recovered else None,
            )
        )
    return out


def state(a, t):
    K = len(a["q"]) - 1
    n = min(t, K)
    active = t <= K
    action = n - 1
    return dict(
        state_slot=n,
        ended=t > K,
        remaining_j=float(a["remaining"][n]),
        cumulative_energy_j=float(a["energy"][: n + 1].sum()),
        cumulative_clear_s=float(a["clear_total"][n]),
        speed_mps=float(np.linalg.norm(a["q"][n] - a["q"][n - 1]))
        if active and n
        else (0.0 if active else None),
        predicted_blockage=int(a["predicted_selected"][action]) if active and n else None,
        actual_blockage=int(a["actual"][n]) if active else None,
        mode=(
            "NO CLEAR REGION"
            if a["no_clear_region"][action]
            else "ESCAPE"
            if a["escape"][action]
            else "NORMAL"
        )
        if active and n
        else ("INITIAL" if active else "ENDED"),
    )
