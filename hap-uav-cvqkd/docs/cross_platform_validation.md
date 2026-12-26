# Cross-platform PE regression contract

The matched Windows original-versus-refactored regression remains **exact**.
Candidate arrays, features, ranker scores, selected actions and saved trajectory
checks remain exact on every tested platform. No production channel, source,
receiver, PE evaluator, seed, checkpoint or controller parameter is changed.

The first Linux CI run compared a Windows-produced floating-point PE fixture
with Linux results using bit equality. It failed only that test, with exposure
maximum absolute difference 2.44249065e-15 and relative difference 2.74272595e-14.
The original run is preserved at
[CI run51931031462](https://github.com/Binh1301/2024_dvcvqkd/actions/runs/51931031462).
This is a separate portability comparison, not a failed same-environment
original-versus-refactored reproduction.

The portability check inherits existing native numerical diagnostics:

- The exposure calculation already compares integrated moments with an
  independent whole-channel calculation at rtol3e-12 and atol2e-10.
- The original `target_fixed_mb_skr_finite_key/study.py:validate_accelerator`
  accepted absolute `K_raw` discrepancy2e-10 bits/use against the canonical
  evaluator. The receiver also retains its original GH64/128 refinement guard.

For comparison between two platform evaluations, the declared allowance is the
triangle sum: exposure rtol6e-12/atol4e-10; mission key difference at most
`2 * 2e-10 * planned_key_uses` bits. It scales with the native planned key uses,
not the observed CI discrepancy. PE nonempty/aborted/valid bin counts must also
match a replay of the exact stored exposure on the current platform. The
diagnostic reports both the reference-exposure replay and the end-to-end error.

These budgets are fixed from the existing native diagnostics before accepting
any new Linux key-result output. A failed budget or changed bin status remains
a failure; the check does not adaptively widen the allowance. On Windows, the
existing exact exposure and total-key assertions are retained without a
tolerance. The original 78 contract tests are unchanged.

Run `python experiments/check_portability.py` for the measured errors and
budgets. This is software portability evidence, not convergence certification,
an operational PE-confidence guarantee or composable security. Hosted CI uses
the reference Python 3.12.10 and independent Ubuntu 24.04/Windows jobs.
Ubuntu 26.04 currently has no setup-python distribution for Python 3.12.10;
the pinned Linux runner avoids that environment-only setup failure.
