# HAP–UAV CV-QKD with frozen LTR-EACEG V1

Research software for **Finite-Size CV-QKD over HAP-to-UAV Channels under Cloud
Coverage and Energy Constraints**. LTR-EACEG V1 is the proposed controller;
DG, EG, EDG, CE-EG and EACEG are its five benchmarks.

This local release candidate preserves the original physical, cloud,
propulsion, Fixed-MB homodyne and parameter-estimation calculations. Reported
key values are **PE-limited finite-size estimates**, not composably secure key
lengths. Publication-held-out evaluation remains unrun.

## Motivation and framework

Cloud blockage, position-dependent optical fading and finite propulsion energy
couple UAV trajectory decisions to the usable quantum transmission time.
The implementation combines causal candidate selection, full-mission EACEG
teacher labels and a small XGBoost learning-to-rank model.

![HAP–UAV system illustration](assets/system_model.png)

```mermaid
flowchart TD
    A[Physical channel + dynamic cloud + propulsion model] --> B[Native candidate generation]
    B --> C[Offline full-mission original-EACEG rollouts]
    C --> D[Terminal PE-limited key estimates]
    D --> E[Seed-separated ranking dataset]
    E --> F[XGBoost ranker training and calibration]
    F --> G[Frozen online LTR-EACEG V1]
    G --> H[Trajectory and terminal-key evaluation]
```

Online V1 uses the unchanged 32-feature schema, one-step current-mask forecast,
original Clear-first eligibility and a fixed hybrid rank-margin gate. Its
checkpoint has 41 stored rounds and 26 active prediction rounds. Offline labels
force one action and then continue original EACEG to the energy-limited end;
they are teacher-policy values, not globally optimal action values.

## Installation and quick start

Python 3.12 is the reference interpreter. From this directory:

```bash
python -m venv .venv
# Activate .venv using your shell, then:
python -m pip install -e ".[plots,dev]"
python experiments/run_demo.py --output-dir results/demo
python experiments/load_frozen_model.py
python -m unittest discover -s tests -v
```

The default demo uses 40 synthetic-weather slots and needs no training dataset.
It explicitly reports horizon truncation. Add `--evaluate-key` to evaluate its
complete observed prefix using the native PE backend; this is a demonstration,
not an energy-limited paper mission or a security certificate.

## Research workflows

```bash
# Recover the original H1 features/teacher labels already shipped with the package:
python experiments/generate_dataset.py --mode archived --output-dir results/dataset
# Fit the recorded ranker recipe on those train/calibration splits:
python experiments/train_ranker.py --output-dir results/ranker
# Generate a small NEW demo dataset with full energy-limited teacher continuations:
python experiments/generate_dataset.py --mode demo --output-dir results/demo_dataset
# Recompute six complete missions on the packaged exposed-development weather:
python experiments/evaluate_planners.py --mode representative --coverage 40 --evaluate-key --output-dir results/comparison
python experiments/evaluate_key.py --algorithm LTR-EACEG --coverage 40 --output-dir results/key
# Run serial timing after other numerical jobs finish:
python experiments/benchmark_runtime.py --output-dir results/timing
# Reproduce saved development figures; no model fitting or held-out access:
python experiments/reproduce_results.py --output-dir results/figures
python visualization/animate_trajectories.py --coverage 40 --output-dir results/animation
```

Outputs use exclusive creation: choose a fresh output directory for a new run.
All workflows use packaged resources and explicit paths. Shared CLI options
include seed, coverage, symbol rate, energy budget, strategy and output path
where applicable. Representative mode validates frozen settings and refuses
unavailable seeds or overrides. Publication-scope execution is unavailable.

## Numerical results and reproduction

The shipped comparison contains **240 development missions**: ten previously
exposed seeds, four prescribed horizon-mean projected coverage conditions
(20%, 40%, 60%, 80%) and the six named algorithms. The representative seed is
the protocol's preselected `529959808`; its 24 native trajectories and four
complete cloud-mask sequences are included. Error bars retain the original
95% seed-bootstrap confidence intervals. Results from H4 or other experimental
planners are not substituted into these figures.

![Development key estimates](assets/key_yield.png)

![Representative trajectories](assets/trajectories.png)

![Frozen EACEG and LTR-EACEG trajectories](assets/trajectory_demo.gif)

See [reproducibility](docs/reproducibility.md), the
[migration report](docs/migration_report.md) and the
[numerical regression report](docs/numerical_regression_report.md) for checked
identities, actual numerical comparisons and remaining limits. Figures use
green for frozen LTR-EACEG V1 and export vector PDF plus 600-dpi PNG.

## Repository layout

`src/hap_uav_cvqkd/` contains channel, cloud, energy, QKD, planning, learning
and simulation modules. `configs/` holds user run settings; immutable model
and numeric resources ship inside the package. `experiments/` exposes workflows,
`visualization/` renders saved data, and `tests/` contains preserved native
contracts plus additional regressions. Large historical experiments and private
manuscripts are excluded.

Hosted CI passes all 92 tests on Windows and Linux. Exact native XGBoost
retraining is verified on Windows; Linux retraining currently fails its strict
checkpoint-equivalence check. See [platform evidence and the open blocker](docs/cross_platform_validation.md).

## Limitations, citation and license

The source `C,w` evidence classification, PE confidence/protocol limitations,
fractional expected symbol counts, idealized receiver, periodic forecast
boundary and omitted acceleration/turn/communications energy remain unchanged.
Model accuracy on new publication-held-out realizations and onboard worst-case
latency are not established. Synthetic demos and exposed development comparisons
do not establish independent generalization.

Authors, publication DOI/status and final citation metadata await author
confirmation. **No open-source license has been applied.** Review the
[publication checklist](docs/publication_checklist.md) before authorizing any
public distribution.
