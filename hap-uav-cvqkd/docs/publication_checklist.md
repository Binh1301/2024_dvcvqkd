# Final author-review and publication checklist

This is an author-review candidate integrated through author-requested PR #5
in the existing research repository. No standalone release or license has been
approved. Complete hosted acceptance is FAILED; see the
[hosted receipt](verification/hosted_CI.json).

## Technical author-review gate

- [x] Frozen LTR-EACEG V1 is the proposed algorithm; DG/EG/EDG/CE-EG/EACEG are
  the five benchmarks. No H4 observation is substituted.
- [x] Specification identity discrepancy traced to actual committed versions
  and bound to the real configuration/checkpoint/experimental provenance.
  No original hash, guard or specification was edited.
- [x] Allowlisted independent source package; no research-code import from
  results and no dependency on the original checkout.
- [x] All78 preserved contracts plus14 additional regressions pass.
- [x] Live numerical candidate/prediction/action/score/PE regression passes.
- [x] Six complete representative missions reproduce native paths, energy,
  blockage, Clear time, duration and terminal PE estimates exactly.
- [x] Original ranking recipe reproduces the V1 checkpoint byte for byte
  in the matched Windows environment.
- [x] Original weather recurrence reproduces all3001 frames/four conditions.
- [x] Clean Windows installation and all documented workflow categories
  work in that reference environment; model, source, datasets and representative masks are included.
- [x] Ten IEEE single-column vector-PDF/PNG600 figure pairs and four actual-data
  trajectory GIFs exported; green proposed algorithm, native mission ends.
- [x] Original repository/source/data/models are preserved.
- [x] Ruff lint/format checks and GitHub Actions workflow configured.
- [x] Hosted Linux/Windows runs executed; all 92 unit tests pass on both.
- [ ] All hosted workflow steps pass on both systems. Linux exact native
  retraining fails on 96/96 calibration scores; root cause remains unresolved.
  The failing step and strict assertion remain enabled.
- [ ] Hosted checks pass on the final author-approved commit.

Inspect [release_status.json](release_status.json) and the machine receipts for
the final wheel-isolation, privacy, source-preservation and file-manifest checks.

## Author decisions before public distribution

- [ ] Confirm the final source/artifact allowlist and release commit.
- [ ] Confirm copyright ownership and institutional/collaborator permissions
  for included software, numeric datasets, checkpoint and derivative figures.
- [ ] Approve the intended code license and separate artifact terms. No license
  has been applied; this candidate does not grant redistribution permission.
- [ ] Confirm the author list, ORCIDs, paper title/venue/status, repository URL
  and actual citation metadata. No DOI or acceptance claim has been fabricated.
- [ ] Review the retained sourceC,w/PE/protocol/security limitations; reported
  numbers remain PE-limited estimates, not composable secret-key lengths.
- [ ] Explicitly approve the GitHub owner, visibility, push and release action.

The software review gate is distinct from scientific/security certification.
Stage4/publication-held-out evaluation remains NOT_RUN and the broader
publication-scale lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## Proposed metadata

Repository: `hap-uav-cvqkd`. Version: `0.1.0rc1`, unreleased.
Suggested description: “Frozen LTR-EACEG V1 trajectory planning for HAP–UAV
links with dynamic cloud blockage, propulsion constraints and PE-limited
CV-QKD estimates.” Topics: `cv-qkd`, `free-space-optics`, `uav`,
`trajectory-planning`, `learning-to-rank`, `xgboost`, `reproducible-research`.

Suggested future commit message:
`refactor: extract reproducible HAP-UAV LTR-EACEG research package`.

## Publishing after explicit approval

Use only this reviewed independent repository and its allowlist. Apply exactly
the approved license/citation metadata, rerun final checks, inspect all staged
files and the manifest, then create the approved remote and push only the
reviewed commit. Verify hosted CI and approved artifact links before tagging
and publishing the approved release. Do not import private original history,
delete historical research files, or treat a software release as authorization
to run reserved scientific evaluation.
