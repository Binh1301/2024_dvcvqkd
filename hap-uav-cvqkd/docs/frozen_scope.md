# Official software reproduction scope and specification provenance

The proposed algorithm in this release is frozen **LTR-EACEG V1**. The five
benchmarks are DG, EG, EDG, CE-EG and original EACEG. H4 and later learned or
heuristic variants are not part of the public comparison API or result figures.

## Why the specification hashes differed

The instruction digest
`561fecc97cdf9967034ffd6865c1605804b624b98f47a091e47f17e520a2a7b1`
matches the actual committed specification at
`169791dc624df790914de109233d8a6824551374` (17,283 bytes).

The current digest
`df83ea63af3b475ecca03a44d22d3240ab24d695ff0ebef31f0cd6747db78c15`
matches the actual committed specification at
`eec4dd114d9f3ab128f82c37be520dafd197caaa` (23,045 bytes).
Three intervening committed versions have distinct content hashes. Thus the
mismatch is a stale historical identity relative to an evolved specification,
not a current CRLF-only mismatch. The complete chain is in
[provenance.json](provenance.json).

The frozen LTR selection and the matched six-method development verification
bind the current `df83...` specification identity. The release instead makes
its narrow executable scope explicit through the exact trajectory configuration,
source payload/arrays, checkpoint, feature schema, selection record and
experiment cohort. Neither specification was edited or silently restored, no
historical recorded hash was replaced, and no original integrity guard was
patched. This resolves the **software provenance discrepancy**; it does not
approve a new physical model, source certification or security proof.

## Exact executable identity

- Fixed-W2 EACEG minimizes the original all-plus objective with weights
  `.60,.25,.15`, unchanged Clear-first eligibility, candidate ordering and ties.
- Frozen LTR uses B_pair_H1, policy1, H1, compact32 features and strict override
  margin `>0.15176333487033844`. Model SHA-256 is
  `21e57d37a3a7fda34ae97872e28d5e619ab6f99ee7464c093e2f0342451f0467`.
  Its41 stored rounds include26 active prediction rounds.
- The aircraft uses the native IEEE2019 profile,359640J budget,1s slots,
  35m/s maximum speed and2km operating square. HAP/UAV/cloud-screen altitudes
  are20/1/2km. Online wind prediction is the native one-slot -5m/s pullback.
- The optical trajectory path uses the original0.30m receiver diameter,
  truncated total PDTE with AoA atom, fixed-MB **homodyne** receiver and native
  mission-union PE evaluator. It does not substitute the broader frozen
  adaptive-modulation framework's ideal-heterodyne calculation or the unrelated
  0.55m redesigned-baseline geometry.
- Source variance, C,w, PMF and complex amplitudes are retained exactly. The
  original payload digest and archived PMF/amplitude digests are verified before
  constructing the receiver. No new source fit or approximation is performed.

The unchanged limitations include `source_evidence_class=INSUFFICIENT_EVIDENCE`,
unvalidated composable protocol/PE confidence coverage, fractional expected
counts and idealized physical/receiver assumptions. They remain visible in
configuration and documentation. `COMPOSABLE_SECURITY_READY=false` and
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS` remain in force. No reserved publication
or original internal-test weather/outcomes were accessed.
