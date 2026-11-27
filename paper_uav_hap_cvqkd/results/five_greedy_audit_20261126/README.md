# Five cloud-aware greedy policies — diagnostic audit

Start with [technical_report_vi.md](technical_report_vi.md), the complete Vietnamese
technical audit, and [data/algorithm_summary.csv](data/algorithm_summary.csv).

This package preserves the **implemented** rotary-wing model: 240000 J budget,
P(0)=1370.252157 W, P_min=933.234372 W, v_me=21.559495 m/s. The task's smaller
power triplet has no matching source configuration in this repository. No physical
coefficients were changed or fitted to those three numbers. These are bounded
diagnostics using the existing model, pending resolution of that parameter conflict.

## Contents

- `trajectory/uav_trajectory_cloud_light.gif`, `...medium.gif`, `...heavy.gif`:
  five policies, CLWC along the HAP ray, actual binary endpoint status, current
  candidates, selected/unfiltered choices, feasible radius, path, energy, distance,
  endpoint clear-time proxy and AEG lambda history.
- `cloud_field/`: three CLWC/binary GIFs, 0..1000 s; the medium GIF also has a
  byte-identical `cloud_field_comparison.gif` convenience copy.
- `metrics/`: remaining energy, center distance, endpoint clear-time proxy,
  blockage status and adaptive lambda GIFs. Curves stop at mission termination.
  Playback is accelerated at 10 FPS; exact source times, including extra mission-end
  frames, are recorded in `logs/render_receipt.json`. No trajectory interpolation.
- `data/algorithm_summary.csv`: all 15 cases, energy, movement, clear/blocked,
  conditional probability, final position, termination, AEG mean/max lambda.
- `data/uav_trajectory.csv`: every actual state, including initial state.
- `data/trajectories/`: 15 separate policy/scenario trajectory CSVs.
- `data/slot_energy.csv`: every completed slot's speed, charge and remaining energy.
- `data/adaptive_lambda.csv`: AEG lambda/rho before each executed action.
- `data/decisions.csv`, `data/candidates.csv`: every decision and all finite proposals,
  including the terminal failed decision. Candidate `blocked=255` means an infeasible
  proposal was not sampled; it is neither a clear nor a blocked cloud observation.
- `data/cloud_*_simulation.npz`: complete renderer/decision arrays. Trajectory padding
  after termination adds no energy or service and is masked in metric plots.
- `sensitivity/`: 24 fixed-EDG/adaptive-AEG parameter cases and their full paths.
- `seed_checks/`: 30 more cases for two additional synthetic diagnostic seeds,
  their shared-per-seed raw fields/masks/CLWC/attenuation and trajectories.
- `audit/coverage.csv`, `audit/gaussian_diagnostics.csv`: framewise coverage,
  spatial/temporal correlations and increments; no meteorological calibration.
- `audit/common_horizon_metrics.csv`: comparisons at the same 175 s.
- `audit/old_energy_audit.json`, `audit/before_after.csv`: old-log reconciliation.
- `audit/independent_verification.json`, `logs/unit_tests.log`: executable evidence.
- `backup/`: pre-change source and hashes of 976 protected old result files.
- `source_snapshot.zip`, `code_and_csv.zip`, `config/`, `logs/`, `figures/`:
  source, provenance, reproducibility and visual review.

## Algorithm and timing conventions

All moving policies use the same 82-proposal generator, physical feasibility and
current-mask clear-first/fallback filter. Stationary may only hover. New action
energy is `dt*P(distance/dt)` at constant speed; historical LCE reproduction remains
available through the original modes. EDG uses fixed `D_ref=sqrt(2)*2000 m`,
`E_ref=max_[0,35] P(v)*dt=1370.252157 J`, lambda=1. AEG uses
`min(10,lambda0/max(E_before/E_budget,0.1))`, lambda0=1. Ties: primary cost within
1e-10, center distance within 1e-10 m, then generation index.

At decision k, observe M_k and choose q_(k+1). Move and pay one slot of energy;
actual link status is M_(k+1)(q_(k+1)). After the whole path is generated, that
endpoint gates one completed-slot proxy of duration dt. No initial/post-termination
slot is counted. This is **not** continuous path-integrated communication time,
finite-size key length or confirmed secure-key availability. No future mask enters
selection. No signal counts or key bits are fabricated.

Light/Medium/Heavy share the exact saved Gaussian realization and use fixed
frame0 quantiles before blur. The 20/50/80% labels are reference coverage only;
later coverage drifts. Blockage does not use CLWC>0 or attenuation>=0.1 dB and does
not imply zero physical transmittance. Continuous optical arrays remain separate.

## Reproduce

Run from `paper_uav_hap_cvqkd/` with its existing `.venv`. Dependencies and versions
are recorded in `config/environment.json`; no new dependency was installed.

The input is **the existing** `results/cloud_avoidance_experiment/data/cloud_fields.npz`.
Its identity is pinned by `config/simulation_config.json`. Keep that older package
available. The ZIP does not duplicate its 113 MB cloud file.

```powershell
# Full fresh comparison, sensitivity, two extra seeds and all GIFs:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --five-greedy-audit --output results/five_greedy_fresh

# Simulation and saved diagnostics only, without GIF rendering:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --five-greedy-audit --simulate-only --output results/five_greedy_fresh

# Render existing five-policy arrays only:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --five-greedy-audit --render-only --output results/five_greedy_fresh

# Optional render group: append --section cloud, trajectory, or metrics.
# Fresh output is required for simulation; old saved results are never overwritten.

.\.venv\Scripts\python.exe -m unittest tests.test_five_greedy tests.test_uav_cloud_aware tests.test_cloud_avoidance_experiment tests.test_ibrahim_cloud tests.test_ibrahim_continuous_attenuation tests.test_uav_algorithm_animation tests.test_uav_lce_comparison -v
.\.venv\Scripts\python.exe -X utf8 -B scripts/verify_five_greedy_audit.py --output results/five_greedy_audit_20261126
.\.venv\Scripts\python.exe -X utf8 -B results/five_greedy_audit_20261126/audit/create_report.py
```

Use one fresh directory per run; do not run the two fresh-generation commands
successively against the same output. `--seed-checks-only` completes missing seed
diagnostics for an already generated five-policy output. Legacy energy/start/dt
flags belong to the old standalone mode; the five-policy audit intentionally uses
the pinned source experiment's unchanged system configuration.

## Limits and publication scope

Finite candidate search and endpoint slot sampling are explicit approximations.
Acceleration, turn costs and takeoff/landing are omitted. The new center-distance
tie rule can strongly alter a trajectory with many equal-energy directions.
Lambda=1 weights normalized terms equally but does not ensure equal changes in
their local scores. EG/EDG/AEG often produce the same path. Three diagnostic seeds
do not establish statistical superiority or validate a weather model.

Full-channel, signal rate, parameter estimation, finite-size security and paper-scale
validation remain pending. No training, held-out/final-test access, official baseline
selection, threshold certification or security promotion was performed. Existing
frozen-model/lifecycle blockers remain unchanged. See the technical report before
using these results in a manuscript.
