# Commands, failures and reproducibility

Workspace root: `E:/py learn/adversarial_attack_DRL/2024_dvcvqkd`. Preserve the existing feature branch; do not checkout historical models into the current worktree.

## Read-only discovery / primary literature

```powershell
git status --short
git branch --show-current
git rev-parse HEAD
Get-Content -Encoding utf8 paper_uav_hap_cvqkd/AGENTS.md
Get-Content -Encoding utf8 paper_uav_hap_cvqkd/results/ibrahim_continuous_attenuation_20261112/metadata.json
Get-Content -Encoding utf8 paper_uav_hap_cvqkd/results/ibrahim_binary_qkd_20261112/metadata.json
Get-Content -Encoding utf8 paper_uav_hap_cvqkd/src/eq14_cloud_diagnostic.py
```

Independent source audit read saved NPZ axes, verified tau=10**(-A/10) and confirmed binary0.1dB masks. One isolated environment probe `python -B -c "import torch; print(torch.__version__)"` printed2.8.0+cu128 and exited0; historical Win4551 logs are not current environment evidence. Primary arXiv PDFs2011.04386/2002.03476 were read through web tools; literature_notes.md records the applicable equations and non-transferable security assumptions.

Inline Python probes loaded preserved primitives/source constructors. Full old `load_sources()` correctly failed with`Source hash changed`; no guard was disabled. A fixed payload was recovered by exact historical SHA256 using`git show 965d93f94207895c1ce85d02576ef9388108bc19:paper_uav_hap_cvqkd/PAYLOAD_PATH`, and existing PMF/amplitude hashes authenticated. An initial coordinate-based search failed on a deduplicated representative; it was corrected to the exact radius² identity. Three formal clear probes then reproduced stored I/chi/K exactly. These warm-up/test calls are separate from the2,064unique rates stored by the main experiment.

## Implementation / tests

```powershell
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/cumulative_clustering_20261114/test_experiment.py
python -X utf8 -B uav_cvqkd_optimization/diagnostics/cumulative_clustering_20261114/run.py
```

Initial test collection was RED before run.py existed; first complete focused suite had10passes. The main numerical run finished all scenarios and saved CSV/NPZ/nativecache. It then failed while rendering Fig3 because mathtext required braces around sqrt(eta). No numerical row was replaced or retuned.

Two regressions were observed RED before repair: all complete math labels parse; cache-only mode refuses a missing state. Independent review also required per-cluster rows for every signal setting and K-specific assignments, not just base results. A small actual-kernel test verifies every strategy has its cluster rows and both tested durations have assignments. The focused suite then passed13cases.

## Cache-only completion and visual revision

```powershell
python -X utf8 -B uav_cvqkd_optimization/diagnostics/cumulative_clustering_20261114/resume.py
```

`resume.py` reads the already computed native_rate_cache, fails on any cache miss and exports into **new** `output/complete/`. It re-creates four original numerical CSVs byte-identically and adds the full audit records. It executes zero fresh native kernels. Initial source/plot snapshots and the render error are preserved in execution_history/. The original numerical wall time was not checkpointed before the renderer failure, so it remains unavailable;17.05s is the measured cache-only completion/export time, not a native model benchmark.

A final inline CSV-only plotting pass changes Fig5 axes to start at zero and explicitly labels the all-zero panel. Its first attempt stopped on an existing figure directory before rendering; mkdir was made idempotent only inside the plotting function. The outer experiment/completion output guards still refuse existing result directories. `render_revision_manifest.json` records prior/current plot hashes, original input-manifest hash and unchanged numerical-input hashes. No QKD/kernel reevaluation occurred during rendering.

## Final scoped checks

```powershell
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/test_diagnostic.py uav_cvqkd_optimization/diagnostics/cumulative_clustering_20261114/test_experiment.py --junitxml=uav_cvqkd_optimization/diagnostics/cumulative_clustering_20261114/tests.xml
python -X utf8 uav_cvqkd_optimization/diagnostics/cumulative_clustering_20261114/verify.py
git diff --check
git status --short
```

Final combined scoped suite:24passed(13new+11spatial regressions),0failed/errors/skipped,3.84s. Full repository suite NOT_RUN. Independent numerical verification checks source/input/output seals,450protected files,2,304strategies,24,997cluster records,422,448K-specific assignments,18,000slot records, all moment/noise/epsilon/signal/proxy identities and sixPNG/PDFpairs. No cloud regeneration, P1/P2 optimization, current0.55m evaluation, composable-security certification, commit or push was run.

To reproduce a new full diagnostic, use run.py in a fresh copy of this diagnostic directory (with the same input locations); existing output is intentionally rejected. To reproduce only verification, use verify.py. `resume.py` is specifically bound to the preserved initial cache/producer and never substitutes a missing cached scientific state.
