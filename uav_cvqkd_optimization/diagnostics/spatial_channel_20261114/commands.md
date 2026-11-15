# Executed commands and reproducibility

All commands run from `E:/py learn/adversarial_attack_DRL/2024_dvcvqkd` unless stated. This log lists discovery, extraction, computation and validation operations; long `Get-Content`/Python inspection statements are summarized by the files/objects they read.

## Repository/source discovery (read only)

```powershell
git status --short
git branch --show-current
git rev-parse HEAD
git diff --stat
Get-Content -Encoding utf8 paper_uav_hap_cvqkd/AGENTS.md
Get-Content -Encoding utf8 paper_uav_hap_cvqkd/docs/PROJECT_STATE.md
Get-FileHash paper_uav_hap_cvqkd/docs/FINAL_MODEL_SPEC.md
rg --files
rg -n 'omega|xi_f|eta_f|T_eff|excess_noise' paper_uav_hap_cvqkd/src paper_uav_hap_cvqkd/configs
git log --all -5 --oneline
git log --all --format="%h %s" -- uav_cvqkd_optimization/results/phase6a_baseline_20261109_rss_retry_20261110/results.json
git log --all --format="%h %s" -- uav_cvqkd_optimization/results/phase5d_full_target_radial_2proc_PHASE5E_20261108/skr_map.csv
git ls-tree -r --name-only 965d93f94207895c1ce85d02576ef9388108bc19 uav_cvqkd_optimization
```

Additional Python `Path.rglob` inventory confirmed current uav_cvqkd directories have no non-cache source/result files. The known Phase6A result path had no Git history. Earlier read attempts at the now-absent Phase5E/6A worktree paths failed; no values were filled from chat history. One Windows rg-wildcard attempt failed and was replaced by explicit file paths.

`git show 965d93f9:PATH` inspected historical package receipt, package manifest, CSV, metadata, geometryf0000 JSON, originalproducer and protocol. No originalproducer was imported. Git object identifiers, SHA256 and exact newline recovery are recorded per used object in `output/source_archive/git_source_manifest.json`.

## Tests and actual diagnostic computation

```powershell
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/test_diagnostic.py
python -X utf8 -B uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/run.py
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/test_diagnostic.py --junitxml=uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/tests.xml
git diff --check
```

The first test collection failed before run.py existed (TDD RED). Implementation initially had an unmatched parenthesis and a misspelled historical source path; both were corrected before successful output generation. An initial test incorrectly applied the equal-width0.08% expected bound to equal-frequency bins; observed quantile-bin widths were larger, so the test was corrected to reflect the two distinct policies, not the algorithm altered to force matching outcomes.

Subsequent focused RED→GREEN checks:

```powershell
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/test_diagnostic.py::test_spatial_quantization_is_not_a_new_channel_model
python -X utf8 -m pytest -q uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/test_diagnostic.py::test_pairwise_discrepancy_excludes_self_pairs
```

Final focused suite:11passed,0failed/errors/skips,2.08s. Independent reviewer separately ran the original9case suite and checked all16configurations/CSV/hash/figure quantities. Added spatialvariance and distinct-pair checks are recorded in final tests.xml.

## Postprocessing and QA (no fresh channel calculations)

Python inline commands loaded the new diagnostic CSVs only to add spatial-quantization columns to this task's clustering_comparison.csv, recompute distinct-pair radial-summary columns, populate report tables, and rerender the four new figures with integer count-axis ticks. These refinements affected only artifacts created by this task. The run.py main routine includes the final logic; rerunning in a fresh diagnostic copy produces the same numerical tables. Existing output directory causes FileExistsError, preserving prior outputs.

Visual inspection used view_image on all four PNGs. Independent review opened each PDF, checked1page/text andPNGresolution/DPI. Final verification checks exact output-manifest file coverage/hashes, CSV row/population conservation, source blob/seal recovery,233protected current-source/config/docs hashes, Git tracked diff, figure headers and600dpi. See verification.json for actual results and hashes.

No native channel/SKR/Holevo evaluation, optimizer, cloud generation, sensitivity simulation, finite-size-per-cluster key calculation, full repository suite, commit or push was executed.
