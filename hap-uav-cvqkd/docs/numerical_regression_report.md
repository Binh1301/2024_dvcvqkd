# Numerical regression report

This report distinguishes live numerical comparisons from artifact integrity.
It does not claim a new security proof, source certification, independent
held-out result or publication-scale lifecycle transition.

## Current checks

| Check | Status | Evidence |
| --- | --- | --- |
| Original78 contracts plus14 additional regressions | CURRENTLY_VERIFIED_PASS | [unit_tests.json](verification/unit_tests.json) |
| Live original-versus-migrated lightweight checks | CURRENTLY_VERIFIED_PASS | [85 checks](verification/light_regression.json) |
| Six complete representative missions and live original PE | CURRENTLY_VERIFIED_PASS | [full mission regression](verification/full_mission_regression.json) |
| Native mathematical definition preservation | CURRENTLY_VERIFIED_PASS | [native_AST.json](verification/native_AST.json) |
| Ranker refit from original data/recipe | CURRENTLY_VERIFIED_PASS | [training reproduction](verification/training_recipe_reproduction.json) |
| All3001 weather frames at four conditions regenerated | CURRENTLY_VERIFIED_PASS | [weather regeneration](verification/weather_regeneration.json) |
| Documented CLI workflows in the independent clean venv | CURRENTLY_VERIFIED_PASS | [workflow checks](verification/workflow_checks.json) |
| Publication/internal-test evaluation | NOT_RUN | No protected weather or outcomes accessed |

The lightweight comparison uses live original functions and the same actual
checkpoint, configurations and mask inputs. It compares coarse/dense candidate
positions, power/energy/distance arrays, feasibility, predicted blockage,
EACEG objectives/eligibility/selection, LTR features, ranking scores and final
actions, and complete-prefix PDTE exposure/PE outputs. Maximum observed numeric
difference was **zero**. The portable native-produced fixture is included in
the wheel; tests do not import the original repository.

## Complete mission reproduction

On exposed development seed529959808 at40% prescribed horizon-mean projected
coverage, all six controllers were executed through their actual energy-limited
end. Full path vertices, action IDs, remaining budget, per-slot propulsion
energy, actual blockage and cumulative Clear time matched the native archived
missions exactly. Original EACEG was additionally run live and matched. The
original terminal PE backend was run live for every reference mission and
compared to the migrated evaluator on the reproduced path.

| Algorithm | Mission duration (s) | Clear time (s) | PE-limited estimate (Gbit) |
| --- | ---: | ---: | ---: |
| DG | 2102 | 1227 | 4.230971189199236 |
| EG | 2774 | 1799 | 6.242781961103374 |
| EDG | 2239 | 1409 | 4.870403644514666 |
| CE-EG | 2466 | 2160 | 7.514991726688334 |
| EACEG | 2636 | 2243 | 7.807622878664673 |
| LTR-EACEG V1 | 2769 | 2589 | 8.996464008200756 |

These six missions contain14,986 completed slots. Full PDTE exposure arrays
and total PE estimates matched exactly: absolute and relative comparison
tolerances were both zero in this matched Windows reference environment.
Existing native physical-consistency checks separately retain their justified
`rtol=3e-13, atol=3e-9` slot-energy allowance; that is not a tolerance used to
hide a native-versus-migrated mismatch. No unexplained numerical discrepancy
was observed.

The other18 representative saved missions are checked for full geography,
speed, energy, actual arrivals and metric consistency, and all24 paths/actual
cloud fixtures are used for the four-condition figures. This is not a claim
that every historical mission or every numerical platform was re-executed.

## Training, model and weather

The native recipe trained on the original942 training rows and96 calibration
rows with the original feature order, qid sorting, relevance tolerance,
hyperparameters, seed and early stopping. The result reproduces the original
checkpoint **byte for byte**, including41 stored rounds and best iteration25.
Calibration predictions are identical. This bounded reproduction does not
select a new model or retune the fixed hybrid threshold.

The original600x50,24km Gaussian-cloud recurrence and the saved thresholds
regenerated all3,001 frames at20/40/60/80%, matching every included binary label.
New tiny teacher datasets are explicitly separate synthetic demonstrations;
their continuations end at verified energy exhaustion and are not truncated
lookahead labels or replacements for the frozen dataset.

## Scope and limitations

Numerical equivalence preserves the original estimates and assumptions. It
does not upgrade the sourceC,w evidence, validate finite-size composability or
PE confidence coverage, establish new-data model superiority, or prove onboard
worst-case latency. The current lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`, `COMPOSABLE_SECURITY_READY=false` and
Stage4 `NOT_RUN`. Independent publication-held-out evaluation remains unrun.

## Hosted platform comparison

The exact results above describe the matched Windows reference environment.
The initial Linux CI exposed a cross-platform floating-point difference in the
PE exposure fixture. See [the portability contract](cross_platform_validation.md)
for the failed-run link, measured errors, unchanged native budgets and the
separate Linux/Windows checks. This does not change the Windows exact results.
