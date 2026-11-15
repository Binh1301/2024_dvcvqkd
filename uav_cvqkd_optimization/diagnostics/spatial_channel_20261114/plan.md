# Spatial channel diagnostic — execution plan

User specification: author_request.txt. Current branch feat/cloud-11-11,HEAD add6401a063a2a027a7da2b0e7b934f79dd7b6c4; tracked worktree initially clean. Historical uav_cvqkd source/data directories are absent in this branch. Read Git objects from commit965d93f94207895c1ce85d02576ef9388108bc19; never switch branches or restore historical files to their old locations.

Scope: historical Phase5E receiver0.30m clear-sky lookup atxi_ch0.0136,xi_det0.005. Reconstruct archived text line endings only when exact original SHA256 matches; preserve archive/provenance in this new directory. No channel/quantum evaluation, source/model edits, normalization changes, optimization, cloud regeneration, paper-mode or commit/push. Current0.55m target remains separate/uncomputed.

Implementation: standalone run.py with read-only Git batch loader and exact seal validation; reuse native saved moments/winners/CSV/NPZ rather than recompute channels. Extract294geometry records, verify212candidate selections pergeometry, map2601native51x51gridnodes. Geometry is derived directly from HAP(1000,1000,20000)m/UAV1000m. Distinguish50x50cloudcells from51x51lookupnodes.

Definitions: T_eff=mh²; N_out=(m1−T_eff)*VA+xi_ch*m1+xi_det*M0; xi_eff=N_out/T_eff. Only validate these stored scalar identities; do not import quantum producer. Optimized modulation is finite-catalog, not global. Scalar noiseomega is undefined: null/UNAVAILABLE, not sourcew, symplecticOmega or beam radius. Beam radiiwL/weff/weq have explicit meters and remain separate.

Statistics: equal-node population mean/std; range andsignedpercentdeparture fromcenter; range/mean andrange/min percentages withundefined0denominator markedmissing. Radial: exactinteger radius² groups plus clearlylabeled10m approximatebands. Exact symmetry is inherited from deduplication; not independent physical certification.

Clustering: J1,2,3,5,10,20,30,50, equal-width andquantileequal-frequency edges, half-openexceptlastclosed. Never split ties. Drop duplicatequantileedges andrecordeffectiveJ. Intra-clusterspread=(max−min)/abs(min)*100; emptybins explicitly counted. Sparse means<10gridpoints asdiagnosticdisplaydefinition, not signals orfinite-sizevalidity.

Trajectory accounting: Phase6A trajectories are absent in current worktree and not in Git history at their known path. Do not reconstruct them fromchat, assume equalvisits, or use pointcounts assignalcounts. Per-cluster signal/penalty/yield and finite-sizeoptimalJ remainBLOCKED pending matched trajectories, z, m0/epsilon and security aggregation interpretation.

Tasks:
- [x] Focused tests RED before run.py existed;11cases nowPASS, including quantization and distinct-pair corrections verifiedRED→GREEN.
- [x] Archive loader, native2601node CSVs,294radialgroups,16clusteringconfigurations andfour600dpiPNG/vectorPDFpairs completed.
- [x] Independent review found no scientific blocker;11focusedtestsPASS. Final coordinator checks confirm233protected source/config/docs unchanged,30outputhashes valid andGittracked diffempty.
- [x] Vietnamese report, numeric tables, commandlog andverification complete. InitialJ3–5/J1control only; per-cluster finite-sizeoptimality unresolved. No overwrittenhistory/commit/push.

Final review completion items: corrected radial CSVs were regenerated; the center singleton pairwise mean is blank and distinct pair count0. Vietnamese prose was rewritten in verifiedUTF-8 for readability. Final hashes/link checks were performed by the coordinator after those refinements; the independent review explicitly timestamps its earlier checks.
