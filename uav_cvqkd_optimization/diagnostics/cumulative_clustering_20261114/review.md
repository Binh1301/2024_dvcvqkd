# Independent scientific and code review

Reviewed 2026-11-14 on branch `feat/cloud-11-11`, HEAD
`add6401a063a2a027a7da2b0e7b934f79dd7b6c4`. The new diagnostic directory is
untracked with other pre-existing `uav_cvqkd_optimization/` work. Ownership of
this review is limited to this file. No scientific source, historical result,
optimizer, cloud realization, security definition, or lifecycle gate was changed.

The numerical experiment is acceptable **only as an explicitly illustrative
historical-model performance proxy**. No critical implementation or scientific
integrity defect was identified within that scope. One important deliverable
gap was reported to the implementer and is now resolved in `output/complete/`.
No important finding remains open in the follow-up source/data review.

## Findings

1. **Important, RESOLVED: missing cluster-level audit records for sensitivity runs.** In
   the reviewed `run.py`, `if s['setting']=='base'` saves cluster statistics only
   for base K=1000, and `if K==c['slots']` saves assignments only for K=1000.
   K=250/500 creates different observed ranges and bins, yet only aggregate
   sensitivity summaries survive. Signal-rate, PE-fraction and epsilon-allocation
   sensitivities also omit their actual per-cluster counts/epsilon/penalty rows.
   This falls short of the request to record full boundaries, assignments and
   valid-signal counts for each configuration. Save deduplicated K-specific
   assignments and full cluster-level sensitivity rows, or generate them in a
   separate verified companion artifact without rerunning native kernels.
   Original locations: `run.py:269`, `run.py:285`, `run.py:289`.
   Follow-up: all settings now export to `cluster_statistics.csv`; assignments
   include K and are shared only across uniform-weight fs/PE/epsilon variants.
   Independent checks verified 24997 cluster rows and 422448 assignment rows
   covering all 2304 configurations, exact retained counts, unique slot assignment,
   and matching valid-signal/key/penalty/epsilon sums for every configuration.

2. **Minor, RESOLVED: include the plotting producer in provenance.** `plots.py` creates the
   exported figures but is absent from `input_manifest.json`'s producer hashes.
   The local numerical producer and native function source hashes are recorded.
   Adding the plotting script hash to the final verification record is sufficient.
   Follow-up: completion manifest records `plots.py`, `resume.py`, corrected
   numerical producer, exact initial executed sources, and the native cache.

   During follow-up review, the first renderer failure (unbraced mathtext sqrt)
   was disclosed and corrected with regression coverage. An additional Fig2
   all-settings overlay defect introduced by the expanded exports was reported
   and fixed by restricting histogram boundaries to base-setting clusters.
   Cache-only completion aborts on a missing state; saved comparison, best-J,
   per-slot and base-cluster CSVs remain byte-identical to the original numerical
   stage. Initial partial exports are preserved; authoritative final data are
   explicitly under `output/complete/`.

