# Reproducibility

The numerical reference environment is Python3.12.10, NumPy2.5.2, SciPy1.18.1,
XGBoost3.4.1 and scikit-learn1.10.0. These numerical versions are pinned in
package metadata. Plotting uses Matplotlib3.10.7 and Pillow12.3.0. Preserve the
XGBoost wrapper's early-stopping range; full41-round booster predictions are
not frozen V1 predictions.

The exact native trajectory, energy, cloud-prediction, candidate ordering and
tie rules are preserved. The terminal evaluator is the original Fixed-MB
homodyne Eq14/Dequal-style PE chain with100 bins, PE fraction0.2, mission-union
PE epsilon1e-10 and default symbol rate1e8. It evaluates a complete accumulated
prefix once and never sums overlapping prefix estimates. Counts remain expected
fractional symbols. The original sourceC,w evidence remains insufficient for
certification; these are PE-limited estimates.

## Three distinct workflows

- The default demo uses new synthetic weather with a frame-zero coverage
  threshold and40 slots. It reports horizon truncation. Its yield is not a
  paper mission result.
- Representative evaluation uses the actual saved3001-frame weather masks
  for exposed development seed529959808. Its prescribed20/40/60/80% coverage
  is the native horizon-mean projected area measure, not t=0 pixel coverage.
  Each algorithm stops at its own energy-limited end. Representative mode
  requires the native budget and symbol rate.
- Figure reproduction reads all240 matched development observations from ten
  previously exposed seeds, preserving the95% percentile seed-bootstrap
  confidence intervals. Those observations are not an independent publication
  test and are not mixed with later H4 cohorts.

Use `python -m unittest discover -s tests -v` for preserved contracts and
portable numerical fixtures. Full numerical regressions and their scope are
recorded in [numerical_regression_report.md](numerical_regression_report.md).
`--dry-run` prints a workflow plan. `--scope publication` is refused.

## Exact weather regeneration

```bash
python experiments/reproduce_results.py --regenerate-weather --output-dir results/weather_and_figures
```

This uses the original600x50-grid generator on the24km periodic x-domain,
cropping original columns50:100 and applying recorded fixed thresholds. It
checks every regenerated binary label against each of the four shipped full
mask sequences. The online forecast retains the original2km periodic current
mask approximation; this refactor does not add halo-aware prediction.

## Offline learning

Exact checkpoint retraining is currently verified in the Windows reference
environment. Linux passes the 92-test suite and frozen-checkpoint inference,
but native retraining fails its exact calibration-score check. The assertion
is retained; see [hosted evidence](cross_platform_validation.md).

The archived dataset export preserves row order, float32 features, native NaN
semantics, full query identities and original teacher labels. The train command
uses training-only relevance tolerance, sorted qids and the native B_pair_H1
parameters, evaluating early stopping on calibration only. It tests model
serialization and, for the bundled original dataset, compares predictions with
the frozen V1 checkpoint. It does not perform post-assessment retuning.

New tiny demo label generation forces each sampled candidate and continues
original EACEG to a verified energy-limited termination. Its finite teacher
bound exceeds maximum possible endurance; truncated labels are rejected.
This is a new synthetic fixture with a smaller explicitly recorded budget,
not a modification of the original training dataset, policy or physical model.

For timing, stop other numerical jobs first. Run
`python experiments/benchmark_runtime.py --output-dir results/timing` for
serial matched-state selector/inference measurements, excluding model loading,
data IO, rollouts, training and terminal PE. These measurements are local
software latency, not onboard/WCET evidence.

## Source identity

See [provenance.json](provenance.json), [migration_manifest.json](migration_manifest.json)
and [data_provenance.json](data_provenance.json). Frozen-resource checks verify
the actual included files; they do not replace scientific numerical regression.
No public DOI, dataset server or GitHub URL is required for a local run.
