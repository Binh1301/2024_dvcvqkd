# Independent diagnostic review

Review status: `CURRENTLY_VERIFIED_PASS` for the scoped numerical postprocessing, source recovery, CSV consistency and figure artifacts inspected on 2026-11-14. No critical or important defect found. This review does not promote the historical model or its security evidence.

Scope inspected: `author_request.txt`, `plan.md`, `run.py`, `test_diagnostic.py`, all generated CSVs and JSON manifests, archived effective protocol and producer source, and the four figure pairs. Current branch was `feat/cloud-11-11`, HEAD `add6401a063a2a027a7da2b0e7b934f79dd7b6c4`. Historical source is pinned to `965d93f94207895c1ce85d02576ef9388108bc19`. A bounded follow-up reviewed the scientific conclusions in `report_vi.md` and the spatial-quantization/distinct-pair changes; the numeric-table placeholder and final command log were outside that follow-up.

## Findings

No blocking findings. The implementation remains offline postprocessing: Git object reads, saved scalar identity checks, statistics, binning and plotting. It never imports or executes the archived quantum/channel producers, trajectory optimizer or finite-size function. Existing outputs are guarded against rerun overwrite.

The historical receiver diameter of 0.30 m, channel noise 0.0136 and detector noise 0.005 are checked explicitly and are separate from the current 0.55 m target. Original package bytes and used CSV/NPZ/geometry records must match their stored SHA256 after the documented newline recovery. The 294 geometry records have their 212-candidate catalog winners rechecked without reevaluation. The archived code supports the reported effective-transmission/noise identities.

The noise distinction is scientifically appropriate: fixed input `xi_ch`/`xi_det`, position-varying selected-VA effective noise, unavailable scalar noise omega, separate beam radii, and finite-catalog modulation parameters. Exact radial equality is inherited from the historical producer's radius deduplication; it is not independent validation of physical isotropy. The metadata retains `paper_admissible=false`.

Equal-width and tie-preserving quantile bins implement the stated half-open intervals with the final interval closed. Point counts are labeled as native lookup nodes, not signal counts or finite-size validity. The tiny transmission variation supports investigating coarse bins, but does not establish an optimal count or security-safe pooling rule.

## Independent checks and results

1. Executed `python -m pytest uav_cvqkd_optimization/diagnostics/spatial_channel_20261114/test_diagnostic.py -q`: **9 passed in 1.82 s**.
2. Independently verified all **30** entries in `output/output_manifest.json` against current file bytes.
3. Verified **2601 unique coordinates**, histogram population conservation and agreement of assignment coordinates with the full grid CSV.
4. Verified all **16** binning configurations: membership obeys interval endpoints, every assignment matches its recorded bin, recorded bin counts match assignments, and all counts sum to **2601**.
5. Verified **294** exact radius groups, with maximum T and effective-noise range both **0**. There are **120 occupied** approximate 10 m bands; their maximum T range is `9.1805389802746e-06`, and maximum effective-noise range is `2.041015627618492e-07`.
6. Visually inspected all four PNGs: readable axes, noise quantities and units, distinct binning methods, appropriate native-node population labels, no observed layout overlap or missing panel. All PNGs verify and record approximately **600 dpi**. All four PDFs open, each contains one page with text. PDF raster appearance was not separately rendered.
7. `git diff --check` returned no whitespace defect. `git status --short` reported the standalone untracked diagnostic tree; it also warned that `paper_uav_hap_cvqkd/.pytest_cache/` is inaccessible. That cache was not needed for these checks.

Numerical cross-check: T ranges from `0.22264575005030587` to `0.22346671313982036`; its range/min is **0.3687306357%**. Equal-width J=3 and J=5 reduce maximum within-bin T range/min to **0.1225631323%** and **0.07245927688%**. The corresponding quantile values are **0.2049968928%** and **0.1719560020%**, with more balanced grid-node populations. Equal-width J=30 has two bins with 1–9 nodes; J=50 has three empty bins and three with 1–9 nodes. These are descriptive grid diagnostics.

## Recommendation and limits

Use **J=3–5 as an initial comparison range**, retaining **J=1 as a comparator**. J=20 or 30 provides finer homogeneity than the small historical spatial range alone appears to require, but cannot be ruled out by a finite-size argument here. Quantile bins balance native-node counts only; they do not establish balanced trajectory visits or signal accumulation.

Matched trajectory, time/slot or dwell weights, valid-slot selection, signal rate, security parameters and a justified per-cluster security/penalty aggregation interpretation are still required to evaluate cumulative finite-size yield. Keep that evaluation `NOT_RUN`; do not invent allocations. No new channel/quantum calculation, current-0.55 m analysis, held-out access or publication-scale run was performed.

Only this review file was intentionally written by the reviewer. Reused historical diagnostic evidence remains the principal scientific limitation; no finite-size optimality or physical symmetry certification follows from this review.

## Bounded follow-up on revised metrics and report

The revised focused suite independently returned **11 passed in 2.03 s**. Distinct unordered-pair differences now correctly exclude self-pairs; a singleton has no defined pairwise mean. The `[1,3]` example correctly yields 2. The within-bin mean reconstruction, RMSE and `100*(1-SSE/SST)` metric are valid spatial quantization diagnostics. Independently recomputed both new CSV metrics from the raw transmission and assignment CSVs for **all 16 configurations**; every value agrees. No QKD representative-state substitution is introduced.

The report correctly restricts J=3 transmission variance captured to 82.38%/83.05% and J=5 to 93.34%/92.28% for equal-width/equal-frequency respectively. Those percentages concern the small spatial T variance only. Its conclusions retain the historical 0.30 m scope, undefined noise omega, deduplication caveat and unresolved finite-size optimum. No scientific blocker was found in those conclusions.

Two completion items were reported to the author: regenerate radial CSVs after the distinct-pair correction (the inspected cached center row still contained the old zero instead of a blank pairwise mean), then refresh/verify final output hashes; and normalize extensive missing spaces between words, symbols and numbers in the Vietnamese prose. The author had already identified CSV regeneration as pending. Earlier manifest/figure checks above describe the pre-refinement snapshot and must not be presented as independent final-hash/visual verification of subsequently rewritten artifacts.
