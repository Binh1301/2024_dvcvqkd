# Lightweight UAV source distribution

The Git branch includes the cloud-aware UAV source, configurations, tests,
readable reports, small summary CSVs and validation receipts. Generated GIF/MP4,
PNG/PDF previews, NPZ fields, ZIP archives, dense candidate/trajectory CSVs,
backups and duplicate replay/source trees remain on the producing machine.
The scoped patterns in the root `.gitignore` keep these generated directories local;
previously tracked small reports remain versioned.

The complete local experiment directories are:

- `results/uav_algorithm_animation_20261126/`
- `results/uav_lce_gif_comparison_20261126/`
- `results/uav_cloud_aware_20261126/`
- `results/cloud_avoidance_experiment/`
- `results/five_greedy_audit_20261126/`
- `results/one_step_cloud_prediction_20261126/`

Their reports and receipts describe the original **local** runs. A fresh clone
does not contain every file referenced by a receipt, manifest or README. Full
artifact verification, exact replay and rendering require those local data,
especially `results/cloud_avoidance_experiment/data/cloud_fields.npz` and the
corresponding source configuration and trajectory CSV. Copy the original dataset
with its recorded SHA-256 before reproducing a saved-cloud experiment; do not
silently generate a different realization to replace it.

The unit tests use bounded fixtures and do not require these large outputs.
From `paper_uav_hap_cvqkd/`, using the project's Python environment:

```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_one_step_prediction tests.test_five_greedy tests.test_uav_cloud_aware tests.test_cloud_avoidance_experiment tests.test_ibrahim_cloud tests.test_ibrahim_continuous_attenuation tests.test_uav_algorithm_animation tests.test_uav_lce_comparison -q
```

No model, energy, security or publication authorization changes follow from
excluding generated artifacts from Git. The frozen-model and lifecycle blockers
recorded in `PROJECT_STATE.md` remain in force.
