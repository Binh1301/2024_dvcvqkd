# Phase 1 commands and reproduction

Run from the workspace root in PowerShell. Only NumPy, Matplotlib, Pillow and pytest from the existing environment are needed. No native QKD producer, Torch initialization, cloud simulation or UAV optimizer is called.

## Check the delivered artifacts

```powershell
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/transmittance_cluster_design/test_design.py
python -X utf8 uav_cvqkd_optimization/diagnostics/transmittance_cluster_design/verify.py
git diff --check
```

The tests check statistics, weighted quantiles, ties, constant distributions, maximum point masses, CDF tails, moment descriptors, source fidelity and the Phase 1 boundary. `verify.py` independently checks saved CSV quantities, assignments, signal conservation, input hashes, protected historical files, PNG resolution and PDF signatures. It rewrites only `artifact_verification.json`; a rerun changing those bytes requires a new delivery seal. To preserve the sealed JUnit artifact, the verification command above does not pass `--junitxml`.

Recorded final test invocation also used:

```powershell
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/transmittance_cluster_design/test_design.py --junitxml=uav_cvqkd_optimization/diagnostics/transmittance_cluster_design/tests.xml
```

The repository-wide suite and the previous cumulative diagnostic's native/finite-key tests were not run. Their execution is unnecessary for this offline Phase 1 scope.

## Recompute into a fresh sibling directory

`run.py` refuses to overwrite completed output. Copy the three producer inputs to a previously nonexistent sibling, preserving the relative locations of the historical source diagnostics:

```powershell
$phase1Source = 'uav_cvqkd_optimization/diagnostics/transmittance_cluster_design'
$phase1Replay = 'uav_cvqkd_optimization/diagnostics/transmittance_cluster_design_replay'
if (Test-Path -LiteralPath $phase1Replay) { throw 'Choose a new replay directory; do not overwrite results.' }
New-Item -ItemType Directory -Path $phase1Replay | Out-Null
Copy-Item -LiteralPath "$phase1Source/run.py", "$phase1Source/plots.py", "$phase1Source/config.json" -Destination $phase1Replay
python -X utf8 "$phase1Replay/run.py"
```

This reuses the stored moments, paths and cloud attenuation; it does not reconstruct physical realizations or measured packages. Verify numeric CSV/JSON exports rather than PDF byte identity, since Matplotlib PDF metadata can include creation time. Source/config hashes change only if the copied inputs are edited; output paths in the replay manifest intentionally differ.

## Execution and review history

- Initial focused tests exposed missing implementation and a constant-data floating-point SD residue; these were addressed before export.
- Independent review found a terminal-quantile atom merged into a lower bin, invisible constant CDF jumps, and an omitted static-grid J=3 reference. Focused regression tests reproduced these issues before correction.
- The revised terminal atom is a closed point bin; identical observations stay together. Constant data still have one effective bin. CDFs show zero/unit tails. Static-grid counts remain node counts, with package/signal fields undefined.
- `initial_design/` and `revision_log.json` retain the first draft source and hashes. Only newly created Phase 1 cluster/design/figure exports were revised. Package and statistics CSV hashes remained unchanged; all 510 protected pre-existing files remained unchanged.
- The producer's offline functions were used to rebuild the affected new exports and refresh its input hashes. No original producer or historical results were changed.
- Final counts and seals are in `verification.json`, `artifact_verification.json`, `tests.xml` and `output_manifest.json`. No commit or push was performed.

No cluster-effective channel, excess noise, SKR, Holevo information, finite-size yield or key optimization is computed here.
