# One-step cloud prediction for the five UAV greedy policies

This is the new prediction mode of the existing program. It preserves all old
results and the historical current-only modes.

```powershell
# From paper_uav_hap_cvqkd/, reuse the existing .venv and saved input cloud:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_cloud_aware_gif.py --one-step-prediction --output results/prediction_fresh

# Generate data only, or render the saved prediction run:
# --one-step-prediction --simulate-only --output results/prediction_fresh
# --one-step-prediction --render-only --output results/prediction_fresh
# Add --section trajectory, cloud, or metrics for one rendering group.

.\.venv\Scripts\python.exe -m unittest tests.test_one_step_prediction tests.test_five_greedy tests.test_uav_cloud_aware tests.test_cloud_avoidance_experiment tests.test_ibrahim_cloud tests.test_ibrahim_continuous_attenuation tests.test_uav_algorithm_animation tests.test_uav_lce_comparison -v
.\.venv\Scripts\python.exe -X utf8 -B scripts/verify_five_greedy_audit.py --output results/one_step_cloud_prediction_20261126
.\.venv\Scripts\python.exe -X utf8 -B results/one_step_cloud_prediction_20261126/finalize.py
```

Use a **new output directory** for simulation. `--render-only` requires saved
prediction data and will reject an old current-only output. Prediction mode never
calls Gaussian generation or extra-seed experiments. Input cloud remains at
`results/cloud_avoidance_experiment/data/cloud_fields.npz`, pinned by SHA256 in
`config/simulation_config.json`. Keep the older source experiment folder available,
including its config and trajectory CSV; the cloud NPZ is referenced rather than
duplicated in the code/CSV archive. Report finalization also compares against the
preserved `results/five_greedy_audit_20261126/` package. Dependencies: NumPy, SciPy, Matplotlib,
Pillow; exact versions in `config/environment.json`.

Prediction is the translated current **binary cell field**:
`M_pred(p) = M_current((p - velocity * dt) mod domain_side)`.
Ray intersection p is evaluated before the pullback. A slot is exactly 1 s;
velocity is -5 m/s in physical screen x. On the existing 40 m grid, -5 m is
**-0.125 pixel**, preserved without rounding or interpolating binary labels.
Periodic translation preserves mask area and each cell's shape. Actual future
Gaussian/CLWC/mask frames remain unchanged and may differ from the prediction.

All four moving policies prioritize Predicted Clear feasible candidates, then use
their unchanged objective, energy and lambda. All-Predicted-Blocked falls back to
the full feasible set. Stationary only hovers. No MPC or multi-step prediction.
Actual arrival status is recomputed after path generation using the real saved
frame at arrival; the forecast is never substituted for communication evaluation.

## Outputs

- `trajectory/uav_trajectory_cloud_light.gif`, `...medium.gif`, `...heavy.gif`:
  five policies, **258 real frames for t=0..257 s**, one frame per time slot,
  played at 10 FPS. Main map is current CLWC; zoom is the one-step translated
  binary mask with Predicted Clear/Blocked candidates and selected/unfiltered best.
  Arrow gives physical cloud direction; labels distinguish UAV current status
  and the chosen candidate's current/predicted labels (0 Clear, 1 Blocked).
- `trajectory/one_step_anticipatory_closeup.gif`: 14 original frames around a real
  Cloud-Medium anticipation event, at 2 FPS. No fabricated cloud map or path.
- `cloud_field/`: current CLWC and actual binary maps through 1000 s.
- `metrics/`: five synchronized metric GIFs. No contribution after termination.
- `data/algorithm_summary.csv`: 15 cases, actual Clear slots, energy, movement,
  termination, prediction accuracy and actual blockage conditional on Predicted Clear.
- `data/candidates.csv`: all current and predicted candidate labels. `blocked` is
  current, `predicted_blocked` is the forecast; 255 means infeasible/not sampled.
- `data/decisions.csv`: decision/arrival times, both labels, actual arrival,
  current/predicted Clear counts, fallback and anticipation flags.
- `data/anticipatory_avoidance_events.csv`: real current-Clear best candidates
  rejected because their predicted arrival state is Blocked.
- `data/uav_trajectory.csv`, `data/trajectories/`, `data/slot_energy.csv`,
  `data/adaptive_lambda.csv`: full states, 15 separate paths, energy and AEG weights.
- `data/cloud_*_simulation.npz`: full numeric arrays for rendering and auditing.
- `validation_report.md`, `validation.json`, `audit/`, `logs/`: evidence,
  before/after comparisons, exact final-source replay and test/render receipts.
- `source_snapshot.zip`, `code_and_csv.zip`: complete relevant code/tests/configs,
  report and CSV; GIFs and numeric NPZ remain separate in this directory.

`config/producer_hashes.json` preserves the initial export identity. The delivered
source, including the final API guards, is independently bound by the exact replay
and source hashes in `audit/final_source_replay.json`.

The preserved primary realization has 15 anticipatory rejections, but none requires
every one of the 82 current candidates to be Clear. That special case is explicitly
tested with a controlled unit fixture; it is not injected into the scientific GIFs.

Prediction can be wrong because the original Gaussian field also evolves through
noise and deformation. Some actual Clear counts decrease. This implementation
does not claim guaranteed avoidance, better key generation or finite-size security.
Accumulated Clear time remains the existing endpoint-slot proxy. Physical optical
transmittance is kept separate from the binary collection assumption.