3. **Literature bibliographic detail:** Ruppert arXiv:2011.04386 was posted in
   2020, but its journal reference is *New Journal of Physics* 21, 123036 (2019),
   DOI 10.1088/1367-2630/ab5dd3. Use an explicit arXiv-2020 reference or the journal
   year 2019. Hosseinidehaj is *Physical Review A* 103, 012605 (2021).
   Primary pages checked: [Ruppert](https://arxiv.org/abs/2011.04386) and
   [Hosseinidehaj](https://arxiv.org/abs/2002.03476).

## Protocol and security assumptions

| Item | Reviewed diagnostic |
|---|---|
| Protocol/modulation | Historical prepare-and-measure 256-state Maxwell-Boltzmann discrete modulation; fixed authenticated source, V_A=1.358333319784304, nu_raw=0.3 |
| Detection | Single-quadrature homodyne Gaussian-effective performance approximation |
| Reconciliation | Reverse reconciliation, beta=0.95 |
| Detector trust | Detector noise folded into total untrusted output noise; no trusted-receiver purification or trusted loss subtraction |
| Normalization | Vacuum variance 1 SNU; X_A=2 Re(alpha); V_A=2 sum p abs(alpha)^2; V=1+V_A |
| Receiver | Historical aperture D_r=0.30 m; current 0.55 m target is not evaluated |
| Regime | Asymptotic rate functional followed by archived finite-block penalty proxy; no finite-size/composable-security proof |
| Attack assumptions | Preserved Gaussian covariance/Holevo expression is evaluated, but applicability to this adaptive fading DM protocol is unproved; no justified general/collective-attack security claim |
| Source evidence | Original source bytes authenticated by SHA256; inherited C,w evidence remains INSUFFICIENT_EVIDENCE |
| Fading/CSI | Stored conditional moments and oracle conditional-mean tags; no measured package-level estimator |
| Cloud coupling | Analyst-stipulated external passive loss conditional on position; not a calibrated joint atmospheric law or HAP-UAV LOS ray trace |

## Derivation path checked

For slot k, let stored clear moments be m1_k, mh_k and M0_k. For scenario C,
use a_k=tau_k*m1_k, h_k=sqrt(tau_k)*mh_k. Scenarios A/B use tau_k=1 in their
channel calculations. Operationally rejected slots do not enter retained pools.
For eligible weights w_k=f_s*dt*(1-PE)*z_k and a nonempty cluster j:

```
m1_j = sum(w_k*a_k)/sum(w_k)
mh_j = sum(w_k*h_k)/sum(w_k)
M0_j = sum(w_k*M0_k)/sum(w_k)
T_j = mh_j**2
variance_j = m1_j - T_j
N_j = V_A*variance_j + 0.0136*m1_j + 0.005*M0_j
xi_j = N_j/T_j
```

The detector contribution is not multiplied by cloud loss. The exact decomposition
`variance_j = weighted within-slot variance + weighted between-slot variance`
is checked. The inherited tiny probability-mass defect is preserved rather than
renormalized, so these remain historical raw moments with a known modeling limit.

The native preserved Eq14 path computes `Z=2*sqrt(T)*C-sqrt(2*N*w)`, covariance
blocks `a=1+V_A`, `b=1+T*V_A+N`, Gaussian symplectic eigenvalues and the homodyne
conditional eigenvalue, and rejects nonphysical spectra. Native discrete-input
homodyne MI uses output Gaussian variance `1+N`. Its reported rate is
`R_j=beta*I_AB,j-chi_BE,j`; it is not an authenticated security lower bound.

The archived proxy is called once per cluster with
`n_j=slots_j*f_s*dt*(1-PE)` and returns
`max(0,n_j*R_j-7*sqrt(n_j)*sqrt(1-log2(epsilon_j)))`.
These values are summed; rates are divided by full elapsed mission duration,
including rejected slots. Primary epsilon allocation is proportional to n_j;
equal allocation across nonempty clusters is a separate sensitivity. Empty
clusters receive zero epsilon and zero key without calling a positive-epsilon
finite-key function. Comparisons across different processing strategies are
alternative experiments, not simultaneous extraction from reused signals.

## Parameter estimation requirements and adaptation audit

The PE fraction removes signal counts only. No noisy estimator, finite-sample
confidence region, worst-case transmittance/excess-noise optimization, PE failure
probability, reconciliation leakage model, energy test, smooth-min-entropy/AEP
term, or correctness/hash analysis appropriate to this DM protocol is computed.
The epsilon-sum check therefore verifies proxy bookkeeping only.

A security extension must define the full public transcript, including channel
tags, data-dependent boundaries, cutoff decisions and any selected J; estimate
each retained cluster with confidence bounds valid for the selection procedure;
account for source/detector calibration and channel correlations; and justify the
relevant DM entropy/Holevo bound after conditioning. Choosing the best J after
examining a dataset is a descriptive diagnostic result, not proof that a
security claim survives such selection. Fixed modulation throughout each pooled
block avoids an additional adaptive-modulation mismatch.

The implementation pools moments first and freshly evaluates each grouped rate;
it does not average stored slot SKRs or treat effective transmittance as an
instantaneous sample. The empirical tag is the slot conditional mean, so it
cannot resolve within-slot fading. Rejected slots retain their physically positive
cloud transmission in the exported channel record. The 0.1 dB cutoff is expressly
unvalidated; gains at relaxed/no cutoff must not be generalized to that baseline.

## Independent numerical checks

- `python -m pytest .../test_experiment.py -q -p no:cacheprovider`:
  **CURRENTLY_VERIFIED_PASS, 13 passed in 2.11 s** after corrections. Original
  pre-correction check was 10 passed in 1.17 s.
- Saved native preflight reproduces I_AB, chi_BE and raw rate at all three
  reference geometries with residual exactly 0 in binary64 output. The direct
  test reauthenticated the historical source and reran this preflight.
- Reviewed outputs contain 2304 comparison rows, 3151 base-cluster rows,
  24997 all-settings cluster rows, 422448 K-specific assignments and no
  native numerical failures.
- Maximum epsilon-sum residual among nonempty configurations: 6.62e-24.
  Independent aggregate eligible-signal accounting residual: exactly zero.
  Base table explicitly represents 764 empty clusters.
- Follow-up: all 21 final output seals and all 21 input/producer seals independently
  match. Four preserved numerical CSVs are byte-identical before and after export
  repair. Cache-only completion reports zero fresh native evaluations and 2064
  original unique native states; it fails closed on any missing state.
- All six final PNG figures were visually inspected (Fig1 is byte-identical to
  the initially inspected Fig1). Labels, units and proxy wording are coherent.
  Baseline Fig6 magnifies very small variance differences; retained within-slot
  variance remains near 6.59e-3, so zoomed separation is not a large physical
  noise reduction. Captions should identify the horizontal path/default settings
  for Figs2-4 and equal-width J=5 for Fig3. Final PDF files were sealed but not
  independently rendered in this review.
- Base C at 0.1 dB: stationary J1=20644.84 proxy bits; horizontal
  J1=45268.46 proxy bits; circular path all tested J give zero. Neither
  nonzero baseline is improved by clustering. Relaxed/no-cutoff sensitivities
  do exhibit proxy gains, which are conditional on those choices.
- Frozen model SHA256 currently reads
  `df83ea63af3b475ecca03a44d22d3240ab24d695ff0ebef31f0cd6747db78c15`,
  differing from the historical expected AGENTS hash. PROJECT_STATE already
  records this discrepancy and NOT_READY_FOR_PUBLICATION_SCALE_RUNS.
  This diagnostic does not resolve or promote that lifecycle state.

## Unsupported claims and review limits

The experiment cannot establish a composable DM secret key, prove Gaussian
attack optimality for the selected fading process, validate actual HAP-UAV
cloud geometry, calibrate an operational cutoff, recommend the best J for the
current 0.55 m system, or claim a global clustering optimum. Source authentication
establishes identity, not validity of the historical source-moment bound.

Skipped: a full experiment rerun, full repository test suite, held-out/publication
evaluation, and independent PDF rendering. No lifecycle, threshold, baseline, or
security approval is implied by this review.
