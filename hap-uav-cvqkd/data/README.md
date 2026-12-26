# Included development data

The package contains the original H1 training/calibration feature matrices and
full-terminal EACEG teacher labels (942/96 rows), the archived240-mission
development summary tables, and24 representative native trajectories with four
complete cloud-mask sequences for exposed seed529959808.

No reserved publication or original internal-test weather/outcomes are included.
Large raw Gaussian fields, alternate models and private historical studies
remain in the original repository and are not runtime dependencies.

`experiments/generate_dataset.py --mode archived` recovers the shipped learning
data. `--mode demo` computes new small synthetic full-terminal teacher labels.
The native600x50,24km generator and archived thresholds can reproduce the
representative masks with `experiments/reproduce_results.py --regenerate-weather`.
This is development reproduction, not a new held-out evaluation. No external
artifact URL or DOI has been invented.
