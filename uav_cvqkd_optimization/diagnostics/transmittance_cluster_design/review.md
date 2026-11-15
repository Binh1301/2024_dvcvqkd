# Independent Phase 1 review

Status: CURRENTLY_VERIFIED_PASS for the bounded Phase 1 implementation and exports reviewed here. All three initial findings are resolved. This does not approve a measurement-based clustering method, quantum security, publication-scale execution, or an unwritten report.

Reviewed `run.py`, `plots.py`, `test_design.py`, `config.json`, the author request, and generated CSV/JSON exports. Review scope is range/distribution/cluster-boundary analysis only. Reviewer changed only this file.

## Protocol/security assumptions

| Item | Evidence / implication |
|---|---|
| Protocol/modulation | Historical fixed 256-point discrete-modulation ensemble is provenance input only; no quantum protocol execution. |
| Homodyne/heterodyne | Not inferred from proxy tables; a future estimator needs the actual detector gain and measurement model. |
| Reconciliation | Not exercised in Phase 1. |
| Trusted/untrusted detector model | No security interpretation assigned; inherited channel/detector noise labels do not establish a trust model. |
| Asymptotic/finite/composable regime | None claimed or calculated here. |
| Collective/Gaussian attacks | No attack reduction or security proof claimed. |

## Resolved findings

1. **Terminal quantile atom:** the producer now preserves a terminal maximum point bin when an interior empirical quantile equals Tmax. The regenerated stationary C J=3 equal-frequency design contains 252 observations below Tmax and 748 at Tmax (all modeled); its accepted subset has 1 below and 748 at Tmax. Identical values remain together. Explicit POINT_AT_MAXIMUM rows and the ordinary final-closed rule make the exported closure unambiguous. Fully constant datasets remain one bin. A targeted regression covers this case.

2. **Constant empirical CDF:** the plotting helper now includes zero/unit tails over a common panel range. The constant dataset has a visible full jump. The revised Figure 3 PNG was visually inspected; coincident constant/near-constant curves legitimately overlap. A targeted regression covers the singleton case.

3. **Static-grid J=3 reference:** `static_grid_J3_boundaries.csv` and the recommendation now contain the independent node-inventory design. The three bins contain 228, 1068 and 1305 nodes (2601 total); package and signal counts remain undefined. A targeted regression verifies that distinction.

No unresolved important finding remains in the inspected implementation/export scope. The main Vietnamese report was not yet available for this review.

## Derivation/parameter-estimation boundary

No SKR derivation is appropriate for this Phase 1 artifact, and no Holevo, mutual-information, finite-key or group-effective-noise calculation is needed to fix the findings. A future stage must first establish a discrete-modulation-compatible protocol/bound, detection normalization, detector trust, and parameter-estimation confidence model. A Gaussian-modulation estimator uncertainty formula cannot be imported solely because the stored quadrature variance matches V_A.

Matched Alice/Bob quadratures, calibrated detector gain, a valid optical temporal model or measured coherence, package sampling/count metadata and estimator uncertainties remain unavailable. One-second records are coarse inherited moments, not established quasi-static measured packages.

## Fading/adaptation audit

The implementation distinguishes stored T_eff proxies, mean eta and cloud transmission, leaves eta_i/T_hat/uncertainty undefined, preserves rejected positive-proxy records, and separates illustrative rate accounting from measurement counts. Static nodes are not treated as transmitted packages. Cloud dynamics are not called optical coherence. Clustering is selected without key-yield optimization. These are appropriate scope boundaries. Future post-selection/adaptation still needs a security treatment of selection information, conditional parameter estimation and finite-sample uncertainty.

The moment quality quantity is explicitly an inherited-moment descriptor, including intrinsic and between-record components. Its tiny historical retained-mass defect must not be promoted to a validated, normalized instantaneous distribution.

## Numerical checks performed

- `python -m pytest uav_cvqkd_optimization/diagnostics/transmittance_cluster_design/test_design.py -q`: CURRENTLY_VERIFIED_PASS, 13 tests, 3.77 seconds in the final reviewer rerun.
- Independently checked all 136032 regenerated exported assignments against all 812 matching exported half-open/final-closed boundaries: CURRENTLY_VERIFIED_PASS. Also independently reconstructed every exported bin's package and valid-signal totals; all agree exactly, and effective bin counts do not exceed requested J.
- Independently checked revised stationary C maximum-atom memberships and the 2601 static-node accounting: CURRENTLY_VERIFIED_PASS.
- Independently verified current package/statistics CSV SHA-256 values against the first-generation hashes in `revision_log.json`: unchanged.
- Initial source arrays have M0 from 0.9999999998943004 to 0.9999999998958911; this review did not renormalize them.
- Exported implied variances were positive; inherited source count conservation is checked by focused tests.
- Only read existing cumulative producer source; did not execute its tests, native routines, cloud generation, optimizer or security functions.

Unsupported claims remain: actual instantaneous Tmin/Tmax, measured package transmittance, validated one-second optical stability, meaningful distinguishability of fine bins, sufficiency of J=3 for real processing, optimal finite-size J, or a composable/attack-model security result.

Not checked: held-out data, native security evaluation, finite-size key yield or publication readiness. These are outside Phase 1; proxy clusters are not a security proof.
