# Evidence Register

## EVID-0248 - One-step mask-transport prediction for five greedy UAV policies

2026-11-26 user requests exactly one arrival-time cloud forecast, no MPC/multiple
steps. Results: results/one_step_cloud_prediction_20261126/; read README.md,
validation_report.md,validation.json,audit/independent_verification.json and
audit/final_source_replay.json. Existing entry point adds --one-step-prediction;
historical modes preserved. Uses saved cloud SHA5614af01e04ec742b556b78904da7b583e0e5b480b6f488b88670c391cf70a0b.
No Gaussian generation or new seed. Cloud/CLWC/actual masks,physical power/LCE and
continuous attenuation modules byte-unchanged. UAV/config/protocol and objective/
lambda definitions checked unchanged against previous five-policy experiment.

Forecast M_pred(p)=M_k((p-vdt) mod L), after HAP-ray intersection. One1s slot,
v=(-5,0)m/s,40m pixels: exact -0.125pixel translation. Piecewise-constant cells
translated geometrically; no binary interpolation/rethresholding,integer rounding,
new coverage or shape deformation. Periodic boundary inherited. Selector accepts
only a one-step translation of the same current snapshot, not a real future frame.
Four moving policies filter PredictedClear first, fallback to all physical feasible;
Stationary hover unchanged. Current/predicted/actual arrival labels logged separately.
Actual M_(k+1) is sampled only in post-trajectory link evaluation, never substituted
by the forecast. Existing endpoint-slot service proxy remains explicit.

CURRENTLY_VERIFIED_PASS:108scoped/108extracted-source tests(14new),3376actions,
3391decisions,278062candidates; zero predicted-clear-first violations. Maximum
energy-update error1.444e-11J. Final-source replay reproduces all states/remaining
energy/predicted labels/selected IDs. 1286old result files SHA-unchanged.
12unique GIFs fully decoded:2381frames/36sample comparisons,maxRGBMAE.43726,
categorical/white preservation and sampled decoded visual QA PASS. Main trajectories
258frames each,t0..257s,one frame per slot; real-event closeup14frames/2FPS.
Recorded15anticipatory best-current-clear rejections. None has all82current-clear;
that special case is proven in a controlled unit fixture, not fabricated in GIFs.

Actual Clear counts can decline: Light EG/EDG/AEG256 vs255; Medium205/205/205
vs218/218/219; Heavy9/9/9 vs10/10/10. Report all outcomes without tuning fields.
Pure advection cannot predict actual Gaussian innovations/deformation; no guaranteed
avoidance/key gain. CSV/NPZ,source/CSV ZIP,original backup,configuration and
validation receipts included. Full repo suite NOT_RUN. Existing frozen mismatch,
security/lifecycle blocks and ObjectiveC USER_STOPPED remain. No production QKD,
training/final-test/heldout/publication or official baseline/threshold approval.

## EVID-0247 - Five-policy greedy diagnostic audit, fixed references and adaptive lambda

2026-11-26 attachment47b2add7. Results: results/five_greedy_audit_20261126/;
read technical_report_vi.md,README.md,audit/independent_verification.json,
audit/old_energy_audit.json,audit/reproduction_verification.json and logs/unit_tests.log.
Existing three modules extended; historical four-policy/LCE and attenuation modes
retained. New --five-greedy-audit uses the same82proposal geometry,current Gaussian
mask clear-first/fallback,constant-speed dt*P(d/dt),fixed D_ref=sqrt(2)*2000,
E_ref=1370.252157J,shared objective/D/index ties,EDG lambda1 and AEG pre-decision
min(10,lambda0/max(E_remaining/E_budget,.1)). No future maps or finite-key objective.
Actual arrival M_(k+1)(q_(k+1)) gates a completed-slot endpoint proxy, not an exact
continuous service integral. Finite candidate search is not continuum optimality.

Energy conflict traced: live P(0)=1370.252157W,Pmin=933.234372W,vme=21.559495m/s,
budget240kJ; task168.484218/125.990760/10.211690 has no matching source config.
All12old CSV missions reconcile with their actual LCE model and common budget;
175hover and257minimum-power slots are mutually consistent. Physical modules
byte-identical; no coefficients fitted/changed. Small-power parameter agreement
remains unresolved; new tables are diagnostics of the existing model only.

CURRENTLY_VERIFIED_PASS:94scoped tests(20new),94portable extracted-source tests,
3377actions/3392decisions/278144candidates,zero clear-first violations,energy update
error<=1.444e-11J,976old result files unchanged. All prior cloud generator definitions
AST-identical; primary saved cloud SHA5614af01e04ec742b556b78904da7b583e0e5b480b6f488b88670c391cf70a0b.
37CSV/NPZ outputs reproduced byte-identically from the final source in replay_v2;
an earlier direct-call relative-path failure is preserved and explicitly superseded.
11unique GIFs/1359decoded frames,33sample comparisons,max RGB MAE.42604,
exact categorical/white checks and sampled visual QA PASS; medium-cloud alias
separate. Full repo suite NOT_RUN. CSVs cover15primary cases,24lambda sensitivity
cases and30additional synthetic-seed cases; per-policy paths,energy,AEG lambda,
conditional selected-clear/actual-blocked and common175s comparisons included.

EG/EDG/AEG often coincide; no AEG superiority claim. Fixed frame0 mask coverage
drifts strongly; Gaussian variance/spatial correlation evolve, so stationarity
and weather calibration are not established. No signal/key counts invented.
Source/CSV archives and receipts,producer hashes,environment,backups and all
verification scripts are in the package. No production CV-QKD/security/frozen,
training/heldout/final-test,official baseline/threshold approval or ObjectiveC change.
Existing frozen hash mismatch/E2INCONCLUSIVE/strictPhaseBfalse/
UNVALIDATED_SECURITY_MODEL/NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain.

## EVID-0246 - Existing Algorithm1 modules, fixed-quantile binary blockage, three UAV scenarios

2026-11-26 user attachmentfeb2779e requests direct project edits, Gaussian-mask
blockage and20/50/80percent reference-coverage scenarios. Complete results:
results/cloud_avoidance_experiment/. Modified existing src/ibrahim_cloud.py,
src/uav_cloud_aware.py,scripts/make_uav_cloud_aware_gif.py; new config and14tests
in configs/cloud_avoidance_experiment.json,tests/test_cloud_avoidance_experiment.py.
Before edits,553source/config/test files and9docs backed up;735old result files
hash-protected. No old result overwritten; inherited energy/frozen/security and
physical input configs byte-unchanged. Read README.md and logs/validation.json.

Reuses original periodic2km/50x50 Algorithm1 CloudSimulator, not the prior16km
frozen-flow illustration. Original Gaussian fine+interpolated coarse,recursive
update,p=.002/P=.05,u5,blur1/radius4,reference normalization,seed20261111 retained.
Original definitions AST-unchanged; exact1001frame replay. Wind-5m/s,dx40m,
fractional shift-.125pixel/slot and wrapping checked. Three masks come from one
shared pre-blur Gaussian sequence with separate fixed frame0 quantiles. No
per-frame recalibration,CLWC>0 gate or attenuation0.1dB gate in this experiment.
Continuous CLWC=L0*normalized blurred noise is a stated uncalibrated unit adapter;
L0=.1g/m3,N100cm^-3,1550nm,slab.5km and attenuation law retained. CLWC/I/A/T remain
separate from M; physical T stays positive even when binary communication is blocked.

Same2km UAV area,Q0(300,400),center(1000,1000),240kJ,35m/s,dt1s,UAV1km/HAP20km,
screen2km,lambda1 and82candidate rules. Ray-plane projection used, no second wind
shift on temporal frames. Current-M clear-first/fallback and eligible-set min-max
remain causal; Stationary hover baseline unchanged. Post-move endpoint M_(k+1)
gates completed-slot availability/clear time; this explicit sampling convention
replaces frozen-flow continuous path-residence accounting for the new experiment.
No signal collection/PE/key-data eligibility in blocked slots. Signal-rate input
missing: blocked counts0,clear signal counts blank; no fabricated pulses or keys.

CURRENTLY_VERIFIED_PASS:74scoped tests(14new),2596actions,2608decisions,
213856candidate rows,0clear-first violations,674fallback slots,318blocked-best
rejections,71decision/actual status changes; full repository suite NOT_RUN.
Coverage initially20/50/80percent; actual0..1000s means1.97834/52.60675/97.95612percent,
at1000s .48/51.96/98.48percent. Original nonstationary variance/interpolation
causes drift; thresholds/noise were not retuned. Do not call these constant-density
20/50/80percent missions. Slot counts in Stationary/DG/EG/EDG order:
Light175/180/257/252,Medium175/186/256/252,Heavy175/181/256/251. No global ranking claim.

Ten scientific GIFs:3cloud(101frames,680x1150),3trajectory(133frames,1200x825),
4metrics(133frames,1000x1050),all10FPS. Shared trajectory/metric frame indices;
all1234frames decoded/timing checked;30source comparisons,max RGB MAE.51152;
69categorical/white color checks retain100percent. Sampled decoded visual QA PASS.
Adaptive-palette color failure retained in attempts; final trajectory palette and
white background corrected without changing simulation data. Medium cloud GIF
also copied to cloud_field_comparison.gif, explicit alias, not a fourth scenario.
Four requested CSVs plus channel/decision CSVs,fullNPZ,configs,PNGs,logs saved.
code_and_csv.zip contains updated modules/configs/tests and fullCSV;24portable
unit tests pass after extraction. Source/data/input/PDF hashes in provenance.

No full-channelPDF/T_total/clustering/PE/key generation or finite-size evaluation;
pending fields blank. Binary availability is a research assumption, not universal
physical extinction or security validation. No production QKD optimizer,frozen
model,official baseline/threshold approval,training/test-data/heldout/publication
run or ObjectiveC restart. Frozen mismatch/E2INCONCLUSIVE/strictPhaseBfalse/
UNVALIDATED_SECURITY_MODEL/NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain unchanged.

## EVID-0245 - Causal cloud-aware candidate selection and scientific GIFs

2026-11-26 user explicitly adds current-map clear-first candidate filtering.
Complete independent results/uav_cloud_aware_20261126/; source
src/uav_cloud_aware.py,scripts/make_uav_cloud_aware_gif.py;10new tests in
tests/test_uav_cloud_aware.py. Prior energy/cloud/scientific sources and results
preserved. Same240kJ/35m/s/Q0(300,400),2km square,center(1000,1000),dt1s,
wind-5m/s,0.1dB diagnostic threshold,rotary-wing LCE and82candidate generator.

At t_k classify physical feasible candidates using the current HAP-ray/cloud
screen snapshot only. For three moving policies, use clear feasible subset if
nonempty, otherwise all feasible points. Normalize D/E on this eligible set,
not the original physical set; same objective/heading/ID ties. Stationary remains
hover-only and cloud-unaware. No cloud-induced stopping, lookahead or finite-key
objective. Unknown/infeasible samples are not silently treated as clear;255 in
candidate CSV means infeasible/not queried, not an unknown physical cloud state.

CURRENTLY_VERIFIED_PASS:34executed tests(10new+24regression),883selected actions,
887decisions,72734candidate records;0clear-first violations,237rejections of a
blocked unfiltered best,16fallback slots. Causal access times/normalization/energy/
movement/cloud projection/CSV records and stopping checked in verify.py.
All157protected old files hash-unchanged; no Gaussian field regeneration.
Full repository suite NOT_RUN. Data in simulation.npz,cloud_reference.npz,
trajectory_metrics.csv,candidate_evaluations.csv,decisions.csv,avoidance_events.csv,
channel_inputs.csv,final_summary.csv. PDF/T_total/cluster/finite-key fields blank
PENDING; physical T_cloud stays positive. Communication is integrated after paths
using the unchanged LCE hover/flight profile and exact cell-residence accounting.

UAV_Cloud_Aware_Comparison.gif:1600x1100,258frames at100ms/10FPS,25.8s.
Cloud_Avoidance_Decision_Closeup.gif:actual slots0..16 slowed3x,17encoded frames
at300ms,5.1s. Both scientific FuncAnimation/PillowWriter exports; no invented paths.
CLWC maps and binary local views use the same ray projection as selection.
Decoded samples visually inspected; source RGB error<5 and full timing verified.
Read verification.json,gif_export_checks.json,visual_review.json,provenance.json.
At t8 DG chooses clearID68 over blockedID81,3.99196255m farther from center.
This is one illustrative scenario, no guarantee of avoiding all moving clouds or
improving total clear time. EG may change direction at unchanged minimum energy.
QKD Clear/Blocked labels refer only to diagnostic cloud gating, not secure keys.

UAV_Cloud_Aware_Source_Data_and_GIF.zip includes complete code,tests,pinned
dependencies,cloud,CSV/NPZ and both GIFs; entry hashes/extracted-source CLI smoke
with energy5000J/lambda0.5 PASS in bundle_receipt.json. No production optimizer,
security functional,frozen specification,official baseline/threshold approval,
training/test-data/heldout/publication evaluation or ObjectiveC restart changed.
Frozen hash mismatch/E2INCONCLUSIVE/strictPhaseBfalse/UNVALIDATED_SECURITY_MODEL/
NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain. Current standalone policy extension
supersedes cloud-unaware selection only for this user-requested illustration.

## EVID-0244 - LCE UAV energy and four synchronized GIFs

2026-11-26 attachment8bddd0f8 explicitly requests lower-convex-envelope E_min,
four GIFs and future-channel records. Complete independent package:
results/uav_lce_gif_comparison_20261126/. Producers src/uav_lce_comparison.py,
scripts/make_uav_lce_gifs.py;14new tests in tests/test_uav_lce_comparison.py.
Reuses unchanged rotary-wing power/candidate kernel and saved16km frozen cloud;
no cloud regeneration or old-result edits.

E_min=dt*LCE(P)(d/dt), nonnegative collinear speed time-sharing; hover first then
tangent-speed flight below v_t=11.810609083056338m/s, original power above.
Positive hover1370.252157W; no acceleration or arbitrary2Dloitering model.
Tangency residual3.5243e-12,20001node lower-support/convexity checks, independent
LP speed-mixture comparisons. NUMERICALLY_CHECKED_NOT_INTERVAL_CERTIFIED.
Cloud residence uses the same hover/flight schedule and actual screen-ray/cell
crossings. Diagnostic0.1dB only; physical cloud transmittance remains positive.

Same2km square,Q0(300,400),center(1000,1000),UAV1km/HAP20km,screen2km,dt1s,
E240kJ,vmax35m/s,lambda1 configurable. All82candidate energies and feasible sets
recomputed before deterministic policy selection; no cloud/future/key objective.
Default selected moving actions exceed v_t, so trajectories match the previous
constant-speed demo;12705feasible positive-speed chord candidates were nevertheless
re-evaluated. See LCE_action_diagnostic.json; no forced differences/ranking claim.

CURRENTLY_VERIFIED_PASS:24tests(14new+10regression),864saved selected-action
checks; four GIFs258frames,100ms/frame,10FPS,25.8s each. Trajectory1200x1200,
metrics1200x800; FuncAnimation/PillowWriter. All timing checked; decoded sample
frames/contact sheet visually reviewed. Tests/provenance,gif_export_checks.json,
visual_review.json,verification.json bind claims. Full repo suite NOT_RUN.
All42previous MP4 package files hash-unchanged. CSV/NPZ preserve candidates,
trajectories, profile energy, blockage,CLWC/A/T_cloud/link geometry and blank
PENDING PDF/T_total/cluster/finite-key columns. Source/data ZIP includes all four
GIFs,tests,pinned dependencies; bundle_receipt.json records entry hashes and
successful extracted-source CLI smoke with energy5000J/lambda0.5.
No PDF/clustering/key evaluation,production optimizer/security/frozen changes,
training/test/heldout/publication work,baseline/threshold promotion or ObjectiveC
restart. Frozen mismatch/E2INCONCLUSIVE/strictPhaseBfalse/UNVALIDATED_SECURITY_MODEL/
NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain.

## EVID-0243 - Four online UAV policies, traceable 1080p explanatory animation

2026-11-26 user attachment af7dd856 requests a synchronized2x2 comparison and
explicit candidate/normalization/energy decisions. Completed independent package:
results/uav_algorithm_animation_20261126/. Main deliverable
uav_algorithm_comparison.mp4:42s,1920x1080,30fps,H264/yuv420p/faststart,no audio.
Source scripts/make_uav_algorithm_animation.py,src/uav_algorithm_animation.py,
tests/test_uav_algorithm_animation.py. Read README.md/configuration.json,
summary.json,simulation.npz,CSV records,verification.json and visual_review.json.

Standalone illustrative scenario:2000m square,Q0(300,400),center(1000,1000),
UAV1km/HAP20km,dt1s,energy240kJ,vmax35m/s.82proposals per slot including hover,
interior radii,16directions,minimum-power radius and reachable center direction.
Every policy uses the same generator and current-state q/energy/heading only.
Stationary restricts action to Q0/hover; others minimizeD,E,Dnorm+Enorm(lambda1).
Normalization uses current feasible set; zero range maps to zero. Deterministic
ties use heading persistence then ID. No cloud/future/key inputs to selection.

Nonlinear rotary-wing power follows Zeng-Xu-Zhang Eq6/TableI(arxiv1804.02238),
physical parameters and assumptions recorded. E_min is explicitly restricted
to straight constant-speed one-slot actions(dtP(d/dt)), not global profile
optimization. Hover has positive cost;v_me21.5595m/s consumes less. Acceleration/
turn/takeoff/landing/communications energy omitted. Shared saved16km frozen-flow
binary cloud screen(-5m/s) is postprocessed after trajectories; illustrative
screen altitude2km, actual HAP-ray intersections and exact cell-residence times.
Diagnostic.1dB gate is not security-validated QKD availability or optical extinction.

Computed operational times175/180/257/252s, unblocked durations135/102.833254/
199.091683/203.699438s in fixed policy order; one illustrative mission, no ranking
or generalized improvement claim. Slow staged decisions/local zoom/candidate
tables, nonlinear power inset, live batteries/metrics, accelerated evolution,
pending-QKD processing flow and final four-trajectory comparison rendered.

CURRENTLY_VERIFIED_PASS:10executed unit tests;864saved action/energy/feasibility/
normalization/objective/communication checks; source cloud and producer hashes;
full1260frame MP4 decode;6encoded-frame samples match source images within
RGB mean-absolute-error<3. Encoded samples/storyboard visually inspected without
clipping/overlap; initial cloud regions identical across four panels. Original
generation producers archived; CSV/NPZ exports and final summary traceable.
Full repository suite NOT_RUN. imageio-ffmpeg0.8.1 installed for native encoding.
No existing scientific/cloud/QKD/channel/frozen/cache/result edits or training/
heldout/publication evaluation. No channelPDF/clustering/SKR/finite-size key
evaluation, baseline/threshold approval or lifecycle promotion. Frozen historical
hash mismatch,E2INCONCLUSIVE,strictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED remain.

## EVID-0242 - Panorama color and reduced labels, saved-data rendering only

2026-11-16 user requests color and fewer words. Current canonical PDF/PNG uses
YlGnBu CLWC, light/dark blue binary states and concise row labels/legend; long
title/footer text removed. Red windows, times0/300/1000,16x2km coordinates,
CLWC scale0..300, page7.2x3.25in and diagnostic0.1dB threshold unchanged.
results/cloud_panorama_color_20261116/ holds current receipts/visual review,
protected_data.json and previous_render/ (monochrome figure/producer archive).
Producer scripts/build_cloud_panorama_16km.py --render-only --receipt-directory
results/cloud_panorama_color_20261116. Original sealed data package is unchanged;
its old receipts/verifier describe the historical monochrome rendering.

CURRENTLY_VERIFIED_PASS:15 source-package files hash-identical, scientific
settings/build_arrays/generate ASTs unchanged, existing binary/attenuation
consistency, PDF one page/zero raster images/embedded fonts,PNG400dpi2880x1300,
final rendered PDF inspected without overlap/clipping; git diff --check PASS.
No data generation or scientific/full-suite rerun. EVID-0241's74test result is
historical scientific evidence, not a new test run. No model/security/lifecycle
change or QKD threshold validation; all prior blockers remain.

## EVID-0241 - New independent 16x2 km panorama, reference-window layout

2026-11-15 task: user reversed the six-panel preference and explicitly authorized
creating an additional16x2km domain to match the supplied two-strip reference.
Completed package results/cloud_panorama_16km_20261115_v2/; current figure at
figures/figure_A_gaussian_and_binary_qkd.pdf/.png, caption/provenance/verification
sidecars. Producer scripts/build_cloud_panorama_16km.py; new7 tests in
tests/test_cloud_panorama_16km.py. Prior six-panel figure/producer/receipts preserved
in figures/analysis/ieee_cloud_six_panels_before_panorama_20261115/.

400x50/40m grid, new Gaussian spatial realization using the existing
two-scale spectral law, seed20261111, u5,wf.35,wc1. Fixed old gamma, positive-part
CLWC with L0.1g/m3,N100cm^-3,H.5km,1550nm unchanged. Displayed CLWC maximum
297.141596mg/m3 (colorbar300), not the external reference's15mg/m3. No tuning to
match an unrelated cloud realization. Current image contains two full continuous
reference strips with grayscale CLWC, black/white diagnostic b, red2km windows at
0/1500/5000m labeled0/300/1000s. Rightward offsets are sampling coordinates for
leftward wind-5m/s. This is an explicitly separate FROZEN_FLOW_REFERENCE, no AR
steps, not a new claim about the old1000-frame AR(1) dataset. No QKD evaluation.

At1500m the offset is37.5cells: spectral latent evaluation followed by nonlinear
CLWC/A/T/b calculations. Integer offsets use exact slices. Threshold.1dB remains
illustrative; all physical transmittances positive; vertical reference slab only.
CURRENTLY_VERIFIED_PASS:74 scoped tests(7new+67prior),16 arrays reproduce exactly,
50x400 panorama/3x50x50 windows, source/output/producer hashes and no-wrap checks.
Prior binary read-only verifier confirms61artifacts and2011protected old files
unchanged. Full repository suite NOT_RUN. Initial attempt is preserved separately
with its failed test: integer Fourier phase roundoff2.75e-14 violated1e-14 exact-
crop check. v2 fixes integer extraction and strengthens it to exact equality;
the half-cell case also passes independent full-complex-FFT comparison.

Current7.2x3.25inch PDF has zero raster images, embedded Times/STIX fonts;
PNG2880x1300 at400dpi. Latest PDF render visually inspected: no overlap/clipping;
sampling arrow correctly separated from its label. Metadata, README, archived
generation producer, tests, visual/export evidence and artifact hashes are bound.
Old QKD/SKR/channel/security/frozen/cloud/results remain unchanged. No source/AP,
training/final-test/heldout/publication evaluation or baseline/threshold/lifecycle
promotion. Frozen discrepancy,E2INCONCLUSIVE,strictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS and ObjectiveC USER_STOPPED remain.

## EVID-0240 - Saved-data IEEE 2x3 cloud figure, presentation only

Historical: canonical figure now superseded by EVID-0241. Six-panel artifact and
its producer/provenance remain in figures/analysis/ieee_cloud_six_panels_before_panorama_20261115/.

2026-11-13 user requested one figure with Gaussian and diagnostic binary maps at
t=0,500,999 s. Producer: scripts/plot_ieee_spatiotemporal_cloud.py. Outputs:
figures/figure_A_gaussian_and_binary_qkd.pdf and .png; exact requested caption
in .caption.txt, input/producer/output hashes in .provenance.json, export checks
in .verification.json. Current branch feat/cloud-11-11, startup HEAD add6401a,
startup worktree clean. Existing simulation packages and their figures unchanged.

CURRENTLY_VERIFIED_PASS for presentation/data binding: original X/A/b shapes and
coordinates match exactly, all 2500000 resolved classifications equal A>=0.1 dB,
selected timestamps equal source slots 0/500/999, source and binary hashes match
saved manifests. Original vector grid cells, no interpolation/regeneration.
2x3 equal-aspect layout, shared Gaussian scale +/-4.4691979657498235, Times New
Roman, leftward 5 m/s arrow bound to source wind metadata, light/dark-blue binary
legend. No undefined cells in these snapshots; renderer preserves 255 separately.

One-page vector PDF has zero raster images and embedded Times/STIX fonts;
PNG2880x1300 at400dpi. User explicitly selected resizing the whole figure to
7.2x3.25 inches (matching the supplied PDF) while retaining six square panels.
Frames0/500/999, source coordinates, colors and thresholds preserved. Prior
7.16x5.65-inch version archived at figures/analysis/ieee_cloud_before_resize_20261113/.
Latest PDF rendered/visually inspected after correcting
row-title/x-label spacing; no clipping/overlap observed. Renderer layout assertions
and git diff --check PASS. No repository test suite or scientific simulations
rerun for this presentation-only change. No QKD-outage/finite-size validation,
physical T=0, or official 0.55 m threshold claim. Existing frozen-hash discrepancy,
UNVALIDATED_SECURITY_MODEL/NOT_READY and scientific lifecycle gates unchanged.

## EVID-0239 - Independent binary QKD availability diagnostic; official threshold pending

2026-11-13 completion of user task f0d5073e, requested output namespace dated
20261112: results/ibrahim_binary_qkd_20261112/. Read report_vi.md, metadata.json,
official_055_status.json, verification.json, export_audit.json and tests.log.
Deterministically reuses original stationary Gaussian 1000x50x50 frames and saved
continuous CLWC/A/T; axes remain [t,y,x], reference vertical cloud columns rather
than ray-traced UAV links. No Gaussian regeneration or physical-array changes.

Prioritized configs/redesigned_baseline_global_mb_va.yaml, Dr=0.55 m. Executed
native SKR/Holevo import probe fails WinError4551 (torch_python.dll); actual log
saved. BLOCKED_BY_ENVIRONMENT. SKR evaluation and threshold search NOT_RUN;
no official Acrit, clear-sky feasibility, monotonicity or root validation claimed.
All official states are b=255/unresolved, qkd_available=False with mask=False;
official blockage and availability ratios are null. No silent 0.1 dB fallback.

Separate user-authorized illustrative scalar threshold 0.1 dB assumes all source
columns clear-feasible. b=0 for A<0.1, b=1 for A>=0.1. Baseline-unavailable and
unknown states are independently supported and tested. Diagnostic 596876/2500000
blocked cell-slots =23.875040%; 596876/601800 cloud-affected A>0 cell-slots
=99.181788%. All blocked cell-slots still have physical T>0. Neither statistic
establishes secure-key feasibility for Dr=0.55 m or physical optical extinction.

CURRENTLY_VERIFIED_PASS for scoped software/data checks: 18 new tests plus 49
cloud regressions =67 tests, all 2.5 million classifications, source hashes,
NPZ reload/coordinates, denominators and unknowns, 2011 protected old files.
Six 400dpi PNG/native-vector PDF pairs rendered and visually inspected; all PDF
fonts embedded, zero raster images. GIF has 1000 frames, every map pixel checked
against saved data in original time order, with official unknown separate.
Sealed artifact/producer inventories and read-only verify.py bind exports to
inputs/config/current producers. Full repository suite NOT_RUN due native Torch
blocker; 67 is explicitly scoped. Initial preexport metadata-reader failure and
original producer/probe are preserved, no old datasets overwritten.

No old QKD/SKR/channel/security/trajectory/frozen/cache/cloud/results edits,
source/AP jobs, training/final-test/heldout/publication evaluation, baseline or
threshold approval, or lifecycle promotion. Frozen historical-hash discrepancy,
E2 INCONCLUSIVE, strict Phase B false, UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS and Objective C USER_STOPPED remain.

## EVID-0238 - User-selected centered Eq14 cloud-loss diagnostic, conditional crossings

2026-11-12, user resolved preflight: use nearest Eq14 branch accepting uncertified
Cw, HAPxy(1000,1000)m, UAV50x50cellcenters in2km square, HAP20km/UAV1km.
Completed package results/cloud_threshold_eq14_diagnostic_20261112_v4/: read
report_vi.md,execution_summary.json,adapter_validation.json,selected_root_validation.json,
verification.json,design_receipt.json,scan_plan.json,resume_provenance.json.
CURRENTLY_VERIFIED_PASS applies to numerical/software diagnostic only:11unit tests,
12independent adaptive-MI/matrix-covariance endpoint checks,9exhaustive-catalog
checkpoints and209sourceA0 replay,552sealed artifacts,1263old files unchanged.
257geometries:251exact radial groups for2500UAVpositions,vertical/domaincorner,
and19.5/20/21/22km extended conditions. No spatial/Cw interpolation.

79full201-level raw sweeps0..100dB/.5;178remaining groups use raw evaluations
around crossing plus200full-range nonpositive MI-upper-bound checks.72completed
full-sweep checkpoints reused unchanged from v3; 37042selected evaluation rows.
Completion v4 runtime90.14s excludes checkpoint production/validation/failed attempts.
Three400dpiPNG/PDF figures rendered/inspected,embedded fonts,1/2purevector.
Grid midpoint crossings .09326171875...09912109375dB,bracketwidth.0009765625dB.
Vertical [.0986328125,.099609375],far-grid[.0927734375,.09375]. Fixed clear-sky
optimum and reselected212catalog have identical crossing brackets at all grid
positions. At22km clearK=-.003126012864bit/use,no positive additional margin;
root null,not a root atA0. Catalog curve is nonmonotonic in the negative region;
no sampled positive re-entry. No official outage rule/security threshold certified.

Preserved functions execute Eq13/14,homodyne discreteMI GH64/128,Holevo80/110digits.
Power attenuation scales m1/mh only;M0/P0 and detector term unchanged. Native
historical CLI import failed Windows4551 torch_python.dll. Isolated numeric-function
loading avoids unrelated Torch import without policy/DLL changes or fake Torch.
195archivedPMF/alpha pairs plus14binary input recoveries match original digests;
3unavailable arrays must be excluded by covariance/MI upper bounds. All212source
identities retained;all delivered catalog selections resolved to1e-10bit/use.
Cw not recomputed,interpolated or promoted. Finite catalog reselection is NOT
continuous/global VA,nu reoptimization; the latter remains NOT_RUN with incomplete
continuous source coverage and blocked optimizer dependency. Original full task's
continuous ExperimentB is therefore not claimed complete.

Earlier v1 failed source-exclusion and v2 failed JSONboolean export; v3 full-sweep
checkpoints preserved and reused byhash in v4. No old QKD/channel/SKR/security/
finite-size/UAV/cloud/cache/frozen/manuscript code/results changed. New diagnostic
adapters only. No sourceAP/training/final-test/heldout/publication evaluation,
security/lifecycle/baseline/default/threshold approval. Full repository testsNOT_RUN.
Frozen-hash mismatch,E2INCONCLUSIVE,strictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED remain unchanged.


## EVID-0237 - Cloud critical-attenuation preflight; physical threshold NOT_RUN

2026-11-12 user attachment95482481 requests fixed/reoptimized cloud thresholds.
Package results/cloud_threshold_readiness_20261112/:report_vi.md,readiness.json,
geometry_bounds.json,existing_geometry.csv,saved_clear_sky_reference.csv,
input_hashes.json,protected_inputs.json,unit_tests.log,verification.json.
CURRENTLY_VERIFIED_PASS applies only to8software tests and audit provenance,
1070protected pre-existing files/13scientific inputs unchanged. No physical Acrit,
new channel/MI/Holevo/SKR/Cw/optimizer call or figures produced; thresholds null,
requested study incomplete. Root callback tests are synthetic fixtures, not SKR.

Current protocol binds Eq14 homodyne Dr.30m,xi_det.005 against a separate frozen
ideal-heterodyne Dr.55m branch; selection pending user clarification. Strict
PhaseBfalse,74insufficient pool sources,winningCw INCONCLUSIVE/no rigorous error
bound, and frozen historical-hash discrepancy independently rechecked. Existing
UAV manuscript grid1km10x10 with offsetHAP is distinct from cloud2km50x50.
Conditional centered2km geometry bounds computed only as geometry, not layout
approval. Library prepares sample/moment pushforward and0..100dB/.5 coarse scan,
bisectionwidth.005dB, raw negative retention, nonmonotonic/no-margin/censored
outcomes. Noise derivation preserves unattenuated detector term and zero atom.
No selected-evaluator adapter connected and no outage threshold certified.
Previous uncommitted attenuation package/ledgers preserved in startup archives.
No scientific/security/frozen/cloud result/model/publication setting change;
UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC
USER_STOPPED unchanged. Full repository suite NOT_RUN. Await branch/layout
resolution; diagnostic source acceptance is distinct from physical certification.


## EVID-0236 - Saved-field continuous cloud attenuation, uncalibrated scenarios

2026-11-12, user attachment8769ef3f authorizes standalone continuous CLWC/optical
attenuation from the saved Ibrahim Stationary Gaussian source. New independent
src/ibrahim_continuous_attenuation.py, config, runner/plotter/report/verifier/tests
and docs/IBRAHIM_CONTINUOUS_ATTENUATION_README.md. Results:
results/ibrahim_continuous_attenuation_20261112/; read report_vi.md, metadata.json,
validation.json, design_receipt.json, verification_provenance.json and
artifact_verification.json. Source X1000x50x50 reused byte-for-byte, seed20261111,
40m/dt1s/vx-5m/s/tau300s; zero Gaussian regeneration and zero RNG draws by runner.

CURRENTLY_VERIFIED_PASS:16new+33old cloud unit tests=49; three previous cloud
packages pass read-only verification.65sealed result artifacts,1003old protected
files unchanged. Seven400dpiPNG/PDF pairs and1000frameGIF; all PDF fonts embedded,
E/F/G pure vector; final visualQA and GIF pixels at0/400/999 verified.

L=L0*max(G-gamma,0), gamma=.6946257315928469 fixed from source; L0/N/H are
explicitly illustrative, uncalibrated assumptions. Paper Eqs5-7 followed literally:
V=1.002/(LN)^.6473, omega=3.91/V*(1550/550)^(-x). Printed Eq6 has THREE branches,
omitsV6; explicit x(6)=1.3 completion, original jumps at6/50 retained. No smoothing,
clipping, saturation or binary optical blockage. L=0 gives omega=A0,T1; infinite
visibility is a limiting sentinel only, not stored in physical arrays. All stored
L/omega/A/T finite; 0<T<=1. Reference uses vertical full-slab geometry; independent
segment/slab API handles misses/partial paths and samples cloud midpoint instead
of UAVxy. Midpoint horizontal approximation, not a ray integral or actual QKD geometry.

Seven one-parameter scenarios; reference L0.1g/m3,N100cm^-3,H.5km has meanA
.923228323046dB,max15.511380783dB,Tmin.028110069651,zeroA75.928%.
Empirical Ax40m correlation.74879422, Eulerlag1s.98585024; eight-slot spatial
correlation peaks at-40m (.95050286), consistent with saved wind. Nonlinearity
changes covariance; no Gaussian-rho substitution or iid confidence claim.
L0/N affect optics through L0*N, preventing separate optical-only identification.
Transform+statistics+compression30.708s for seven scenarios; plotting separate.

Original plot/report producers archived before presentation/documentation-only
finalization; no field/ensemble/parameter rerun. Initial branchfeat/cloud-11-11,
HEAD3e5823f745323bbdbac7165bae1b6676463309e9, initial worktree clean. No existing
QKD/channel/SKR/finite-size/UAV/cloud source, prior results, frozen specification,
cache/manuscript or security/publication settings changed. No training/test/
heldout/publication evaluation or baseline/QKD threshold approval. Full repository
suite NOT_RUN; physical calibration/actualQKD integration NOT_RUN. Frozen historical
hash mismatch,E2INCONCLUSIVE,strictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED remain.


## EVID-0235 - Exponential spatial GRF cloud field with exact wind and AR(1)

2026-11-11, user attachment0dbecb9d authorizes independent cloud generation only.
New src/stochastic_cloud_grf.py, config, runner/plotter/tests and
docs/STOCHASTIC_CLOUD_GRF_README.md. Package results/stochastic_cloud_grf_20261111/;
read report_vi.md, validation.json, spectrum/frozen/boundary/support validations
and artifact_verification.json. CURRENTLY_VERIFIED_PASS:12new+21old regression
unit tests=33;152predeclared four-SE ensemble checks;11seeds x1000slots;
56sealed artifacts and941protected pre-existing files unchanged. Pre-existing
EVID0234/DEC0217 dirty worktree and untracked Ibrahim files preserved; startup
diff/handoff saved. No old experiment rerun or overwrite.

Target Ks=exp(-distance/200m), mean0/marginalvariance1 in ensemble. Positive
circulant embedding minEigen.0124993489975,max1256.73727707,negative/clipped0,
reconstruction error3.33e-16. Internal3200x150,5x40m/16000x6000m; output50x50,
40m/2km; dt1s,k0..999,vx-5m/s,tau300. Refined lattice gives exact integer wind
permutation, -0.125outputcell/slot,-40m/8slots; frozen fullvariancechange0,
covariancechange3.33e-16, value multiset bitwise preserved. Backtraces stay
unwrapped at400/999s through1000s guard horizon. All exported space-time pair
offsets <=6955/1960m lie below8000/3000m embedding halfperiods; exact target
covariance on required lattice, no fractional spectral covariance substitution.

Fixed ensemble theta=.5244005127080407, A=q1. Main coverage33.32%->27.56%,
time mean28.88036%;11seed mean mission30.01817%+/-2.055pp and final30.00727%
+/-4.05552pp approximate95%CI. Initial target is expected30%, not forced each
frame. ROI population variance expectation.951924560732 distinguished from
marginalsecondmoment1. All152four-SE checks PASS;5pointwise95%CIs exclude
target,maxerror3.10073SE, so no simultaneous-confidence or perfect-match claim.

158195observed track segments record ROI/time censoring and merge/split/lost
association; not physical cloud lifetimes. Eight400dpiPNG/PDF pairs,E/F/Gvector,
1000frameGIF,fullcroppedNPZ and CSV/histogram/covariance outputs visually checked.
Primary Peleg publisher HTML and Carpentieri author preprint accessed; final
ETH published-PDF endpoint403 disclosed. AR(1) is explicitly a proposed simplified
model, not verbatim source replication or meteorologically calibrated CLWC.
Existing cloud/QKD/channel/SKR/finite-size/UAV/frozen/cache/manuscript unchanged;
no optical blockage/attenuation, baseline selection/QKD threshold approval,
training/final-test/heldout/publication evaluation. Full repository suite NOT_RUN.
Frozen-hash discrepancy,E2INCONCLUSIVE,strictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED unchanged.


## EVID-0234 - Proposed stationary multiscale Gaussian cloud model, eleven-seed validation

2026-11-11, user attachment34fe1283 authorizes independent cloud generation,
stationary temporal law and padded wind advection only. New module/config/
runner/plotter/tests and docs/IBRAHIM_STATIONARY_CLOUD_README.md. Package:
results/ibrahim_stationary_cloud_20261111/. Read report_vi.md, validation.json,
boundary_validation.json, numerical_validation.json, artifact_verification.json.

CURRENTLY_VERIFIED_PASS:11 focused unit tests,67 predeclared descriptive
ensemble checks,11 seeds x1000 slots,44 sealed artifacts,236 protected existing
production/config/frozen/baseline files unchanged. Baseline read-only verifier
PASS; no baseline simulation rerun. Default crop50x50/40m, dt1s,k0..999,
vx-5m/s, tau300, rho.9966722160545233, weights.35/1, u5; all illustrative.
Independent normalized Gaussian innovations share the initial target covariance.
Odd-grid Fourier shifts preserve C; no per-frame/sample-std normalization.
Synthetic225x105/9000x4200m with1000m guard; backtraces remain unwrapped through
1000s, explicit400/999s checks. No geometric re-entry, not compact-support
independence from the finite-torus covariance. Spectral variance error9.99e-15
and max covariance error2.62e-14 after1000 shifts; displacement -40m/8s.

Main gamma.6946257315928469 fixed from initial crop30%; main average24.072%,
final19.08%. Across11 seeds final29.7236% +/-3.9562pp approximate95%CI; initial
ROI variance1.01403+/-.09832, final.99985+/-.08678. No forced30% per slot.
Connected-component and material-frame temporal correlations recorded with
seed-level uncertainty; proof and empirical checks are not meteorological fit.
Six400dpiPNG/PDF pairs, E/F vector, complete1000-frameGIF and full croppedNPZ.
PDF/GIF visualQA checked. Final audit fixes GIF y orientation and moves tagged
packet y into the observation band with positive control; probe/tests repeated,
no ensemble/field rerun or parameter/criterion change. Original source/probe
snapshots and unchanged pre-run receipt retained in finalization provenance.

Old cloud/QKD/channel/SKR/finite-size/UAV/frozen/cache/manuscript untouched.
New source is cloud-only; no optical blockage/CLWC calibration or integration,
security functional/baseline/QKD threshold approval, training/final-test/heldout/
publication evaluation. Full repository suite NOT_RUN. Frozen hash discrepancy,
E2 INCONCLUSIVE,strictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED unchanged.


## EVID-0233 - Isolated Ibrahim Algorithm-1 dynamic cloud diagnostic

2026-11-11, user attachment 596f14b1 authorizes standalone cloud implementation,
example figures and focused tests, without QKD/mobility integration. Added
src/ibrahim_cloud.py, configs/ibrahim_cloud_demo.json,
scripts/visualize_ibrahim_cloud.py, tests/test_ibrahim_cloud.py and
docs/IBRAHIM_CLOUD_README.md. Results: results/ibrahim_cloud_demo_20261111/.
Read report_vi.md, run_report.json, validation.json and unit_tests.log.

CURRENTLY_VERIFIED_PASS: 10 focused tests; 24 sealed artifacts; 205 protected
tracked production/config/frozen inputs unchanged. Default 50x50/2km/40m,
u5, dt1s, vx=-5m/s, vy0, 1000s, seed20261111, p.002/P.05 illustrative only.
Fixed gamma .6308975316793873 from G0 70th percentile. Initial coverage30%,
time mean10.8842757243%, final7.6%; no per-slot recalibration. Noise-free pulse
centroid moves -40m in8s, fractional .125-cell weights verified. Five400dpi
PNG/PDF pairs, GIF and full-slot CSV/selected NPZ produced; PDFium renders
visually inspected. Final typography rerender used saved NPZ, no science rerun.

Paper line9 plus-index/pixel sign is explicitly distinguished from requested
SI physical pullback. Periodic bilinear interpolation, numerical diffusion,
Gaussian-kernel settings and fixed reference-minmax normalization are declared
choices, not paper-supplied numerical settings or physical CLWC calibration.
400s geometric wrap is not exact field recurrence. No existing cloud/QKD/
channel/SKR/finite-size/UAV/cache/frozen source edited; no security functional,
baseline/threshold approval, training/final-test/heldout/publication evaluation.
Full repository suite NOT_RUN; scoped unittest and saved-package verifier PASS.
UNVALIDATED_SECURITY_MODEL, NOT_READY_FOR_PUBLICATION_SCALE_RUNS, frozen
historical-hash discrepancy and ObjectiveC USER_STOPPED remain unchanged.


## EVID-0232 - Positive-only base10 SKR figure from saved data

2026-10-26, explicit user request: log10 Y and hide negative plotted values.
New isolated package results/skr_vs_zenith_log10_positive_20261026/ contains
skr_vs_zenith_log10_positive.pdf and600dpiPNG, report_vi.md, plot_validation.json,
export_validation.json and verification.json. Reuses only the sealed renderer's
saved-CSV validation/style functions. True base10 Y, range1e-5..1e-3; X0..60deg.
22 positive samples displayed (FixedMB6 at0..5deg, OptimizedMB16 at0..15deg).
161 negative samples hidden viaNaN display mask; all183 original rows and raw
CSV values remain unchanged. Uniform has no positive curve, explicitly labeled
in the legend. No zero clipping, new point, smoothing or crossing interpolation.
PDFium render visually inspected PASS; embedded Times/STIX fonts, vector PDF,
no raster image XObjects; 2103x1623 PNG at600dpi.16 new sealed artifacts and
10,274 historical files verify. No production/manuscript/frozen/cache or old
figure edit; no C,w/channel/MI/Holevo/SKR evaluation, sourcejob or sweep.
DIAGNOSTIC_ONLY and all E2/evidence/security/lifecycle/strictPhaseB gates remain.


## EVID-0231 - Winning-source spectral diagnostics and checkpoints; C,w INCONCLUSIVE

2026-10-26, user attachment 4645f53f. Package:
results/phaseE2_winning_source_spectral_validation_20261026/.
Read validation_report_vi.md, full_support_spectral_audit.md,
sector_spectrum_diagnostics.csv, spectral_lower_bound_certificate.json,
unresolved_spectrum_error_analysis.md and verification.json.
The original winning MB ensemble, VA binary64 identity, cached C,w and
INSUFFICIENT_EVIDENCE classification remain unchanged. Phase E was freshly
verified without rerunning its producer. No expensive target source job ran.

Saved Fock NF256/260 retains 231 modes; Gram180 retains 186. Correct sector
mapping is Gram s to Fock r=(-s) mod4. The 186 common eigenvalues agree within
2.6966330305187137e-27 relative. The other 25 Fock modes are unresolved, not
mathematically zero. C4 decomposition is complete; float64 basis checks pass.
No near degeneracy is observed within the reliable retained sector spectra.
Old Gram260 text rank messages do not supply eigenvalue/eigenvector checkpoints.

A new exact-rational/directed-Decimal Lagrange-Vandermonde argument proves
full-Gram sector lambda_min lower bounds 1e-302,1e-305,1e-308,1e-312 in Fock
sector order. A separate directed Poisson bound gives
||H-H_NF256||<=1.802212e-174. These certify scalar positivity/tail facts only.
They do NOT bound the missing contribution to w with inverse-square-root,
eigenvector, rounding and operator-truncation errors. C,w convergence remains
INCONCLUSIVE; no certified C,w/Z/SKR interval or source evidence upgrade.

Isolated checkpoint_wrapper.py stores validated per-sector Gram matrices,
spectra/eigenvectors, residuals, reconstruction/orthogonality, rank/conditioning,
source/code/precision identities, CPU/wall and dependent C,w contributions.
14 current focused tests PASS, including interruption, atomic replacement,
compatible resume, identity/corruption rejection and small-method equivalence.
The development run is retained separately. Across both batches 20 small-source
moment checks use M<=16; target C,w calculations and target AP jobs remain zero.
No new channel/MI/Holevo/SKR or zenith/mobility evaluation.

Prepared, NOT authorized/executed: independent 400/500-digit four-sector runs,
3600s total/600s stage cap, sampled 1024MiB actual-worker working set, one thread.
controlled_run_plan.json and controlled_run_authorization_plan.md bind the exact
command, source, implementation, checkpoints, criteria and stop conditions.
Future output is separately named; no authorization receipt exists. Numerical
sector completion cannot automatically certify C,w or upgrade evidence.

verification.json: CURRENTLY_VERIFIED_PASS for 106 sealed preparation artifacts
and 10,166 protected historical files. Existing production, manuscript, frozen
specifications, caches and Phase E artifacts are intact. Strict Phase B false,
UNVALIDATED_SECURITY_MODEL, NOT_READY_FOR_PUBLICATION_SCALE_RUNS and Objective C
USER_STOPPED remain. No training/test/held-out/publication, baseline/default/
threshold promotion, external edit, commit or push. Deliver and STOP.

## EVID-0230 - Independent Fock/Gram source comparison; full support INCONCLUSIVE

2026-10-26 user929b2f88 authorizes bounded independent selected-source checks.
Package:results/phaseE_Cw_fock_gram_repo_comparison_20261026/. Read README.md,
validation_report_vi.md,Cw_comparison.csv,convergence_diagnostics.csv,
mathematical_derivation.md,repository_Cw_audit.md,Cw_numerical_stability.md,
Z_SKR_sensitivity.csv,job_receipts.json andverification.json.
Two exact authenticated MB ensembles: Winner nu_raw.3/VA1.358333319784304 and
Fixed nu_raw.25/VA1.6249995399703647. No source definition/ordering/normalization
change. Independent A builds Fock states/tau/a; B builds full coherent-overlap
Gram/annihilation entries. Each independently uses exact C4 reduction for AP;
no repository moment evaluator is imported/called by A/B. Same canonical C,w.
Publisher Sayat2024 Eq20-22 verified in local12page PDF,page3247; Denys MP/w
and canonicalv43 cross-referenced. No endpoint/security-equation change follows.

66scheduled jobs:63complete,3limited;183numeric rows+3timeout markers. Six
small Uniform/MB4/16/64 labels agree with full small-source rank; MB4 aliases
Uniform4. Additional11focused repeatability/permutation/phase/norm/import checks
PASS. All4best-tested scalar C,w pairs round to original cached binary64 values.
Winner A:NF256/dps260/rank231;B:dps180/rank186. Both recorded C1.0679110503286458875
andw5.7003031835792022675e-10. FixedA:NF128/dps140/rank128;B:dps180/rank186,
C1.2135302410613147934,w2.8564932768911208344e-10 (small higher-digit A/Bdelta).
No full256 support certificate:keep INSUFFICIENT_EVIDENCE. Float cutoff1e-10
vs1e-16 materially changes winner w; residual reduces cancellation but not
support/conditioning error. Active repository is full-support C4Gram,not legacy
thresholdedFock; broad workerabs1e-7 criterion alone cannot certify tiny-wrelative
accuracy. Current complex128 Rgate rejects both selected ensembles;only sectors/
eigensystems checked,no production source/fallback calculation.

Worker cap1200s total/180s each; observed upper1200.122s polling. Gram260two
jobs time out;Fixed Fock256 hasremaining9.17s and timesout. Rawpartial sector
logs retained,no invented finalmoments. InitialvenvlauncherRSS incorrectly sampled
45jobs;stopped,diagnosed,preserved,then actualbase interpreterPID monitored.
One interrupted Fock attempt resumedonce;no timed-outGram retry orUniform job.
Actual monitored peak146.94MiB vs1024MiB cap. Limit andmonitor caveats explicit.

One savedprimary context zenith.213231827275deg;Eq14only at80/110digits,
Zalternative delta~-7.99985e-17. SameMI/betaMI reused. Independent full-support
gate unresolved:0alternativeHolevo/SKR calls,fieldsblank/NOT_RUN;storedpositive
K.0007959663284000662 read unchanged. No newchannelintegration or sweep.
9975historicalfiles unchanged,0catalogentries modified/reclassified. Newindependent
moment diagnostics onlyinnewnamespace. StrictPhaseBfalse,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED remain. No production/
frozen/manuscript/cacheedit,training/test/heldout/publication,commit/push.
Safestnextstep:checkpointed separatelybudgeted full-support precision study for
onewinner;no automatic escalation above260digits orfullcatalog restart. Deliver STOP.


## EVID-0229 - Phase D cloud mathematics, indexing robustness and paired statistics COMPLETE

2026-10-26 user attachment e8b1b3eb. New requested namespace:
results/phaseD_cloud_validation_robustness_20261025/. Read phaseD_validation_report_vi.md,
README.md, preseal_verification.json, final verification.json and artifact manifest.
912 Phase C summary rows reproduced exactly from11400 mission records; original
geometry/physical/mission data not rerun. Conditional Gamma vs marginal Gamma+I/3,
Uniform means, independent slots, threshold antiderivative80digits, mixture binary
correlation and temporal lags1/2/5/10 validated from100 archived missions.
Max covariance entry errors3.4073/3.5825 clusterSE (<6 diagnostic gate). G lag1
pointwiseCI slightly excludes0; all16 Bonferroni temporal CIs include0; retained.
Paired t and10000 mission-bootstrap: p.4 mean-rate gain.0499% unresolved from0;
U gain.85679% and distance reduction49.1751% supported in sample. Atp.8 U+13.5131%,
K+13.4500%, unavailability-68.9796%, distance+12.0013%; paired CIs exclude0.

5index assignments at3p*100missions: row900 algorithm records reused;1200new
mapping/mission/p configurations,3600algorithm calls; no new independent cloud
draws. Same label-field arrays permuted onto unchanged physical K/grid. DP U
gain vsGreedy atp.8: Row13.51%,Snake13.60%,RandomA5.59%,RandomB7.00%. Indexing
limits gain magnitude. Row/Column DP andStationary exact transpose invariance;
300Greedy-only equivariant-tie checks isolate physical-index tie effects.
4unitmethods+3restricted-graph brute-force cases+7600savedDP inequalities+2400new
indexing inequalities pass;3600stored newpaths/rewards/speed/objectives verified.

Winnerb083ac84 source identity/PMF/VA2nbar/nurepo42.5nuraw settings pass; bounded
2722artifact scan and202matches recover no winning per-precision receipt. Payload
writer discards detailed rows. Keep INSUFFICIENT_EVIDENCE. Primary guard correctly
rejects168 artificial C,w attempts;14stored calls pass, probe preserved. Separate
unchanged Eq14/Eq13 component helper with cachedMI/channel:182successful cases,
13scenarios*14contexts, allpositive/rank1 against fixed211competitors. These are
arbitrary stress inputs, not new C,w or certified error bounds. Total196successful
downstreamrate calls inclprobe;0new channel integrations/C,w/source jobs.

SixnewPNG600dpi/vectorPDFs rendered/visually checked,fonts embedded/no raster
XObjects/no clipping. Four isolated IEEE subsections andcaptions,not applied.
TeX structure checks pass;IEEEtran compilation NOT_RUN,noengine. Canonical PDF
sameSHA has4pages inclreferences; correct older3page prose onlyinnewreport.
9886historicalfiles intact. Production/frozen/manuscript/cache/sourceclasses and
Eq14/MI/Holevo untouched. StrictPhaseB false,UNVALIDATED_SECURITY_MODEL and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain. No training/test/heldout/publication,
ObjectiveC resume,source recovery execution,commit/push or lifecycle promotion.
Deliver completed diagnostic package and STOP.


## EVID-0228 - New-cloud centered-primary mobility comparison executed

2026-10-25 user c6df5d65 plus explicit option3 geometry approval. Package:
results/phaseC_new_cloud_dp_greedy_stationary_20261025/. Read validation_report_vi.md,
scientific_validation.json,cloud_validation.json,execution_overview.json,
summary_comparison.csv,primary_secondary_model_comparison.csv,relative_improvements.csv,
figure_index.md and final verification.json. New conditional Gaussian covariance
9*.9^indexlag,mu iidUniform(-1,1) everycell/slot;no temporalAR in primary generator.
Zero threshold is an explicit convention,calibratedp.1..8 separate extension.
ConditionalGamma/marginalGamma+I/3 tested separately;512mission audit and4unit
methods PASS. Binary/G correlations measured separately;rowmajor anisotropy noted.
No numeric threshold falsely attributed to inaccessible ref13 or local FSO letter.

Centered HAP(500,500)m primary100positivepositions,Kstar.0007862304..0007959663.
Historical HAP(11419.65511459133,450)m secondaryallrawnegative,Kstar0. Same old
v43 Eq14/MI/Holevo/noise/normalization/retained moments;212historical C,w reused,
0newsource jobs/interpolation/evidenceupgrades.74nonintegercontexts/15688SKR pairs.
100paired missionIDs/case,30slots*20s,100positions,vmax15m/s,Dref1000m,
lambda_ref9.468026677248516e-6 and10historical numeric penalties. Freeinitial,
no terminal cost,Euclidean300m incldiagonals/stay. Same C/S perpolicy/mission;
old/new whiteinnovations coupled and sameclouds acrossgeometry.3800caseviews,
3600actualtriplets/10800algorithmcalls;200zero/p.5aliasviews reused.19cases pergeom.
7600DP inequalities/342000trajectory rows checked;0failures. Actualmission replay
exact,3additional verification calls.5700secondarynumeric records and original
archive arrays unchanged when adding primary;producer stages preserved.

Primaryp.4 U:Stationary.000629400835,Greedy.000781406458,DP.000788101470;
DP U+.85679% vsGreedy and+25.21456% vsStationary;distance687.565 vs1352.812m.
Atp.8 DP unavailability5.0667% vsGreedy16.3333%,U+13.5131%,butdistance+12.0013%.
Zero modeDP U.000783980287 vsGreedy.000770347188 vsStationary.000558056065.
Allsecondarypolicies U/rate/distance0,availability0. OfflineDP/Stationary are not
online forecasters. Old/new comparison changes both spatial and temporal laws;
no isolatedAR causality or individuallybestmetric guarantee. SD/missionStudent-t
CIs andpaired deltas saved;zero denominators useabsolute differences.0/100outage
missions doesnotcertifyzero risk;one-sided95upper any-outage probability2.9513%.

9645historicalfiles unchanged.8PNG600dpi/vectorPDF pairs opened/visually checked,
fonts embedded/native curves-text-heatmaps/no rasterXObjects or clipped text.
IsolatedLaTeX replacement/addfilepatch only;canonical3pagePDF has noeditablecloud
subsection. Productioncloudhelper remains frozen-hash-bound and used only inOLD
control;new_cloud_model.py is the primary generator in this namespace. Allwinners
remain INSUFFICIENT_EVIDENCE;strictPhaseB BLOCKED,UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED unchanged. No source
job,production/frozen/cache/manuscript edit,training/test/heldout/publication,
baseline/default/threshold approval,commit/push. Deliver and STOP.

## EVID-0227 - IEEE SKR-versus-zenith figure formatting from sealed CSVs only

2026-10-25 user attachment c2d16c60. New package:
results/skr_vs_zenith_eq14_v43_phaseB_publication_figures/.
Three requested PNG600dpi/vectorPDF pairs complete:skr_vs_zenith_publication,
skr_vs_zenith_zoom,skr_vs_zenith_two_panel. Read figure_validation_report_vi.md,
figure_data_validation.json,export_validation.json,figure_captions.tex and
plot_skr_vs_zenith.py. Styling only;all data remain DIAGNOSTIC_ONLY.
Actual183 selected CSV rows match pure historical select function ranking over
12932 saved candidates at61angles. Source/VA/nu/C/w/K binary64 identities match.
Existing select function extracted via AST without importing historical runner;
only dict/max/sorted/len builtins called. Renderer imports standard library,
NumPy,Matplotlib only. Zero channel/MI/Holevo/SKR/C,w evaluations;no sources added.
Full figure retains183 raw samples,including161 negative selected values;
zoom uses19 saved samples per MB scheme(0..18deg),Uniform explicitly omitted.
No clipping,smoothing,interpolated values or artificial points. Expected reported
maxima/sign ranges/crossing brackets matched as checks,not plotted substitutes.
Uniform best-.030747146463279806 at60deg;FixedMB best6.522377066492391e-5 at0deg,
positive0..5;bracket[5,6]. OptimizedMB best.0007960878080861267 at0deg,positive
0..15;bracket[15,16]. No continuous threshold/global optimum/security claim.

Times New Roman/STIX embedded(Type0),axis9.5pt,ticks8.5pt,legend8pt,line1.65pt.
Single-column3.5in anddouble-column7.16in layouts,no decorative title or large
watermark. DIAGNOSTIC_ONLY retained in PDF/PNG metadata,English captions/report.
PDFs opened with pypdf,pdfplumber,rendered via bundled pypdfium2(Poppler absent)
and visually inspected. Native vector paths/text present,no raster image
XObjects,no characters outside page,no visible label/legend overlap/clipping.
PNG sizes2103x1623(single)and4299x1773(two-panel),nominal600dpi. Initial rotated
PDFplumber text-order check replaced by pypdf content plus character-box checks;
no data/figure correction caused by that extraction issue. QA history recorded.
9621 protected historical files unchanged. User/worktree changes preserved.
Only new figure namespace/plan and current project ledgers changed. No historical
figure/cache/PDF/manuscript/frozen/source-production edit or lifecycle promotion.
All positive rates remain INSUFFICIENT_EVIDENCE;missing exactUniform unchanged.
Strict Phase B BLOCKED,UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS
and ObjectiveC USER_STOPPED remain. No LaTeX/manuscript compilation,training,
test/heldout/publication evaluation,commit/push. Deliver figures and STOP.

## EVID-0226 - Historical-exact 61-angle diagnostic complete; strict gate unchanged

2026-10-24 explicit user task authorizes extending the completed nine-angle
historical-source diagnostic to the original 61-angle grid, without C,w jobs.
New isolated package: results/skr_vs_zenith_eq14_v43_phaseB_61angle_diagnostic_20261024/.
Read protocol.json, diagnostic_summary.json, diagnostic_skr_61_angles.csv,
best_scheme_by_angle.csv, validation_report_vi.md, numerical_validation.md,
artifact_integrity_report.md, preseal_verification.json and final verification.json.
Original /angles_deg in results/skr_vs_zenith_eq14_v43_20261023/protocol.json
is 0..60 inclusive by 1 degree; all nine prior angles are members. Same fixed
212-source pool (33 Uniform,179 MB) at every angle, exact identities and original
VA[.05,10]/nu_raw[0,.4] domain. 12932 unique candidate pairs:1908 historical
values/9 contexts reused unchanged;11024 new rate evaluations/52 new contexts.
All12932 numerical PASS,47 positive/12885 negative/0zero; no failed row omitted.
Raw K preserved; separate K_operational=max(0,K_raw). No C,w calculation,
interpolation, source-generation attempt, new source payload or duplicate pair.

Canonical diagnostic Eq14/Eq13 function objects and homodyne MI reused unchanged;
VA=2*nbar,nu_repo=42.5*nu_raw,[0,1] moments/atom/truncation diagnostic, common
physical/noise assumptions and frozen experiment binding preserved. Three focused
checks PASS before execution;235 independent selected checks PASS(35 reused,
200new), adaptive MI maxdiff1.366962099069724e-15, covariance maxdiff6.217248937900877e-15.
All selected winners and sampled crossing/switch points checked, including
strict-source subset. All1908 old numerical fields preserved, arithmetic residual0.
Initial preparation current-only run.py hash assertion failed before evaluations;
producer snapshot was then checked as in baseline verifier. Difference is only
stdout JSON cleaning, not mathematical code. preparation_history.json records it.

Best sampled raw K:Uniform -.030747146463279806 at60deg(VA.06);FixedMB
.00006522377066492391 at0deg;OptimizedMB .0007960878080861267 at0deg.
Fixed positive sampled0..5deg,nonpositive starts6;crossing bracket[5,6]deg.
OptimizedMB positive sampled0..15deg,nonpositive starts16;bracket[15,16]deg.
Uniform has no positive sampled available-catalog rate. These are sampled sign
brackets, not continuous-angle limits. OptimizedMB selected VA/nu:
0..47:1.358333319784304/.30;48..55:1.116666359980243/.25;
56..59:.9388888798562025/.30;60:.7416615151490328/.20.
Fixed source remains VAhex0x1.9ffff84830112p+0,nu.25,original ensemble hash.
Missing Uniform at that exact VA/nu0 remains explicit; no global Uniform claim.

212 source classes retained:21exact/1alternative/190insufficient. All47 positive
candidate rows and every Fixed/OptimizedMB selection rely on INSUFFICIENT_EVIDENCE.
Strict-source subset has no positive selection. No evidence promotion from SKR.
Strict Phase B remains BLOCKED by73 pilot convergence-evidence gaps and missing
exact-VA Uniform payload/receipt. Diagnostic scope only, not strict pilot completion.
9456 protected historical files unchanged,238 old source payload files unchanged.
Four requested PNGs350dpi and vectorPDFs rendered from checked CSV, inspected.
Production/manuscript/frozen/cache bytes untouched; all pre-existing edits kept.
No training/test/heldout/publication, baseline/default/threshold approval, source
job, ObjectiveC restart or commit/push. UNVALIDATED_SECURITY_MODEL and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain. Deliver diagnostic and STOP.

## EVID-0225 - Historical exact-source reuse diagnostic completed at nine angles

2026-10-24 user3aadec7f explicitly permits compatible historical insufficient-
evidence payloads for labeled diagnostics while preserving strict source classes.
New package:results/skr_vs_zenith_eq14_v43_phaseB_exact_reuse_20261024/.
Read validation_report_vi.md,exact_source_inventory.csv,pilot_source_coverage.csv,
nine_angle_coverage.csv,historical_source_reuse_report.md,missing_uniform_source.md,
diagnostic_results.csv,artifact_integrity_report.md and diagnostic_summary.json.
238 historical exact payloads verified;235 distinct canonical sources(38Uniform,
197MB),3 proven duplicate aliases.245 catalog/source tables and59439 bound rows
cross-check without conflict. Canonicalization is preserved LF-only code alias
policy;VA/nu hex,source arrays/hash and C,w values unchanged. No source job.

Pilot81 coverage:80 available(33Uniform/47MB),7 with prior adequate evidence,
73 compatible but INSUFFICIENT_EVIDENCE,one Uniform missing at exactVAhex
0x1.9ffff84830112p+0/nu0. Existing taxonomy6exact/1alternative/74insufficient/0invalid
unchanged. Do not substitute roundedVA1.625 or FixedMB C,w.
720 pilot candidate results retained. To reuse all available historical sources
inside approvedVA[.05,10]/nu[0,.4],a separately bound catalog diagnostic adds132
sources(1188unique pairs),total212sources(33Uniform/179MB) at9 common angles.
23 outside-domain inventory sources excluded explicitly. nine_angle_coverage.csv
has236 rows including missing Uniform; pilot_nine_angle_coverage.csv retains81.
All1908 unique candidate records numerical PASS;12 positive/1896 negative raw K,
no clipping. All12 positive rows use source evidence INSUFFICIENT_EVIDENCE.
Full catalog views split198 strict-source-evidence rows(22sources) and1710
incomplete-evidence rows(190sources). Strict source subset still has no positive K.
FixedMB remains insufficient. No strict gate/evidence category upgraded.

Finite-catalog MB best sampled0deg K=.0007960878080861267,VA1.358333319784304,
nu_raw.30;positive sampled0/5/10/15deg. FixedMB positive0/5deg,Uniform none.
HISTORICAL_EXACT_RESTRICTED_CATALOG_DIAGNOSTIC labels bind every result;
not original full81 optimum,continuous threshold or security/operational claim.
Canonical directEq14/Eq13 function objects reused,discretehomodyneMI/RR/beta.95,
[0,1] moments/deficit andVA2*nbar unchanged. No full-Z/search/interpolation.
5 focused reuse and2 postprocessing checks PASS;36 independent MI/covariance
checks PASS(27 reused,9 new). Initial import-path,NumPy JSON and saved CSV numeric
ranking errors are preserved;formulas/tolerances unchanged.1188 additional rate
attempts were repeated once after unsaved postprocessing failure;720 pilot
rates reused unchanged. Execution history records3096 candidate attempts plus
4 regression calls,1908 unique records,zero source C,w computations.

9388 historical files verified unchanged;final manifest/verification cover package,
source invariance and saved-record arithmetic. Frozen spec/current experiment
binding intact. Strict Phase B remainsfalse due73 pilot evidence gaps and one
missing Uniform payload/receipt. No strict pilot,61sweep,source generation,
production/frozen/manuscript/cache changes,training/test/heldout/publication or
baseline/threshold promotion. Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
ObjectiveC USER_STOPPED. Diagnostic complete;deliver and STOP.

## EVID-0224 - Phase B unblocking forensics complete; no source upgrades

2026-10-24 explicit user task e53c2464. New isolated package:
results/skr_vs_zenith_eq14_v43_phaseB_unblocking_20261024/.
Read validation_report_vi.md,pilot_source_evidence.csv,uniform_timeout_diagnosis.md,
uniform_recovery_plan.md,readiness_summary.json,artifact_integrity_report.md.
Expanded saved-evidence recovery scanned2826 reachable Git text blobs(829979370
bytes),7ZIP archives and133 relevant tool-output records in3 execution files.
Two immutable Git artifacts corroborate already accepted Uniform VA2 full-ladder
proof; no new source upgraded. Four exact-array metadata matches lack precision
rows. Existing strict receipt/alternative checkers reused unchanged.
81-source inventory:6 VERIFIED_EXACT,1 VERIFIED_BY_ALTERNATIVE_EVIDENCE,
74 INSUFFICIENT_EVIDENCE,0 INVALID.80 payload identities/C,w preserved;73 existing
sources(26Uniform/47MB,including FixedMB) still lack convergence evidence,plus
one missing Uniform. CSV includes nu_repo=42.5*nu_raw,exact identities,cache key,
artifact/log/diagnostic references and unresolved requirements. Original job IDs
not recorded are marked missing,not inferred from a copied cache namespace.

Uniform timeout confirmed in child diagonal_solve_worker after3600s; no payload
or row checkpoint. Newly recovered9 process snapshots show samePID33676 and
userCPU535.4375->2380.421875s. This proves CPU activity,not precision/convergence.
Exact internal bottleneck,memory pressure and last precision remain UNKNOWN.
Static worker inspection finds no progress/checkpoint output before all rows,
12 planned eigensystems across3precisions,many matrix operations. Diagonal solve
optimization was already active. No source-worker restart found. Lightweight
float64 gate reproduces fallback need; no rank/C,w inferred from rounding modes.
5 new forensic tests CURRENTLY_VERIFIED_PASS. Initial CPU-line parser assertion
failed on absent trailing whitespace; corrected and retained in execution history.
Two float64 gate checks and one synthetic3x3 MP identity check; zero expensive
C,w/source jobs,pilot or61sweep. No recovered profile is assigned to this job.

9346 protected files verified unchanged; previous49-artifact readiness package
read-only verifier also passes. Current/historical frozen and versioned experiment
hashes preserved. Final manifest/verification record package and protection checks.
PHASE_B_STRICT_READY=false;2 blocker families:73 existing evidence gaps and one
missing Uniform payload/receipt. Future recovery plan recommends tested row
checkpoint/profiling wrapper before any separately authorized bounded attempt;
wrapper is proposed,not implemented or executed. Production/manuscript/source
caches/formulas/security/lifecycle unchanged. Deliver and STOP.

## EVID-0223 - Phase B readiness assessed; source dependencies remain BLOCKED

2026-10-24. Explicit readiness-only task completed in
results/skr_vs_zenith_eq14_v43_phaseB_readiness_20261024/.
Read validation_report_vi.md, readiness.json, pilot_source_verification.csv,
source_verification_evidence.json, remaining_source_gaps.csv and source_job_outcome.json.
All81 proposed pilot sources classified:6 VERIFIED_EXACT,1
VERIFIED_BY_ALTERNATIVE_EVIDENCE,74 INSUFFICIENT_EVIDENCE,0 INVALID.
Read-only recovery inspected1956 historical identity records and138 precision
candidates. Uniform VA2 alternative evidence binds exact PMF/amplitude digests
and full1050/1250/1450 support256 ladders; C,w residual tolerance is the existing
1e-7+1e-6*abs(reference). Limitations and supporting records are saved explicitly.
No C,w recomputation in provenance audit; missing receipts never imply bad C,w.
73 existing sources remain evidence-insufficient (26Uniform/47MB,including Fixed
MB); guarded producer/cache labels alone do not restore missing precision rows.

The single authorized Uniform VA1.6249995399703647/nu0 job preserves VA hex
0x1.9ffff84830112p+0 and exact ensemble42166462...ffd00d7. Python/diagonal
producer with1050/1250/1450 ladder timed out after3600.0956285999855 seconds:
BLOCKED_BY_ENVIRONMENT,no payload/C,w/receipt. No retry or GMP policy bypass.
source_job_cleanup.json confirms no remaining worker. This missing source is
the74th insufficient entry, not INVALID.

Frozen historical hash561fecc...a2a7b1 recovered byte-exact from Git commit
169791dc624df790914de109233d8a6824551374. Current df83ea63...c15 matches HEAD
after four committed content changes; AGENTS retained the old snapshot hash.
Full Git history/diff and specification_comparison.csv trace formula, physical,
precision, correlation and source differences. Separate experiment_spec_v1.json
SHA2564868392f68af9be5b52b684dac1a23d4242e4cf44a871d4e66944349aa874d21
binds this explicitly approved experiment; historical/current checks stay active.

Isolated gated nine-angle runner prepared with exact81-source identity checks,
shared channel/noise, direct Eq14/Eq13 and discrete homodyne MI.10 readiness
tests CURRENTLY_VERIFIED_PASS; source-job receipt test NOT_RUN because no payload.
Final focused run has2 passes/1 dependency skip,no failures/errors. Phase A9
sealed checks reused by hash, not rerun. Raw negative K preserved in mock tests;
zero operational channel/SKR candidate evaluations,pilot NOT_RUN,full61 NOT_RUN.
readiness.json: BLOCKED,phase_B_ready=false. Minimum dependencies are the73
existing convergence evidence gaps and one exact Uniform payload/receipt.

9295 protected historical files verified unchanged against startup_manifest.json.
artifact_manifest.json and verification.json record final package/protection checks.
Production scientific/security code,manuscript,frozen spec,historical caches,
training/test access,baseline and threshold approvals unchanged. Preserve
UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,ObjectiveC USER_STOPPED.

## EVID-0222 - Approved Phase A conventions validated; pilot evidence remains incomplete

2026-10-24. User explicitly accepts [0,1] truncation for the selected baseline,
with deficit recorded and no renormalization, and fixes VA=Vmod=2*nbar,
X_A=2Re(alpha). Append-only revision: results/skr_vs_zenith_eq14_v43_20261024/.
Read validation_report_vi.md, protocol.json, gate.json, receipt_investigation.json,
receipt_root_cause.json and pilot_evidence_gaps.csv. Previous Phase A is preserved.

9 focused tests CURRENTLY_VERIFIED_PASS: eight initial passes and one focused
retry after correcting an exact binary64 export assertion differing by one ULP.
Initial failed assertion is preserved in attempt_01; unchanged test AST checked.
No scientific tolerance/formula changed. Exact Eq14/Eq13 function objects reused.
All212 source ensembles/payloads/settings/implementation identities rechecked;
33Uniform/179MB satisfy the approved VA/Vmod/quadrature convention.
Fresh channel checks only0/60deg pass closed/direct and80/110digit checks.
Deficits1.056995513649377e-10/2.5885985333934575e-12 are diagnostics, not blockers.
No claim that the truncated law is mathematically normalized. Two existing,
receipt-verified Uniform/MB end-to-end fixtures at0deg pass MI/spectrum checks;
both signed negative K values are retained, with no search or optimum claim.

Expanded receipt search:93 files in15 source roots;16 additional source_result
receipts recovered, total21/212.191 not located; pilot has6/80 receipts,74 gaps
(27Uniform/47MB), including Fixed MB. Missing evidence is NOT incorrect C,w.
Producer inspection shows fallback_rows discarded by historical cache writer;
its FULL_SUPPORT_CONVERGED guard is not a per-ensemble saved receipt. Four legacy
artifacts match recorded CRLF hashes/C,w but also lack full ladders.

gate.json: phase_A_model_conventions_ready=true;phase_B_ready=false.
Remaining:74 pilot receipts, one Uniform at exact fixed-MB VA hex
0x1.9ffff84830112p+0, frozen-spec hash discrepancy, and pilot orchestration.
No gate waiver or C,w recomputation. B-F guards return2 without writes.
Read-only verifier checks30 revision artifacts and9263 protected historical
files unchanged. Production/frozen/PDF/old source caches unchanged; zero source
jobs or operational pilot/sweep candidates. No training/test/heldout/publication,
baseline/threshold approval, ObjectiveC restart, commit or push.
Keep UNVALIDATED_SECURITY_MODEL and NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## EVID-0221 - Direct Eq14 Phase A implemented; mathematical gate remains BLOCKED

2026-10-23. User requests implementation of the accepted three-scheme zenith
plan, explicitly starting with Phase A and stopping at unresolved mathematical
dependencies. Isolated package: results/skr_vs_zenith_eq14_v43_20261023/.
Canonical PDF remains f970cd6d...fc27b. protocol.json fixes the receiver30
35urad/1.561urad/0.10m baseline, xi_ch=.0186, xi_det=.005, no eta_det,
homodyne/RR, correlation_policy=manuscript_eq14_direct. No peak30 constraint
is introduced into the user-selected VA[.05,10],nu_raw[0,.40] domain.

model.py implements the exact Eq14 scalar and printed Eq13 homodyne components;
no full-Z search, endpoint choice, cap branch, projection or eigenvalue repair.
Operational evaluate() fails closed on channel-law/VA mapping/source-evidence
gates. Synthetic component/gate tests:13 CURRENTLY_VERIFIED_PASS (unit_tests.json).
These are not physical HAP-UAV SKR evaluations or a security certification.

Fresh angle0 preflight: M0=.9999999998943004; stable positive eta>1 tail
1.056995513649377e-10. Closed/direct moments and precision80/110 checks pass;
the probability law remains BLOCKED_PDF_SUPPORT_NORMALIZATION independently
of numerical tolerance. No further angle or operational candidate was evaluated.
VA=2*nbar versus printed Vmod=nbar/2 remains unresolved; no formula correction.

All212 sources(33Uniform/179MB) pass reconstructed p,alpha,ensemble hash,
payload/source-code/settings and C,w identity checks. Only5 have located,
payload-bound precision-ladder receipts in the inspected source directories;
207 marked NOT_LOCATED_PAYLOAD_BOUND_RECEIPT, not claimed nonexistent globally.
source_catalog_coverage.csv includes the missing Uniform at the fixed MB VA;
no new source was generated. Pilot existing80/proposed81; full proposed213.

gate.json: phase_B_ready=false; operational_candidate_evaluations=0;source_jobs=0.
skr_vs_zenith.csv contains183 BLOCKED rows, with blank Z/MI/Holevo/K, not zeros.
Only angle0 has diagnostic unnormalized moments; this is not a completed sweep.
CLI B-F guards return2 without file mutations. No source_job.py/plot.py is built
before the corresponding dependencies pass. Read-only run.py --verify-only
checks23 sealed artifacts and9238 protected historical files unchanged.

Report: validation_report_vi.md; protocol/source/equation/parameter tables,
execution_history.json and artifact_manifest.json retain traceability.
Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
frozen hash df83ea63...c15 versus561f...,ObjectiveC USER_STOPPED.
No manuscript/production/frozen/old C,w/history changes, optimization, AP,
training/test/heldout/publication evaluation, baseline/threshold approval,
commit or push. Phase A dependency report complete; B-F NOT_RUN.

## EVID-0220 - User confirms canonical PDF identity; prior audit remains unchanged

2026-10-23 user clarification: "đúng cái đấy rồi" explicitly confirms that
Downloads/2026__Binh_s_work (43).pdf is the v43(2) document intended in user544a73ad.
Fresh SHA256 matches audited copy:
f970cd6d810874c8d16fb2ba18aebbe322c27f4fa045387345422201d36fc27b.
Reference identity is USER_CONFIRMED_AVAILABLE_REFERENCE; canonical source
binding CONFIRMED_BY_USER. This resolves EVID-0219's missing-reference blocker;
it is not a claim of byte comparison between two separate PDFs.

Current registry: docs/MANUSCRIPT43_CANONICAL_REFERENCE.md.
Append-only addendum results/manuscript43_canonical_model_comparison_20261023/
reference_binding_user_confirmed/ has binding.json,user_confirmation.txt,
report_vi.md, four bound CSV metadata views,preledger_verification.json and
read-only verify.py. Verification CURRENTLY_VERIFIED_PASS:9164 protected old
files and51 sealed prior audit artifacts unchanged;9 comparison rows keep
all numeric values/statuses. No evaluator/AP/optimization rerun.
Historical report/manifest/seal remain exact snapshots before confirmation;
use addendum verifier for current state after ledger changes.

Eq10 critical normalization remains BLOCKED (.9013297245653482 retained mass).
B=C bounded positiveK belongs to DIFFERENT law. Corrections PROPOSAL_NOT_ADOPTED;
no canonical production evaluator or secure-SKR approval. Production,security
functional,frozen specs,exact C,w and old results unchanged. Keep frozen-hash
conflict,UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
ObjectiveC USER_STOPPED. No further PDF request; no automatic optimization,
training/test/heldout/publication,baseline/default/threshold,commit/push.

## EVID-0219 - Fixed manuscript channel audit passes; v43(2) binding BLOCKED

2026-10-23 user544a73ad authorizes mathematical comparison only, no optimization
or production edits. New isolated results/manuscript43_canonical_model_comparison_20261023/
contains report_vi.md, three_model_comparison.csv,54-parameter provenance,
22-row equation comparison,35-component classification with function/line/hash,
separate mathematical differences and correction_proposal_v1 PROPOSAL_NOT_ADOPTED.
preledger_verification.json SHA256
a0a6059ec4fbd0ac2763bcc58ccb71232268f7fe53fcd5739bddad18109deb55
records CURRENTLY_VERIFIED_PASS for saved fixed diagnostics only.
9164 pre-existing protected files and actual source cache unchanged.

Requested 2026__Binh_s_work (43)(2).pdf is NOT LOCATED; user path clarification
pending. Available (43).pdf SHA256
f970cd6d810874c8d16fb2ba18aebbe322c27f4fa045387345422201d36fc27b
is explicitly not assumed identical. All equation labels/findings provisional
against available43 plus formulas explicitly supplied by user. Canonical
binding/evaluator adoption BLOCKED, not a completion of v43(2) standardization.

Three labels represent TWO laws: B historical random-width and C Uniform
bounded invoke same module/function object, function-source SHA256
08cf06f0607607f631c067803e2747b53a0cc9896c21c0700b7c84c1959207d6.
AtDr.30m,zenith0,L19km,fullDiv10urad,jitter.5urad,positionSD.03m,
Uniform VA3, beta.95, xi_ch.0186/xi_det.005, real1D homodyne/RR, no eta_det:
A raw Eq10 retained mass=.9013297245653482,tail=.09867027543465177,
rates BLOCKED. B=C mass1,T=.7782215745755737,N=.023658546444018845,
I=.8378901900472914,chi=.6881131202506823,K=.10788256029424448.
Do not attribute positive result to Eq10 or normalization alone.
Conditional-active moment control remains different from random width.

3 fixed scenarios/9 rows,84 selected check records; no optimization/new AP.
Closed/direct moments,GH64/128,adaptiveMI,16/256 and X/P/scaling,
physical Gamma/homodyne spectrum,Z33/129,entropy80/110 checked.
Old pooled MI quadrature precision failure retained. Prospective addendum
uses equivalent radial variable, unrenormalized tail<=exp(-40), two levels;
MI=.8381949725693328,deltaI=.00030478252204146905,
deltaK=.0002895433959393956 at held-fixed chi; convergence delta1.06e-13.
This mixture comparison is diagnostic only,not new security approval.

Confirmed available43 issues: printed Vmod=nbar/2 versus vacuum1/VA=2nbar;
complex-alpha real-y likelihood not normalized; gamma/nu and centering;
Eq10 rho!=0 differs from exact Rice product by analytic q-moment ratio.
Production optical nu uses wL rather than printed weff; finite-aperture
scintillation mapping differs from raw Rytov. Production heterodyne spectrum/
MI, active-resampling law and historical v37/noise modes stay separate.
Tiny-tail subtraction floors are not physical-tail relative precision.

No scientific production/security functional/frozen config/cache or historical
result changes; proposed corrections not adopted. Preserve frozen-hash
discrepancy,UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
ObjectiveC USER_STOPPED. No training/test/heldout/publication,default/baseline/
threshold approval,commit/push. Only next dependency: obtain/bind exact PDF
and review version differences; do not launch optimization automatically.

## EVID-0218 - Uniform v43 staged search; primary no positive, bounded law separate

2026-10-23 user9f6181d7. Completed isolated results/
uniform_positive_skr_manuscript43_20261023/ with report_vi.md, candidate_comparison.csv,
StageA/B/C, explicit channel/source exclusion catalogs, same-law three-scheme tables,
matched aperture/parameter/law comparisons and three vectorPDF/350dpiPNG pairs.
Prospective protocol and outcome-adaptive completion plan are hash-bound.
Verification CURRENTLY_VERIFIED_PASS applies to saved finite diagnostic only;
verification.json SHA256 844b896a8d475cb906355653efdd0bd722c428de8fd6c1501dc9f1a04665a623.
7051 pre-existing protected files unchanged; branch/HEAD/frozen identity preserved.

Only Uniform p=1/256,VA=2*nbar,real1D Gaussian-effective homodyne/RR,beta.95;
v43 xi_ch.0186/xi_det.005 and NO eta_det. Same Tf=mh^2 and
N=(m1-Tf)VA+.0186m1+.005M0 in MI/DBL/covariance/full-Z homodyne Holevo.
Keep raw Eq10 [0,1] mass1e-10 gate,explicit AoA atom and true eta>1 tail;
no normalization/clipping/tail reassignment/interpolation or source substitution.
33 exact Uniform and197 MB sources; 18373 CSV rows,
1889 channel contexts,0 covariance/information failures.
1620 saved selected MI/Holevo/covariance checks plus guard/source/PDF/moment checks.

Primary Uniform positive found=False; strongest raw
K=-0.024464166579485941 atDr0.4m,fullDiv50.0urad,
jitter0.5urad,positionSD0.03m,
zenith0.0deg,VA0.6.
Failed-mass geometries have unavailable rates,not0. StageC extends divergence60
without relaxing the gate; larger receiver is not automatically normalized.

Independently defined bounded random-width/circular-aperture law is SECONDARY,
not Eq10 repair/replacement. AtDr.30,fullDiv10urad,jitter.5urad,positionSD.03m,
zenith0,L19km,Uniform VA3.0 has K=0.10788256029424448.
All secondary contexts checked GH32/64; best channel also independent GH96/radial
Legendre512. Same-law MB shaping gain at this receiver30 geometry is
0.4027029148361031 bit/use.
Larger-aperture secondary results are separately tabulated; Dr.30 is smallest
tested positive aperture,not a proven global/hardware minimum.

GMP launch failed before source computation: Windows ApplicationControl blocked
gmpy2 DLL. Standard Python MP fallback retained full-support/kernel and fixed
1050/1250/1450-digit ladder,3600s budget,versioned new cache.
Requested initial exact-source gaps=[]; full requested initial-point
availability=True. Failures/timeouts and
coverage limits explicit,no invented C,w. No policy bypass.

All maxima best exact-tested; no global-Z enclosure,operational/finite-key/
composable security,flight/PAT/payload verification or secure-default claim.
Production/security functional/frozen config/old caches/history unchanged.
Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
historical frozen-hash discrepancy,ObjectiveC USER_STOPPED. No training/test/
heldout/publication,baseline/default/threshold approval,commit/push. STOP.

## EVID-0217 - Manuscript43 zenith figure COMPLETE; finite exact catalog and exclusions

2026-10-23 userf84ac5ba authorizes one diagnostic sweep and figure under
results/skr_vs_zenith_manuscript43_20261023/. Deliver skr_vs_zenith.png(350dpi),
skr_vs_zenith.pdf(vector),183-row skr_vs_zenith.csv,report_vi.md,source catalog,
61 angle checkpoints,protocol/receipts/read-only verifier and final seal.
Startup6959 historical/scientific files unchanged; five relevant ledgers only.
Branchfeat/image,HEAD9cc25e9f8320542b61adaec05c755e98fe93cdc2 unchanged.

Base receiver30: HAP20/UAV1km,Dr.30m,lambda1550nm,full divergence35urad,
jitter1.561urad,positionSD.1m,rho0,tau.92,wind21,Cn2-ground1e-14,
AoA halfFOV6.25mrad/sigma1.5mrad,AO/phaseOFF,beta.95,xi_ch.0186.
Original Eq10 retained PDF and xi_det=.005 independent,NO eta_det.
Real homodyne1D Gaussian-effective MI and matching Tf=mh^2,N effective
in source correlation interval,quantum covariance and full-Z homodyne Holevo.
No random-width substitution,pooled legacy MI or production heterodyne calls.

61 angles0:1:60; all distance/optical/turbulence/pointing/atmospheric terms
recomputed. Exhaustive catalog argmax at each normalized angle:36 Uniform VA
points and197 MB(nu_raw,VA),233 authenticated source payloads,VA=2*nbar.
Fixed MB(.25,VA1.6249995399703647),source
01c79ae70c9aacd627a5eb0e689b0b383df80bae9d89ba17088fd81f69e34754
is the current receiver30 reference. No new AP/interpolation/cache changes,
continuous/global optimum claim or unrelated optimization.

Angles0-4 fail unchanged mass tolerance1e-10; at0 deficit
1.056995513649377e-10 reproduces prior diagnostic. No candidate/MI/Holevo
evaluation at those angles;15 scheme rows blocked/unavailable,not0.
Angles5-60 pass within tolerance;233 sources each=13048 candidate evaluations,
zero candidate or selected-numerical failures.168 numerical scheme rows:
12 positive plotted,156 nonpositive omitted from log plot and kept raw inCSV.
No renormalization,clipping,tail/outage reassignment or positive-rate forcing.

Optimized MB is best exact-tested at all56 evaluable angles. Positive5-15deg,
peakK=.0007281372514840734 at5deg,nu_raw.3,VA1.358333319784304,
sourceb083ac8400f7e1068ec045f9882bd256cbbfdec50b64d66d8b7f2d84c05eb214.
FixedMB positive only5deg,K=1.259549660342918e-05. OptimizedUniform has
no positive point; its largest rawK=-.030747146463279043 at60deg,
VA.06,nu0,source9d90d825de1266050f27136524206ae9048a70390ed683cdeffac9fa4750ee5a.
The maximum at5 is among evaluable1deg-grid points,not proof5 beats0-4,
whose rates remain blocked. Positive optimized-MB values decrease with angle.

All candidates have independent covariance/uncertainty/symplectic checks and
finite discrete-MI/entropy/capacity domain checks. Every selected source
also passes GH64/128,independent adaptive MI,256/16,X/P,scaling,
16conditional Gaussian integrals,full-Z33/129,entropy80/110 and physical
quantum-plane consistency. Closed/direct PDF moments and explicit atom/noise
moment identities checked at all61 angles. Raw negatives retained.

One log-axis figure with exact title/labels and three specified legend labels;
Uniform omitted with explicit no-positive annotation,fixed MB isolated marker
visible,and optimized-MB line5-15deg. NaN gaps exclude bad/nonpositive points;
no connection through omitted nodes. PNG and independent PDF render visually
inspected:readable,no overlap/clipping. PDF has one page,98 vector drawing
paths,zero embedded raster images. PDF SHA256
3371745050e818de49b00e2e850904a37e09b09a428b9acd1e343034b84f9c53.
CSV SHA256f5ced54765583bbbbe6d63dbcca442fb8fb01b4f7d643157d8285fb6d13d673f.
Verification SHA256e571eac86a5f030854fe6c66fe91d4d0b81395384c92123de2c4e304d5e32f79.
Source and checkpoint producer/protocol/input hashes in receipts. Reference
image was not attached; style follows user's explicit figure instructions.

Read-only verifier imports no evaluator. Historical receipt ledger hashes are
snapshots; new task ledgers do not alter old numerical artifacts. No production
code/security functional/frozen/source/cache changes,training/test/heldout/
publication evaluation,production baseline/threshold approval or commit/push.
Finite catalog and numeric full-Z checks do not certify global optimum,
operational/finite-key/composable security or a secure default.
Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
historical frozen discrepancy,ObjectiveC USER_STOPPED. Deliver and STOP.

## EVID-0216 - Fixed receiver30 parameter provenance and A/B verification COMPLETE

2026-10-23 user843d84ac authorizes one fixed configuration only. Deliver results/
manuscript43_homodyne_audit_20261023/receiver30_configuration_verification_20261023/
report_vi.md,parameters.csv,results.json,moments.csv,conditional_normalization.csv,
numerical_checks.json,verification.json,protocol/startup/producers and final seal.
124 parameter rows record value,unit,source file/function-line or artifact field,
specified/derived status and model applicability. No production code,historical
artifacts or exact-source cache modified;6934 startup-protected files unchanged.

Fresh A uses original power_conserving_random_width moments and fixed source,
Gaussian real homodyne/RR/untrusted detector eta=.95,epsilon=.005.
Same20/1km,0deg/L19km,Dr.30m,full divergence35urad,jitter1.561urad,centering.1m,
lambda1550nm,tau.92,xi_ch.0186,beta.95,VA1.6249995399703647,nu_raw.25.
Source identity01c79ae70c9aacd627a5eb0e689b0b383df80bae9d89ba17088fd81f69e34754;
C=1.2135302410613147,w=2.856493276891121e-10,payloadSHA
f50b7253bc19791fa5e652832fdcb903fc198094e3cc871733a5855977a95018.
nu_repo10.625,nbar.8124997699851825,VA=2*nbar unchanged. No AP/interpolation.

A: m1=.22893092877019486,mh=.472859898131668,Tf=.22359648326109144,
Tq=.21241665909803686,Npost=.017280257434744876,
sigma2=1.0172802574347448,xi_f=.08135076367418763.
I_AB=.21074687539663958,betaI=.2002095316268076,
chi_BE=.19481699897277194,K=.005392532654035664 bits/transmitted-use.
This exactly reproduces the Gaussian receiver30 target. Original pooled MI
.210784854649766/K=.0054286129445057785 remains a separate historical result.

B is explicitly authorized xi_det=.005 in xi(eta)=.0186+.005/eta,
with NO eta_det parameter or epsilon/.95 conversion. Same physical geometry,
original Eq10 retained PDF,real1D Gaussian likelihood and matching Tf/N in
the gated homodyne Holevo path. M0=.9999999998943004;
missing mass1.056995513649377e-10 exceeds fixed1e-10. Closed/direct moments
and independent tail quadrature agree. B m1=.23006036312239064,
mh=.4727226598544017,Tf=.22346671313982036,
E_eta_xi=.009279122753547968,N=.01999380094195028,
sigma2=1.0199938009419502,xi_f=.08947104766086754 are unnormalized
diagnostic coefficients only. MI,betaI,Holevo and rawK unavailable/BLOCKED;
no information-rate evaluation occurs after the failed mass gate.
AtomP0 remains explicit; zero-limit electronic contribution8.492833828070532e-7.
No renormalization,clipping,tail reassignment or surrogate substitution.

39 scoped checks PASS: exact requested point/source identity, fresh optical/
channel and Gaussian matching,GH64/128,adaptive MI,256/16/X/P/scaling,
16 normalized conditional PDFs,full-Z33/129,entropy80/110,independent
uncertainty and symplectic matrices,raw-PDF/noise moment integration,
no-efficiency B API and expected blocked-rate behavior. Verification SHA256
326e6d130787b8da33fd129e80839450b0e3c8bcc6cdcb229fbc948c4312efbf.
First table-render attempt hit inspect/lru_cache TypeError; attempt_1 retains
producer/protocol/failure. Corrected inspect.unwrap only; equations/tolerances
unchanged; all checks rerun. PDF mass FAILED is retained as a model finding.

Actual w0=.028193161347707173m,wL=.3336931290074428m,
w_eff=.3345668706829517m. Raw B A0=.3285476076954618,w_eq=.3725066351663425m.
A has no fixed A0/equivalent-beam collector; its nominal circular collection
at w_eff is .3310320058798557. Launch curvature is implicit waist-plane
propagation,not a passed R input; receiver curvature NOT_STORED_NOT_USED.
Cn2 ground coefficient1e-14 differs from full HV Cn2(0)=1.027e-14.
AO/phaseOFF; additional optical/hardware losses and repetition rate unmodeled.

Parent seal passed before new authorized ledger updates. Its artifact bytes
stay intact; historical ledger hashes are snapshots and need not match this
later task. New verifier protects all old artifacts and current-task seal.
No optimization of aperture/VA/nu,source generation,training/test/heldout/
publication,baseline/threshold approval or security/default promotion.
Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
historical frozen-hash discrepancy,ObjectiveC USER_STOPPED. Deliver and STOP.

## EVID-0215 - Manuscript43 homodyne audit COMPLETE WITH MODEL BLOCKERS

2026-10-23 user7944a7e7 authorizes an isolated mathematical-consistency patch,
not positive-SKR optimization or production model promotion. Deliver results/
manuscript43_homodyne_audit_20261023/report_vi.md,manuscript_corrections_vi.md,
README.md,variants.json,protocol.json,old_vs_new.csv and convention/PDF/source/
covariance/independent-check artifacts. Manuscript four-page SHA256:
f970cd6d810874c8d16fb2ba18aebbe322c27f4fa045387345422201d36fc27b.
Original PDF and exact byte copy unchanged; equation pages2-3 and references
page4 visually checked. All mathematical changes live in this new namespace.

Fresh original evaluator regressions preceded corrected comparisons:10 PASS.
18 unit tests PASS;233 authenticated source payloads retain identical ensemble,
VA,C,w and SHA. Repository source uses VA=2*nbar with X=2Re(alpha), whereas
the manuscript nbar/2 differs by factor4 under these units. Centered MB PMF
mapping nu_repo=42.5*nu_raw is retained. No new AP, interpolation or cache edits.
Initial17-test harness integration failed KeyErrorB from passing passive-channel
geometry to the raw PDF audit; attempt_1 preserves producer/tests/failure.
Caller uses the preserved original lognormal/Rician factory after correction,
with a guard and18th test. No acceptance criterion or tolerance changed.

New C: homodyne1D/RR/untrusted, Tq=eta_det*mh^2 and
Npost=eta_det*((m1-mh^2)*VA+.0186*m1)+epsilon_det. Same quantum Tq/Npost in
DBL correlation interval,covariance and homodyne nu3. Classical rescaling only
changes likelihood units; MI invariant and quantum covariance unchanged.
The DBL reference supports homodyne; frozen repository production heterodyne
is a different protocol,not a restriction of that theorem. C is a numerically
validated Gaussian component with guards,not an approved secure protocol.
Literal complex-mean1D density fails normalization; B-as-printed has no rate.
B real projection remains diagnostic. Explicit xi_det A=epsilon/eta and
B=chi_hom plus unresolved independent parameter are preserved separately.
144 convention rows cover two geometries and all eight efficiency/noise pairs.
ConventionB matches classically rescaled MI when M0=1 but not physical quantum
Holevo: baseline MI residual3.73e-17,chi difference+.53397618734.

Nine focused fixed-source Gaussian checks: GH64/128,adaptive integration,
full-Z33/129 and entropy80/110 agree within preregistered audit tolerances.
All historical-noise/Holevo helpers match the new C; old main MI was actual
pooled fading MI,not the requested Gaussian approximation. At28.1cm,
K_old=2.1077487381976345e-05 becomes K_Gaussian=-3.04873940221162e-06
with the SAME historical passive law/source/Holevo. Do not transfer the old
minimum-positive claim. At30cm passive-law Gaussian K=.005392532654035664;
40.1cm=.00017446109490709683;55cm=.03509327539937468. These numbers
are not raw manuscript-PDF results. Eight-cm recent K=-.023678535864695302
under the same passive law; the original raw-trial rate also reproduces.

Original Eq10 closed/direct bounded moments agree; no PDF normalization repair.
noise_moment_checks.csv explicitly compares288 detector/context/definition/outage
noise moments by linearity of the saved independent zeroth/first quadratures;
max residual3.3306690738754696e-16. scenario_parameters.csv and the report
provide the fixed-point parameter table. No additional MI/Holevo rerun.
Mass tolerance1e-10 stays fixed. Raw-PDF M0 at40.1cm=.9987766103198625,
55cm=.9985195274888609,30cm=.9999999998943004 FAIL. Their C rates
are unavailable,not zero. Tail loss at30cm=1.056995513649377e-10 remains
blocked despite proximity to tolerance. At28.1cm tail3.33608e-12 is within
tolerance; raw-law Gaussian K=-.005357291084005428. AtomP0 explicit;
zero-limit noise moment xi_ch*m1+xi_det*M0 versus active-only removes
xi_det*P0. No gating/postselection substitution. Rician rho!=0 whole-support
product counterexample reaches2.1468percent at fixture rho.5m,q1; Eq10 is
not an exact general product there. Eq5 variance/log-amplitude distinction
is recorded without changing atmospheric parameters or distributions.

repository_map.csv locates37 files/functions; cache_impact.csv287 entries;
affected_results.csv252 entries =107 directories plus145 root files. Only
selected historical scenarios were reevaluated; other results NOT_REEVALUATED.
Metadata count correction is preserved separately; no numeric rerun.
startup manifest6867 files includes five allowed ledgers;6862 other protected
files are byte-identical. Branchfeat/image and HEAD9cc25e9f8320542b61adaec05c755e98fe93cdc2 unchanged.
Saved-artifact verifier imports no evaluator. Completion checks SHA256
734d50f6ff2d373b26f053f864325f14ddc724f91fd0f149246ee4f5310f9f47;
validation SHA256 c8326b836faaab173456ea62650a9e94fa0c70e3fc6fa5e4f811a004898e61de;
comparison receipt SHA25669b9ae06326be30b80b7a9f5a7fa15fc4770830ea15f20aa1f10cb3eae8b8f4e.
Producer/input hashes and execution history are in the isolated artifacts.

No production scientific/security functional,frozen spec,config,source/cache
or historical artifact edits. No secure default because raw-PDF failures,
manuscript detector definition and operational/security interpretation remain
unresolved; finite numerical maximization is not rigorous global certification.
Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
historical frozen-hash discrepancy and ObjectiveC USER_STOPPED. No new
optimization,training/test/heldout/publication,baseline/threshold approval,
commit or push. Audit complete with explicit model blockers; deliver and STOP.

## EVID-0214 - Receiver/detector SWaP diagnostic COMPLETE; positive but fragile

2026-10-23 continuation of user attachment17217c3e. Authorized namespace:
results/uav_skwap_aware_positive_skr_20261022/. Deliver report_vi.md with a
readable parameter table at the start, TablesA-D, source/threshold/PAT and
robustness CSVs, ten primary manufacturer/prototype hardware references,
nine vectorPDF/350dpiPNG pairs, reproducible scripts and sealed hash receipt.
Startup protects6548 old files except five task ledgers; imported
historical model/source/cache/config/frozen/results and old receipt hashes
remain intact. Branch feat/image, HEAD9cc25e9f8320542b61adaec05c755e98fe93cdc2 unchanged.

Same existing passive collector/propagation, pooled homodyne1D MI bytecode,
untrusted detector noise/covariance/full-Z Holevo and exact233 sources
(197MB/36Uniform). Adapter exposes onlyDr to the same aperture CDF. Four fresh
matching regressions(8cm baseline/recent,40.1cm,55cm) passed before search.
HAP20/UAV1km,tau.92,beta.95,epsilon_ch.0186,AO/phaseOFF retained. Noise only
.0135/.005SNU, eta.8/.85/.9/.95; no below-floor noise, new AP or interpolation.
Cached Stage-A metadata excluded2/90 physical points in initial coordinates;
separate completion includes90/90 across24 branches, preserves phase1 snapshot
and original hash-bound producer. No equation/model/security/source change.

28093 logged nodes=26747new+1346 authenticated exact reuse;
96 catalog-context files, logged four-start P1/P2 ascent,
16 fixed-common-source local roots(target0/1e-4) and bounded selected-source
aperture refinement. No global optimum/minimum or production threshold claim.
Minimum refined positive A:Dr0.281m,full div35urad,jitter1.561urad,
centering.1m,zenith0deg/L19km,eta.95/noise.005,MB(nu0.2,VA1.3833230302980657).
I=0.16562822490366971,betaI=0.15734681365848621,chi=0.15732573617110424,K=2.1077487381976345e-05.
A is below1e-4 engineering margin; joint10 K=-0.0087927339075128397.
C:Dr.30m,same optics/PAT/detector/geometry,MB(nu.25,VA1.6249995399703647),
K=0.0054286129445057785; joint10=-0.0054985719238148101,joint20=-0.017079510449498847.
B is an explicit unmet-balanced-objective reference at the same configuration
asC, not a third independent successful design. No jitter>=3 positive found
through30cm;15-20cm remains negative in tested catalog/domain. No fallback
source optimization needed; above30cm common-source curves are comparisons.

46 CURRENTLY_VERIFIED_PASS scoped numerical/provenance checks, including
all source/node constraints, exact reuse line hashes, mass/outage/passivity,
noise once/covariance/spectrum, same MI dependency, full-Z33/129,entropy110,
width32/64,direct mixture/Fourier MI,half spacing,observed nominal/robustness
convergence and phase1 preservation. All seven positive shortlisted rows have
seven requested perturbation/noise cases. validation.json SHA256
2b16fca27e483358773825080ad2eafa4f1979c5d668572d74ddf3dbd781c59f. Figure review in visual_review.json;
current AST,UTF-8 labels,table/receipt consistency and Git whitespace checked
at packaging. Read-only verify.py imports no evaluator and reruns no science.

Grounded component examples do not establish a compatible UAV BOM or total
mass/power. f_rep,external availability,flight energy/time/duty UNKNOWN; no
invented bit/s,J/bit or sortie yield; no sum of incompatible components or
integrated-terminal double counting. Detector.005 remains an assumption.
Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,historical
frozen-hash discrepancy and ObjectiveC USER_STOPPED. No hardware/security
validation,training/test/heldout/publication,new AP,baseline/threshold approval,
commit or push. Deliver and STOP.

## EVID-0213 - Lightweight8cm parameter-only diagnostic COMPLETE; no positive found

2026-10-22 user attachment b4a0546e-1cbb-4ddd-b603-d3205df15e57 authorizes
results/lightweight_uav_positive_skr_20261022/. Vietnamese report, parameter
and engineering tables, full stage/catalog/coordinate/robustness CSVs, eight
vectorPDF/350dpiPNG pairs, reproducible staging/validation/report scripts and
read-only verify.py. startup_manifest.json protects6445 old files except five
relevant task ledgers. All prior receipt artifact hashes authenticated.

Imports the preceding numeric.py and its passive circular-Gaussian/full-Z/
homodyne/untrusted implementation unchanged. No PDF/moment/security/MI/source
normalization or collection/propagation equation changes. Dr=.08m everywhere;
epsilon_det only .0135/.005, eta .8/.85/.9/.95. Fresh current bounded baseline
matches saved baseline before search: K=-.05869636307980502. Historical trial
-.058724314679977559 authenticated separately, not substituted across laws.
Manuscript233urad and config223urad are full-angle divergence; jitter15.61urad.

Staged physical screening: eight beams, six coupled PAT tiers, three angles,
eight detectors, plus independent pointing/divergence/detector scans. Primary
heights remain20/1km; no altitude attenuation model/profile invented. Full
catalog233(197MB/36Uniform) ranked at26 targeted contexts, exact P1/P2 ascent
and one source/physical coordinate step. No Cw/SKR interpolation/new AP.
9923 logged nodes=9821 new+102 authenticated exact reused; no positive found.
Finite coverage does not establish a global optimum or no-key theorem.

Closest refined references share Dr8cm, full div50urad, jitter1.561urad,
residual optical centering SD.1m, zenith0deg/L19km, MB(nu.25,VA1.62499953997),
ideal Gaussian Tx99=.059893495049m. A detector(.8,.0135) K=-.0569672629018;
B(.9,.005) K=-.0237609202135; C(.95,.005) K=-.0236784908824.
C I=.0116489199771,betaI=.0110664739783,chi=.0347449648607; gap=.0236784908824.
Tf=.0106030752956,epsilon_f=.540475890731; Ndet=.005263157895 dominates
Nchannel=.0002002764404 and Nfading=.0002672722297 at that point.
C joint+20percent pointing K=-.0242248336829; nominal negative, not robust.
Previous positive points atnoise.0005/jitter1urad/centering.05m are excluded.

validation.json SHA256
350cd48011756521b93222a72860e8c7b04529e09732448c6d9b65d7a86ed71f:
33 CURRENTLY_VERIFIED_PASS scoped checks across all9923 rows. Exact source/
parameter/line-hash reuse, detector floor, mass/outage/passive support, noise
once, raw rate, PSD/symplectic, selected full-Z33/129, entropy110digits,
width32/64, direct-mixture/Fourier and halfspacing checks pass. Eight selected
MI256x32/512x48 changes <=5.155e-9. Protocol JSON recorded during physical phase,
after baseline and before source/refinement; plan/producer existed before run.
All8 figures inspected; source-comparison bars changed to markers for legibility.

No implemented payload mass/electrical-power/flight-time model found in src or
configs. Engineering proxies only, no kg/W/flight-time saving or hardware advice.
Residual optical centering is not UAV GPS precision. No scientific source,
security/config/cache/frozen/historical result changes; no production baseline/
threshold approval,training/test/heldout/publication/newAP. Keep UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen historical discrepancy,ObjectiveC
USER_STOPPED. Completed numerical producers must not be rerun for inspection.
Deliver report and STOP.

## EVID-0212 - Fixed8cm positive-rate geometry/detector DIAGNOSTIC COMPLETE

2026-10-22 user599ac194 authorizes results/
positive_skr_without_receiver_enlargement_20261022/. Dr=.08m at every node;
no receiver sweep. Outputs: VietnameseQ1-Q10 report,executive conclusion,
tables1-4,eight vectorPDF/350dpiPNG figures,source/alternating/threshold/
reversion/robustness/weather logs and final_receipt.json. Historical inputs
and model/source/cache files preserved; only five task ledgers updated.

Exact historical trial regression reproduced before search:
I=.0007587634870959417,chi=.0594451399927187034,K=-.0587243146799775588.
Bounded-model actual-MI baseline separately K=-.05869636307980502. Generalized
geometry matches all9 original primitives exactly at20/1km/30deg; all changed
geometries recompute HV integrals,diffraction,Gd,pointing and passive fading.
233urad manuscript/223urad config are FULL divergence;15.61urad is pointing.

User supplied weather pairs visibility/tau_zen23/.92,15/.89,5/.75. Use tau
directly,not an additional Kruse factor. No vertical extinction profile was
provided: changed-height cases retain fixed zenith optical depth as explicitly
uncalibrated sensitivity,excluded from primary recommendations and L roots.
All final primary candidates keep HAP20/UAV1km,homodyne1D,untrusted detector,
epsilon_ch.0186,beta.95,AO/phaseOFF,previous full-Z/circular-Gaussian model.

No original-detector positive point found in sampled domain. Final A (same
source winner as final catalog) at0deg/19km,25urad,jitter1urad,sigma_h.05m,
eta.8/epsilon.0135,MB(nu.21,VA1.8): K=-.052613115773571605. Detector-only
source ranking stays negative even atzero noise (-.00004000792378778014).

Selected B:15deg,L19.6702474278km,div25urad,jitter1urad,sigma_h.05m,
eta.8,epsilon_det.0005,MB(nu.25,VA1.6249995399703647),Tx99.119786990098m:
I=.0346549889958,chi=.0327442103107,K=.00017802923529202513.
C same geometry/PAT/source/noise,eta.95:
I=.0409617503498,chi=.0379514042980,K=.0009622585343795273.
Original geometry30deg/L21.9393102292km with C detector/PAT/source also gives
refined K=.000012302147235361549; explicitly near-zero,not robust/not selected.
Eleven coordinate reversions show all5 B physical changes necessary on that
fixed-source branch; C geometry shortening and efficiency improvement are
alternative margin contributions,not both logically required for K>0.

Source catalog233 (197MB,36Uniform),exact-hash reuse,no moment/SKR interpolation
or new AP. Alternating4starts/delta1e-8 remains finite-catalog only. Uniform/
fixedMB/bestMB and same-VA comparisons separate energy from shaping effects.
All rates use actual pooled fading-likelihood MI,not the separately saved
surrogate MI. Full-Z is numerical,not a rigorous global/security enclosure.

Fixed-source B roots:eta_crit=.7651237072,epsilon_crit=.000534930401,
jitter_crit=1.172440187urad,sigma_h_crit=.05142903759m,
zenith_crit=19.86219753deg,L_crit=20.20175177km. DivcritB27.18371909urad,
DivcritC32.01342558urad. Roots scoped to fixed source/other coordinates;
NO_SIGN_CHANGE recorded rather than invented thresholds. K1e-4 is only an
engineering comparison target,not security definition. B needs5 physical
changes plus source adaptation; C6. Both require divergence9.32x,angularSD
15.61x,horizontalSD20x,noisevariance27x improvements; no modest-hardware claim.

Joint+10percent pointing: B K=-.0005908454722,C=.00005534415366 (below1e-4).
Joint+20percent fine: B=-.0014913737441,C=-.0010051967452. No selected candidate
is robust to joint20percent. All weather/source/pointing cases retain signedK.

validation.json SHA256
f7a43481cb202f605bb98078777a0947f7509bf41f0333aa6e746f2a167fbe7d:
34 CURRENTLY_VERIFIED_PASS checks,9849 logged evaluations (9792 new,57 exact
reused). Selected MI256x32/512x48 observed changes<2e-8; entropy110digits,
full-Z33/129,width32/64,direct mixture/Fourier,half spacing,independent HV,
passive support/outage,noise-once,PSD/spectrum and reused-line hashes checked.
6291 startup inputs protected except5 authorized ledgers. Read-only verify.py
binds artifacts/current HEAD and calls no evaluator. All8 PNGs inspected;
distance/zenith legends moved off curves,zero-angle root marker unclipped.

No operational secure-key,hardware/PAT,coupling,finite-key or platform claim.
No production source/security/config/cache/frozen/baseline/threshold changes,
training/test/heldout/publication or lifecycle promotion. Keep NOT_READY,
UNVALIDATED_SECURITY_MODEL,historical frozen discrepancy,ObjectiveC USER_STOPPED.
Deliver and STOP; further numerical work requires a new scoped request.

## EVID-0211 - Minimal physical-change SKR DIAGNOSTIC COMPLETE

2026-10-22 userf1566258 authorizes the isolated result namespace
results/minimal_physical_positive_skr_20261022/. Artifacts: report_vi.md Q1-Q8,
executive conclusion, tablesA/B/C, seven vectorPDF/350dpiPNG figures,
final_selection.json, source/alternating/coverage logs, 26 fixed-source roots,
25-point pointing perturbations per candidate and final_receipt.json.

Primary baseline is manuscript233urad full divergence, not config223urad and
not pointing15.61urad. Same previous passive random-width/exact circular
collection model, untrusted(.8,.0135),channel.0186,beta.95,homodyne1D,
30deg/21.9393102292km,AO/phaseOFF. Actual pooled fading-likelihood MI throughout;
Fourier inversion is a checked acceleration of the same mixture, not a new
channel. Prior A/B regressions match within3e-15; historical files untouched.

All independent baseline sensitivities remain negative. Reducing horizontal
residual from1m to.1m gives the largest one-variable gain, deltaK=.000245478868.
No positive8-30cm node found in the staged domain; this is not an all-source/
all-channel no-key theorem. At40cm/25urad/1.561urad/.1m, catalog-best
K=-.0002160003975. Fixed-source local divergence refinement25.0785813719urad
is still negative; Rx roots .4004323905m forK0 and .4006325197m forK1e-4.

Final three numerical candidates, after refined actual-MI checks:
1) Rx.401m/div25.0785813719urad/jitter1.561urad/sigma_h.1m,
   MB(nu.3,VA1.7777777597124051),Tx99.1194116489m,K=.0002836738804036787.
2) Rx.55m/div35urad/jitter3urad/sigma_h.1m,MB(.22,2.15),
   Tx99.0855621358m,K=.03514983766504004. All25 sampled perturbations survive;
   joint+20percent fine K=.0009378242616157606.
3) Rx.55m/div15urad/jitter3urad/sigma_h.1m,MB(.22,2.15),
   Tx99.1996449835m,K=.08045681491664947. Higher nominal rate, pointing-sensitive.
Worst+20percent fine K for1/3 is -.04181146525/-.04127408969.

233 authenticated sources reused (197MB,36Uniform), no Cw/SKR interpolation or
new AP. Same-energy comparisons have separate exact hashes. Source catalogs
and numerical roots are best-tested/local only; rounded40.1cm is not a global
minimum or millimetre hardware tolerance. Nominal Pareto and robustness guard
are distinguished. Prior75cm/10urad and55cm/25urad stay regression/comparison.

checks.json:26 CURRENTLY_VERIFIED_PASS checks over4527 logged evaluations;
SHA256 b87e98bc8412291ce8cb4e1392a3843250ba2384d247600b90c244f7ecf60c82.
Selected MI256x32/512x48 observed changes <=2.135e-7; full-Z33/129,
entropy110digits,width32/64,direct-mixture vs Fourier and half output spacing
checked. These are numerical checks, not rigorous global/security enclosures.
All7 PNGs inspected; figure1/5 label spacing revised. Optional pypdf import
failed and was replaced with standard-library/vector-object checks, no install.
Read-only verify.py binds artifacts,6193 startup inputs (five ledgers excepted),
producer/config/source hashes and current HEAD. No numerical rerun in verifier.

All selected Rx exceed30cm; platform SWaP, hard-pupil diffraction/coupling,
phase tracking and measured PAT remain unvalidated. Tx99 is ideal encircled
power, not a certified aperture. Security_valid=false/hardware_validated=false.
No scientific source,production config/cache/security/frozen changes; no new
baseline/threshold approval,training/test/heldout/publication or lifecycle
promotion. Keep prior frozen discrepancy,NOT_READY,UNVALIDATED_SECURITY_MODEL,
ObjectiveC USER_STOPPED. Deliver and STOP.

## EVID-0210 - Untrusted positive-rate feasibility DIAGNOSTIC COMPLETE

2026-10-22 explicit user64840f73 authorizes bounded physical/detector/source
investigation. Results/untrusted_positive_skr_feasibility_20261022 contains
reproducible scripts, Vietnamese Q1-Q7 report, tablesA/B/C, thresholds, source/
coordinate logs, actual pooled-fading MI, five vectorPDF/350dpiPNG figures,
validation and final receipt. Prior trial and all caches/results preserved.

Exact historical diagnostic regression I=.0007587634870959417,
chi=.0594451399927187034,K=-.0587243146799775588 PASS; detector/channel
noise ratio3436.1418639, fading/channel22.8412830. Same original link catalog
ranking remains negative (-.0584489853); even zero detector noise does not
make the tested original-link catalog positive. No trusted-detector switch.

Audit finds full-Z/homodyne and passive normalization necessary but not enough
for operational security. The equivalent-beam large-aperture pointing law can
substantially overestimate collection; old conditional-active and tail-erasure
models remain comparison-only. New explicitly declared passive Gaussian
random-width surrogate integrates exact circular Gaussian collection and
Rayleigh jitter; each beam has unit total power, T<=eta_atm<=1, no clipping or
silent renormalization. Its atmospheric closure/hardware are unvalidated.

Primary detector .8/.0135, beta.95, epsilon_ch.0186, AO/phaseOFF. Best exact
tested .75m/10urad, position/angular jitter .1m/1.561urad, MB(.125,8):
0deg/19km K_surrogate=.4240680742;30deg/21.9393102292km K=.4025681221.
Actual pooled-MI functionals are .4242466625 and .4027555073 respectively.
Smaller-transmitter candidate .55m/25urad at30deg,same pointing/detector,
MB(.2,3.5): eta_f=.6285534706,epsilon_f=.08799081575,I=.7125629079,
chi=.5756128574,K_surrogate=.1013219051;actual pooled-MI K=.1015473738.
Required ideal99%-power transmitter diameter .119787m (.299467m for10urad),
not verified hardware. VA8 catalog boundary is not a global optimum.

140 fixed-source optical configurations across3 models; authenticated233-source
catalog ranking at selected/adaptive contexts, finite-catalog alternating
P1/P2 with4 starts/tol1e-8; detector5x5 grids, targeted aperture/divergence
catalog refinements, bracketed fixed-source zeros. Minimum tested positive
diameter .55m at improved pointing; .4m remains negative. Widest tested
positive divergence50urad atD.75m;100urad remains negative. Fixed-source roots
D=.4503850896m andtheta=75.61341893urad are scoped, not globally optimized
thresholds. Bright-link detector roots .1392143726SNU/.1869946793 efficiency;
joint pointing-factor root .1479534462 at0deg. At38km K=.2411912611 remains
positive: maximum tested distance only, not a maximum range.

51 named validation checks over19370 saved rows plus boundary checks; independent
Gaussian aperture convolution, covariance uncertainty/symplectic spectrum,
DBL moment identity, full-Z33/65/129, width32/64, entropy80/110, actual-mixture
quadrature128/256/512. All5932 distinct positive nodes checked:208 coarseGH64
failed2e-13 convergence (max1.4024e-9), retained and refined throughGH512;
final adjacent difference<=2.776e-14. Final tables/recommendations unaffected.
All headline/selected convergence passed; no tolerance relaxation. Actual-MI
quadrature uses explicit diagnostic2e-5 tolerance, not a rigorous enclosure.

Initial q0 d/d rounding failure and numpy-int64 final-summary serialization
failure retained; numerical stages reused rather than rerun after serialization.
Additional bright-link search corrects the initial negative-K darkest-link
selection bias; all earlier negatives remain. No AP/source generation,
interpolation, production/frozen/config/cache/manuscript change, training/test/
held-out/publication, baseline/threshold approval, commit/push. Preserve
UNVALIDATED_SECURITY_MODEL,NOT_READY,frozen historical conflict,ObjectiveC STOP.

## EVID-0209 - Fixed-source corrected excess-noise trial COMPLETE

2026-10-22 user attachment ead53cdc authorizes an isolated trial, no optimization
or source generation. Producer scripts/run_corrected_excess_noise_trial.py;
results/corrected_excess_noise_trial_20261022/ contains result.json, comparison.csv,
quadrature_convergence.csv, report_vi.md, proposed noise LaTeX, startup/protected
manifest, validation.json, independent_review.json and receipt.json. Startup
feat/image HEAD9cc25e9f8320542b61adaec05c755e98fe93cdc2, initially clean.

Two exact MB sources verified, VA/nu=(5.475,.165) at 8cm/233urad/30deg and
(5.5,.165) at historical55cm/10urad/21.9393102292km. epsilon_ch=.0186,
epsilon_det=.0135 outputSNU, eta_det=.8, beta=.95. Detector loss/excess assigned
untrusted before ideal measurement; homodyne1D and heterodyne kept distinct.
Boxed zero-limit and active-only unconditioned variants evaluated separately.
Manuscript boxed I=.0007587634870959417, chi=.0594451399927187034,
rawK=-.0587243146799775588; active-only K=-.0587160460775980431.
Historical mixed manuscript replay K=.0000966579973751190; reference ideal
heterodyne direct-Zminus replay K=.07798099387393764. These are not matched
nonideal/noise-only comparisons. Declared total-to-excess matched convention
recalculates identical MI/Holevo/K; literal total noise is not inserted into
an excess covariance and xi_det is not identified with epsilon_det/v_el.

Manuscript retained law/moments agree. Reference retained mass
.9999634640362218031 FAILS1e-10 normalization; saved raw moments differ from
[0,1] integrals. Reference boxed K=-.703985971297380418 and active-only
K=-.703982727380193183 are incompatible-input algebra ONLY, NOT accepted
SKR for the requested PDF. No renormalization/moment replacement performed.
111 producer numerical/provenance checks and27 additional checks PASS;
reference PDF acceptance remains FAILED, security acceptance NOT_ESTABLISHED.
Source/fading/uncertainty/spectrum/entropy80-110/GH convergence checked;
epsilon_det=0 evaluated through actual covariance;6108 tracked input hashes
protected before ledger updates. Final receipt records only5 allowed ledger
changes. Gaussian surrogate MI, direct endpoint worst case, outage/operational
security remain unvalidated. Frozen hash matches recorded experiment re-freeze;
historical hash discrepancy, NOT_READY and ObjectiveC USER_STOPPED retained.
No production/config/frozen/cache/manuscript change, training/test/held-out,
publication run, optimizer/source generation, commit or push.

## EVID-0208 - Zenith-angle non-monotonic-rate root cause COMPLETE

2026-10-21 explicit user task 3e709e3c authorizes saved-data analysis and bounded
historical fixed-source controls only. New results/zenith_angle_root_cause_diagnostic_20261021/
contains Vietnamese report answering all ten questions,31-angle/93-selected-rate
decompositions,channel/pointing/fading/noise/source tables,representative angles,
coordinate attribution,English captions and12 vector-PDF/PNG350dpi pairs.
Branch feat/image,startup HEAD401b1d5c3f1c507152e5d87787af757b61d5c15a,clean.
Final receipt f497f1382a9704b4ddac1466756320b5ba29ff000452b7650b2c51d3b292a669
binds64 artifacts;8408 producer and6689 independent saved-artifact checks PASS.
All5539 startup files protected except five authorized ledgers;original sweep,
production,source cache/config/frozen files and manuscripts unchanged.

Authenticated original218-source catalog (182MB+36Uniform),6758 stored candidates,
all31 angles and93 selected components;no new source search or Cw. Fixed/optimized
MB peak48deg atK .000241357175677/.000342145110300252;Uniform52deg .00010662595172733.
All original signed values retained;semilog omits nonpositive display points only.
Reconstructed K subtraction residual max6.844026213814747e-19 bit/use.

Tf and meanT decrease at all30 intervals. With zero boresight,1+Rf factors as
(1/P1)*((d+.5)^2/[d(d+1)])*exp(sigmaR2/4),up to the retained-tail correction
<8.18e-118 at sampled moments. Relative pointing improves while scintillation
worsens;Rf/xi minima56deg,not48deg. FixedMB24->48deg loses betaI6.684498663e-4
while chi falls9.022072606e-4,givingK+2.337573942e-4. After48deg MI loss dominates.
48->50deg symmetric numerical attribution:Tf -1.768617803e-5,Rf +1.312921455e-5,
sum -4.556963478e-6. Source remains constant around both positive-rate peaks.

Canonical78 fixed-source calls only:31 frozen-shape controls,31 deterministic
matched-mean controls,4 accuracy probes and12 coordinate corners. Both controls
decrease at every interval. Four original K probes replay exactly;independent
80/110-digit entropy and five-angle PDF integrals pass. Initial deterministic
sqrt-square guard failed on4.06e-115 rounding at2deg with physical covariance;
failure/resolution retained,guard admits four arithmetic ulps,no scientific
tolerance or historical formula changed. Aborted attempt added3 duplicate rate
calls and1 security-only call;execution history discloses81 total completed calls.

Explains the implemented formula,not physical secure keys:mixed2DMI/homodyne
Holevo pairing remains inconsistent;true-fading MI,full-Z worst case,protocol/
finite-size/composable security unestablished. No correction or new consistent
receiver evaluation performed. UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
frozen discrepancy and ObjectiveC USER_STOPPED remain. No catalog sweep/AP/AO,
mobility/cloud simulation,training/test/held-out access,publication promotion,
manuscript equation change,commit or push. Complete;deliver and STOP.

## EVID-0207 - Saved-data IEEE classic restyling COMPLETE

2026-10-21 user requests all existing SKR/optimization figures in classic IEEE
Matplotlib style, without scientific reruns or historical overwrites. New
results/ieee_classic_restyled_figures_20261021/ contains219 vector-PDF/350dpi-PNG
pairs (49 current-manuscript layouts,170 historical layouts),Times New Roman,
thin lines/distinct markers,dotted grids,inside legends and black axes. Keep
original log/symlog transformations,raw signs,point order,CI and all saved data.
Same-unit curves share one Y-axis;the one retained twin-axis plot has SKR and
distance. Spatial/distribution/categorical figures retain their semantics.

7399 scoped artifact checks PASS;219 numeric-artist/scale fingerprints match
before/after,all PDFs have no raster Image XObjects and every PNG is350dpi.
Nine historical receipts/505 members authenticate;5051 protected old files
unchanged apart from five authorized ledgers. Inventory maps415 direct old
image files and324 copies/typography aliases;86 channel-only/reference files
are outside this plot scope. Representative figures/contact sheets reviewed;
old dense annotations/inset labels cleaned without changing their values.
Initial rasterization and verifier path-resolution issues resolved;logs kept.

README/index/inventory/VI validation report,19 review contact sheets and ZIP
(443 members,33329848bytes) delivered. Final receipt 88498f3f1ea6ca946d4ed84a1e9a8f8868923694f6dd2c81fd00aa2fa9b3ab45
binds478 artifacts. No SKR/channel/Cw/source optimization,DP/Greedy/cloud
rerun,training/test/held-out access,production/cache/config/frozen/TeX change,
security/lifecycle/baseline/threshold promotion,commit or push. Keep existing
UNVALIDATED_SECURITY_MODEL,NOT_READY,frozen discrepancy and ObjectiveC STOP.

## EVID-0206 - Single-file Overleaf export COMPLETE

2026-10-21 user requested LaTeX in the attached complete-document style.
New results/manuscript_ieee_overleaf_20261021/main.tex inlines both compact
section files and the four-item bibliography;no input/bib dependencies.
overleaf_compact.zip contains main.tex,figures/compact_sensitivity.pdf and
README_vi.txt. Original compact manuscript/35 receipt members unchanged.
Local Tectonic build succeeds with3pages,all page pixels identical to original
at150dpi and extracted text identical. ZIP integrity/member bytes,figure hash,
labels/citations and no errors/undefined/overfull/underfull/font substitutions
checked. Existing vendor comment-encoding warning retained. Actual Overleaf
account build NOT_RUN. validation/final_receipt.json binds13 artifacts;
SHA256 f2ca45dc16a474f149208c465a143471e48d10abd6ab0e3a638240996b79c8c4.
Packaging only,no new science,renderer,optimizer,cache/frozen/security/lifecycle
change,training/test/held-out,external upload,commit/push. Preserve flags and
ObjectiveC USER_STOPPED. Deliver singlefile/ZIP and STOP.

## EVID-0205 - Compact Optimization-to-Conclusion IEEE revision COMPLETE

2026-10-20 user request e5da92aa. Separate output
results/manuscript_ieee_compact_20261020/:main.tex/main.pdf (3 A4 IEEEtran pages),
protected system_model.tex,compact_sections.tex,one three-panel vector figure,
saved plot rows,compression_report.md and validation artifacts. No overwrite.
Receipt validation/final_receipt.json CURRENTLY_VERIFIED_PASS:17368 scoped
provenance/saved-data/document checks,35 bound artifacts. SHA256:
c16293a4ef6820661f0813af1ed8a30bb321bdd93fcf3c3cd8e60531f2799da0.

Actual rendered area Optimization-through-Conclusion=1.4842238232351483 IEEE
pages/2.9684476464702967 columns INCLUDING full figure andcaption. Starts page2
left at52.00635 PDFpt fromtop;Conclusion ends page3left at510.20309pt. Figure
spans page3top;right-column portion outside sequential end-column flow is
explicitly union-counted,not omitted. Reading-flow-only span1.342198649pages
is not used as total. Bibliography follows Conclusion/outside target boundary.
PDFium glyph/form bounds and actual TeX672pt columnheight/252pt width measure
layout;no word-count estimate,margin/font reduction,negative spacing or equation
scaling. Three current PDF pages rendered150dpi and visually inspected. No
errors/undefined/overfull/underfull/font warnings;preexisting algorithm.sty
Latin1 copyright-comment warning retained. Body10pt;figureminactual8.4763pt.

Frontmatter/preamble/title/authors/abstract/keywords unchanged. Geometry/rawSKR
and complete physical/security section preserved verbatim;only P1-P3 material
moved out of System/Problem into compactOptimization. Original bib and compiled
bbl byte-identical. Six essential numbered equations retain labels;long
pseudocode/auxiliary repeats removed. Numerical discussion has3 paragraphs;
Conclusion76words. Composite retains J-U,p-unavailability,rho-distance for all
3 methods,57 saved points with identicalCI rows. Other4 originalfigures/panels
remain in old results;tradeoff retained numerically. No new simulation points.

Verified J DP U+11.409%;p.8 unavailableP2/G/DP24.60/16.53/4.07%;rho0-to.98
DPdistance1038.25-to31.84m,Ugain/P223.712%-to.155%;lambda0-to-ref DPdistance
-88.370%,K-.515%,with correct respective denominators. Means checked against
stored100 pairedmissions;no P1/P2/P3/Greedy/Bellman,SKR/C/w/channel/cloud/RNG.
All7870 startup files preserved except authorized ledgers,including original
manuscript and102-image copy package. Prior44/42-member receipts authenticated
directly;no oldverifier/scientific test replay. Source/cache/config/frozen,
security functional,baseline/threshold/lifecycle unchanged;no final-test/held-out,
external edit,commit/push. KeepUNVALIDATED_SECURITY_MODEL,NOT_READY,frozen hash
conflict,ObjectiveC USER_STOPPED. Document completion only;deliver andSTOP.

## EVID-0204 - IEEE manuscript revision and read-only security audit COMPLETE

2026-10-20 user request 3726068f. Isolated output:
results/manuscript_ieee_revision_20261020/. Deliver main.tex/main.pdf (6 A4
IEEEtran pages), system/method and numerical III.A-F includes, provisional
abstract/conclusion, verified bibliography and four unchanged final vector
PDF figures. New docs/security_model_consistency_audit.md and
docs/manuscript_final_validation.md record the audit and document validation.

validation/final_receipt.json CURRENTLY_VERIFIED_PASS for document/saved-data
scope:47271 named arithmetic/provenance/build checks,44 bound artifacts.
SHA256:9e181aa6ccaf14841d22884effb632df93318fb12461b63a68fd84d78a107bd7.
All7720 startup files protected except five authorized ledgers;four historical
receipts/318 members authenticated directly,233 source payloads and their
existing LF/CRLF producer identities checked. No historical verifier invoked.
8700 saved mission records/696 statistical rows and117 plotted values checked;
U reconstruction,paired IDs and saved DP objective dominance pass. These are
saved-data checks,not new scientific tests or Bellman/optimizer evaluations.

Verified J10-to100 DP U gain11.4090846%;p.8 unavailability P2/G/DP
24.60/16.5333/4.0667%;rho0-to.98 DP distance1038.2504-to31.8438m;default
lambda0-to-ref distance reduction88.3702432%,K reduction.5147744%,with respective
zero-penalty means as denominators. Numerical/source/channel/cloud/solver/RNG
calls all zero. Historical rates/figures/caches/evaluators remain byte intact.

Primary-paper-supported measurement audit finds INCONSISTENT_MEASUREMENT_PAIRING:
MI integrates both quadratures at variance1+N and means2sqrt(t)alpha;Holevo
uses homodyne conditional nu3. SourceVA=2nbar and ideal-detector/noise bookkeeping
are internally consistent in the stated scope,but do not validate security.
DBL footnotes11-12 require general correlation-interval caution;endpoint
sufficiency,effective-fading MI/outage/estimation/aggregation remain unverified.
Homodyne/heterodyne correction options documented separately,NOT_APPLIED.

Latest corresponding TeX unavailable after scoped search;system/optimization
chain reconstructed from authenticated three-page PDF,with verbatim older
available preamble/authorship. Exact-source merge fidelity NOT_VERIFIED;
TBD/XXX retained. No original overwritten. Portable Tectonic0.17.0 official
release digest verified;T1 encoding fixes XeTeX fonts,bibliography basename avoids
Windows directory collision,existing balance package used. Final build has
no errors,undefined refs,overfull boxes or font substitutions. Two underfull
vboxes and vendor algorithm.sty Latin1 copyright-comment warning retained and
disclosed. All6 current PDF pages rendered at150dpi and viewed;four figures
legible at full two-column width. PDF/source/inspection hashes bound.

Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen
historical-hash discrepancy,Objective C USER_STOPPED. No scientific/security/
frozen/cache/config/baseline/threshold/lifecycle change,training/test/held-out,
external manuscript overwrite,commit/push. Completed internal-review document,
not a publication-ready quantum-security claim. Deliver and STOP.

## EVID-0203 - Final saved-data numerical-results package COMPLETE

2026-10-20 explicit user request0dc017fa. New output only in results/
mobility_parameter_sensitivity_final_20261020/:four final main vectorPDF/350dpiPNG
figures,source CSVs,696-row statistical table,232 paired summaries,8700 selected
records,figure/source mapping,23-figure inventory,English captions,complete
sectionIII A-F draft and detailed VI report with six requested answers.
validation/final_receipt.json CURRENTLY_VERIFIED_PASS:54866 independent checks,
42 artifact hashes. SHA256:893ad90809c64c8d2ed742c374bf02dda2169842b71b6cef499fa3bb00960a09.
All5283 startup files preserved except five authorized ledgers;Git branch/HEAD
unchanged. Six original/StageA/StageA-review/StageB receipts authenticated directly.
No old recursive verifier invoked because those can replay optimization/clouds
or predate the new namespace. No old tests counted as current tests.

Final Figures1-4:U versusJ;K/unavailability versus fullp.1:.1:.8;U/distance
versusrho;K-D tradeoff at all10saved penalties in true order. Consistent width
7.2inch,blue circleP2,orange dashed diamondGreedy,red triangleDP,linear axes
retain genuinezero,117 actual points/CIs checked and actual finalPNGs viewed.
No extra supplementary rendering. Fig4 stationary reference outlined at its
true coordinates,not jittered,when coincident with DP.

22200 unique original mission-method records agree across overlaps;14800 unique
mission-wise DP U dominance comparisons passat1e-12. Selected261000slot rewards
reconstructed from existing paths/masks/currentP1;no P1/P2/P3/Greedy rerun or
Bellman calculation. Stats mean/sampleSD/median/N and paired signs/ratios/CIs
verified. Existing count vectors20261020 reused for missing mean/diagnostic CIs;
original tradeoff pairedK/U intervals retainseed20261019. No new RNG draws.

Verified default DP K gains4.16162%vsP2/2.69538%vsGreedy,U gains3.07498%/4.41766%.
At rho0 to.98,P2 clear fraction77.033% to99.967%,always-clear candidates0 to29.56,
cell-slot switches48.213% to6.346%,DP moves7.36 to.19,missions withDP motion100
to10. These support persistent favorable offline stationary choices without
causal/online claims. Saved-mask spatial full-grid blockage0 to2.70% forell50
to1000;relative mobility gain increases while absolute performance falls.
Greedy-minus-P2 U CI includeszero atp.5/.7,so no positive-confidence claim.
P1 fixedMB(.125,8) at all100 positions;do not call cloud-avoidance gain changing
source shaping. No matched-energy or fixed-deployment ablation added.

No quantum/channel/source/Cw,cloud generation,new parameter points,optimizers,
production code or old-result edits. Preserve UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen hash discrepancy,Objective C STOP,
finitecatalog/grid,syntheticgeometry/weather,offlineinformation,noenergy/
reacquisition/transit and mixed2DMI/homodyne limits. No training/test/held-out,
baseline/threshold/lifecycle promotion,external manuscript edit,commit/push.
Deliver completed package and STOP.

## EVID-0202 - User-authorized Stage B cloud sensitivity COMPLETE

2026-10-20 completion: results/mobility_parameter_sensitivity_stage_b_20261020/
report_vi.md,four vector-PDF/350dpi-PNG multi-panel figures,English captions,
complete CSVs,cloud masks/latents,paths and validation/final_receipt.json.
CURRENTLY_VERIFIED_PASS:47978 independent named checks,9 current boundary tests,
56 artifact hashes. Receipt SHA256: 32e0c6abce8448806cecf7b22fee66e6a4a65d489d3894cb8a327d2e812083fe.
All5221 startup files preserved except five authorized ledgers;Stage A and its
report continuation remain byte-identical,Git branch/HEAD unchanged.

16 unique configurations,100 paired IDs,two fixed absolute penalties;9600
metric records and288000 selected-slot values reconstructed. Only300 new
masks at p.3/.5/.7;1300 archived masks replayed exactly. Independent SciPy
Cholesky/PCG64 AR reconstruction and112 mission-cluster calibration checks pass;
Bernoulli targets independently agree using Plackett integration. Baseline600
records/paths reproduce exactly. Reuse5400 Stage A metric records and recompute
4200 records via1400 new DP/Greedy pairs;200 baseline audit pairs separately.
3200 independent cumulative Bellman optima and6400 U dominance comparisons pass;
nested-p optimal-U monotonicity,P2 lambda invariance,DP distance monotonicity in
lambda,Greedy current-slot replay,all means/SD/median/paired signs/ratios/CIs,
234 actual artist points and four actual reviewed PNG hashes verified.
Reuse original20000 whole-mission bootstrap count vectors;no new draws.
Audit11.370s,cloud8.819s,compute19.376s,aggregate1.752s.

At lambda_ref,new p.3/.5/.7 have DP U gainvsP2 1.52004/5.34622/14.21236%.
CI95% respectively[1.03313,2.05522]/[4.34323,6.41568]/[12.18282,16.42194]%.
At p.8 gain25.04165%,DP availability95.9333%. Temporal rho0 to.98 raises
DP K1.54389454e-4 to1.57107776e-4 andU1.44559271e-4 to1.56806279e-4,
whileD falls1038.250m to31.844m;gainvsP2 falls23.71231% to.15514%.
Persistent clear locations make offline stationary selection competitive in
this sample;no causal isolation or monotone theorem claimed forrho/ell.
Rho.98 latent time989.966s exceeds600s mission;binary lag1 correlation.871359
is distinct fromrho.98. Finite observed blockage varies and is reported with
mission-cluster intervals,not forced to nominalp.4. Among cloud-only tested
ranges,p gives the largest K spans for all methods and DP availability;rho
gives largest absolute DP-minus-P2 U span2.7465223e-5,not a normalized universal
sensitivity index. Figures B1 andB3 are the strongest Stage B additions.

No physical SKR,MI,Holevo,Cw,source/cache/scientific/frozen/security change;
UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen historical
hash conflict,Objective C USER_STOPPED remain. No training/test/held-out,
baseline/threshold/readiness promotion,external manuscript edit,commit/push.
User-authorized Stage B cloud-only scope complete;deliver and STOP.

Historical pre-run preparation:

2026-10-20 user explicitly requests Stage B. New artifacts only in results/
mobility_parameter_sensitivity_stage_b_20261020/ and four dedicated config/
runner/plotter/test files. startup_manifest.json protects5221 prior files;
pre_run_protocol.json fixes p.1:.1:.8,ell50/100/250/500/1000m,rho0/.3/.6/.9/.98,
100 paired IDs,seed20261015,two absolute lambdas0 and9.468026677248516e-6.
Only p.3/.5/.7 need new masks(300 missions);13 other configurations already
archived. Reuse nine Stage A mobility cases;compute seven current-P1 cases,
1400 solver pairs plus200 baseline-audit pairs. Four figures planned.
This is preparation,not completion evidence; numerical validation pending.
Preserve frozen hash discrepancy,UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS
and Objective C USER_STOPPED. No quantum/source/cache/model/frozen changes,
training/test/held-out,readiness promotion,external edits,commit/push.

## EVID-0201 - Stage A figure/report continuation from saved data

2026-10-20 user selected continued Stage A figures/report, not Stage B.
New append-only child: results/mobility_parameter_sensitivity_20261020/
analysis/figure_report_review_20261020/. Includes report_review_vi.md,
discussion_en.md, figure_review.csv,17 derived metrics and supplementary
S1 paired-objective-gap figure (vector PDF/350 dpi PNG,38 actual artist points).
Retain six original figures unchanged and main-figure selection A1,A2,B,C.

validation_receipt.json CURRENTLY_VERIFIED_PASS:319 named checks,15 artifact
hashes. SHA256: 5851b59219c96f5bbf307d57aaa6440bd2b4294743e6b4fc52b5aa7ab40f36ad.
All5205 startup files preserved except five authorized ledgers; original Stage A
receipt e6086960e7d0e84f28cda02d689da399930910dab1e378791a1bf6e8c14330af
and all75 bound members/producer hashes unchanged. Original full verifier passed
7445 checks before child creation; after extension use verify_review.py to
check receipt members directly because the older verifier assumes exact recursive
coverage. No old receipt or verifier edited. Git branch/HEAD unchanged.

Baseline at lambda_ref: DP objective+3.074978%vsP2,+4.417659%vsGreedy;
paired relative CI95%[2.350120,3.854171]% and[3.324728,5.787795]%.
DP distance172.433m versus Greedy430.610m,59.956128% lower. Changing DP
lambda0 to lambda_ref reduces mean distance1482.688 to172.433m (88.370243%)
with meanK loss.514774%; no new cross-lambda CI assigned. At positive lambda,
K_DP<K_Greedy in486/2600 unique case-mission pairs at tolerance1e-12, despite
objective dominance. Offline initial-position selection and future-information
advantage separated from motion benefit; horizon normalization and J10
connectivity caveats retained. S1 uses saved paired CIs without new bootstrap.
Seven actual PNGs visually reviewed and hash-bound, all report links checked.

No new mobility optimization, source/channel/SKR/Cw, cloud or bootstrap draw;
Stage B NOT_RUN. Keep UNVALIDATED_SECURITY_MODEL,NOT_READY_FOR_PUBLICATION_SCALE_RUNS,
frozen hash discrepancy,Objective C USER_STOPPED,finite-catalog/grid/synthetic
limits. No scientific/security/cache/frozen/baseline/threshold/lifecycle changes,
training/test/held-out,external manuscript edit,commit/push. Deliver and STOP.

## EVID-0200 - Approved Stage A parameter sensitivity COMPLETE

2026-10-20 completion: results/mobility_parameter_sensitivity_20261020/report_vi.md,
six vector-PDF/PNG350dpi multi-panel figures,complete mission/aggregate/paired/
incremental/range CSVs,global-index paths and protocol/source map/English captions.
validation/final_receipt.json CURRENTLY_VERIFIED_PASS:7445 independent named
assertions,18 current deterministic tests,75 output hashes. Receipt SHA256:
e6086960e7d0e84f28cda02d689da399930910dab1e378791a1bf6e8c14330af.

26 unique configurations,100 paired missions,two fixed absolute penalties;
15600 metrics and423000 selected-slot values independently reconstructed.
5200 cumulative Bellman optima and10400 mission-wise DP-versus-baseline objective
comparisons pass;5000 guaranteed monotonic inequalities checked for nested J,
relaxed speed and nested p masks. Every Greedy decision independently replays
its current-slot Nt-lambda score. All344 primary plotted points and CIs bind
to saved statistics; actual final images reviewed and hashed. No forced trends
for Greedy,availability,distance versus speed,Nt or ell. Bootstrap20000 paired
whole-mission resamples,seed20261020; pointwise,not security confidence bounds.

At fixedlambda_ref9.468026677248516e-6,J10→100 DP meanK1.403426836905077e-4
→1.5649535266182735e-4(+11.50945%),meanU+11.40908%,availability92.6→99.9%.
J10 graph has8components/7isolates,J20 connected; geometry/connectivity effect
is explicit. Speed15→25m/s raises meanU DP only.03175155%;v0 DP=P2 and its
51.0783% gain over Greedy is offline initial-position selection,not mobility.
p.8 DP meanU gain25.04165%vsP2/15.95044%vsGreedy,availability95.9333%;no
interior peak or beyond-.8 inference. Nt5→30 U gainvsP2 .091556→3.074978%
despite lower absoluteK/U; normalization/lookahead effects not conflated.
ell50→1000 lowers DP K/U but raises U gainvsP2 1.45886→5.95899%;no assumed
monotone mobility-gain law. Full finite-range effect rankings are method-specific:
P2 most affected by p,Greedy by speed,DP by J for K/availability. DP−P2 gain
span largest for p; no universal normalized-sensitivity or causal claim.

Audit11.663s,compute27.333s,aggregation3.156s from actual receipts.1000baseline
solver pairs+4 archived deterministic controls,5000new pairs; no new P1/channel/
SKR/Cw/cloud calls. All240 old receipt members and exact-source payloads match;
5118 old files protected except five task-ledger paths. Scientific source,
production evaluator,detector,cache,config and frozen bytes unchanged. Preserve
UNVALIDATED_SECURITY_MODEL,NOT_READY,frozen conflict,Objective C USER_STOPPED.
Stage B NOT_RUN; no final-test/held-out,promotion,external edits,commit/push.
Recommend A1,A2,B,C; complete deliverables and STOP.

Historical preparation for the same approved task follows:

2026-10-20 explicit user approval authorizes Stage A implementation and execution
only in results/mobility_parameter_sensitivity_20261020/. Startup protects5118
pre-existing project files and records the dirty fix/channel checkout and unchanged
HEAD49597cd766638bf1ab557776b6ff010dc29eb6e4. Four new implementation files;
no old scientific/source/cache/config/frozen changes. Stage B and new clouds prohibited.

validation/test_receipt.json:18 current deterministic mobility tests pass, including
small exhaustive DP checks, current-slot Greedy, Nt-lambda scaling, subset nesting,
configuration boundaries and no physical/cloud evaluator calls. validation/audit.json:
CURRENTLY_VERIFIED_PASS; all3000 baseline metric records and3000 paths reproduce
at all10 saved penalties;1000 independent cumulative Bellman checks. Input manifest
authenticates current233-source P1 and archived mask provenance; transfer boolean
masks only, never old optical SKR. Batch/plots/final independent verification pending.

Approved J10/20/40/60/80/100;v0/2.5/5/7.5/10/15/20/25;Nt5/10/15/20/25/30;
p.1/.2/.4/.6/.8;ell50/100/250/500/1000. Freeze absolute lambda0 and
9.468026677248516e-6,100 paired mission IDs,20s slots,Dref1000m,availability S>0.
Only lightweight P2/Greedy/DP; preserve UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen discrepancy,Objective C USER_STOPPED.
No Stage B,weather generation,physical SKR/Cw,final-test/held-out,external edits,
readiness/baseline/threshold promotion,commit or push.

## EVID-0199 - Eight saved-data comparative mobility figures

2026-10-20 completion of direct request 276fe769 and its continuation. New
artifacts only in results/manuscript_mobility_p1_p2_p3_20261019/analysis/
comparison_figures/: eight vector PDFs and PNGs at 350 dpi, actual-data
inventory, aggregate and paired CSVs, slot/cumulative/P1 data, plotted-point
trace, source map, English captions, Vietnamese interpretations and the
eight-question comparison_report_vi.md. Render and independent verification
sources are included. CURRENTLY_VERIFIED_PASS: 737 named assertions, 38 output
hashes and all 202 members of the original and analysis receipts unchanged.
Receipt validation_receipt.json SHA256:
89e3510949650756df66fc874671ff49f8d8fce7fdec848cb2893ba9df7cb05f.

Independent arithmetic verifies all 3000 mission metrics, 90000 selected-slot
values and all 514 primary plotted points against original arrays. All 2000
mission-wise DP objective comparisons pass within 1e-12; P2 distance is zero
and DP distance is non-increasing at the tested penalties. Means, sample SDs,
medians and Student-t95% intervals are checked; paired intervals reuse the
authenticated 20000 whole-mission bootstrap resamples, not a fresh simulation.
Actual images were viewed; visual_review.json binds the reviewed PNG hashes.
Styles are blue/circle Stationary, orange/dashed/square Greedy, red/triangle DP.
Lambda zero and all negative Uniform raw rates are retained; no smoothing.

Requested rounded lambda 9.46803e-6 is not exactly in the saved schedule. Use
the unchanged representative 9.468026677248516e-6; difference is
3.32275148422e-12 bits/use. Mean K gains are 4.1616192% over P2 and 2.695385%
over Greedy; mean U gains 3.0749782% and 4.4176593%, using ratio of paired
mission means. Strict U wins are 61/100 and 89/100. Figures 6/7 disclose
post-hoc mission 84; cumulative SKR sums are not physical secret-bit counts.
Recommend Figures 2,4,5,8. These eight figures do not include Fixed44 and do
not independently establish the earlier P2 versus fixed-reference gain.

Startup protects 5076 pre-existing project files; only the five task-ledger
paths may change. Scientific sources, evaluator, detector, configs, cached
moments, frozen model and old results remain byte-identical. No new physical
SKR, source moments, clouds or P1/P2/P3/Greedy calls. Prior 24/346/883 evidence
is historical and was not rerun or counted among the 737 current assertions.
UNVALIDATED_SECURITY_MODEL, NOT_READY_FOR_PUBLICATION_SCALE_RUNS, frozen hash
conflict and Objective C USER_STOPPED remain. No final-test/held-out access,
lifecycle/baseline/threshold promotion, external manuscript edit, commit/push.

## EVID-0198 - Saved-artifact quantitative mobility analysis

2026-10-19 request ff757cb9 authorizes analysis only,without optimizer/SKR/
source/cloud reruns. Deliver results/manuscript_mobility_p1_p2_p3_20261019/
analysis/report_analysis_vi.md,numerical_results_discussion_en.md,19CSV tables,
13vectorPDF/PNG350dpi pairs and analysis_receipt.json. CURRENTLY_VERIFIED_PASS:
883 independent arithmetic/coverage/bootstrap/provenance/figure/link checks.
57 output hashes;receipt SHA256 f95d5a3ee989c015b7677831d949e1f47b517955e4abce3e2b7bc6ab6d1fe798.
All145 original result hashes remain exact. Analysis startup protects5016 prior
project files;only five documentation ledgers may change. No physics imports
or optimizer calls;newSKR/newCw/newcloud counts all0. Old24tests/346checks are
hash-verified historical evidence,not tests rerun during this analysis.

P1 all100 locations retain MB(.125,8);meanK .00013724245947223157,
population spatialSD1.308760671071471e-5. MB runnerup(.15,8) everywhere;
gap4.3329612063554073e-7--4.5018478198787177e-7,or .2745848541--.3871016269%.
VA8 is catalog ceiling;small numerical gap is not a continuous optimum or
robustness proof for unswept optical parameters. Uniform best raw negative
everywhere;usable gain absolute only. Equal-VA8 saved comparison is separated
from independently VA-optimized family comparison.

P2 reference44 already exists in protocol as geometric reference(450,450)m;
its fixed-location metric is a clearly labeled post-analysis reconstruction,
not a preregistered operational baseline. MeanK .00008101245823018964 to
.00015024281866088824,+85.45643712475275% ratio of means;mean paired difference
.00006923036043069859. P2 selects34 locations;index40(50,450) and90(50,950)
each8/100. Mean availability .5806666667 to .9776666667;67 missions fully clear.
Symmetric algebraic decomposition attributes84.034519927% of mean gain to
availability,descriptive only. P2 is offline and uses complete cloud horizon.

At unchanged representative lambda9.468026677248516e-6: DP meanK gain over
P2=6.252534000939099e-6(+4.1616192086%),overGreedy=4.107440897879122e-6
(+2.6953849884%). MeanU gains4.6199338536731476e-6(+3.0749781553%) and
6.551869453152406e-6(+4.4176592560%). StrictU wins61/100 and89/100;rest tied
within1e-12. DP unpenalizedK lower thanGreedy in25/100,consistent with penalty.
Paired whole-mission percentile bootstrap20000,seed20261019,pointwise95% CI:
DeltaU/P2[3.577323009604003e-6,5.736504878817311e-6];DeltaU/Greedy
[4.9992010713305755e-6,8.460481589743572e-6]. No multiplicity/security inference.

DP travel nonincreasing for every mission;all stationary from testedlambda
.0003156008892416172=.1lambda_hi. Greedy has31 increasing-distance adjacent
transitions over25 missions;first-divergence saved local scores explain
finite-grid policy switching,not fresh cloud sampling. No universal bestlambda.
Post-hoc explanatory cases84(maxDP-P2U),9(equalmovingDP/Greedy),0(noDPUgain)
at fixedrepresentativelambda preserve the original mission0 illustration.
52/112DPmoves across38missions are immediately disadvantageous vsstaying;
all stored continuations have nonnegative residual gain versus freezing at
the previous point. InID84slot2,clear81→clear80 moves before21future blocked
slots at81. These are saved-path counterfactual sums,not new optimization.

33 missions with blockedP2 slots all have positiveDPUgain;mean9.8515249315e-6
versus2.0431800392e-6 among67fully-clearP2 missions. Seven zero-headroom cases
have no mobilitygain. Grouping/correlations/examples are exploratory,not
held-out/causal validation. Keep finitecatalog/grid,syntheticcompleteblockage,
neglectedtransit/reacquisition,uncalibrateddistancecost,offlineinformation and
mixed2D-MI/homodyne limitations. Preserve UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen discrepancy,ObjectiveC USER_STOPPED.
No original simulation/pipeline/cache/frozen/external manuscript edits or
training/test/final-test/held-out/publication evaluation,commit/push.

## EVID-0197 completion - Manuscript P1/P2/P3 and causal Greedy comparison

2026-10-19. CURRENTLY_VERIFIED_PASS in results/
manuscript_mobility_p1_p2_p3_20261019/validation/final_verification.json:
346 named saved-evidence checks plus exhaustive row/path assertions;145 hashed
artifacts. Receipt SHA256 f7615f65d174d7c2de34186fe5f2ac174994598937e7fd8286f8ba0acf015f0f.
Report report_vi.md, RUN.md, source/config/input/startup manifests and per-stage
producer byte snapshots provide implementation and execution traceability.

233 authenticated sources (197MB+36Uniform),100 positions,60 exact geometry
identities. P1 evaluated13980 distinct source/channel pairs,expanded23300 rows,
stored100 union maxima and200 family maxima; raw maximum before clipping.
Both30deg references reproduced before batch. Candidate-dependent noise,
GH16/32/64 and covariance checks passed; P1 max MI delta5.828670879282072e-16,
min uncertainty eigenvalue5.344268129729361e-6,max spectrum residual2.3092638912203256e-14.
Representative direct-PDF/full256-mixture/80vs110-digit entropy controls pass.
All100 selected sources are MB(nu=.125,VA=8); rawK range
.00011629627744942274--.00015780044462080858 bits/use. Uniform family usable
K=0 at100/100 positions; retain negative raw rates and catalog-boundary limits.

Scenario0 archived100 boolean cloud missions reused exactly, generator/input
hashes checked and seed IDs0,1,99 replayed. S=(~C)*Kstar exactly; complete
blockage does not call quantum evaluator. Penalties locked afterP1 before
trajectory solving: lambda_hi=.003156008892416172,representative
9.468026677248516e-6;missionID0 prechosen.1000DP+1000Greedy produce3000 metrics,
90000 slot rows,210 ordinary and60 paired statistics rows. All key sets,
source identities,metrics and Student-t95% CIs independently reconstructed.
Literal cumulative Nt-lambda Bellman1000 checks,max residual1.0842021724855044e-19;
DP objective dominance and nonincreasing flight with lambda passed.

At representative lambda,100mission meanK: P2=.00015024281866088824,
Greedy=.00015238791176394823,DP=.00015649535266182735 bits/use;mean distance
0,430.61018325352387,172.4329897790698m respectively. CIs and paired differences
are saved; positive mobility gain is not assumed mission by mission. In chosen
mission0 DP/P2 coincide stationary at index80;Greedy90→80 travels100m and has
higher meanSKR but lower penalized objective. No seed/lambda/path reselection.

Figure1 reuses6758 verified rows and adds465 evaluations for15 existing MB
sources:7223 source-angle rows at31 physical distances19--38km. GH winner
identity stable for Union/MB/Uniform at every angle. No newCw/AP/AO. Eleven
350dpiPNG/vectorPDF pairs and plot-dataCSV exported; all11 actual PNGs visually
reviewed, PDF raster-image absence/DPI and input/renderer hashes verified.
24 current scoped tests pass (18 manuscript+6 existing cloud); independent
backend,runner,plots and whole-change reviews approved. P1 runtime388.563s;
1000-pair comparison20.033s, excluding import/preflight/figure export overhead.

Preservation:4845 prior files unchanged;only five allowed task-ledger docs
changed out of4850 protected. Scientific helpers,old caches/results,external
manuscript and frozen spec unchanged. Retain UNVALIDATED_SECURITY_MODEL,
NOT_READY_FOR_PUBLICATION_SCALE_RUNS,frozen historical hash discrepancy and
ObjectiveC USER_STOPPED. Finite catalog/grid synthetic numerical evidence only;
P2/DP are offline benchmarks,Greedy causal. No training/test-data/final-test/
held-out/publication evaluation,baseline/threshold approval,commit or push.

## EVID-0197 preparation - Approved manuscript P1/P2/P3 and Greedy implementation

2026-10-19 direct user PLEASE IMPLEMENT THIS PLAN authorizes the previously
reviewed isolated diagnostic. Startup manifest protects all prior files and
the dirty worktree.233 exact sources,100 positions/60 unique geometries,
100 paired synthetic cloud missions and10 prescribed scaled penalties.
No numerical run has completed yet. Frozen hash conflict is preserved.
No production/scientific-kernel/old cache edit, new Cw/AP/AO, training/test-
data/final-test/held-out/publication access, ObjectiveC restart, commit/push.

## EVID-0196 completion - Fresh zenith-angle exact-catalog comparison

2026-10-19. results/skr_vs_zenith_angle_20261019/validation_report.md and
required PNG/vectorPDF/CSV outputs complete.31 fresh angles0:2:60deg,
36 Uniform+182 MB sources,6758 raw candidate evaluations. Source hashes,
ensemble PMF/geometry/VA=2nbar/support256 validated; no new Cw/AP/AO.
Channel233urad/Dr.08m recomputed from primitive geometry/HV/Gd and retained
[0,1] PDF at every angle; no distance-curve relabeling or moment renormalizing.
Normalized2D MI/component variance1+N, channel-only xi=.0186 and imported
homodyne nu3 unchanged. No interpolation or negative clipping.

Reference gate30deg precedes sweep: fixed MB K9.665799737511703e-5,
UniformVA.0475 K-4.850670994797474e-5, matching prior values within2e-13.
Best catalog MB at30deg(.125,8):K.00013951628857127992,+44.340139833267465%
versus fixed. Uniform positive at44:2:60deg; both MB schemes positive24:2:60.
All three remain positive at60deg/L38km. No positive-to-nonpositive transition
observed; no artificial operational bracket or unnecessary refinement. Negative-
to-positive entry brackets are[42,44]deg Uniform,[22,24]deg both MB (initial2deg
resolution, no interpolated crossing). Uniform tested peak52deg K.00010662595172733;
fixed/optimized MB peak48deg K.00024135717567699987/.0003421451103002522.
All three subsequently decline.60deg is only the investigated boundary.

7445 producer checks,9 numerical controls,280 saved-evidence checks PASS.
All6758 evaluations GH16/32/64:maximum MI delta6.062858548538941e-16;
min eig(Gamma+iOmega)2.150310047812697e-6;matrix spectrum delta<=2.8422e-14.
Closed-vs-direct PDF quadrature and80/110digit channel/entropy controls at
0/30/60deg pass. Full256-mixture kernel agrees with product tensor at all
three representative angles. near_zero_MI_convergence.csv records selected
near-zero controls. Both350dpi PNG layouts visually reviewed; vectorPDFs
verified. Layout-only render_figures.py/receipt uses saved CSV unchanged.

validation_receipt.json binds all outputs/producer/input/source roster and
verifies4802/4807 prior files unchanged; only five authorized task-ledger docs
changed. Catalog-limited best-tested only: UniformVA12 and MBVA8 reach their
respective catalog ceilings. No continuous/global or physical homodyne security
claim. Production/scientific/security source/config/old cache/frozen files
unchanged. UNVALIDATED_SECURITY_MODEL/NOT_READY/frozen hash conflict/ObjectiveC
USER_STOPPED remain. No training/test-data/final-test/held-out/publication,
baseline/threshold certification, external edit, commit or push. COMPLETE;STOP.

## EVID-0196 preparation - Requested zenith-angle finite-catalog comparison

2026-10-19 request874a2276 explicitly requests a fresh 0--60deg/2deg sweep,
Uniform VA and MB nu/VA finite-catalog selection, fixed MB(.165,5.475), direct
transition refinement <=.25deg and separate figures/tables. Startup manifest
protects all pre-existing files including both completed 20261019 diagnostics.
Reuse exact source moments only after payload/ensemble/hash verification.
No scientific run completed yet; reference30deg must pass before full sweep.
Frozen actual df83ea63...db78c15 differs from historical expected561fecc9...a7b1;
preserved diagnostic-only blocker. Production/lifecycle NOT_READY unchanged.

## EVID-0195 completion - Uniform exact-tested manuscript-style 2D optimization

2026-10-19. Report docs/UNIFORM_MANUSCRIPT_2D_OPTIMIZATION_VI.md; artifacts
results/uniform_manuscript_2d_optimization_20261019/.36 exact-tested candidates,
VA .02--12, comprising30 authenticated historical Uniform sources plus6 new
objective sources. A seventh new payload is the VA.05 source-parity control;
old/new Cw agree bitwise. New source1250/1450 rows retain256 modes and converge.
All raw Uniform K are negative. Best tested VA=.0475,
C=.15583351386208738,w=.0012545586980808594,
I_AB2D=1.6689494031578547e-5,betaI=1.585501932999962e-5,
chi=6.436172927797437e-5,K=-4.850670994797474e-5 bits/use.
Fixed MB reference unchanged K=9.665799737514629e-5;
DeltaK=MB-Uniform=.00014516470732312103; percentage omitted for negative Uniform.

188 producer checks and6 independent numerical prechecks pass. GH16/32/64
maximum MI difference3.7868132566308554e-16. Best original MB full tensor2D
kernel residual<=1.318322079106593e-16; no1D switch or1/2 factor. Independent
matrix symplectic/uncertainty checks pass for36/36; best entropy80/110dps stable.
Same fixed channel/moments/noise/normalization at every VA; no Cw/SKR interpolation.
Four PNG350dpi/vectorPDF figures, three mandatory layouts visually reviewed;
all negative values/zero lines retained. Full candidate, source, convergence,
comparison, protocol/environment and saved-result verification artifacts exist.

Scope BEST_CURRENT_EXACT_TESTED_CANDIDATE_ONLY, no global/continuous certificate
or physical homodyne security proof. UNVALIDATED_SECURITY_MODEL/NOT_READY/frozen
hash conflict/ObjectiveC USER_STOPPED remain. Validation protects4702 prior files:
4697 unchanged, only five task-ledger documents updated. Production/source/
optics/config/cache/frozen specs and all MB artifacts unchanged. No MB optimization,
training/test-data/final-test/held-out/publication/baseline-threshold certification,
ObjectiveC restart, external manuscript edit, commit/push. Deliver and STOP.

## EVID-0195 preparation - Uniform-only exact-tested manuscript 2D search

2026-10-19 user request6b0f6694 explicitly authorizes Uniform VA optimization,
fresh exact Cw where absent, fixed MB reference and three diagnostic figures.
results/uniform_manuscript_2d_optimization_20261019/startup_manifest.json
protects4702 preexisting files including all MB recheck artifacts and dirty
worktree edits. Fixed channel recomputed once and matches MB at high precision.
All30 authenticated historical Uniform candidates freshly evaluated; raw K all
negative, preliminary best VA.05/K-4.8508380437604e-5. Source generation for8/12
and source-arithmetic parity control are RUNNING; no new Cw accepted yet.

search_protocol.json records adaptive reuse of all historical points, coarse
extension8/12, local .025/.075 then .0475/.0525. Exact source/kernel/unit checks
and full candidate/convergence ledger are separate from historical caches.
Six numerical prechecks pass for 2D-mixture factorization against original MB
kernel and diagonal-solve identity. Full source parity/convergence remain pending.
Source AP uses1050/1250/1450 and all256 modes; an isolated diagonal-system
solve replaces redundant LU only, no source/security/MI equation change.
Original preliminary12 probe stopped before an accepted result and replaced
by the isolated path; no partial source accepted. No MB optimization,
production/frozen/config/cache change or lifecycle/security promotion.
Numerical optimization only; NOT_READY_FOR_PUBLICATION_SCALE_RUNS remains.

EVID-0195 progress: source_parity_control.json verifies new diagonal-solve
Uniform VA.05 Cw bit-for-bit equal to the historical cached float64 values;
all1050/1250/1450 rows resolve256 modes, minimum~6.9e-950. Fresh8/12 sources
pass support and1250/1450 convergence, identical saved50-digit Cw. Their raw
K=-.00045325708129059984/-.00043364392506578346. Completed32-candidate
preflight verifies source hashes, Uniform identity and physical eigenvalues.
Four fixed refinements .025/.075/.0475/.0525 are being prepared with source
concurrency2, evaluations serial. An experimental FLINT matrix-kernel trial
was stopped without accepted output and is NOT_USED_FOR_ANY_CANDIDATE.
All reported sources retain the validated C4/diagonal-solve path. Orchestration
restart retained accepted sources and rejected partial work; artifacts record it.

## EVID-0194 - Explicit single-point manuscript homodyne/noise comparison

2026-10-19. User task fa11cb3c and supplied Copy_ (12).pdf SHA256
84e1ba495d7f57ea1147426eac9a38fbadf59bae5edc6d7f17b9e1b4c9f192cc authorize
one-point (nu_raw,VA)=(.165,5.475), corrected xi_n=xi_ch=.0186 and ideal R1/xi_det0.
Separate scripts/recheck_manuscript_homodyne_noise.py freshly computes PDF
Eq19/20 retained moments, normalized 2D Eq12 tensor GH16/32/64 and literal
homodyne Eq13/14 at70/100dps. Exact Cw cache/ensemble/catalog authenticated;
no source generation or interpolated moment/SKR. Report
docs/MANUSCRIPT_HOMODYNE_NOISE_RECHECK_VI.md; artifacts and validation receipt
results/manuscript_homodyne_noise_recheck_20261019/.

Numerical17 self-checks PASS; max MI quadrature difference7.915e-17, chi precision
residual4.435e-70. Primary explicit-cache-normalization hybrid MI=.001922199913607,
chi=.001729431920551503, raw K=+9.665799737514629e-5. Independent real-quadrature
MI=.0009610999568034853 gives raw K=-.0008163869615881919 with same homodyne chi.
Reference sign/magnitude reproduced; printed reference digits NOT reproduced.
Alternative unbroadened-aperture A0 diagnostic also does not match both numbers.
No coefficient is tuned to the reference; missing reference provenance remains.

Literal PDF/source compatibility FAILED: PDF VA=nbar/2 versus cache VA=2nbar;
same ensemble nbar2.7375 corresponds PDF VA1.36875. Relabeling existing Cw gives
nu2=.997405770245025 and is rejected without entropy clipping. Literal VA5.475
requires a different ensemble; no literal-point/security claim is made. PDF MB
gamma/nu and index notation, unspecified finite Nmax versus full-support Gram,
omitted HV/Gd closure and 2D-MI/homodyne measurement consistency remain explicit.
Raw retained PDF mass passes; no renormalization or detector/pure-loss noise added.

Startup branch fix/channel HEAD49597cd766638bf1ab557776b6ff010dc29eb6e4 clean;
4687 existing tracked files hash-bound. Initial receipt verifies all unchanged;
final receipt permits only five task-ledger documentation updates. Production
scientific/security source, defaults, source cache and frozen specs unchanged.
UNVALIDATED_SECURITY_MODEL/NOT_READY/frozen discrepancy/ObjectiveC USER_STOPPED
remain. No optimization/AP/AO/training/test-dataset/final-test/publication,
baseline/threshold approval, external edit, commit/push. Deliver and STOP.

## EVID-0179 - Separate manuscript-literal three-moment implementation

2026-10-12. User supplied manuscript (37), SHA256
9e7e1af3c218aa8136cf9c00e41309e84c083bab5f8be9735bf14b73e3a8ca95.
New src/manuscript_literal_3moments.py is outside the historical objective
identity's src/channel and src/cvqkd scans. New config/single-point entry/tests
and validation runner; existing source/channel/MI/Holevo/AO files unchanged.
results/manuscript_literal_3moments/implementation_validation_4/validation.json
records CURRENTLY_VERIFIED_PASS for implementation: 5 tests, 3.823s unittest,
3251 old/protected hashes unchanged, 26 historical contexts compatible,
original reference K=.07798099387393764 reproduced. Independent finite-domain
integrals match Eqs12--14 for rho0/.2; domain/source tampering fails closed.
Reference new-mode normalization FAILED: mass=.9841200272202841, discrepancy
-.015879972779715867; no renormalization. Covariance numerical validity PASS,
raw new K=-2.454774809836829, explicitly not an operational/security-certified
rate. Mapping/DM-MI/G_d gaps disclosed in MANUSCRIPT_LITERAL_3MOMENTS_REPORT_VI.md.
AP/AO/182-catalog/sweep/final-test NOT_RUN. Prior failed validation receipt
retained. Frozen historical hash discrepancy/lifecycle/Objective C stop unchanged.


## EVID-0178 - Objective C explicitly stopped by user

2026-10-11 21:59:57UTC+7: user says "dung". Verified controllerwrapperPID7132
and entire scientific tree terminated with taskkill/T/F. Two subsequent CIM
checks find zero ObjectiveC/source workers. user_stop_receipt.json records PIDs,
statusUSER_STOPPED,2395protectedhashesunchanged/catalog182/partialsource NOT accepted.
AP1(.16375,5.5) interrupted before validCw; nonewSKR/noStage2. CheckpointPID0.
Forcedcontrollerexit didnot execute outerSleepfinally; threadscoped requests die
withprocess, but independent powercfg/requests verification BLOCKED_BY_ENVIRONMENT
(administrator required). No finalactualJobreceipt is fabricated. STOP,no restart.


## EVID-0177 - Objective C182-source reconciliation and multi-start readiness

Launchruntime: controller16960/session5456,deadline2026-10-13T02:49:30.558738Z.
Stage1epoch0 five original paired-starts giveincumbent(.165,5.5),sameK,
iterations1/2/2/2/3/allSTAGNATED_IN_EXACT_CATALOG; recordedreferencecomparison/
fullcoordinatehistories. ActualanalysisJobemptyclosed/noACgap/SleeprestorePASS.
AP1(.16375,5.5)P2started2026-10-11T14:49:41.097352Z,worker26500live;
noCw/26SKR/finalJobreceipt yet. Protected2395hashes verified afterlaunch.


2026-10-11. ObjectiveB retry(.25,3.5) validatesC2.1937405622248556,
w1.340293816933285e-6,26SKRno gain,Jobempty/Sleeprestored/no worker. Reconciled
authority grid_timeout_retry_1/objective_checkpoint.json:182uniqueMBsources,
4732storedSKRs/51gridpoints at26distances. Old full31batch unchanged181/50.
ObjectiveC/preflight.json checks182identities/5pairedstarts/referenceincumbent/
ACSleep/protectedhashes.19testsPASS5.232s (test_objective_c,full51execution,
windowsSleepSafety,upperP1execution);diffcheckPASS. Source/evaluator/AO defaults
unchanged. Original multi-start distanceAO and actualJob supervisor reused;
additional convergence classification requires2closedstableiterations and
conditional relative1e-5/absolute1e-8. No totalerror enclosure or nu0 closure.
NoAP at preparation; currentcheckpoint/Jobreceipts supply runtime evidence.


## EVID-0176 - Explicit single grid-timeout retry readiness

Launch confirmed: ONEattempt/controller12972/session57841, originalAPworker25592,
start13:01:23.378075Z on11Oct; totaldeadline15:01:12.222459Z. Checkpoint status
RUNNING_ONE_EXPLICIT_RETRY/APattempts1; no successful source or cleanup claim yet.

2026-10-11. Prior full_51_grid_exact_completion/final_report.json independently
shows31attempts/30success/1timeout,181sources/50gridpoints/1300gridrows/780newSKRs,
outerSleepreleased/actualJobs empty. No scientific worker remains before retry.
1953protected input hashes CURRENTLY_VERIFIED_PASS; catalog181 identities verified,
(.25,3.5) still absent. Exact key3b32f0756a22ddd4178afc72324bdfc0c33d84523a1c7d811baa84c7d27cd303;
binary64hex(0x1.0000000000000p-2,0x1.c000000000000p+1). Three fresh safeACsamples,
temporarySleepactivation/restorationPASS.17testsPASS5.271s: test_grid_timeout_retry,
test_full_51_grid_execution,test_windows_sleep_safe_supervision,
test_P1_upper_refinement_execution. gitdiffcheckPASS. Entry binding only; original
source/API/APprecision/internal3600s/quadrature/MI/Holevo/AO unchanged. Output
grid_timeout_retry_1/,ONE attempt/no additionalAP/noAO. Source/26SKR/finalcleanup
PENDING before launch; checkpoint and source/objective supervision receipts are
authoritative once created. Historical spec-hash discrepancy remains unchanged.

## EVID-0175 - Full31-source batch preflight PASS, AP0 at preparation

Runtime update2: p02(.16,5.) VALIDATED_SUCCESS,wall2146.282s,JobCPU2087.59375s,
C2.958039459769374,w8.496348575771721e-07;source provenance+26SKRs verified,
actual source/objectiveJobs emptyclosed. Catalog153/grid22of51/572gridrows;
referenceK.07777958771339188 below incumbent,adds L23km improvement.
Now10distance maxima23-29km improve versus initial151-source baseline.
Probe3(.16,6.5)startedUTC2026-10-10T16:29:42.666817+00:00,APattempts3.
1953protected hashes and p01 26row/equation integrity recheckedPASS;no science
changes,original36h deadline unchanged. See live checkpoint,not historicalcounts.

Runtime update: probe1(.16,4.5) VALIDATED_SUCCESS,wall2772.328s,
JobCPU2688.671875s,C2.704163082248768,w7.435643469462286e-07.
p01/source_checkpoint.json and validated_objectives.json contain valid
source provenance and26 exact SKRs; source/objective supervision receipts
both verify actualJobempty/closed,Sleep restoration,no power/watchdog abort.
Catalog152/grid21of51/546gridrows;refK.07722185905848489 below incumbent.
Full-catalog maxima improve at24,25,25.5,26,26.5,27,27.5,28,29km,only
finite evaluated maxima,ordering uncertified. Probe2(.16,5.) startedUTC
2026-10-10T15:53:53.281431+00:00. ControllerPID7536/session23677 remains
live under unchanged original36h absolute deadline. Do not duplicate/retry.

Date: 2026-10-10. Artifacts: results/theta10_D55_objective_B_numerical_skr_optimization/
full_51_grid_exact_completion/{preflight.json,protected_input_manifest.json,
batch_checkpoint.json,batch_execution_ledger.csv}. Initial151sources,20/51grid,
31missing and1953protected hashes verified. AC three stable samples and Sleep
activation/restoration PASS. New operational runner reuses original P1 source
child and Windows Job watchdog; no dummy gate/observer/profiler/science changes.
Scoped18 tests PASS5.344s;git diff --check PASS. Actual scientific Job cleanup
must be verified after each attempt. Historical frozen discrepancy unchanged;
NOT_READY_FOR_PUBLICATION_SCALE_RUNS remains.


## EVID-0174 - Two-level51-pair grid:20 cached,31 missing;exact-only figures

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_CACHE_ONLY_2D_GRID

Artifacts: results/theta10_D55_objective_B_numerical_skr_optimization/
two_level_2d_skr_grid/{parameter_grid_51.csv,exact_cache_coverage.csv,
existing_skr_grid_reference.csv,existing_skr_grid_26_distances.csv,
offgrid_existing_exact_candidates.csv,near_optimal_grid_candidates.csv,
missing_source_priority.csv,two_level_grid_report.md,grid_verification.json,
final_verification.json};grid_coverage/skr_landscape/near_optimal_region PNG/PDF.
Additional exact matrix/status CSVs,runtime evidence,next-batch proposal retained.
GridA30+GridB25-4=51 unique binary64 pairs;cached20,missing31,invalid0.
CoverageA11/30=36.6667%,B12/25=48%,union20/51=39.2157%;full51tableprinted.
SourceCw/cachekey/ensemble/provenance/settings verified,no approximate matching.
20reference grid rows/520grid26-distance rows+131off-gridpairs/3406rows preserve
all3926 objectives.806proposed combinations unavailable,not synthesized.
9nu x8VA matrix:20exact/31missing/21not-requested slots,all blank masks retained.
All stored MI/betaMI/Holevo/K/Cw independently matched,fullcatalog best used
perdistance. Refbestgrid=fullcatalog(.165,5.5),K.07798099387393764,gap0.
Nearreferencegrid1/offgrid8,neargrid26distance12;no continuous-optimum claim.
Three scatter-only figures actualnonuniform coordinates,400dpiPNG(3000x1839)
andPDF;nearplot separately marks/zooms off-grid samples. Visual checksPASS;
PDFheader/EOF/one-page structure checked,fullPDFparser BLOCKED_BY_ENVIRONMENT
(pypdf absent),no parser-pass claim. First own render draft archived unchanged
as two_level_2d_skr_grid_draft_1/;legend moved outside landscape data/no point hidden.
13scopedtestsPASS2.379s;1929input/protected hashes unchanged,19outputhashesverified.
FinalgridverificationSHA23f6691a7723bdd10e0ab0e7e39c3527f0ea8b4f2805aea0f8f0f8a1e81ac2eb.
Finalcacheexportwall9.219s/CPU8.984375s excludesdraft/tools/tests/agenttime.

Cost14unique successfulsourceJob timings35.225-53.3961min,mean41.6868min;
31source empirical-mean scenario21.5382h,sample envelope18.1996-27.5880h,
NOT bounds/predicted individual runtime/success guarantee. Failure/timeout
receipts retained separately;31h internal60min single-attempt allowance does
not guarantee completion/exclude supervisory overhead. CoveragepriorityA19,
B12,C0(newoptional refinement deferred). Small complementary nextbatch
(.15,3.5) broad emptyVAcolumn and(.165,6.) focusedincumbent-nu neighbor;
coverage rationale only,unknownK,NOT_AUTHORIZED. AP/newCw/newSKR/AO0,
originalscience/defaults/evaluator/AO/config/oldresults unchanged. Ordering
NUMERICALLY_UNCERTIFIED,NOT_READY/frozenhistoricalhash unchanged;STOP.

## EVID-0173 - Complete151-point reference listing and3926-row cache-only export

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_CACHE_ONLY_FULL_CATALOG

Artifacts: results/theta10_D55_objective_B_numerical_skr_optimization/
all_exact_skr_points/{all_151_points_reference.csv,
all_near_optimal_points_reference.csv,all_3926_points_26_distances.csv,
near_optimal_points_by_distance.csv,full_catalog_analysis.md,
relative_threshold_counts_reference.csv,catalog_verification.json,
final_verification.json}. New scripts/export_theta10_D55_all_exact_skr_points.py
reuses read-only provenance/catalog audit;5 new tests plus4 previous testsPASS,
9 total2.656s. Independently checked all3926 exported SKRs bit-equal to original
checkpoint,per-distancebest/gaps/relative fractions/classifications correct,
151distinct pairs/sourcekeys at eachdistance,zero missing combinations.
1921 input/protected hashes unchanged,including all previous analysis artifacts;
6 generated output hashes verified. Terminal printed all151 rows with all9
requested fields;independent captured-output check ranks1..151 complete.

Refbest(.165,5.5),K.07798099387393764. Relative loss<=1e-5 (0.001%) yields9
referencecandidates;threshold0.0001%/0.001%/0.01% counts4/9/17,includebest.
Largestacceptedreference deviations deltaNu.0006250000000000144,
deltaVA.025000000000000355;nu[.165,.16562500000000002],VA[5.475,5.525].
Near-optimal rows across26distances39;each uses own finite-catalog maximum.
All26 currentmaxima positive;testednonpositive-best branch yields UNDEFINED,
notdivision;negativecandidate SKR values preserved. Missing records explicitly
reportable,no invention. Full binary64 precision andcachekeys exported.
Exportwall3.719s/CPU3.515625s excludesagent/tests/reporting.
CatalogverificationSHA a2d2baf9016a1a5e499c89bd0066e516ba983d59ce048dca4125e0693f2b760d.
No AP/newCw/newSKR/AO/fit/interpolation/scientificcode/config changes;source
method/precision/quadrature/AO unchanged. Performance thresholds notcontinuous
optimality/errorbound;orderingNUMERICALLY_UNCERTIFIED. Frozenhash/lifecycle
unchanged,STOP after requested cache-only listing.

## EVID-0172 - Cache-only near-optimal SKR landscape:151 pairs,26 distances

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_CACHE_ONLY_ANALYSIS

Artifacts: results/theta10_D55_objective_B_numerical_skr_optimization/
near_optimal_skr_analysis/{near_optimal_skr_report.md,analysis_verification.json,
test_verification.json,top20_skr_reference.csv,near_equal_skr_points.csv,
closest_parameter_neighbors.csv,near_optimal_threshold_counts.csv,
best_vs_second_best_26_distances.csv,all151_skr_reference.csv,
known_P1_points.csv,nu_slice_by_skr.csv,nu_slice_by_parameter_distance.csv,
missing_coordinate_points.csv,compatible_objective_table_audit.csv}.
New stdlib analysis script reads the latest lower/minimal_run checkpoint only;
source provenance reuses the existing read-only helper.182 source files reconcile
to151 MB pairs (29Uniform excluded,2 consistent duplicate copies).3926 stored
objectives/26 model identities verified;73 objective tables cross-checked,
53444 repeated compatible rows,zero conflicts/additional compatible candidates.
1906 protected/input files unchanged,including original1870 and latest outputs.
No AP/newCw/newSKR/newAO/fit/interpolation/scientific/config changes.

Reference21.9393102292: rank1(.165,5.5),K.07798099387393764;
rank2(.165,5.496875),K.07798099350667076,deltaK3.6726688357191506e-10,
relative4.7096973932600884e-7%,deltaNu0,deltaVA.0031249999999998224.
Inclusive threshold counts1e-6/1e-7/1e-8/1e-9/1e-10:9/5/2/2/1,including best.
At1e-8 both are fixednu.165;at1e-6 eight fixednu points plusone nu-only
neighbor. Ten non-incumbent neighbors per coordinate,four side neighbors,
four suppliedP1 values andall20 fixedVA5.5 nu samples reported without rounding
before sorting. MissingP1/P2 requests explicitly MISSING,no estimatedK.
Best/second-distinct pair,gap,separation andnearcount reported atall26 distances;
only reference has2 within1e-8,other25 have1. StoredAO selection remainsmax26/26,
not anAO rerun. P1/P2 brackets/refinement/zero closures unchanged.

Retained accuracy audits report ERROR_UNBOUNDED; epsilon_opt1e-8 is NOT an
errorbound. Every ranking NUMERICALLY_UNCERTIFIED, no continuous plateau/global
maximum claim.4 scoped testsPASS2.563s; independent CSV arithmetic/hash checkPASS.
Analysis wall2.281s/CPU2.21875s excludes tests/agent/reporting. Top20 and26-distance
tables printed in terminal. Producer/helper/test/input/output hashes retained;
test_verification binds analysis_verification SHA
5142dc6c204f4d44a569a8199201152ab6e48ae0580d71fb1e03dad4b2fba759.
Historical frozenhash discrepancy/NOT_READY unchanged. Taskcomplete,STOP.

## EVID-0171 - ONE lower P1 complete; bracket25% narrower, catalog151 no gains; STOP

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_FINITE_CATALOG_ONLY

Artifacts: b2_P1_lower_refinement/minimal_run/objective_B_progress.md,
P1_bracket_update.md, source_result.json, final_report.json, final_verification.json,
reference_P1_comparison.csv, new_exact_skr_26_distances.csv and test_verification.json
under results/theta10_D55_objective_B_numerical_skr_optimization/.
ONE(.165,5.496875) succeeds,no timeout/retry/additionalP1/P2. Original AP gives
C3.209726318326182,w1.0213661080792113e-6,support256/provenanceVERIFIED,
precision1050/1250/1450/internal3600unchanged. SourceAPI2536.594s,
sourceJob2542.312s/CPU2450.875s,postJob104.531s/CPU101.171875s;
controller2659.453s,Jobs+controllerCPU2566.703125s excluding audit/tests/tooling.
Clock09:56:43.362245Z->11:56:43.362245Z,final_cleanup records reporting/cleanup.
Both actualJobs0active/closed,allSleep restored,no watchdog or power/suspendabort,
no scoped scientific worker;1870 protectedhashes unchanged.

Independent verification3900 oldrows/26 channelidentities unchanged,26 new exact
SKR rows,catalog150->151 from182files/29Uniform/2MBduplicates countedonce.
Original129starts/283cycles/618coordinates,selectedactualAOmax26/26,gains0/
closures0;20individualstagnated/109unresolvedboundary. Reference lowerprobe
K.07798099350667076,incumbent(.165,5.5),K.07798099387393764 unchanged,
delta-3.6726688357191506e-10,not certified total-K ordering. Exact fourpoint
comparison saved. ActualP1[5.496875,5.50625],width.009374999999999467,25%narrower,
radius.006249999999999645 unchanged. One exactdependency/zero newlycompleted
pairedlevels. FIRST next(.165,5.4984375),SECOND(.165,5.503125),bothmissing/notrun.
Conditional fixed-best13pairedlevels/14loopvisits estimate,notguarantee;
cap4/missingmoments/P2/outerclosure/totalKdiscrimination unresolved.

8prelaunchtestsPASS1.543s,67postrunregressionsPASS26.549s. New noautoAP test
corrected to check no mkdir instead of assuming outputs remain absent; original
prelaunch bytes archived/hash-matched. Original numerical producers untouched.
No source/evaluator/precision/quadrature/MI/Holevo/AO/default/model change,
dummy/infrastructure/profiler/observer redesign,oldartifact/ObjectiveA overwrite,
continuous/global certificate or lifecycle promotion. STOP, budget closed.

## EVID-0170 - Fresh approved ONE lower P1 started; original source/controller reused

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_PRELAUNCH; SOURCE_RUNNING_RESULT_PENDING

Fresh explicit approval ONE(.165,5.496875),120total/90outer/internal60 unchanged/
30reserve/no retry/otherP1/P2. b2_P1_lower_refinement/execution_readiness.json
records8 testsPASS1.543s,1856 protected hashes unchanged, stableAC/Sleep restored
in prelaunch. New scientific binding entry delegates source_child/main/supervisor
to unchanged validated upper entry; only pair/I-O/clock and150->151 objective
bookkeeping differ. No new evaluator/observer/profiler/Windows diagnostic logic.
minimal_run/execution_authorization.json: origin09:56:43.362245Z,
deadline11:56:43.362245Z,controller20712. Source_attempt1 starts09:56:49.308926Z,
supervisor5394.047s/internal3600. Original full_support_c4_worker actual26280
observed running. SourceCw/SKR/cache-onlyAO/finalJobempty/Sleep cleanup PENDING.
No completion/convergence/lifecycle claim; old science/defaults preserved.

## EVID-0169 - Lower P1 scientific preflight complete; fresh execution confirmation pending

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_SCIENTIFIC_PREFLIGHT_ONLY_AP_NOT_RUN

Artifacts: results/theta10_D55_objective_B_numerical_skr_optimization/
b2_P1_lower_refinement/scientific_preflight.md, objective_B_progress.md,
P1_bracket_update.md, catalog_reconciliation.json, confirmed_candidate.json,
live_reference_searches.json, preflight_verification.json and regression_verification.json.
New user's attached task requires fresh execution confirmation after preflight;
confirmation requested, not received. Previous upper budget closed/not reused.
150 unique compatible MB pairs independently reconciled from181 cachefiles;
29Uniform excluded,2 consistent duplicateMB copies countedonce. All3900 saved
metrics/26 channels/129 original savedstarts/26 ranked maxima checked, not freshAO.
Two live original cache-only coordinate calls reproduce selected-final histories.
P1[5.49375,5.50625],best(.165,5.5),K.07798099387393764. Genuine FIRST required
lower(.165,5.496875),hex0x1.5fccccccccccdp+2,key9b0e009b708f2099ccf64c1bfdcf1d6d121cf2e85f59a93f5ca6cda53c2e7db3,
sourceabsent; SECOND(.165,5.503125) not authorized. P2 unresolved/0closures.
Width~.0125/radius~.00625 versus1e-6: conditional fixed-best balanced estimate
13 paired levels/14 loopvisits, not guarantee; unchanged cap4/missing sources
block current call. No forced bracket change or unknownK interpolation.
65 regressions PASS22.326s,1856 protected hashes unchanged; current stableAC/
temporarySleep/restoration PASS. No native dummy gate or new Windows observer/
profiler infrastructure. AP/newCw/SKR/fullAO0; actualAPJob readiness must be
checked after approval, not claimed from preparation. Source/evaluator/defaults/
AO/model unchanged, oldscience preserved, historicalfreeze/NOT_READY unchanged.

## EVID-0168 - ONE upper P1 exact source complete; catalog150 unchanged maxima; STOP

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_FINITE_CATALOG_ONLY

Artifacts: results/theta10_D55_objective_B_numerical_skr_optimization/
b2_P1_upper_refinement/minimal_run/scientific_report.md, final_report.json,
final_verification.json, source_result.json, new_exact_skr_26_distances.csv,
optimized_skr_26_distances.csv, old_vs_new_skr.csv and reference_P1_refinement.csv.
Unchanged validated entry executes ONE(.165,5.50625), success/no timeout/retry/
otherAP/P2. Original AP route yields C3.214470263936996,w1.0319626288646324e-6,
support256/provenance VERIFIED/precision1050-1250-1450/internal3600s unchanged.
SourceAPI3090.110s; sourceJob3097.672s/CPU2998.953125s; postJob36.797s/CPU35.5s;
controller3146.937s, measured jobs+controllerCPU3049.1875s (audit/tests excluded).
Origin08:25:01.613412Z;120min totaldeadline10:25:01.613412Z; independent validation
3352.268s <7200s. Final reporting/cleanup clock recorded in final_cleanup.json.

Catalog149->150; independently181 cachefiles/152MBfiles representing150 unique
pairs/29Uniform.26 new original-SKR rows,3874 old rows/26 channel identities
unchanged,1825 protected hashes unchanged. Original129starts/283iterations/
618coordinates; selected actual AO terminals match independent catalog maxima
26/26,0 selected gains/coordinate closures. Individualstatuses20stagnated/
109unresolvedboundary. Reference incumbent(.165,5.5),K.07798099387393764 unchanged;
probeK.07798095622951573,delta-3.7644421913007875e-8.22km old(.165,5.475),
K.07661740491526092 unchanged. P1 exact bracket[5.49375,5.50625] one-third
narrower; one new upper dependency/0 complete paired levels. Next original
FIRST(.165,5.496875),SECOND(.165,5.503125), both missing; P2 unchanged/missing.
TotalK discrimination/continuous/global/outer closure NOT_ESTABLISHED.

10 prelaunch tests PASS;63 post-run regressions PASS~10.96s. Actual two Job
receipts verify0active/closed/no watchdog/power gap; nested/outerSleep restored,
scoped scientific processes absent. Original source/evaluator/precision/
quadrature/MI/Holevo/AO/model/defaults unchanged. Old artifacts preserved;
no dummy gate or new observer/profiler infrastructure. STOP, no further AP/P2,
frozen historical discrepancy and NOT_READY lifecycle unchanged.

## EVID-0167 - Fresh approved upper P1 attempt started through validated entry

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_PRELAUNCH; SOURCE_RUNNING_RESULT_PENDING

Fresh explicit ONE(.165,5.50625) approval; original controller unchanged, no
dummy gate. Output b2_P1_upper_refinement/minimal_run/, origin08:25:01.613412Z,
controllerPID21580, totaldeadline10:25:01.613412Z. Runtime authorization,
native_preflight and source_attempt_started.json record one attempt08:25:10.905624Z,
supervisor5390.703s/internal3600s unchanged/reserve1800s, no retry/otherAP/P2.
10 scoped prelaunch tests PASS3.028s;1809 protected inputs/current producer hashes
unchanged; target absent before run. StableAC1/noncritical, temporarySleep lease
acquired/restored during prelaunch and acquired for run. Actual worker Job cleanup
is mandatory at phase end. Source Cw/SKR/AO and final cleanup are PENDING, not
claimed PASS. Original scientific defaults and NOT_READY lifecycle unchanged.

## EVID-0166 - Redundant dummy gate removed; actual Job cleanup verified; AP NOT_RUN

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_SCOPED_INFRASTRUCTURE_TESTS_AP_NOT_RUN

Artifact: results/theta10_D55_objective_B_numerical_skr_optimization/
b2_P1_upper_refinement/infrastructure_cleanup/verification.json and report.md.
Removed active upper controller's embedded dummy harness/CLI/prelaunch PID gate
and receipt dependencies. Archived failed controller/test bytes match original
manifest; old failure/results/manifests preserved, not retroactively promoted.
Original shared supervisor/AC watchdog/Sleep/internal3600s timeout unchanged.
Actual worker Job now requires ActiveProcesses=0 before CloseHandle, with bounded
termination/accounting polling inside existing wall allowance; unverifiable
cleanup records failure and blocks continuation. No observer/profiler redesign.

64 scoped tests PASS15.943s, including native normal-root-exit/live-descendant
and timeout cases: Job0 active/closed, Sleep restored, no watchdog; negative
cleanup and no-automatic-AP tests PASS. Integration tests are NOT scientific AP.
All1809 protected inputs unchanged; old failed1825 manifest differs only at two
authorized current controller/test paths, exact historical copies archived;
other1823 entries unchanged. Scientific source/postprocess/budget function ASTs
unchanged. No active scoped scientific workers. AP/source/SKR/fullAO0. New future
minimal_run/ and target source absent. Catalog149/refK.07798099387393764/P1 bracket
[5.49375,5.5125]/0closures unchanged. Upper(.165,5.50625) execution path tested,
conditional on fresh approval/live safeguards; no current AP authority or run.
Frozen historical discrepancy and NOT_READY lifecycle unchanged.

## EVID-0165 - Upper controller stopped at native dummy cleanup gate;AP not invoked

Date: 2026-10-10

Status: FAILED_NATIVE_PREFLIGHT_AP_NOT_RUN; CURRENTLY_VERIFIED_PASS_POST_ABORT_CLEANUP

Approved entry runs ONCE, origin07:31:20.756551Z, then STOPPED_PREFLIGHT_FAILURE_NO_AP
after16.172s/controllerCPU6.3125s. Error AssertionError:Dummy tree escaped occurs
at immediate root/child process-handle assertion AFTER dummy supervisor. Dummy
receipt return124/deadline9s inside12s limit/6 processes/2.578125s JobCPU, no AC
error/gap/watchdog thread; outer/nested Sleep release verified. No sourceattempt/
source result/cache payload, APattempts0/timeout0/retry0. No26-distance freshSKR/
AO or scientific progress. All original artifacts/failed producer retained.

Subsequent native recordedPIDs22384/24616/controller23760 and all scoped workers
absent;1825 protected hashes unchanged. No persistent Job escape proved. New entry
checks descendants immediately, whereas successful priorB2_A waited0.2s. Original
supervisor waits its launched root and closes Job but not every descendant handle.
Asynchronous teardown race is PLAUSIBLE_INFERENCE_NOT_PROVEN, not a measured
cause/timeline. Do not promote nativeFAIL toPASS from eventual absence alone.
Respect user's STOP-on-safety-failure: no controller/dummy/AP retry or runtime edit.
Future focused remedy would boundedly wait for recorded descendants within cleanup
allowance, native validate, and obtain new direction before AP. No observer project.

52 scoped module/artifact tests PASS9.550s, distinct from failed native gate.
diffcheckPASS. Catalog149/bestref(.165,5.5),K.07798099387393764 and22km results/
P1[5.49375,5.5125]/P2/0closures unchanged; upper(.165,5.50625) still missing,
alongside firstlower(.165,5.496875). No source/science/precision/quadrature/AO/
default/model/ObjectiveA changes or lifecycle/continuous/global promotion.
Frozen historical discrepancy/NOT_READY unchanged. Budget closed on safety stop.

Results b2_P1_upper_refinement/approved_run/:objective_B_progress.md, final_report.json,
execution_ledger.csv, dummy_supervision.json, abort_verification.json.
final_reportSHAa051ef17d2fc72678458635df496b2bfed03472e09af40544c8a0a9cf6f564ab;
abort_verificationSHAde4b28ffa124451ae0fb87a0586b5c49a17cbb417de92ad48123aec261268bb5.

## EVID-0164 - Approved one upper P1 attempt:entry tests PASS, native gate required

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_MODULE_TESTS_ONLY; APPROVED_PENDING_NATIVE_PREFLIGHT

User explicitly APPROVES one raw(.165,5.50625), total7200s, outer source<=5400s,
reserve1800s, original internal3600s unchanged, no retry/additionalAP/P2. New
run_theta10_D55_P1_upper_refinement.py reuses original source API/precision/
evaluator/AO/Sleep/Job supervisor.8 scope tests PASS1.494s; scientific preflight
EVID-0163 verifies149-source baseline/required upper key. New run artifacts will
be b2_P1_upper_refinement/approved_run/, new exact payload only parent/exact_source_cache/
to respect validated path limit; all preflight/old artifacts preserved.
Controller origin precedes imports; native stableAC/Sleep and same-entry dummy
Job deadline/tree cleanup must pass before source. No timeout interception,
observer/profiler or original scientific/default edit. On valid newCw evaluate
26 saved channels and run original multi-start/warm AO on baseline149+new1,
independently rank and report actual requests/statuses. On failure stop/no retry.
No result or runtime/native readiness claim yet; actual receipts authoritative.
Frozen historical discrepancy and NOT_READY lifecycle unchanged.

## EVID-0163 - P1 upper scientific preflight:149 identities reconciled, AP not run

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_SCIENTIFIC_PREFLIGHT_ONLY; AP_NOT_AUTHORIZED

New output objective_B_numerical_skr_optimization/b2_P1_upper_refinement/.
180 cachefiles individually verified and physical ensembles reconstructed:
151 positive-MB files/29Uniform files,149 unique MB binary64/canonical keys/
ensemble hashes.2 byte-identical(.2,2)/(.22,2) copies counted once,0 conflicting/
excluded/incompatible/incomplete records.147 baseline reconciles exactly with
PREEXISTING(.25,2) from exact_mb_asymptotic/B1 and NEW_B2_A(.165,5.49375).
Full149-source provenance roster/file hashes in catalog_reconciliation.json.
All3874 saved metrics/26 original channel identities and genuine129-start/618-
coordinate records independently validated; stored selected maxima26/26,0closures.
No fresh AP/moments/SKR/channel/full-AO execution, no interpolation.

Two LIVE original cache-only reference coordinate calls reproduce original
selected-final histories/brackets. P1[5.49375,5.5125],best5.5,K.07798099387393764;
stage1 requires5.496875 FIRST and5.50625 SECOND before checking missing rows.
Thus proposed upper(.165,5.50625) is genuinely required, not the full-bracket
midpoint or first request. Global source absent. Binary64 nu0x1.51eb851eb851fp-3,
VA0x1.6066666666666p+2, keydbb7a2a7024f84f97c455b0b3b564e9a307f369b362f80e055dfbf1e5d49497f.
Source_missing blocks before inner4 cap; paired completed levels0/P2 unchanged.

Proposed fresh120min total/90min outer source ceiling/30min reserve/ONE attempt
is NOT approved. Original fallback timeout3600s remains; an outer90min ceiling
does NOT extend AP fallback beyond60min. No timeout override, retry, other AP,
P2/cap16 or old-budget reuse. Fresh native Job launch readiness must be repeated
AFTER explicit approval; not claimed from old receipt. Current3AC samples and
temporary native Sleep acquire/release PASS, restored, no matching worker.
50 scoped tests PASS9.609s/1809 protected hashes unchanged/diffcheckPASS.
All science/precision/quadrature/MI/Holevo/AO/defaults/ObjectiveA/artifacts preserved;
frozen historical mismatch/NOT_READY lifecycle unchanged.13 required answers in
objective_B_progress.md; new moment/SKR/comparison files pending, not fabricated.

preflight_verification.json SHA:b781075b85925da4d98eac5858591473773a3edd663ed4ff7ef92bb520abdb62
regression_verification.json SHA:713e471c3bb94fe8d6fb2b5b66fe97f65b3bbc1fc98e3a7e1617974c65ba7b4b

## EVID-0162 - One original AP source completed; recovered original149-source AO

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_SINGLE_SOURCE_AND_FINITE_CATALOG_ONLY

Approved B2 raw(.165,5.49375) succeeds: C3.2081449662247756,w1.017877140191374e-06,
original AP/fullsupport256/precision1050-1250-1450. Source Job3039.063s wall/
2938.09375s CPU, one attempt/no timeout/retry/extra AP. New payload in
objective_B_numerical_skr_optimization/b2_A/ has verified binary64/code/settings.
Original postprocess fails ONLY on strict JSON encoding of unchanged positive
Infinity radius_of_curvature_m metadata. Retain original partialCSV/traceback/
final_report broad abort label; receipts prove source success, not AC or AP failure.
Separate postprocess_recovery/ reuses original evaluator/AO with newAP forbidden,
changes output storage only, permits +Infinity ONLY for radius metadata. SAME
05:44:15.276385Z origin/06:59:15.276385Z overall deadline, no clock reset.

149 compatible sources=147baseline+1PREEXISTING(.25,2)+1newAP,3874 metrics,
26 unchanged channel identities.52 objective calls in recovery plus2 duplicated
20km calls in failed postprocess, no duplicated AP. Genuine original129 starts/
283cycles/618coordinates select independently ranked maxima26/26;59/129 individual
maximum matches,0 terminal changes/SKR gains/closures. Reference(.165,5.5),
K.07798099387393764; newpointK.07798098033334322, gap1.3540594423488983e-8
not accuracy-certified.22km(.165,5.475),K.07661740491526092 unchanged. P1 gains
one exact lower neighbor, bracket[5.49375,5.5125]25% narrower, not a complete paired
refinement level. Next actual(.165,5.496875)/(.165,5.50625); P2 unchanged/missing.

RecoveryJob37.484s wall/36.65625s CPU, completes3310.265s after original origin.
Measured Jobs+controllersCPU2999.9375s includes dummy/failed postprocess, excludes
tests/tooling/docCPU. Final verification06:46:58.1133983Z, UTC-derived overallwall
3762.8370133s (<4500s), offset-aware timestamps.48 scoped tests PASS8.347s,
independent3874-metric/channel/source/genuine-iteration/ranking checks included;
1767 protected hashes unchanged, no native matching worker, all Sleep leases
restored/watchdogs gone, no AC abort/gap, Job deadlines/diffcheckPASS.
No new figure because selected data unchanged; ObjectiveA/old artifacts/science/
precision/quadrature/AO/defaults untouched. Level1 finite-catalog only; totalK
discrimination/continuous/multistart/global/outer completion not established.
Frozen historical discrepancy/lifecycle NOT_READY unchanged. No extra AP authority.

Key hashes: source3e5658e673dac26bcad014087a2bcae4a6b84f5d93c58b3e70c105819ab09f4b;
CSVf432dc703676eb54cfe22c2e18d5ec58ab530ff22e7a908e971f6b987fb47167;
reporta0a1bcb0ae49b538dd1a71a372343637e73b30c62673666fb41a34dbc7471dac;
finalverificationc5857f43029ec3a8733a0318c38a865f15e333575a81a477a8bd94c78c6844ba.
Full hashes/14 scientific answers/runtime/next exact keys in b2_A/objective_B_summary.md,
postprocess_recovery/final_verification.json and targeted_exact_probe_plan.csv.
Subsequent final_cleanup.json at06:52:19.4821017Z records overall4084.2057167s
UTC wall (68m04s), still <4500s; all1767 protected and41 output/producer hashes
unchanged, no native matching workers. Documentation finalized within same budget.

## EVID-0161 - Approved one-attempt original-method B2 pilot RUNNING

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_PREFLIGHT; SOURCE_RUNNING_NO_RESULT_YET

User "chạy" approves the immediately preceding ONE(.165,5.49375)75min total/
60min source/15min reserve proposal. New output objective_B_numerical_skr_optimization/
b2_A/ holds persistent execution_authorization/protected manifest/preflight and
source_attempt_started receipts. Origin2026-10-10T05:44:15.276385Z, overall deadline
06:59:15.276385Z; source starts05:44:30.664849Z with3584.610s shortened ceiling,
approximately06:44:15Z. Controller13960, source tree23872/15528/15704/22980
observed native processes; last child runs original full_support_c4_worker.py
directly, no profile/observer worker. Original source API/precision1050-1250-1450/
quadrature/science/AO/defaults unchanged. No old budgets reused or retries/other AP.

11 scoped budget/power/B1 tests PASS before controller; native same-entry dummy
Job timeout/whole root+child cleanup PASS, original aggregate CPU accounting,
verified AC samples and nested Sleep leases. Longest generated source path218
chars within preflight bound247. Lease held for campaign, existing watcher enforces
ACunsafe/poll-gap/deadline termination and finally cleanup. If unsafe stop entire
attempt; no instrumentation development. Source internal3600s timeout unchanged;
outer limit shorter to preserve900s processing/cleanup. Protected old/B1/ObjectiveA
bytes verified. On validCw only, evaluate original26 channels and original AO on
149-source catalog (baseline147+preexisting outside1+newAP1), independently rank
and preserve actual statuses/requests. No moment/result/optimality claim yet.
Frozen historical discrepancy/lifecycle NOT_READY unchanged. Live receipts,
not this running snapshot, govern completion/safety and remaining budget.

## EVID-0160 - Objective B1 live coordinate reconstruction and focused AP proposal

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_B1_PREPARATION_ONLY; B2_NOT_AUTHORIZED

Attachmentc0ca2a36 authorizes B1 reconstruction/preparation, expressly STOP before
AP/fresh-budget approval. New results/theta10_D55_objective_B_numerical_skr_optimization/
contains7 requested focused files plus compact verification/regression JSONs.
Original live reference P1/P2 calls use147 restored metrics; histories/brackets
match saved searches, zero fresh evaluations within those calls. P1 missing
(.165,5.49375)/(.165,5.50625), bracket[5.4875,5.5125]; P2 missing(.16375,5.5)/
(.16531250000000003,5.5), bracket[.1625,.16562500000000002]; stage1 missing,0closures.
No AP/new source, full AO/distance sweep, source/evaluator/default change, observer
or profiling development. Current power readAC1 is one sample, not runtime readiness.

All179 repository source-cache payloads checked,0 incompatible;148 unique positive
compatible sources include PREEXISTING(.25,2) outside baseline147. One original
reference evaluator call on its existing Cw/saved channel yields K.06321019816401585,
delta-.014770795709921791, not an improvement. Reference best remains raw(.165,5.5),
K.07798099387393764 among148; other25 distances keep historical147-source scope,
baseline26matches/3822 metrics preserved. Genuine multi-start baseline59/129 matches,
reference4/5;nu0=.8 ends(.4,3),K.06912585821984563 with coverage/boundary blockers,
not a proven basin. Strongest claimLevel1 stored finite-catalog maximum; gap7.83448e-8
accuracy unresolved, no total source/MI/Holevo/K error bound. J4 insufficient from
current radii under fixed-incumbent14/12 halving assumption; brackets/maps restart
but persistent exact catalog can seed tighter future calls with new valid sources.

Next minimum proposal ONE fresh P1(.165,5.49375) attempt75min total/60min maximum
source/15min processing-cleanup reserve; actual source deadline shortened by
preflight/remaining total. Raw binary64 cachekeydb17b04f...ae59 exact in planCSV.
Other3 points are inventory, not included approval. Original unprofiled fallback
has3600s inner limit; no hidden outer-only extension or profiling-worker launch.
Reuse original API+existing AC/Sleep/Job supervision only after fresh native minimal
preflight; not currently end-to-end AP-ready. Latest A339.265s monitoring abort/
329.828125JobCPU separated from numerical timeout; no auto retry. Expanded J16
experiment proposed only/separate authority. Full scientific answers tied to14Qs.

44 scoped tests/diffPASS;1757 protected hashes and2 additional provenance receipts
unchanged, ObjectiveA preserved. Verification SHA256:
41a0292caab5f9dcb929d30f609ffc7ef2c5909433e9e97b1798fdaeac419958.
Frozen historicalhash discrepancy PREEXISTING_UNCHANGED/lifecycle NOT_READY remain.

## EVID-0159 - Objective A joint-optimization manuscript and standalone Overleaf package

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_WRITING_STATIC_ONLY; COMPILE_NOT_VERIFIED

Attachment525d3c8c authorizes writing/integration/consistency/build only, no new
AO/SKR/source/observer calculations and STOP before Objective B. New
results/theta10_D55_ao_manuscript_finalization/ contains all8 requested outputs,
two supplementary LaTeX tables, five byte-identical existing figure PDFs, two
byte-identical small CSVs and objective_A_overleaf.zip (118639bytes/19 files).
Existing article standalone master is the only manuscript master found; no
full-paper/IEEEtran/bibliography source discovered. Integration into that absent
full master is NOT_VERIFIED. New article wrapper previews P1(5)/P2(6)/stop(7)
using explicitly documented counter offset2, not fabricated original-paper evidence.
Original known labels retained; Algorithm1 uses consistent previous-nu/new-VA
indexing, original status/stopping/latch/multistart logic and fixed defaults.

Saved provenance/147 sources/3822 values/26 maxima/129 starts/283 baseline cycles
checked. All16 sensitivity configurations/416 rows/9856 coordinate calls checked:
selected values unchanged, epsilon1e-6 cycles279, no completed coordinates,
55 missing pairs,20 stagnation/109 unresolved per configuration. Safeguards not
accuracy/convergence guarantees. Compatible Uniform samples independently
cover26 stored points atnu0 but not full VA-boundary optimum. Five PDF inputs
copied unchanged; compact4-row main sensitivity table and16-row appendix,
26-parameter appendix/fullprecisionCSV. No old manuscript/result/science/defaults
overwritten; no evaluator/optimizer invoked. AP/AO/evaluator guards fail closed.

35 current scoped tests PASS; ZIP checksum/extraction/input graph/labels/braces/
environments/static numbering verified,1733 protected hashes unchanged, diffPASS.
No engine on PATH, no installation or remote compile; no manuscript PDF created.
Build/undefined macros/packages/actual numbering/layout/overfull boxes remain
NOT_VERIFIED. README specifies overleaf_main.tex/pdfLaTeX and official upload/
main/compiler instructions. Machine manuscript_validation.json SHA256:
0acea7ae7ac90a2651398acd79b13c699a74d47dcb91e00e90a65338b9b76b3b.
ZIP SHA256af885fe015495c0df58a333b5028fc477e2abd4f456b610570e8695157755c82.
verification_results.json records35 tests/current scope. Frozen historical
discrepancy/lifecycle NOT_READY unchanged; ObjectiveB NOT_RUN.

## EVID-0158 - Original-AO cache-only stopping sensitivity, sixteen configurations

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS; CONTINUOUS_CONVERGENCE_NOT_CERTIFIED

Attachment62a837d5 authorizes temporary Rmax/epsilon overrides only, without new
AP, physics/security changes, inner-search changes or overwriting older results.
New results/theta10_D55_ao_stopping_parameter_sensitivity/ contains all14 requested
deliverables plus genuine per-setting JSONs, iteration CSV and validation/manifest.
147 compatible sources/3822 objective rows retain original provenance. Original
AO replay first exactly reproduces129 starts/283 iterations, histories, terminal
states and26 finite-catalog maxima. Each of16 settings uses its own warm chain.
Overall2064 starts/4512 iterations/9856 coordinate calls. Selected pairs/K and
all individual terminal pairs/K unchanged at all tested settings; selected matches
maximum26/26. Caps4/6/8/10: no cap termination, max actual4. Eps1e-6:279 cycles,
125 zero-increment incomplete stops; eps1e-7/8/9:283 cycles/129 such stops.
Each setting:20 STAGNATED_IN_EXACT_CATALOG/109 UNRESOLVED_BOUNDARY,129 starts
missing-source blocked, zero completed coordinate calls, same55 missing sources.
Four22km starts stop one cycle earlier at eps1e-6 (deltaK5.488961496435962e-7),
without changing terminal values. Ref nu0=.8 remains(.4,3)/K.06912585821984563.

Per-setting AO-body calls/hits/missing:4447/3605/842 for eps<=1e-7,4371/3541/830
for1e-6; postchecks406/324/82. No new source or fresh SKR evaluation. Measured
16-setting wall322.89248490010505s/CPU308.15625s, report finalization11.833741599984933s/
11.03125s; initial setup/full-process clocks NOT_RECORDED after report-reader
schema KeyError, repaired only after16 saved checkpoints with no AO replay.
Original scientific/AO files/settings unchanged, overrides restored;1591 protected
hashes unchanged.30 scoped tests/diffPASS, two vector PDFs/400dpi PNGs visually
reviewed; epsilon axislog10. LaTeX versions141/296 whitespace words/staticPASS;
compile NOT_RUN_NO_LOCAL_ENGINE. Scientific validation SHA256:
4e9eecfd1fbea96d1a612c5b4bf53eccb93b622c25be675637799833d2880fc9.
Classification BASELINE_PARAMETERS_ONLY_COMPUTATIONAL_SAFEGUARDS: finite-cache
invariance is not continuous convergence, global optimality or absolute K accuracy.
Frozen discrepancy PREEXISTING_UNCHANGED/lifecycle NOT_READY unchanged.

## EVID-0157 - Focused AO scientific deliverables from verified147-source saved data

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_SAVED_DATA_EXPORT; CONTINUOUS_OPTIMUM_NOT_CERTIFIED

Attachmentd27e299e authorizes scientific analysis/Algorithm1/manuscript/figures,
explicitly no newAP or observer engineering. New focused output
results/theta10_D55_ao_final_scientific_results/ has all13 main deliverables,
Overleaf main, four reference/22km exact-coordinate plot pairs and compact
scientific CSV/JSON evidence. No source/channel/MI/Holevo/objective/AO rerun;
original evaluator/precision/quadrature/algorithm/settings unchanged. Data
identities/ensemblekeys/sourceprovenance/decomposition rechecked,147MB/3822rows/
26distances/129actualstarts/283outerupdates/618alignedcoordinatecalls preserved.
Independent full-catalog maximum equals selected AO result26/26;0closures.
Only59/129individualterminals hitcatalogmax,0distances unanimous acrossstarts;
20stagnation/109unresolvedboundary states. Reference4/5best(.165,5.5),
K.07798099387393764,runnerupgap7.834476867252249e-8;nu0.8 stops(.4,3),
K.06912585821984563 withmissing(.4,1.5)/(.2,3),not a convergedbasinproof.
22km best(.165,5.475),K.07661740491526092; itsnu slice hasoneevaluatedpoint.

Algorithm1 and Englishjointsection matchinitialization,positive-onlynu domain,
allavailablepointselection,endpoint halving/doubling cap3,pairedmidpoints cap4,
radius1e-6/epsilon1e-8/outer6,earlierunresolvedlatch/stopping/classification.
Theorynu>=0versuscode>0/wholeKerror/remotedomain andrefinementlimits remainopen.
Conditional14P1/12P2fixedincumbenthalvings are planningcounts,not newiterations.
Targetedprobes are conditionalrequests only; no executionauthority/AP granted.

Sevenfigures visually checked;sevenonepagevectorPDFs parsedusingavailable
systempypdf,0rasterobjects,PNG400dpi. Maincomparison standardbase10log,
onlypositiveactualsamples: Uniform7ends25km,MB26eachthrough40km; raw78rows
preserved inthree_scheme_exact_data.csv,nointerpolation/crossing/abs/zero.
Originalfixedbinarypair(.2,1.3833230302980657) unchanged. SelectedAO exceeds
fixedMB onall26samples;reference ratio1.4800609772150557,40km1.3683590388984217
fromstoredvalues only. Historiesplots haveactualP1halfsteps, no paddediterations.

27currentscopedregressions/diffPASS,1561protectedhashes unchanged. LaTeXbraces/
environments/input/figurepaths checked; localcompile BLOCKED_BY_ENVIRONMENT
(no pdflatex/xelatex/lualatex/tectonic); Overleafmain/packages/snippets supplied.
Scientific_validation.json bindsproducer/inputhashes,counts/tests/scope;compact
ao_numerical_validation.md/final_scientific_summary.md contain scientificclaims.
Producer scripts/export_theta10_D55_ao_scientific_results.py;
tests/test_ao_scientific_export.py. No scientific/frozen/lifecycle/training/
finaltest/baseline/threshold approval changed;historicalfrozenhash discrepancy
PREEXISTING_UNCHANGED,NOT_READY_FOR_PUBLICATION_SCALE_RUNS unchanged.

## EVID-0156 - Path-fixed A safely stopped on lost heartbeat; partial real AP preserved

Date: 2026-10-10

Status: STOPPED_WATCHDOG_ABORT_FINAL_VERIFIED_NO_RETRY

EVID-0155 preflight was genuinePASS, but actual AP monitoring failed later.
One A attempt, Jobwall339.265s/JobCPU329.828125s/fiveprocesses/return125,
power_watch reason POWER_CHECK_FAILED: OBSERVER_MONITORING_HEARTBEAT_LOST.
No AC loss, recorded schedulergap, source deadline, numerical failure or retry.
Job termination succeeded; watchdog/wholetree gone; Sleep restored. Origin/
deadlines unchanged; controllerfinish705.179007s, saved finalaudit995.36s from
01:14:24.465780Z, inside9000s. ExecuteparentCPU6.78125s/nativepreflightJobCPU
7.546875s/auditparent.375s measured separately; inclusive campaignCPU not
measured because repair/regression child CPU excluded.

Original longpath overflow resolved for generated paths:134 actualfileoperation
checks max247chars (conservative250), staging+mapping+verifiedtransfer PASS.
8 realpath/v2 nativefixtures PASS,53 finalcurrentregressions/diffPASS,
1561 protected hashes unchanged. Nevertheless production shortduration dummy
coverage did not establish durable concurrent-reader atomic publication.
31 committed AP snapshots/31heartbeatlines, wall305.375s/processCPU297.203125s.
Temporary snapshot32 is fully written at315.531s/CPU307s but uncommitted;
not counted as a valid published snapshot. No recorded observer exception:
watcher's error retained in memory and forcedstop prevents shutdown persistence.
Unchanged atomic writer with a held reader on dummyfile reproduces PermissionError
(WinError5), sameold/temp pattern, succeeds afterreaderclose. Consistent with
replace contention; exact production exception/lock holder NOT_CAPTURED, so
causal attribution remains inference. No observer/source repair after this run.

Actual original APmain/1050digitrow executed, only PARTIAL_AP_STAGE_INTERVAL:
completedGram1call23.890625exclusiveCPU,eigen4calls169.390625,LU2calls50.34375;
thirdLU open. No completedprecisionrow/1250/1450/fullprofile. Eigensystem leads
only completed observed subset, not fullsource bottleneck. BOTTLENECK_NOT_LOCALIZED;
collectorCPU.078125s partial, no independently measured totalinstrument overhead.

0 validnewCw/sources/metrics/channel/security/newAO; catalog147/3822 unchanged,
old ref/22km max unchanged,0 newP1steps/bracketshrink/bestchange/closures.
FreshAO NOT_RUN because sourcevalidity condition unmet; saved26/26 only.
P1 missing(.165,5.49375),(.165,5.50625); P2(.16375,5.5)/
(.16531250000000003,5.5) plus stopping/error/boundary gaps remain.

All15 requested outputs present under observer_v2_recovery/path_fixed_probe_A/,
failure CSV placeholders explicitly NOT_RUN, no inventedCw/K. Savedbaseline26
table copied byteidentically as baseline_147_source_26_distance_SAVED_ONLY.csv.
29staging files including uncommitted32 hash-verified in staging_archive/ then
only verified per-file copies removed, not recursively; data recoverable there.
Final artifacts final_answers.md, final_saved_verification.json,
heartbeat_abort_audit.json, final_regression_tests.json, transfer_verification.json,
run_report.md/json and source_supervision.json. Final audit producer
scripts/audit_path_fixed_probe_A.py is saved-only/dummy persistence, no AP/SKR/AO.
Original science/precision/quadrature/context/MI/Holevo/AO/sourcekeys/settings
unchanged; no interpolation/unapprovedAP/registry/permanentpower change;
frozen historicalhash PREEXISTING_UNCHANGED, NOT_READY lifecycle unchanged.

## EVID-0155 - Short-path production preflight PASS; fresh one-A pilot running

Date: 2026-10-10

Status: CURRENTLY_VERIFIED_PASS_FOR_PREFLIGHT; SOURCE_A_RUNNING

Explicit attachment40a340bf-7abf-43a6-a977-2c9b707270c1 authorizes path-only
repair/production preflight and exactly one new A(.165,5.49375) attempt if ready.
New persistent budget origin01:14:24.465780Z, deadline03:44:24.465780Z (9000s);
prep deadline01:59:24.465780Z (2700s), AP<=4500s, final reserve>=1800s.
Initialization/execute phases retain the same origin, never reset/reuse oldbudget.
No B/P2/other source/retry. Old scientific/evaluator/observer-v2 producer bytes
preserved. Thin observer_v2_short_path_entry binds mapped prefix to original
v2 production gate and delegates original main/precision/context/math/hooks.

New output observer_v2_recovery/path_fixed_probe_A/. Production staging
C:/aoobs/p3c613a8ebe/obs/a; per-run exclusive ASCII directory, short names,
hash-bound full binary64/key/long scientific identity mapping. Original source
cache remains repository/exact_source_cache with unchanged full key. Conservative
250-character maximum includes temp/rename normalization. Actual create/fsync/
read/atomicreplace/rename/hash/delete and archive-transfer controls PASS on
generated production paths, not character counts only. Existing new-run budget/
manifest preserved byte-identically. No registry/longpath/powerplan changes.

53 current scoped regressions/diffPASS. Eight native Job dummy cases PASS using
same mapped production path generator/wrapper: productionprefixa repeated5
snapshots, normal, disabled, instrumentation failure, numerical failure,
deadline, simulatedAC loss, watchdoggap. Original context/hooks restored,
descendants contained/cleaned, Sleep restored. Dummy data quarantined/preserved
then cleared from live A prefix so actual heartbeat cannot be stale. Separate
preflighted fallback captures typed-sidecar persistence exceptions.

147 compatible source provenance reverified, candidateA absent, protected inputs
verified; AC stable1/battery96 and Sleep/Job/watchdog gates passed. Actual A
started~01:20:27Z, source absolute deadline02:35:27.896676Z, first real v2 AP
snapshot01:20:32.778354Z. One attempt consumed; no C,w/newSKR/newAO yet.
Profile validity/bottleneck/overhead and scientific gains remain NOT_YET_KNOWN.
Existing147/3822/ref/22km/26savedmatches/0closures remain baseline only.

Authoritative live artifacts budget.json, production_path_preflight.csv,
observer_v2_integration_tests.csv, regression_tests.json, readiness.json,
execution_authorization.json, execution_status.json, execution_ledger.csv,
path_manifest.json, protected_input_manifest.json, source_A.log and staging
obs/a_stage_snapshot.json. Producers run_path_fixed_probe_A.py and
observer_v2_short_path_entry.py; tests test_observer_short_paths.py. Original
source/AO reused, no interpolation/settings/model/frozen/lifecycle promotion.
Historical frozen hash discrepancy remains PREEXISTING_UNCHANGED and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS unchanged.

## EVID-0154 - Approved observer-v2 controlled A pilot stopped: pathname persistence failure

Date: 2026-10-10

Status: STOPPED_INSTRUMENTATION_FAILURE_VERIFIED_NO_RETRY

Fresh explicit user authority: total90min from controller origin, A<=75min,
reserve15min, exactly1attempt(.165,5.49375), no B/P2/retry/oldbudget reuse.
Only guarded observer_v2_recovery_entry.py production entry was launched;
old overnight-v1 controller was neither imported nor executed. Original
source evaluator/request/precision1050/1250/1450 and science/AO settings unchanged.
Binary64 pair/key/request hash bound in execution_authorization.json under
observer_v2_recovery/controlled_probe_A_20261010/.

Origin01:02:33.946327Z; totaldeadline02:32:33.946327Z; source deadline
02:17:33.946327Z, actual source limit4485.880392s after preflight/reserve.
13 preflight regressions and three native dummy Job deadline/AC-loss/gap cases
PASS. Stable AC1/battery96, Sleep active, native Job tree containment verified.
Source Job4.234s/3.875CPU seconds/five processes; controller stopped19.687s
after origin. Recorded controller+source JobCPU8.375s excludes preflight/test
child Jobs and subsequent separate audit CPU, not inclusive campaign CPU.

Source classification INSTRUMENTATION_FAILURE, not numerical failure/timeout.
Windows LongPathsEnabled=0; ordinary initial snapshot temporary pathname265
characters and failed result sidecar temporary pathname264. Parent exists;
unchanged atomic writer succeeds on short ordinary pathname and same long
extended pathname, fails on ordinary long pathname in quarantined dummy controls.
Observer initialization snapshot precedes original AP main; failed result-sidecar
write masks first persistence exception. No real AP stage observations or C,w.
Readiness/preflight fixtures exercised short paths, not this production path length;
unit/native PASS is not a production persistence PASS. No Windows setting changed.

0 valid sources/0 source timeouts/1 instrumentation abort, cache147 unchanged,
0 new metric/channel/security/AO runs. Saved baseline table copied byte-identically
as baseline_147_sources_26_distances_UNCHANGED.csv, NOT fresh SKR. Original saved
AO still matches catalog26/26; fresh AO NOT_RUN because source-success condition
was not met. Reference old(.165,5.5),K.07798099387393764;22km(.165,5.475),
K.07661740491526092. P1 bracket[5.4875,5.5125] unchanged,0 new steps/closures;
still paired missing5.49375 and5.50625. P2 moments/stopping/error/boundary gaps
remain. No numerical/global optimum claim or full-run AP profiling/overhead.

49 current scoped regressions and gitdiffcheckPASS;1523 protected inputs unchanged;
separate saved audit completed179.285406s from same controller origin, within90min.
Job closed, watchdog gone, no worker, temporary Sleep restored; no retry/B/P2.
All old scientific artifacts preserved. FINAL_MODEL_SPEC historical hash discrepancy
PREEXISTING_UNCHANGED; lifecycle NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

Artifacts: controlled_probe_A_20261010/execution_authorization.json,
execution_ledger.json, source_supervision.json, source_result.json, source_A.log,
pilot_report.json/md, path_length_failure_audit.json, final_regression_tests.json,
native_safety_preflight.json, final_validation.json, final_conclusions.md,
baseline_147_sources_26_distances_UNCHANGED.csv, session_handoff_before_pilot.md.
Producers: scripts/run_controlled_observer_v2_probe_A.py,
scripts/audit_controlled_probe_A_failure.py; test_controlled_observer_v2_pilot.py.
No active observer/source producer repair performed after failure.

## EVID-0153 - Observer v2 recovery: controlled-pilot readiness, no AP authorized

Date: 2026-10-10

Status: READY_FOR_CONTROLLED_AP_PILOT; CURRENTLY_VERIFIED_PASS FOR DUMMY/PREFLIGHT ONLY

User attachment31e6f96b-637b-4222-b3a2-25c098fe6543 authorizes execution
infrastructure/dummy/native-supervisor/provenance/cache-only diagnostics, NOT AP.
observer_v2_recovery/ contains all12 required artifacts plus dummy receipts,
regressions/context snapshots, source_provenance_validation.json and
final_saved_artifact_verification.json.0 AP/source/SKR/newAO invocations.

Prepared observer_v2_recovery_entry.py uses corrected observerv2 context reader,
calls original worker.main/JSON/input/precision/output with DUMMY numerical
leaves under actual original native supervisor. Fake fixture rows are explicitly
quarantined/non-scientific, never source cache. Original context object/dps/prec/
rounding/backend and all hooks restored; observer disabled gives identical dummy
outputs/calls. OwnercProfile7 snapshots retains late work/cumulative deltas;
stage heartbeats persist after first snapshot and retain OPEN intervals on kill.
Collector CPU measured by thread_time, numerical stage CPU processaggregate;
no full actualAP profile/equivalence claim. Legacyv1 invalid module.dps and old
overnight redirect preserved as forensic paths, excluded from new active entry.

Seven native worker cases plus NOT_RUN pass: normal and disabledSUCCESS,
instrumentation70/NUMERICAL71, deadline124/TIMEOUT, injectedAC125/AC_SAFETY_ABORT,
thread-selective simulated6.25s gap125/WATCHDOG_ABORT. Live child Job membership/
whole-tree cleanup, original temporarySleep restoration and no watchdog/orphan
verified. No physicalAC disconnect or OS suspend. Typed instrumentation errors
and explicit supervisor reasons replace generic numerical-failure classification
in prepared path; production --approved-ap guarded by fresh authority/nativeJob/
exactbinary64/cachekey/requesthash/deadline, NOT_RUN here.

46 current regressions PASS, gitdiffcheckPASS,1442 protected hashes unchanged.
All147 source caches revalidated by original provenance checker;26 objective
identity matrices/3822 stored metric decompositions/codehashes verified without
fresh numerical evaluation. Saved AO129starts/283iterations/maxima26/26,0 recorded
monotonicity violations beyond1e-8,0 closures/55 missingpairs, reference/22km
unchanged. Seven paired fixed-dummy overhead trials medianwall+2.544873%,
processCPU ratio0 at measured clock resolution, prospectivewall gate<=10%PASS;
this is not zero realAP overhead or an AP runtime prediction.

Proposed freshpilot90min TOTAL, A<=75min, reserve>=15min, exactly one source
(.165,5.49375)/keydb17b04f..., no auto retries/B/P2. Fresh explicitapproval and
repeat stableAC/Job/Sleep/provenance/noorphan checks required. A may narrow
one P1side or move bestVA; partner5.50625 remains conditional, not authorized.
WholeK error/global/domain/cap/frozen historicalhash/publication limitations unchanged.

Recovery reportSHA89b54c84e943bd3b4dce42e245d38f0dbb71df3148f98337d92d72419bf46cda;
prepared entrySHA48399c4a49ced570c34536433003e8f45a659c4961b394f35812d34a0d0dc33a;
recovery producerSHAa5e12662eca93398a1fb3b8f90f8f0c18db9bf4b583c7218e330f91c1b0428b6.

## EVID-0152 - Overnight stopped on new observer integration defect; no C,w produced

Date: 2026-10-09

Status: FAILED FOR PRODUCTION OBSERVER; CURRENTLY_VERIFIED_PASS FOR CACHE-ONLY FINAL AUDIT

Authoritative overnight_ao_run/ao_overnight_report.md/json and
production_failure_audit.json correct the raw generic failure classification.
Original raw_before_failure_audit_* files and all executed producers/receipts
are preserved. Controller17256/session57925 exited1, no AP/controller remains.
ProbeA launched once: NUMERICAL_FAILURE raw label, actual INSTRUMENTATION_FAILURE
at3.438wall/3.234375aggregateJobCPU. Observer getter used worker.mp.dps where
mpmath is a module; correct attribute is worker.mp.mp.dps. AttributeError occurred
before original AP Gram construction.0 success/0 timeout/0 ACwatchdogabort/
1 instrumentation failure/3 notrun; no retry or later AP after observability failure.
This defect was introduced in the new operational observer, not scientific code.
Initial39 dummy tests missed module/context integration; do not present them
as sufficient real-source observability validation.

Versioned overnight_source_observer_v2.py uses correct context accessor.
2 new real-mpmath-module DUMMY tests exercise original1050/1250/1450 contexts
with fake numerical operations and validate argument/result/call count/restore;
v2 AP NOT_RUN, no scientific state or calculation changed. First snapshot lifecycle
repair itself remains dummy-tested; no full AP-stage coverage or expensive
source-stage localization. BOTTLENECK_NOT_LOCALIZED; retained0.016s exception
snapshot/failed frames are NOT completed numerical stages.

BeforeA, actual originalAO129 starts/283 iterations independently matched147-row
catalog at26/26 using verified saved matrices.0 fresh source/SKR rows, no gains,
reference(.165,5.5),K.07798099387393764 and22km(.165,5.475),K.07661740491526092
unchanged. Both targeted P1/P2 brackets/missing sources unchanged,0 paired
refinements/coordinate closures;55 missing pairs. Four/five priority starts agree,
nu0=.8(.4,3.0) boundary-blocked. All17 requested artifacts/four genuine baseline
PNG/PDF pairs and actual Algorithm1 TeX present; TeX compilation NOT_RUN.

Final41 current tests PASS, gitdiffcheckPASS,1361 protected science/prior artifact
hashes unchanged. Controller wall680.313s inclrepair; total through final audit
1041.657s/28800, original23:44:48.165007Z deadline retained. Recorded Job+
controllerCPU62.671875s excludes independent repair/preflight/final-audit/tests.
Sleep fully restored2147483648, AC1/no gap during A, no permanent power change.
Source model/precision/quadrature/MI/directZminus/Holevo/AO settings and prior
Phase1/2A/diagnostic artifacts untouched. WholeK/error/global/domain/frozen
historical-hash/publication limitations unchanged. No AP continuation authority
in this failed-observer batch; stop and report as requested.

Executed controllerSHA17af6868be56f6cc71a547e25f3942b34cfe358d2997dd35c5bd8107e9843dac;
failed observerSHA8d53377b3f722815f7b549ff0f1cdc08cd72969f7c0114b9273f88f358727ddd;
dummy-corrected v2SHAeb99265cb616134dc7fda2fc481df808d73d62e4dc17fc9e926c4a3e019df583.

## EVID-0151 - Approved overnight observer repair and native safety preflight

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR PREFLIGHT; AP NOT YET LAUNCHED

User attachment6d52def4-2579-474b-bf60-c4bcec222f71 explicitly approves new
28800s total including repair/tests/source/objectives/AO/reports/cleanup,
900s final reserve, ordered A75min/Bconditional60min/C120min/Dconditional120min.
Operational instrumentation repair only; science/precision/quadrature/AO unchanged.
Authoritative overnight_ao_run/execution_authorization.json origin
15:44:48.165007Z(monotonic140860.343), absolute23:44:48.165007Z(169660.343).
Origin conservatively precedes actual execution controller to include repair,
no restart/reset or automatic resume after safety-abort.

New overnight_source_observer.py isolates lifecycle repair: owner-thread
cProfile snapshots dump and reenable immediately; dummy validates late work,
timestamps/cumulative deltas. Real AP uses lightweight wrappers around original
worker functions/stage calls,10s durable heartbeat, explicit OPEN intervals and
exclusive nested-stage accounting, no detailed full-call profile claim.
Original scientific worker/gram/source/security/AO files and older instrumentation
producers remain untouched. Existing probe timeout interception is reused to
extend AP per approved deadline without changing numeric policy.

overnight_ao_run/preflight_report.json at15:53:27Z CURRENTLY_VERIFIED_PASS:
39 scoped tests PASS, no worker, currentAC1/battery96, protected provenance PASS.
Native busy-parent/live-idle-child Job test real wall timeout124/fulltree cleanup;
native simulatedAC-loss125 safely stops entire tree, Sleep acquired/restored,
no watchdog left. Dummy benchmark cProfile medianoverhead.1574159, stage
.1466200 includes startup/disk costs of very short dummy; NOT an AP runtime
prediction or an AP speedup claim. Actual snapshot overhead will be recorded.
Baseline147/3822 and reference/22km saved values verified unchanged. No newC,w/K
yet; all four binary64 identities recorded in selected_exact_probes.csv.
Current lifecycle/frozen historicalhash blocker/wholeK error limits unchanged.

## EVID-0150 - Exact-source bottleneck diagnostic: collector truncation, unresolved late-stage cost

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR CACHE-ONLY DIAGNOSTIC; BOTTLENECK_NOT_LOCALIZED

Explicit diagnostic-only user authorization: inspect code/cache/logs, dummy
tests, plans; no AP, source/SKR/channel/AO rerun or execution-layer fix. Output
results/theta10_D55_ao_numerical_optimum_validation/source_bottleneck_diagnostic/
contains all13 requested files plus source/profiler/provenance/input/test records.
diagnostic_report.json SHA256
7e686428be9f321565ada31a542a2198ed02f8373b1edf4869d30cfb531e3580;
producer scripts/diagnose_theta10_D55_source_bottlenecks.py SHA256
da3c88aa20bf8241a6d0a526fa4099fd8d3b7d42931e4d0cd8262b05a7a3eb1e.

A(.165,5.49375):1799.031wall/1733.859375 aggregateJobCPU, safety-abort
Job125/gap15.578s/AC0; not numerical timeout. B(.16375,5.5):3595.75wall/
3469.96875CPU, internal instrumented AP timeout; wrapper exit0. C
(.16531250000000003,5.5):3595wall/3516.90625CPU, AP timeout/Job124, AC1/
no recorded gap. B power history and exact failed-source AP child PID/start-stop
times/resource/precision progress are NOT_RECORDED where absent, never invented.
High CPU ratios support expensive active work, not proof of numerical progress.

Retained profiles including successful(.165,5.5125) contain only~10s/one
_row/_sectors/zero recorded eighe calls. Original collector dump_stats invokes
stdlib create_stats->disable, and never reenables; dummy-thread reproduction
records before-dump work but not after-dump work. This verifies OBSERVABILITY
defect; full AP bottleneck still BOTTLENECK_NOT_LOCALIZED, not proof of a stall,
OOM, singularity or eighe/LU dominating the60min run. Original stage map and
potential expensive operations documented without altering scientific code.

Current P1 paired dependencies(.165,5.49375)/(.165,5.50625), P2
(.16375,5.5)/(.16531250000000003,5.5), exacthex retained. Original unchanged
best geometric radii.0125/.0025 need14/12 paired halvings to1e-6; inner cap4
cannot close current brackets in one call and fourth-stage tolerance is not
checked after execution. Outer6 does not guarantee24 stages under stagnation/
unresolved-history policy. Future exact cache prepopulation/replay is possible,
not implemented or authorized here. Partial AP checkpoint/resume unsupported;
existing profiles/ledgers resume campaigns, not mpmath numerical state.

147 sources/3822 stored objectives/current finite maxima26/26 unchanged.
Recommended Plan A(.165,5.49375) then conditional(.165,5.50625), proposed
60min each/130min total only after separate approval for observer improvements
and fresh compute. Dedicated Plan B upper-nu then conditional lower-nu120min
ceiling is a bounded investigation proposal, no runtime guarantee; instrumented
worker timeout-8 path, not an unintercepted3600s fallback, must be checked.
Plans NOT_RUN, operational improvements NOT_IMPLEMENTED,0 AP/SKR/AO workers.

36 current scoped tests PASS, git diff --check PASS,1340 protected hashes
unchanged including all prior Phase1/2A files and147 source provenance. Diagnostic
producer20.609s wall (not an AP campaign runtime). No model/security/moments/
precision/quadrature/AO settings/threshold/training/test access/baseline change.
Numerical ordering still error-unbounded, no continuous/global certificate;
historical frozen hash discrepancy unchanged, NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## EVID-0149 - Phase2A finished: one exact source, unchanged maxima, unresolved refinement

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR SAVED EXECUTION AND FINITE-CATALOG COMPARISON; CONTINUOUS OPTIMUM UNRESOLVED

Authoritative artifacts in results/theta10_D55_ao_numerical_optimum_validation/phase_2A/:
phase_2A_report.json, execution_ledger.csv, objective_checkpoint.json,
postprocess_report.json, independent_catalog_verification.csv,
coordinate_refinement_progress.csv, final_regression_tests.json,
completion_read_only_verification.json and phase_2A_final_conclusions.md.
All three authorized pairs attempted once: probe1 safety-aborted (raw
PROCESS_FAILURE/Job125, 15.578s monitoring gap and AC0); probe2(.165,5.5125)
completed with C=3.2176328023710283,w=1.0391362032418032e-6; probe3
(.16531250000000003,5.5) timed out. No retries or excluded Phase2B source.
Actual suspend versus scheduler delay is not distinguished for probe1.

Catalog146->147, 26 new exact objective rows, 3822 total. Original AO129 starts/
283 iterations matches independent catalog maximum26/26, deltaK exactly0
at every distance. Reference(.165,5.5),K=.07798099387393764;22km
(.165,5.475),K=.07661740491526092. Reference P1 bracket[5.4875,5.525]
narrows to[5.4875,5.5125], one upper midpoint measured, NOT a complete paired
stage; next VA5.49375/5.50625 missing. P2 unchanged with nu.16375/
.16531250000000003 missing. Zero newly completed selected directions;
618 searches remain312 boundary-open/306 source-blocked,55 missing pairs.
ORDERING_REPRODUCED_BUT_ERROR_UNBOUNDED, no continuous/global certificate.

Original deadline14:46:13.577171Z unchanged. Production/test processing ended
by14:34:25Z, measured10090.781s total wall including setup/stops/idle/cleanup.
Recorded Job+controllerCPU8088.203125s excludes independent setup/audit/test
process CPU.32 final regression tests PASS before deadline; four saved original
evaluator repeats bit-exact.1243 protected hashes unchanged, all workers exited,
Sleep request restored. Later usercontinue caused only read-only saved-artifact
inspection and documentation after budget expiry, not further scientific runs.

Producer hashes: run_theta10_D55_ao_phase2a.py
51c0ee8bdf9702a47cf3eceebd59bee778597c2db93635dd763c6f26dbfa4863;
continue_theta10_D55_ao_phase2a_after_ac.py
de20c01f84e3d61c00ee888755b24d1526c303a20a6864dd3cb39db66751af51.
Final report SHA2564065cd9dfd894fab78c57238f589a65680d7bdadf8f237a8431f3caaf66f6b80;
new-source26 CSV SHA256f493def3faedd210f39f8475eb222e6b9c6161d385ce64a0c9f2db178604b9a6;
selected26 CSV SHA256479c355013fb3662f5d9cf9ff4440012c8657f973ac83a24bd4329d9e242a189.
Eight PNG/PDF pairs produced in budget. Renderer numeric decoding only;
signed comparison CSV unchanged, positive-only base10 log figure Uniform25km,
both MB40km. Preparation selection CSV/stop audits remain historical snapshots;
execution ledger and final report are authoritative for actual outcomes.
No scientific formula/settings/frozen model, training/test access, baseline or
threshold approval changed. Frozen historical-hash discrepancy unchanged;
NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## EVID-0148 - Phase2A resumed only unattempted sources after live AC restoration

Date: 2026-10-09

Status: RUNNING_RESUMED_UNATTEMPTED_SCOPE; NO NEW SOURCE RESULT YET

Usercontinue; live12:42:48Z GetSystemPowerStatusAC1/battery96, no scientific
workers, originalcontroller6380dead,1202 protectedhashesverified.7405.391s
originalbudgetleft. No new3h approval/reset. Dedicated continuation delegates
originalsource worker/Job/Sleep/evaluator/AO, skips every attemptedkey and
asserts only probes2/3 pending. ContracttestPASS forskip/time-bound/originalAO.
Archive stoppedrootfiles/firstsource receipts before updatingliveledger;
acquireSleep/recheckAC/nativewall/childcleanup beforerealAP. Allscience/settings
unchanged; hardPhase2B/abortedprobe1 neverretried. Originaldeadline14:46:13Z,
480s processingreserve may shortenlastprobe. Sourcecounts unchanged untilvalid
receipt; finalold146vsnew independentcatalog/genuineAO/progresschecks required.
Renderer-only CSVfloatdecoding fixes categoricalaxes withoutchanginganymath or
inputCSV. Frozen-spec/publication/totalobjectiveerror boundaries unchanged.
Controller22548/session90612; probe2started12:46:11Z,3600s limit. NativeAC/
Sleep/Jobwall/idlechildcleanup currentlyPASS, AC1/battery96/leaseactive. Source1
safetyabort receipt preserved; only remaining3 conditional afterprobe2. Resume
producer continue_theta10_D55_ao_phase2a_after_ac.py SHA256
de20c01f84e3d61c00ee888755b24d1526c303a20a6864dd3cb39db66751af51.
Live sourceledger/probe2JSON authoritative; stoppedreport/audit snapshots
historical. No newC,w/SKR/continuousconvergence result yet.

## EVID-0147 - Phase2A safety stop on monitoring gap and AC0; no source completed

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR SAFETY-STOP AUDIT; BLOCKED_BY_ENVIRONMENT_AC_REQUIRED

Only approvedprobe1(.165,5.49375) attempted under3600s ceiling. Supervisor
terminated entireJob with125 after1799.031s wall/1733.859375s JobCPU.
Watchdog abort UNEXPECTED_SUSPEND_OR_SCHEDULER_GAP, measured15.578s pollgap;
lastpowerAC0, battery100. Actualmanualsuspend versus schedulerdelay is not
distinguished. This is SAFETY_ABORT, NOTtimeout or numericalfailure; raw
PROCESS_FAILURE status/receipt preserved.0success/0timeout/1safetyabort/2notrun.
No valid C,w/newsource/newSKR/AO recheck; catalog146 and storedreference
(.165,5.5),K=.07798099387393764/22km(.165,5.475),K=.07661740491526092
remain prior finite evidence. P1/P2 newsteps0/newclosures0. No fabricated gain/
continuous/global convergence or post-expansion Phase2B decision.

Controller6380/session54545 exited1; allPython workers terminated, outerSleep
state restored to2147483648. Innerlease restores its previouslyheld outer
request first; finalouterreceipt confirms completecleanup. No powerplan change.
Current audit12:27:13Z:AC0/battery100,8339.938s originalbudget left; no execution
on battery. Originalorigin11:46:13.577171Z/deadline14:46:13.577171Z unchanged,
notpaused/reset. Executionwall2266.781s includes setup/preflight/stopcleanup;
measuredJob+controllerCPU1741.8125s excludes separate setup/audit/testCPU.
Auditelapsed2460.062s includes laterverification. Native idleSleep prevention
passed/held; manualSleep/powerloss/scheduling gaps cannot be guaranteed absent.
Supervisor detectedgap/AC0 and correctlyfailed closed with fulltree termination.

Output phase_2A/phase_2A_report.md/json and safety_stop_audit.md/json contain
9 finalanswers and honest NOT_RUN/newmetrics unavailable. Probe1 rawreceipt,
sourceledger/profiles/log, preparation_snapshot and checkpoint_at_safety_stop
preserve executionhistory. HardPhase2B notrun, source1 neverretried.32 current
scopedtests/diffPASS;1202 protectedhashes unchanged. Safety auditor
scripts/audit_theta10_D55_phase2a_safety_stop.py SHA256
c0295447d7512a178d8a937ac23acadabb21a838f093213a74958c866e4da18c.
Executedwrapper51c0ee8b... unchanged. Verifiednumeric renderer prepared but NOT_RUN
because no finalAO/newsource data; no draftfigure represented as an updatedresult.

Stop until stableAC reconnected. Any continuation can consider only unattempted
probes2/3 inside SAMEoriginaldeadline after fresh safety/preflight/provenance,
not an automaticprobe1 retry or a new3h budget. Onceexpired, freshauthority is
required. Original physical/security/APprecision/quadrature/MI/Holevo/AO/settings
and old scientificartifacts unchanged; no train/test/baseline/threshold/lifecycle
change. Frozen-spec discrepancy and NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain.

## EVID-0146 - Explicit Phase2A execution approval; original three-source scope

Date: 2026-10-09

Status: RUNNING_APPROVED_PHASE2A; NO NEW SOURCE RESULT YET

User explicitly approves fresh10800s total including verification/processing/
cleanup, <=3600s source, max3 sequential, >=480s reserve, timeout continuation
only with safeAC/provenance/remainingtime, no automatic retries. Order:
(.165,5.49375),(.165,5.5125),(.16531250000000003,5.5). Hard(.16375,5.5)
excluded Phase2B. execution_authorization.json records origin11:46:13.577171Z,
monotonic126545.75/deadline137345.75; no budget reset or old authority reuse.
AC1/battery100/no scientific worker checked before setup. Dedicated wrapper
scripts/run_theta10_D55_ao_phase2a.py delegates originalAP worker/precision,
Sleep/nativeJob and evaluator/coordinate routines; separate new output overlay.
Original settings/model unchanged, three-source/budget/original-routine contract
test currentlyPASS. Native readiness will be checked before realAP. Preserve all
Stage1 root files in preparation_snapshot and protect them plus old1173 inputs.
Live ledger/probe records authoritative, historical pending report archived.
No completed source/newSKR/refinement/gain/convergence result inferred. Full
original129-start AO and independent newcatalog maxima only after probe outcomes.
Frozen-spec discrepancy/NOT_READY_FOR_PUBLICATION_SCALE_RUNS unchanged.

Live: controller6380/session54545, originalAP worker24332 for probe1 started
11:53:58Z,3600s limit. NativeJob wall/idlechild cleanup preflight PASS; AC1/pin100,
Sleep lease active. Executed producer SHA256
51c0ee8bdf9702a47cf3eceebd59bee778597c2db93635dd763c6f26dbfa4863.
Source_generation_ledger/probe JSON authoritative; oldpending files preserved
in preparation_snapshot. No newC,w/objectives yet. Verified numeric renderer
prepared separately to decode saved CSV floats before plotting (CSV strings
otherwise become categorical coordinates); no scientific or runningproducer edit.

## EVID-0145 - Phase2A preparation and native preflight; fresh AP approval pending

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR STAGE1; AWAITING_EXPLICIT_NEW_PHASE2A_AUTHORIZATION

New attachment authorizes preparation only and explicitly requires fresh budget
approval before AP. Prepared results/theta10_D55_ao_numerical_optimum_validation/
phase_2A/ with all14 requested paths. Execution-dependent CSVs are headers-only
or labeled baseline/NOT_RUN with blank new metrics, not fictitious results.
146 compatible MB sources/3796 objectives/26 stored finite maxima independently
verified via current original source/objective identities.178 compatible cache
files checked; none contains the3 sources. Original binary64 midpoint/ensemble/
source keys and genuine selected-reference dependencies match Phase1 inventory.

Order: (.165,5.49375) keydb17b04f09fb7555f681236d204ce658a95c1f413a3ab1b48cc2fefae322ae59;
(.165,5.5125) key6d4fda6bc30868ae691f2b091bddfc0fdd1e8b00373c2c7581a1aa964596a92a;
(.16531250000000003,5.5) key166137fde3766af677d0741fa2457da169a9f4ecfc38f53197856835a01a26e0.
Hardpair(.16375,5.5) excluded/reserved Phase2B. Prior3600s timeout retained;
post-Phase2A necessity/budget recommendation remains provisional, not executed.
Nu0=.8 baseline real histories/searches and storedUniformnu=0 comparisons saved
with explicit limits. No attraction-basin/global/domain-closure claim invented.

AC1/battery99 before/after. Two short ORIGINAL native Job dummy tests PASS:
approved2s/4s, measured1.5s/3.016s including cleanup, return124; live idle
descendant PID verified removed. Temporary ES_SYSTEM_REQUIRED active/restored
on owner thread, exception cleanup PASS; no global power-plan changes. No
scientific/orphan worker before/after or at final handoff. Short readiness test
does not guarantee future power or manual-Sleep immunity; recheck/reacquire
before every future authorized probe. Native supervisor/science bytes unchanged.

Proposed10800s total including postprocessing/cleanup, <=3600s per source,
max3 sequential,480s final reserve may shorten last source. No completed approval,
expired Batch3 budget reuse, AP/source/newK/AO call or retry. Catalog remains146,
0 new moments/objectives,0 claimed new coordinate closures. All old artifacts
protected.31 current scoped tests and diffcheck PASS;1173 hashes unchanged.
Producer scripts/prepare_theta10_D55_ao_phase2a.py SHA256
f504faa7f0bcc54e52ffce764d7debc93f3cf7a03f31d9a04cd95e09e9bcd163.
phase_2A_report.json SHA256
e84983e7a9e60a2a5d851d051babcd80975688c2fac868efc5083c9c0a93d2b3.
Preparation wall39.906s/controllerCPU19.34375s excludes subprocessCPU. No model/
precision/quadrature/MI/Holevo/AO/threshold/training/test/lifecycle change.
Frozen-spec historical-hash discrepancy PREEXISTING_UNCHANGED and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS persist. Stop for new explicit Phase2A
authorization; do not start Phase2B under Phase2A budget.

## EVID-0144 - Cache-only AO numerical-optimum validation; no continuous certificate

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR SAVED-RECORD AUDIT; PHASE1_COMPLETE_STOP_BEFORE_NEW_AP

Output results/theta10_D55_ao_numerical_optimum_validation/ contains all12
requested artifacts,8 PNG300dpi/vectorPDF pairs, full historical traces,
146-source provenance table,52 selected-coordinate diagnostics and55 prioritized
missing dependencies. Original146 MB sources/3796 saved objectives independently
restored with current source/objective identities; all26 AO finite maxima verified.
No new AP, channel generation, scientific objective or optimizer calls. Fixed-GH8
MI software test is separate from the saved scientific objective audit.

All129 recorded starts/283 iterations/618 searches aligned by actual fixed values,
bestK/status/event histories and inter-iteration propagation.0 monotonicity
violations under the code's1e-8 check (not a certified total-error bound).
Reference and22km4/5 starts agree; nu0=.8 ends(.4,3.0), lowerK. Both selected
reference searches are bracket-source blocked;22km P1 likewise, P2 singleton
nu=.165 atVA5.475 has missing lowerouter.0825 and opposite side unchecked.
312 boundary-open/306 bracket-missing calls;0 closed final directions. Actual
per-coordinate fresh/cache counts retained; requested calls only recorded per
run/distance, not invented at subproblem level. Historical versions never merged
into one fabricated trajectory or substituted for the146 checkpoint.

Current reference(.165,5.5),K=.07798099387393764;22km(.165,5.475),
K=.07661740491526092. Claim FINITE_CATALOG_MAXIMUM_ONLY. Mathematical nu>=0
target includes Uniform; implementation strictnu>0 gap explicitly documented.
178 compatible source-cache files inspected; none supplies missing55 pairs.
4 pairs advance one paired step in BOTH reference searches, not convergence:
(.165,5.49375),(.165,5.5125),(.16375,5.5),(.16531250000000003,5.5).
Lowernu has prior60min timeout. Secondary needs(.165,5.4625),
(.165,5.481249999999999),(.0825,5.475); first AC-aborted, no automatic retry.
Binary64 keys preserved. Other24 distances gated on stronger priority evidence.

Original innercap4 not reached in current calls, but current bracket radii require
conditional15/12 midpoint levels for VA/nu at reference with fixed best and
entry-check stages16/13. This is geometric reasoning, not an executed alternative
optimizer or certified stopping prediction. All baseline settings unchanged.
Six retained original-evaluator repeats checked delta0; candidate-specific AP
residuals discarded by old producer, wholeK error bound NOT_ESTABLISHED.
Algorithm1 accurately describes incomplete exact-tested updates, not ideal argmax.
TeX compilation NOT_RUN; figures visually inspected. Positive-only distance
renderer ends Uniform25km and bothMB40km; signed78-row CSV intact, base10log.
Historical fixedMB actualVA1.3833230302980657 discrepancy retained/disclosed.

38 current scoped regression tests and git diff --check PASS;1126 protected
file hashes unchanged, including prior artifacts/scientific/optimizer code.
Producer scripts/audit_theta10_D55_ao_numerical_optimum.py SHA256
0ac50c0a9c7cb35f942e4b58f6710865e5806a50b2d69d822a5a62c1c11d52a9.
ao_validation_report.json SHA256
aaf8dd872d67cc07a5615225e0491d599f98b1f956e85b946ab282734c29a17f.
Completed producer wall50.281s/controllerCPU22.4375s; regression-childCPU not
included. No Python worker remains. Scientific model/precision/quadrature/MI/
Holevo/AO/lifecycle unchanged. Frozen-spec historical-hash discrepancy remains
PREEXISTING_UNCHANGED. No training/test/baseline/threshold approval. Stop before
Phase2; no budget request or reuse of expired Batch3 authorization.

## EVID-0143 - Batch3 complete with146 sources; no maximum SKR improvement

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR FINITE-CATALOG/SAFETY VALIDATION; NO CONTINUOUS CERTIFICATE

Output targeted_expansion/batch_3/ has all13 requested paths plus independent
verification/reproducibility and original/resume stop snapshots. Probe1 power-
aborted once, not retried; probe2(.165,5.4875) COMPLETED_EXACT; probe3
(.16531250000000003,5.5) NOT_RUN_INSUFFICIENT_UNRESERVED_BUDGET.0 AP timeouts.
Final_selected CSV updated with actual outcomes; initial bytes copied to
final_selection_before_execution_status_update.csv and preserved snapshots.

New source C=3.204982206511816,w=1.0109632916527298e-6, exactrawkey
e0b4f67abe7e7514f95471b59f034e9e8e7eab34a8d29a4fc0824c1ade393c45.
Wall2177.703s/2190.664953s allocated; JobCPU2117.703125s. Source/provenance
verified by original1050/1250/1450 method; no precision/quadrature/formula change.
AC1 throughout resumed source, no polling gaps/abort. Source2 source entry alone
raises145->146;26 new exact objectives,3796 complete MB objective rows.

Independent exhaustive catalog audit confirms all26 maxima unchanged(deltaK0).
22km best(.165,5.475),K=.07661740491526092. Newsource runner-up K=
.07661723159351552,gap1.733217454003011e-7. Nearest evaluated VA neighbors
of5.475:5.45/5.4875,both lower. Lower midpoint5.4625 remains missing.
Reference21.9393102292km best(.165,5.5),K=.07798099387393764; newrunner-up
K=.07798091552916897,gap7.834476867252249e-8. No sampled-fit/global inference.

Original cache-only ALT_OPT rerun129 starts/283 iterations/618 coordinate calls,
maximum agreement26/26,312 open-boundary/306 bracket-source-missing. Selected
4 stagnated/22 unresolved;0 fully closed invocations or newly closed final
directions.55 unique missing pairs vs54 before: old5.4875 measured, new exact
midpoints5.481249999999999(at22) and5.49375(reference) requested. Different
coverage inventory is not a global convergence/regression metric. AtVA5.475
nu slice remains singleton.165, no new nu bracket because probe3 not run.

Independent verifier scripts/verify_completed_theta10_D55_mb_batch3.py SHA256
798e7e2ff98953efcaaf3f596c7c8bc3c49429ef3a644d7dbbce01b9cffe3dfe.
completed_independent_verification.json SHA256
89d17a03bc53ea97b12f61709b0024ea2e805762e16d21128957ec0cd6053bbc.
Six representative original-evaluator metric repeats from newC,w bit-exact;
ORDERING_REPRODUCED_BUT_ERROR_UNBOUNDED,total error bound NOT_ESTABLISHED.
36 final scoped tests/diff PASS;929 protected hashes unchanged. No Python
worker/controller remains; original Sleep state restored, no power-plan changes.

Unreset origin07:56:11Z/deadline10:56:11Z. Controller exited0 at10:49:22Z,
authorization wall10391.192873s including stopped/idle/preflight recovery;
resume wall2267.656s. Measured Jobs/controllers CPU4149.515625s (earliest
failed-preflight JobCPU and independent-test subprocess CPU not fully included).
Independent numerical audit completed10:51:15Z, before deadline. Final narrative/
status handoff written after10:56:11Z; do not claim whole interactive turn within
3h. No numerical/source/optimization calculation was started after deadline.
No additional AP under unused/expired budget. Further targeted work may serve
coverage/sensitivity only with new explicit scope/runtime approval, not promised
gain or convergence. Science/physics/security/AO/settings unchanged, no
interpolation/training/test access/lifecycle promotion. Frozen-spec blocker and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain unchanged.

## EVID-0142 - Batch3 resumed unattempted sources under original deadline

Date: 2026-10-09

Status: RUNNING; NO NEW SOURCE COMPLETION CLAIM

User says continue; live AC restored1, charging flag8. Original absolute
deadline10:56:11Z retained, no new3h budget. Probe1 power-abort not retried.
Controller26208/session50362 now attempts probe2(.165,5.4875), started10:11:40Z,
timeout2190.664953s<=3600s; AP23844 and original profiling worker only. Probe3
(.16531250000000003,5.5) remains conditional on remaining time after480s
AO/cleanup reserve.145 baseline/no completed new C,w or objective yet.

First no-AP resume preflight stopped because two busy dummy processes triggered
Windows Job aggregate CPU-time guard (3221225540) before wall timeout124.
Raw failed resume/safety-stop files preserved in checkpoint_before_AC_resume
and checkpoint_before_AC_resume_wall_preflight. New test isolates wall timeout
with one busy parent plus live idle child; unchanged supervisor still keeps
CPU guard enabled. Native wall deadline124, actual child PID/cleanup, AC and
Sleep restoration PASS at2s/4s. No production safety check or math was relaxed.
Official API explains sum-of-user-CPU job limit and default termination:
https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information

Live artifacts: source_generation_ledger.json, resume_active_power_preflight.json,
resume_native_wall_preflight.json, probe_results/e0b4f67a...json/prof/log.
run_report.json still contains stopped checkpoint until final resume report;
use live ledger/probe record, not its stale stopped status. No duplicate/AP1 retry.
Original producer d41204a... and failed resume5ccbdd... unchanged/hash-protected.
Current orchestration scripts/continue_theta10_D55_mb_batch3_after_ac.py SHA256
8cc27ec2b73e90d02884a783e8861d84a38b6533abaa97b8c3b64dd64935a4fa.
Pure resume budget/skip assertions and original Batch3 contract3 tests PASS.
No formulas/evaluator/precision/quadrature/MI/Holevo/ALT_OPT changes or
interpolation. Frozen-spec/publication restrictions and total-error limits remain.

## EVID-0141 - Approved Batch3 stopped safely on AC loss; no new exact source

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR SAFETY-STOP AUDIT; BLOCKED_BY_ENVIRONMENT_AC_REQUIRED

User explicitly approved new10800s total/3600s per source/max3 sequential,
timeout continuation without retries, order(.165,5.4625),(.165,5.4875),
(.16531250000000003,5.5). Original session origin07:56:11Z; deadline10:56:11Z
not reset after preflight recovery. Controller16568/session17086 exited1.
Native AC1/battery100, temporary Sleep lease and real single/descendant Job
deadline/cleanup preflight PASS. Earlier no-AP preflight failures archived in
batch_3_execution_preflight_failed_attempt_1/2, original snapshot bytes retained.
Only orchestration was corrected; science/provenance files unchanged.

Probe1 started07:59:40Z, aborted after1952.719s, JobCPU1926.453125s.
Returncode125, power_watch abort AC_LOST_OR_CRITICAL_BATTERY, actualac0,
termination_request_succeeded=true, no polling gaps, no watchdog remains.
Raw PROCESS_FAILURE is a POWER ABORT, not TIMEOUT or a mathematical failure.
0 successful/0 timeout/1 power-aborted source; no C,w committed. Probe2/3 NOT_RUN.
Catalog remains145 compatible MB pairs;0 new SKR/full AO, no new optimization
or numerical convergence claim. Old22km best remains(.165,5.475),
K=.07661740491526092, explicitly existing145-catalog evidence only.

Session active-stop wall2162.932809s includes carried-over preflight time;
measured current-controller plus JobCPU1937.28125s. Earlier failed-preflight
JobCPU not fully measured; do not present this measured sum as fully captured
CPU for every prior attempt. Stop did not pause/reset the authorization clock.
Audit09:59:11Z records elapsed authorization7380.183s and3419.817s remaining.
Live AC0/battery48; no Python workers, Sleep original state restored,885 protected
file hashes unchanged. Supervisor deadline compliance PASS, unsafe power rightly
stopped AP. Scientific formulas/precision/quadrature/MI/Holevo/ALT_OPT unchanged.

Artifacts targeted_expansion/batch_3/: source_generation_ledger.json,
probe_execution_ledger.csv, probe_results/9370909a...json/prof/log,
native_job_sleep_preflight.json, sleep_prevention_final_receipt.json,
run_report.md/json, safety_stop_audit.md/json, probe_execution_status_at_stop.csv.
Original no-result selection snapshots preserved. Do not fabricate full13
postprocessing outputs as completed when no valid source exists.
Producer scripts/run_theta10_D55_mb_batch3.py SHA256
d41204a0a5c606c593df4a2e4d9ff923dd455e831d9bad0648c0d4765311b280.
Read-only scripts/audit_theta10_D55_mb_batch3_safety_stop.py SHA256
1946264e9c2544ff89a1b5bd3b02031628f35cf5bfcd4f1a8750aa2c9f0197d4.
35 scoped startup regressions passed; final safety audit and diff PASS.
Frozen-spec discrepancy and NOT_READY_FOR_PUBLICATION_SCALE_RUNS unchanged.

## EVID-0140 - Batch3 final selection; separate compute approval pending

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR SELECTION; AP NOT_RUN

Current execution attachment explicitly requires fresh budget approval before AP.
Only Stage1/cache verification and transient safety checks performed. Output
targeted_expansion/batch_3/: batch_3_final_selected_probes.csv,
probe3_coordinate_reconsideration.json, selection_power_preflight.json,
selection_regression_tests.json, protected_input_manifest.json,
input_manifest_after_selection.json and run_report.md/json.
Producer scripts/finalize_theta10_D55_mb_batch3_selection.py SHA256
0e1f6c7bbe83b6f5a50a142931f502794c4c898c157bb83e5c907937e1e37a65.
Report SHA256dadd1b91de2f5791e40584970ce5af65a501465fb7514826e28da2f9d7fac662.

145 unique compatible sources and3770 objectives currently reverified; source
binary64/ensemble/settings/implementation/objective identities consistent.
Stored original AO matches maximum26/26; no new full AO. Three original
cache-only1D searches replayed at22km,0 new source or objective evaluations.
Nu slice atVA5.475 contains onlynu=.165; original algorithm requests lowerouter
.0825 and stops missing before refinement. No nu midpoint exists on this slice;
.33 oppositeouter remains unchecked. Therefore retain original third
(.16531250000000003,5.5), an actual missing midpoint on theVA5.5 nu slice.
First two remain(.165,5.4625)/(.165,5.4875). All missing/currentrawkeys verified.
This selection does not close theVA5.475 nu direction or predict missing K.

Live AC1/battery100 and temporary native Sleep prevention active/restored PASS;
lease released now. Recheck/reacquire and complete native Job/descendant-deadline
preflight before actual AP after approval. No permanent power-setting changes.
33 current scoped tests and git diff --check PASS;876 protected files unchanged.
No Python worker remains. Initial selection-only guard KeyError archived in
batch_3_selection_failed_attempt_1/ with producer snapshot; orchestration guard
fixed without changing original science/provenance code, no AP ever launched.

Fresh proposed total10800s/per-probe3600s/max3 sequential batch not yet approved;
no prior authorization carryover. Scientific model/evaluator/precision/quadrature/
MI/Holevo/AO/settings unchanged. No interpolation, training/test access,
baseline/threshold approval or lifecycle promotion. Frozen-spec discrepancy and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS unchanged.

## EVID-0139 -145-source cache-only validation and Batch3 preparation

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR FINITE-CATALOG DIAGNOSTIC; AP NOT AUTHORIZED

New artifacts: results/theta10_D55_mb_exact_targeted_expansion/batch_3_preparation/.
All ten requested outputs exist, plus full3770-row matrix,145-source provenance,
channel reference/22 replay,24 original-evaluator repeats,10 original local
coordinate histories, regression receipts and final_preparation_verification.json.
Producer scripts/prepare_theta10_D55_mb_batch3.py SHA256
dc62e1ab64635dd08450669f7bdc1d2e305ba0193279324ef7ace2ad311a3927.
Independent artifact verifier scripts/verify_theta10_D55_mb_batch3_preparation.py
SHA25618ea00effd61fc7d46c8de76cef1a58c0c676c0c02a01812734e769330462a29.
Report JSON SHA256:
`d495e1d36d5f76ae75cadedaa3ad647cc7d15b8a95292eea7b04a3a4fb5f526d`.

145 unique compatible positive-nu MB source pairs and3770 stored objectives
verified against current exact ensemble, source/settings/implementation aliases
and objective identities. Zero missing objective evaluations needed. Stored
original129-start ALT_OPT matches independently reconstructed maximum/runner-up
ordering at26/26; no new full multistart run. Original local generator replayed
only10 representative coordinate calls; no source generation or algorithm changes.

22km best(.165,5.475),K=.07661740491526092; neighbors5.45/5.5 give
.07661714229913241/.07661685601911128. All six requested VA points exist,
including5.55; thirteen available VA values onnu=.165. Sampled local maximum,
not certified continuous maximum. AtVA5.475 onlynu=.165 exists; lower outer
(.0825,5.475) missing, upper(.33,5.475) untested, bracket absent.
Reference21.9393102292km best(.165,5.5),K=.07798099387393764.
Original channel dictionaries reproduced exactly: T_eff .2011265222214531
(reference) versus.19841067967448092(22km). K(5.475)-K(5.5) reverses sign:
-3.620594889452988e-7 versus+5.488961496435962e-7, consistent with stored ordering.

24 unchanged GH8/directZ-minus evaluations using existing C,w reproduce every
stored metric bit-exactly; no quadrature/precision variant. Accuracy classification
ORDERING_REPRODUCED_BUT_ERROR_UNBOUNDED. Final subtraction input-ULP scale<=
2.220446049250313e-16 is not a total-objective bound. Cache producer discarded
per-precision fallback rows; fast residual belongs to rejected fast route.
Existing GH stability evidence uses other channel/ensemble contexts. No rigorous
total objective error bound or physical significance of1e-7 gains established.

All54 missing pairs independently reconstructed from618 existing calls
(312 boundary/306 bracket-source-missing); counts are not interchangeable.
Each ranked with exact hex/key, affected unique calls/distances, measured neighbors,
parameter proximity and prior timeout history. Exactly3 NOT_RUN selections:
(.165,5.4625),(.165,5.4875),(.16531250000000003,5.5). All original binary64
midpoints, missing and never previously timed out. Two complementary VA shoulders
and one nu reference-ridge midpoint; no predicted gain or guaranteed closure.
20/21 alternative(.15,6.375),23/24 directions inspected; known timeout
(.16375,5.5) deferred. Nu direction atVA5.475 remains explicitly open.

139->142->145 at22km: VA5.5->5.45->5.475; cumulative gain
5.488961496435962e-7. Second increment smaller, not an extrapolated convergence
law. More AP can characterize coverage/sensitivity only under new authorization.
Zero AP probes/new C,w;145 catalog unchanged.856 protected hashes unchanged;
35 current scoped tests and git diff --check PASS; no Python worker remains.
Main diagnostic wall42.922s/CPU24.28125s, test subprocess CPU excluded.
Source/scientific/model/settings/MI/Holevo/ALT_OPT unchanged; no interpolation.
Frozen-spec discrepancy and NOT_READY_FOR_PUBLICATION_SCALE_RUNS unchanged.

## EVID-0138 - Batch2 completed:145 exact MB candidates, no continuous closure

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR BATCH/PROVENANCE; CONTINUOUS SEARCH UNRESOLVED

Artifacts targeted_expansion/batch_2/: run_report.json/md, completed_verification.json,
source_generation_ledger.csv, new_exact_sources.csv, expanded_catalog.csv,
exact_skr_26_distances.csv, previous_vs_new_optimum.csv, top_two_candidates.csv,
alt_opt_validation.csv, cache_only_searches/runs.json, coordinate_changes.csv,
remaining_missing_exact_pairs.csv and reassessment_after_probe_*.json.
Producer scripts/run_theta10_D55_mb_batch2.py SHA256faa8af752b06efda10c7f8b6500e487dae48a38a1067f60c22beea1bfa78c4ff.

Three successful unique original-method probes, zero timeout/retry/parallel AP:
(.165,5.475):C3.1986564642787387,w9.973886145561931e-07,
wall2159.172s,JobCPU2101.03125s;
(.165,5.425000000000001):C3.1733504920888835,w9.46327534412786e-07,
wall2444.406s,JobCPU2368.921875s;
(.15,6.25):C3.590350464949084,w2.285969661118393e-06,
wall2163.468s,JobCPU2104.0625s. Source/cache/provenance verified, exact binary64
identities preserved; original source precision1050/1250/1450/evaluator settings
unchanged. Remaining priorities reassessed after each valid source from measured
exact neighbors, retained without predicting missing K/monotonicity.

142->145 MB pairs,78 new exact objectives atall26 distances. Compare strictly
with142 baseline: only22km changes(.165,5.45)->(.165,5.475),
K .07661714229913241->.07661740491526092,delta2.626161285101958e-07.
Other25 maxima unchanged. Historical136 max at22 remains.07661685601911128
reported separately, not used as current baseline.20km new runner-up(.15,6.25),
K .13782413021318984; top-two gap.0004177534149630846->.00018940106797205036.
21.939km best unchanged, gap4.5690643701856715e-07->3.620594889452988e-07.
Tiny positive numerical ordering lacks demonstrated total objective error
bound; no certified physical-significance/global optimum claim.

Original129-start cache-only ALT_OPT plus52 final checks matches145-catalog
maximum26/26.618 actually rerun coordinate calls:312 BOUNDARY_NOT_CLOSED,
306 BRACKETED_EXACT_CATALOG_SOURCE_MISSING. Selected4 STAGNATED_IN_EXACT_CATALOG,
22 UNRESOLVED_BOUNDARY; zero newly fully closed selected searches, zero numeric
convergence.54 distinct missing pairs requested. Counts differ from prior142
replay(310/308,52 missing) because expanded catalog changes visited slices and
requests further refinement; do not mistake available3 points for closure.

Measured campaign wall6935.906s(<10800s), Job+controller CPU6744.1875s (excludes
preparation/independent checks); all source probes<3600s and stage deadlines PASS.
AC1/pin100 recorded through watches, no unsafe gap/abort. Temporary system-awake
request verified active, original state restored verified; no power-plan changes.
No worker/controller remains.796 protected input/preparation hashes unchanged,
32 scoped tests4+24+2+2 and git diff --check PASS. Earlier source/caches/CSVs/
figures/reports intact, preparation snapshots retained. Original science/model/
formulas/normalization/provenance/MI/Holevo/AO unchanged, no interpolation.
Frozen-spec discrepancy and NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain.

A further batch is justifiable for targeted coverage of actual missing ridge
requests, not promised gain/convergence, and needs new scope/runtime approval.
Examples recorded requests(.165,5.4625),(.165,5.4875); preserve exact binary64
keys and reassess current neighbors before selection. No extra AP authorized
from unused time; completed max3 approval ends here.

## EVID-0137 - Freshly authorized batch2 running with142 baseline

Date: 2026-10-09

Status: RUNNING; NO NEW SOURCE COMPLETION CLAIM

Batch2 checkpoint2: (.165,5.425000000000001) COMPLETED_EXACT,
C=3.1733504920888835,w=9.46327534412786e-07,wall2444.406s,CPU2368.921875s.
MB144;52 new original-evaluator objectives at26distances. Only22km remains
improved by probe1 (.165,5.475),K=.07661740491526092; no additional maximum
change from source2. Reassessment_after_probe_2.json retains(.15,6.25) with
actual20/21km neighbors, no predicted missing K. Source3 started06:24:16Z,
AP8420; first/second trees absent. Final AO pending; no convergence inferred.

Batch2 checkpoint1: (.165,5.475) COMPLETED_EXACT, validated provenance;
C=3.1986564642787387,w=9.973886145561931e-07,wall2159.172s,CPU2101.03125s.
All26 new objective rows saved, MB143. Only22km improves relative142 to
(.165,5.475),K=.07661740491526092,delta2.626161285101958e-07; other25 unchanged.
Meaningful physical gain not certified without total objective error bound.
Reassessment_after_probe_1.json uses updated exact neighborhoods, retains
two independent originally missing midpoints without predicting unknown K.
Probe2(.165,5.425000000000001) started05:42:49Z, AP18092. First tree gone;
only source2 active. Final cache-only AO pending; no convergence established.

User explicitly approves NEW10800s total/3600s per probe/max3 sequential probes,
independent continuation after timeout, no retries, reassessment after each valid
source. Controller12356 started2026-10-09T05:06:20Z, exec session37875.
scripts/run_theta10_D55_mb_batch2.py SHA256faa8af752b06efda10c7f8b6500e487dae48a38a1067f60c22beea1bfa78c4ff
delegates original probe worker/Job/power supervisor and original science/AO.
Probe1(.165,5.475), key4ff64d8ff1b9cb558e7feab44d02d62b15f2c430a0440ccb9af74b0e42e31a5d,
currently running (AP20204). active_power_preflight.json verifies AC1/pin100,
active transient sleep lease. Original state restored only at campaign exit.

Preparation files saved byte-for-byte under batch_2/preparation_snapshot/;
previous142 baseline/source caches and earlier batch outputs hash-protected.
Baseline22 reference.07661714229913241, not139 baseline. Priority2 binary64
VA5.425000000000001 and priority3(.15,6.25) preserved. Reassessment records use
measured exact neighborhoods only, not predicted missing K or monotonicity.
Original eps1e-8/param1e-6/outer6/inner4, precision1050/1250/1450 and129 starts
unchanged.360s reserved for final AO/cleanup; source deadlines may shorten as
total expires. Current catalog improvement/C,w/global closure NOT_ESTABLISHED.
Frozen-spec discrepancy/publication gates unchanged; no model/training/test change.

## EVID-0136 - Batch2 prepared from verified142 catalog; fresh budget pending

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR READ-ONLY PREPARATION; AP/SKR/AO NOT_RUN

Artifacts results/theta10_D55_mb_exact_targeted_expansion/batch_2/: selected_probes.csv,
local_exact_neighbor_gaps.csv, all_missing_candidate_evidence.csv, baseline142_*.csv,
power_preflight.json, planning_regression_tests.json, input manifests, run_report.json/md.
scripts/prepare_theta10_D55_mb_batch2.py loads original provenance/configuration
and validates142 unique exact MB sources plus3692 saved objective rows, matching
current142 maxima/runner-ups. No source moments, channel/MI/Holevo/SKR or AO
executed; patch guards fail closed on science generation.780 protected hashes
unchanged,30 existing scoped tests and git diff --check PASS. Native AC1/pin100
and temporary sleep-request active/restoration verified; request now released.
No worker remains. Original science/settings/precision/quadrature/AO unchanged.

Provisional ordered probes: (.165,5.475),(.165,5.425000000000001),(.15,6.25).
All cache/ensemble/binary64 identities checked; missing requests14/9/7 on
actual prior searches; no previous exact attempt for these points. Original
second midpoint differs by1 ULP from proposed5.425; do not round it into a
different source key. Saved exact neighbors: baseline21.939 K5.45=.07797944573315274
vsK5.5=.07798099387393764;22km K5.45=.07661714229913241 vsK5.5=.07661685601911128.
Priority1 serves both opposite-ridge sides.20km atnu=.15: K6=.13753857118567137,
K6.5=.1380135312811619; midpoint6.25 gives diversified unresolved short-distance
coverage without predicting its K. Every52 missing pair inspected with cached
local values/actual dependency/prior attempts. Expensive prior(.16375,5.5),
(.15,4.75) not selected. Priorities2/3 remain provisional and should be reassessed
after measured new results; no interpolation or fabricated potential gain.

Current reference is142, not139;22km K_reference=.07661714229913241. Existing
618 unresolved calls and52 missing pairs are historical baseline, not a new
AO invocation. Attachment says proposed10800s total/3600s per probe/max3 and
execution once authorized. Explicit confirmation requested; new batch budget
NOT confirmed and unused prior budget NOT reused. No AP started. Frozen-spec
hash discrepancy remains recorded/unchanged; publication NOT_READY persists.

## EVID-0135 - Three sleep-safe exact probes completed; finite catalog142

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR EXECUTION/PRESERVATION; CONTINUOUS SEARCH UNRESOLVED

Artifacts: results/theta10_D55_mb_exact_targeted_expansion/resumed_sleep_safe_run/
run_report.json/md, completed_run_verification.json, final_scope_audit.json,
new_exact_mb_sources.csv, old_vs_new_mb_skr.csv, alt_opt_recheck.csv and
remaining_missing_exact_pairs.csv. Producer scripts/run_theta10_D55_mb_sleep_safe_expansion.py
SHA256409a1c4f072da38e04278f154e5f02dbd064541c388b537eee61730104515876.

All three original-method probes complete with verified source provenance,
unchanged1050/1250/1450 precision ladder, no interpolation or numerical/model
change. Ordered(nu,VA,C,w,wall,JobCPU):
(.16562500000000002,5.5,3.211307653120286,1.0282071401398513e-06,3203.765,3093.28125);
(.165,5.45,3.186004082405213,9.712251500409402e-07,2199.937,2143.671875);
(.165,5.525,3.2239576594753885,1.0537499123188515e-06,2148.906,2095.65625).
No timeout/retry/parallel source.78 new exact objectives atall26 distances,
139 initial MB candidates expanded to142. Only22km max changes to(.165,5.45),
K=.07661714229913241 vsold.07661685601911128,delta2.8628002113340045e-07.
Other25 catalog maxima unchanged. Total objective error bound not established,
so this is numerical finite-catalog ranking, not meaningful physical-gain proof.

Original cache-only full sweep:129 starts (four per distance plus25 warm),
52 final-coordinate checks,618 coordinate calls. AO equals142-catalog max
at26/26 distances. All calls remain unresolved:310 BOUNDARY_NOT_CLOSED,
308 BRACKETED_EXACT_CATALOG_SOURCE_MISSING. Selected4 STAGNATED_IN_EXACT_CATALOG,
22 UNRESOLVED_BOUNDARY; zero numeric/global convergence, zero newly closed
searches. Replay requests52 distinct still-missing source pairs. New points
were used22/45/36 times in exact search histories; available points alone do
not complete refinement.

Actual campaign wall7732.75s (<10800s), measured aggregate Job+controller
CPU7515.03125s (excludes preparation/independent regression checks). Each probe
wall<3600s; every supervised-stage deadline PASS. AC1/pin100 throughout recorded
watches, no power abort/suspend gap. Temporary sleep request active verified,
original state restored verified, no power-plan modification. No worker left.
725 protected input/preflight hashes unchanged;30 scoped tests (4+24+2) and
git diff --check pass. Prior failed run, source CSVs/caches/figures intact;
prior preflight byte snapshots retained. Frozen-spec discrepancy remains
recorded and unchanged; NOT_READY_FOR_PUBLICATION_SCALE_RUNS persists.

## EVID-0134 - Authorized sleep-safe serial three-probe execution started

Date: 2026-10-09

Status: RUNNING; TWO EXACT SOURCES VERIFIED; FINAL AO PENDING

Checkpoint2: probe2(.165,5.45) COMPLETED_EXACT;
C=3.186004082405213,w=9.712251500409402e-07, wall2199.937s,
CPU2143.671875s. Catalog141;52 new objective rows (2sources*26distances).
At22km finite catalog max changes to(.165,5.45), K=.07661714229913241,
deltaK=2.8628002113340045e-07; other25 maxima unchanged. This is numerical
ranking, not meaningful-gain certification: total objective error bound not
established. Power/real deadlines pass; old probe1/2 trees absent. Probe3
(.165,5.525) started2026-10-09T03:47:59Z, actual AP17496. Final AO pending.

Checkpoint update: probe1 COMPLETED_EXACT, source/provenance verified;
C=3.211307653120286, w=1.0282071401398513e-06. Wall3203.765s, Job
CPU3093.28125s, real deadline respected, no watch gap/power abort. New source
evaluated at26distances using original evaluator; catalog140, delta maximum
K=0 atall26. Probe2(.165,5.45) started2026-10-09T03:10:38Z. First worker
tree absent; only probe2 tree active. Final AO not yet run; no convergence.
Receipts: new_exact_mb_sources.csv, postprocess_report.json,
postprocess_after_probe_1_supervision.json, old_vs_new_mb_skr.csv.

Machine receipt active_power_preflight.json under
results/theta10_D55_mb_exact_targeted_expansion/resumed_sleep_safe_run/
verifies AC1/battery100 and active thread-owned sleep prevention. Fresh user
approval covers all three ordered pairs,10800s total/3600s per probe, serial,
continuing after success or timeout without further approval. Controller2080
started at2026-10-09T02:16:30Z; unified execution session39160. Probe1 is running.
Original probe worker, source precision ladder/quadrature/scientific evaluator
and AO are imported unchanged; only operational coordination is added.

Preflight files are copied byte-for-byte into preflight_snapshot/ before
updating current requested result paths. Prior failed run and all protected
scientific/catalog inputs are hash-checked. Temporary sleep lease lasts through
the campaign; same-Job AC/deadline watch aborts unsafe conditions.360s reserved
for final original cache-only26distance sweep and cleanup, so final probe may
receive less than3600s. No retry within this execution. Source and final results
must be read from live ledgers; no convergence or completion inferred here.
Four operational and24 provenance/stopping tests independently pass at start.
Frozen-spec discrepancy remains recorded; publication lifecycle unchanged.

## EVID-0133 - Sleep-safe operational preflight, fresh budget unconfirmed

Date: 2026-10-09

Status: CURRENTLY_VERIFIED_PASS FOR SHORT PREFLIGHT; AP/SKR/AO NOT_RUN

Artifacts: targeted_expansion/resumed_sleep_safe_run/. All nine requested file
paths are saved with NOT_RUN placeholders/current139-source snapshot. Native
power_and_supervisor_preflight.json records AC=1, battery_percent=100,
battery_flag=1. Temporary thread-owned ES_CONTINUOUS|ES_SYSTEM_REQUIRED was
verified while dummy jobs ran, then the previous state was restored in finally.
Real API exception cleanup also passed. No permanent power-plan change or
global hibernation change was made; no request remains held while awaiting
confirmation, and it must be re-established before future AP.

Operational helper scripts/windows_sleep_safe_supervision.py delegates the
unchanged Job supervisor/CPU accounting and adds AC/critical-power monitoring
on the same Job. Power loss/read failure or unexpected polling/suspend gap
requests termination; measured wall overrun is never PASS. A shutdown margin
reserves cleanup time. User-initiated sleep/shutdown or critical-power actions
are not prevented; short preflight is not a full-duration hardware guarantee.

Native dummy tests: busy worker measured.609s within approved.8s; descendant
tree measured.906s within1.2s, actual child spawned and complete cleanup verified.
Both requests verified active and released; Job CPU/accounting receipts saved.
Independent simulated AC-loss native test returned125/AC_LOST_OR_CRITICAL_BATTERY
and verified request/thread/worker cleanup. Only the dummy's power-read input was
injected; physical AC was not changed. Four operational unit tests and24
existing provenance/stopping regressions pass. All709 protected hashes unchanged;
git diff --check passes. No scientific evaluator/source/precision/quadrature/AO
or frozen specifications changed.

Current compatible MB count139; all three selected exact pairs remain missing.
New AP budget is PROPOSED10800s total/3600s probe, NOT explicitly confirmed.
Old failed three-hour authorization is not reused. No AP probe, new source,
new SKR or AO execution occurred. Stop for fresh explicit budget confirmation
before source(.16562500000000002,5.5), then conditional later probes. Never retry
(.16375,5.5) in this experiment. Frozen-spec discrepancy/lifecycle gates persist.

## EVID-0132 - Probe1 timeout after host hibernation; wall deadline FAILED

Date: 2026-10-09

Status: SOURCE TIMEOUT; FAILED WALL-TIME COMPLIANCE; PRESERVATION/CLEANUP VERIFIED

Artifacts: targeted_expansion/probe_1_authorized_3h/ raw source_generation_ledger,
run_report, probe_results and new_exact_source_moments are unchanged. Separate
deadline_compliance_audit.json, audit_deadline_compliance.py and probe_1_outcome.md
record the failure without rewriting wall time as CPU time.

Only first source (.16562500000000002,5.5) was attempted. It returned TIMEOUT,
no completed C,w or source payload, supervisor return124/deadline_exceeded=true.
Probe wall=30405.938000000002s vs3600s limit; session wall=30410.82800000001s
vs10800s total. Aggregate Job CPU=1771.3125s (29m31.3125s), NOT evidence that
wall deadlines passed. Per-probe/total wall overruns=26805.938/19610.828s.

Windows System events establish battery sleep: Kernel-Power42 at15:52:53Z,
Power-Troubleshooter1 gives SleepTime15:52:50.627478900Z and
WakeTime23:47:41.516142700Z onOct08; Kernel-Power507 confirms resume from
hibernate. Bangkok:22:52:50 Oct08 ->06:47:41 Oct09. Supervisor polling could
not execute during suspension; it killed the Job after resume. Thus the awake
deadline self-check passed but the real elapsed-time guarantee FAILED in this
environment. No intrinsic invalidity/inferiority or 60-minute active-compute
failure is inferred for the source ensemble.

Current CIM checks find no scoped or other Python worker remaining. Zero new
source payloads, SKR evaluations or AO runs; probes2/3 NOT_RUN. MB remains139.
All694 protected hashes and executed-producer snapshot match;24 regression
tests and git diff --check pass independently of failed deadline compliance.
Original methods/formulas/precision/quadrature/AO/frozen files unchanged.

Stop the session and treat the wall-time authorization as exhausted (ledger
remaining0). Do not use low CPU usage to authorize more work. Before any new
attempt, separately agree stable power/no-suspend operating conditions and
fresh runtime authorization. No power configuration or supervisor math/source
code was changed after this event. Frozen-spec discrepancy and publication
NOT_READY_FOR_PUBLICATION_SCALE_RUNS persist; no lifecycle approval changed.

## EVID-0131 - Newly authorized targeted probe1 in progress

Date: 2026-10-08

Status: AUTHORIZED_PROBE_1_RUNNING; SOURCE COMPLETION NOT_YET_ESTABLISHED

User explicitly authorizes a new10800s total budget with3600s per exact source
probe, starting only (.16562500000000002,5.5) and reporting its result before
deciding probe2. Separate ledger under
results/theta10_D55_mb_exact_targeted_expansion/probe_1_authorized_3h/;
authorized_utc=2026-10-08T15:20:54Z, controller_pid=17208. Producer
scripts/run_theta10_D55_mb_targeted_probe1.py delegates unchanged run_batch,
original probe_worker/full_support_c4_worker and Windows Job/deadline supervisor.
Supervisor CPU/deadline self-check passed: .406s wall, .359375s Job CPU.
Original plan artifacts, source caches and previous results are hash-protected.

No source C,w, new SKR, coordinate closure or convergence is claimed while
the probe is RUNNING. On successful original-method validation, its new
objectives at26 distances and affected coordinate searches are processed
under the remaining total budget with AP forbidden in postprocessing.
Timeout/invalid probe does not automatically launch another candidate.
Probes2/3 remain NOT_RUN. Original methods/precision/quadrature/AO settings
and lifecycle are unchanged. Frozen-spec discrepancy remains open;
NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## EVID-0130 - Targeted MB pilot prepared, awaiting new hard budget

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR STAGE-1 PLAN; SOURCE/SKR/AO EXPANSION NOT_RUN

Producer scripts/prepare_theta10_D55_mb_exact_targeted_expansion.py; outputs
results/theta10_D55_mb_exact_targeted_expansion/. Live provenance checks still
accept 168 source identities, including 139 positive-nu MB. No additional
compatible MB source appeared in the scoped validated cache directories since
the finite-set certificate. Exact binary64, source/cache/settings identities
and current missing midpoint requests were rechecked without AP generation.

Selected pilot sequence: (.16562500000000002,5.5), (.165,5.45), (.165,5.525).
These are actual selected baseline/22-km coordinate requests, not invented
pairs. Current dependent search invocations=18,8,8; each belongs to two selected
terminal searches. The first prior timeout had only 33.781s of remaining
budget (wall29.125s), not an unsuccessful 60-minute feasibility trial. The
second/third are paired VA refinement neighbors; runtime is unknown. Deferred
(.16375,5.5) already timed out under3600s, so do not automatically retry it.
It remains necessary for the other side of the nu search; no completion or
improvement is promised by the selected three.

No newly approved total/per-probe runtime is present in the scoped runtime
settings or user request. Old14400s/3600s ledger is STOPPED_AT_HARD_BUDGET;
unrelated configuration watchdogs do not authorize another session. Therefore
zero new source attempts, source pairs, SKR evaluations or AO runs occurred.
All11 requested file paths exist: actual plan/current139-source snapshot and
explicit LAST_KNOWN/NOT_RUN downstream placeholders. New-source CSV is
header-only, new probe wall/CPU fields blank; no fabricated after metrics or
figure. Prior26 finite-set maxima remain historical evidence, not new expansion.

680 protected hashes unchanged;24 current scoped regression tests and git
diff --check pass. Runtimeepsilon1e-8,paramtol1e-6,outer6,inner4 and source
precision1050/1250/1450 unchanged. Original scientific/source/security/model/
training/test/baseline/threshold approval unchanged; frozen-spec discrepancy
and NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain open.

Next step requires explicit new total and per-probe hard runtime approval.
Start with one serial probe, original evaluator/Job supervisor, validate and
checkpoint, measure wall/CPU, evaluate only newly enabled exact objectives at
26 distances, and assess benefit before continuing. Tiny raw SKR differences
must not be treated as meaningful merely because they exceed epsilon_opt;
use existing reliability evidence or mark ranking INCONCLUSIVE. No precision
or quadrature relaxation, interpolation or source-method replacement allowed.

## EVID-0129 - Exhaustive exact-catalog maxima and unchanged refinement audit

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR EXPLICIT FINITE-SET COMPARISON ONLY

Producer scripts/certify_theta10_D55_exact_catalog.py; artifacts under
results/theta10_D55_alt_opt_catalog_certification/ contain all 12 requested
outputs, catalog identity/runtime settings, 4368 exact objective rows,
before/after protected-input manifests, scoped test receipt and independent
read-only verify_catalog_certificate.py.

C_reference is the 136 distinct MB pairs in the hash-bound historical
candidate_evaluations.csv, not a rectangular domain or a newly redefined bank.
All 136 have compatible sources and PASS objectives at each of 26 distances
(3536 rows). Source loader/provenance, ensemble/key/channel/metric identities
were rechecked using the corrected newline policy. C_available_all contains
168 compatible sources: 139 positive-nu MB and 29 Uniform nu=0. C_available_MB
is the explicit positive-nu subset; Uniform is not silently put in MB's domain.

All 26 ALT_OPT selected pairs exactly attain both the reference maximum and
the available MB/all-source maximum. Labels are CERTIFIED_REFERENCE_CATALOG_MAXIMUM
and CERTIFIED_AVAILABLE_EXACT_SET_MAXIMUM only on these defined finite sets.
No outside-reference source improves the selected rate. Existing objectives
were reused (3551 MB cache hits); 63 missing MB objectives were evaluated from
already validated source moments. Zero AP generation; source_moments was
guarded to raise. Original sources, driver, evaluator and old results unchanged.

Reference first-minus-second gaps span 1.0251308796282999e-6 to
0.0004177534149630846 bits/use. At 21.9393102292 km reference best
(.165,5.5), K=.07798099387393764; reference runner-up (.165,5.55),
K=.07797926607881778, gap=1.7277951198657604e-6. The available-set runner-up
(.16625,5.5) gives gap=1.3812403720780964e-6, without changing the best.

Raw strict-rerun logs independently establish 129 executed starts, 279 outer
iterations, and 57 iterations in the 26 selected runs (5*3+21*2). No start had
zero iterations or reached outer cap 6. Selected zero improvements terminate
with unresolved searches, not numerical convergence.

Runtime epsilon=1e-8, parameter tolerance=1e-6, outer cap=6, inner stages=4
and imported function/default identities verified. The inner stage counter
resets per coordinate-search invocation and increments after both midpoint
attempts, including missing/cache-hit attempts. Strict history: 280 no-refinement
open-boundary invocations and 278 first-attempt SOURCE_MISSING_REFINEMENT;
current representative history: 35/95. No search reached cap 4. Offline caps
4/8/12/16/20 produce 650 records, all UNKNOWN_SOURCE before the cap, zero
additional closures. No cap or tolerance was changed.

17/12 baseline midpoint levels mean ceil(log2(parameter radius/1e-6)) if the
best stays fixed. They do not describe objective tolerance or global proof.
The actual radius test is at loop entry; that conditional idealization needs
18/13 allowed stages for the completion verdict. A synthetic, nonphysical
unit fixture independently verifies last-stage radius attainment still yields
REFINEMENT_LIMIT_REACHED in the unchanged four-stage routine.

All 661 protected hashes unchanged; independent output/maxima/accounting/cap
verification passes, 24 regression tests and git diff --check pass. Finite-set
maxima do not certify completed coordinate searches, numerical convergence,
all boundary directions or continuous global optimality. Frozen-spec discrepancy
and NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain. No training/test access,
baseline selection or threshold approval changed; stop without further AP.

## EVID-0128 - Cache-only ALT_OPT closure-blocker diagnostic

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC AUDIT; NO NUMERICAL CONVERGENCE

Artifacts: results/theta10_D55_alt_opt_closure_diagnostic/. Producer:
scripts/diagnose_theta10_D55_alt_opt_closure.py. All 11 requested diagnostic
outputs are present, plus full returned searches/runs, objective identities,
protected-input manifests, current inventory and offline sensitivity rows.

Reconstructed 218 source identities (168 available plus 50 missing), selected
coordinate landscapes at all 26 distances (21 historical only), and actual
consumption of all 3 new sources at each of the 5 representatives. At baseline
and 22 km their successive nu brackets were [0.16,0.17] -> [0.1625,0.17] ->
[0.1625,0.1675] -> [0.1625,0.16625]. Each new K is below the selected K. At
20/23/24 km these VA=5.5 sources are consumed on transient/competing slices,
not the final selected nu slice. VA slices received none of these new sources.

One complete unchanged five-distance replay used 25 starts, 60 outer iterations,
130 coordinate/postchecks and restored all 367 compatible objective rows.
There were zero new objective evaluations and zero AP source generations;
source_moments was guarded to raise before any AP launch. All 1314 candidate
history entries match cache availability and exact objective K. All five
selected nu/VA/K, three iterations and unresolved statuses remain unchanged.
225 missing-source calls are repeated requests in this replay, not distinct
sources or the 786 historical requests. No coordinate closure or numerical
convergence was added. No verified cache-consumption or status-bookkeeping
fault was found. Stored-only analysis updates do not repeat this AO replay.

The selected baseline radii are VA=0.1 and nu=0.0025 versus tolerance 1e-6.
If the best stays fixed, they need 17/12 halvings, exceeding the frozen four
refinement stages in one search. This is conditional geometry, not a promised
step count, proof of impossibility, or authority to change the cap. Earlier
unresolved searches also block convergence. Offline sensitivity at 1e-7,
1e-8 and 1e-9 changes zero scalar decisions across the 60 recorded iterations.

Ranked planning-only probes: (.16562500000000002,5.5), (.16375,5.5),
(.165,5.45). They affect 18,18,8 current search invocations, with 2 selected
terminal searches each at 21.9393102292/22 km. Probe 1 previously timed out
under only 33.781s remaining budget; probe 2 hit the original 3600s limit;
probe 3 has unknown original-method runtime. None was executed here. Even
success leaves (.165,5.525), subsequent midpoints, other representative and
competing/earlier searches, and the independent global-certificate gap.

633 protected input/result hashes remain unchanged; source count remains
165+3; 24 scoped regression tests and git diff --check pass. Original model,
security functional, source method/precision/quadrature, optimizer, tolerances,
initialization, training/test access and approvals are unchanged. The first
observer attempt failed on a diagnostic channel-field name; its partial
directory is retained separately, and only the observer was corrected.
Frozen-spec discrepancy persists; NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## EVID-0127 - Budget-complete exact-source closure continuation

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR ARTIFACT/PROVENANCE AUDIT; NUMERICAL CLOSURE NOT ESTABLISHED

The authorized 14400s session ended at measured session wall=14397.36s;
source wall=14342.312000000002s and aggregate Windows Job CPU=13651.15625s.
Six one-source batches ran with original evaluator/precision and unchanged
coordinate search. Three completed exact sources: (.1625,5.5), (.1675,5.5)
and (.16625,5.5). The first two fill original dependencies; the third is a
new adaptive midpoint. Thus 2/50 original missing ensembles were completed,
plus one new ensemble, leaving 48 original sources and 786 historical
dependency requests without exact moments (before 50/836).
The latest adaptive dependency map additionally requests two new missing
ensembles, so the union of historical and adaptive missing sources is 50
(48 original plus 2 new), not a claim that all missing-source work shrank to 48.

Other probes timed out without C,w: (.15,4.75), (.16375,5.5), and
(.16562500000000002,5.5). The final probe used only 33.781s of remaining
allowed time and timed out after 29.125s. No timeout is interpreted as an
invalid ensemble, zero rate or inferior candidate. Per-probe limits and
CPU/wall receipts are stored in source_generation_ledger.json and
new_exact_source_moments.csv. All 3 rows pass strict source identity/settings;
original source cache remains 165 rows, overlay adds 3 (combined 168).

Each completed batch genuinely continued 20, 21.9393102292, 22, 23 and 24 km
with original 4 starts plus neighboring-distance initialization: 75 trajectories,
180 outer iterations and 390 coordinate/postcheck invocations across 3 passes.
Compatible objective checkpoints were reused; no rectangular-grid restart.
All five selected nu/VA/I_AB/beta-I_AB/chi_BE/K remain exactly unchanged,
terminal delta K=0, and STAGNATED_IN_EXACT_CATALOG remains. All final VA/nu
searches remain BRACKETED_EXACT_CATALOG_SOURCE_MISSING. After scalar epsilon
passes, A/B/D still fail; no numerical convergence is declared.

The stored-artifact audit matches identical historical slice/invocation keys
before counting resolution: zero additional numerical coordinate closures
and zero boundary closures. Original historical counts 558/280 must NOT be
compared directly with cumulative subgroup 390/105 counts. All-26 fresh
after-counts are explicitly NOT_RUN; the other 21 table rows remain LAST_KNOWN
because representative validation failed. No parameter/SKR change is confirmed
at those unexecuted distances. Updated-five plus last-known-21 status counts
remain 5 stagnated, 21 unresolved-boundary and 0 converged.

All 567 protected input/result hashes remain unchanged. Epsilon_opt=1e-8,
parameter tolerance=1e-6, max outer=6, endpoint/refinement caps, GH8,
source definitions/numerics, physical model and direct-Z-minus security are
unchanged. Three sources are complete, not a continuous-domain certificate.
24 scoped regressions and git diff --check pass; no worker remains running.
Computational timeouts and remaining exact probes limit local closure;
an unbounded-global analytic certificate is independently unavailable.

Artifacts: results/theta10_D55_alt_opt_closure_continuation/ includes all
requested CSVs/ledgers/reports, before_after_metrics.csv,
missing_source_dependency_map_after.csv, same_slice_resolution_comparison.csv,
coordinate_batches/, exact_source_cache/, exact_objective_cache/ and
finalize_stored_results.py. The executed producer is preserved as
script_snapshots/run_theta10_D55_alt_opt_closure_continuation_executed.py,
SHA bound to the ledger. After completion, only operational duplicate-PID
and expired-budget guards were added to the reusable runner; the exhausted
--resume refusal was executed without starting AP. Numerical code unchanged.

No frozen specification, baseline/threshold approval, training/test access or
publication lifecycle changed; the historical spec hash discrepancy remains.

## EVID-0126 - Closure dependency inventory and authorized exact-source batch

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR STAGE-1 INVENTORY; SOURCE CONTINUATION RUNNING; NO CONVERGENCE CLAIM

The strict-rerun histories were independently mapped into 836 dependency
rows, 50 unique exact source ensembles, 558 coordinate invocations and 280
open-boundary invocations. Each dependency records binary64 nu/VA, source
and ensemble identity, search ID, coordinate, start, iteration, distance,
probe direction and exact missing-source reason. Each search also records
the local bracket/radius and distinction between local completion and the
unavailable global continuous certificate. All 165 existing source rows
pass current provenance; 567 protected input/result files retain their hashes.
Current regressions pass (24 tests). No new SKR/source evaluation occurred
while generating Stage 1.

The user explicitly selected a total hard budget of 4 hours, at most 60
minutes/probe, batch size 1. The new orchestration-only runner delegates to
the original probe_worker and corrected bounded_process supervisor, retaining
the original source equations and 1050/1250/1450 precision ladder. Native
Windows Job accounting measures total descendant user/kernel CPU without
changing scientific computation. A busy-worker self-check was terminated
at measured wall 0.406s for a 0.4s limit; Job CPU=0.359375s over 3 processes.

The first new authorized source is nu=.15, VA=4.75, linked to 32 searches and
8 distances, including the terminal stagnation blocker at 24 km. It timed out
at measured wall=3600.0s; aggregate Job CPU=3340.125s over 5 processes,
deadline_exceeded=true, returncode=124. No new source row was generated.
Batch 2 (.1625,5.5) is RUNNING; it affects 25 searches at 12 distances,
including terminal stagnation at 21.9393102292 and 22 km. No closed search
is claimed here. Source-generation ledgers and per-probe receipts are the
authority for subsequent completion, timeout and CPU/wall measurements.
The original previously timed-out .15/4.027433695248145 probe is preserved
and is not silently retried as the first batch.

Artifacts: results/theta10_D55_alt_opt_closure_continuation/. Producers:
scripts/prepare_theta10_D55_alt_opt_closure_continuation.py and
scripts/run_theta10_D55_alt_opt_closure_continuation.py. The first report is
explicitly a Stage-1 snapshot; the controller updates its convergence report
after each safely saved batch. Old Uniform/fixed/MB/strict-rerun artifacts,
scientific implementation, epsilon=1e-8, parameter tolerance=1e-6 and outer
cap=6 remain unchanged. Missing evaluations have no K value. Other 21
distances will not be blindly replayed before representative validation.
The historical frozen-spec hash discrepancy and publication lifecycle gate
remain open; no continuous/global-optimum certification is authorized.

## EVID-0125 - Strict 26-distance ALT_OPT reproducibility rerun

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR EXACT-TESTED REPRODUCIBILITY; CONTINUOUS SEARCH UNRESOLVED

User-authorized diagnostic reran the existing corrected ALT_OPT driver at
all 26 requested distances with four original starts and prior-distance
continuation: 129 actual trajectories, 279 outer iterations and 1357 fresh
exact MI/direct-Z-minus evaluations. No persistent objective rows or old
final MB solutions were preloaded. The original coordinate algorithm,
physical/security/source calculations, GH8, epsilon_opt=1e-8, parameter
tolerance=1e-6 and max outer iterations=6 were unchanged.

All six fields (nu, VA, I_AB, beta I_AB, chi_BE, K) match the historical ALT_OPT
table exactly at 26/26 distances; max absolute delta K=0. The baseline at
21.9393102292 km passes. Actual totals, independently measured rather than
forced, equal the reference: 4147 calls, 1357 exact evaluations, 1954 hits,
836 missing requests, 558 unresolved inner directions and 280 unresolved
boundary directions. Missing requests still represent 50 unique source pairs.

The corrected actual selected-trajectory stopping statuses are
STAGNATED_IN_EXACT_CATALOG at 20, 21.9393102292, 22, 23 and 24 km, and
UNRESOLVED_BOUNDARY at the other 21 points (including 21 km). Every selected
terminal delta K is zero; this is NOT numerical convergence. The original
driver's aggregate search status is preserved in aggregate_search_status and
its reports are preserved separately as driver_run_report.json/md.

541 protected input/scientific/historical files retain identical raw hashes
before, after and at post-run verification. All 165 source rows pass the
current canonical provenance loader. An execution guard recorded zero calls
to source_moments; --allow-new-source was disabled. Existing drivers,
source-moment mathematics/method, precision ladder and security evaluator
were not edited. 24 scoped regression tests pass in the current execution.

The new PNG was visually inspected: correct three labels (third is ALT_OPT
MB-shaped 256-QAM), title, units and standard log10 axis. Renderer evidence
shows 7 positive Uniform points through 25 km and 26 positive points for
each MB curve through 40 km. Uniform/fixed rows retain exact input CSV
contents, including fixed binary64 VA=1.3833230302980657 (display 1.3833230303).
No interpolation, absolute values, zero substitution or K=0 line is used.
PNG/PDF signatures pass. Optional PDF text extraction was unavailable because
pypdf is not installed in this venv; no dependency was installed and no PDF
text-extraction PASS is claimed.

Artifacts: results/theta10_D55_alt_opt_26distance_strict_rerun/ contains the
summary, coordinate/objective/multistart CSVs, previous_vs_rerun_comparison.csv,
run_report.json/md, PNG/PDF, rerun_config.json, before/after manifests,
script_snapshots/, verify_rerun.py and post_run_checks.txt. Orchestration-only
producer: scripts/run_theta10_D55_alt_opt_26distance_strict_rerun.py; plan:
docs/superpowers/plans/2026-10-08-alt-opt-26distance-strict-rerun.md.

No publication/global-optimum/continuous-convergence claim follows. The
pre-existing FINAL_MODEL_SPEC hash discrepancy remains open and the
publication lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS.

## EVID-0124 - Canonical cache provenance and ALT_OPT stopping validation

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR PROVENANCE AND STOPPING REGRESSIONS; BLOCKED_BY_ENVIRONMENT FOR EXACT-SOURCE COMPLETION

`scripts/exact_cache_provenance.py` now verifies complete historical source
identity/settings, preserves original raw hashes, and adds separate canonical
LF hashes/cache keys. Historical hashes are accepted only when current bytes
or explicitly reconstructed LF/CRLF bytes reproduce them. Missing identity,
code/settings differences and corrupt keys fail closed. All 165 original
source rows pass this policy without rewriting their files. Objective reuse
has a separate scientific implementation/config/channel identity; historical
objective rows are bound through the prior independent audit. Mutable runtime
settings, precision, quadrature, channel and scientific-file changes reject
cached evaluations. The regression ledger records 24 tests passing.

The actual optimization epsilon remains `1e-8` bits/use, parameter resolution
`1e-6`, outer cap 6, boundary expansion cap 3 and refinement cap 4. Both ALT_OPT
drivers share the corrected stopping policy: numeric convergence requires
complete two-sided local brackets and no invalidating unresolved search.
Catalog stagnation, open boundaries, numerical failure and iteration exhaustion
are separate states. Missing initial catalog probes cannot yield a successful
search; singleton searches do not close both sides from one outside sample.
The unchanged baseline zero delta is classified as catalog stagnation.

The 836 historical missing requests reduce to 50 distinct source keys and
50 exact ensemble hashes. A prioritized pilot attempted only
`(nu_raw,V_A)=(.15,4.027433695248145)` and timed out; no exact moment was added.
Measured elapsed was 860.313 seconds despite a configured 90-second per-probe
timeout and 270-second total budget. This overrun is retained explicitly;
its cause is not established by the partial profile. The supervisor was then
corrected to absolute-deadline polling plus Windows Job Object CPU/descendant
limits and regression-tested. No further source probe ran after budget
exhaustion. The partial profile captures the original high-precision sector
construction; source mathematics and the 1050/1250/1450 ladder are unchanged.

Representative multi-start/neighbor replay at 20, 21.9393102292, 25, 30 and
40 km reused compatible exact objective rows and kept all selected pairs/K
unchanged. The first two best trajectories report STAGNATED_IN_EXACT_CATALOG;
the other three report UNRESOLVED_BOUNDARY. Both coordinates at every final
pair remain incomplete. The remaining 21 distances were not optimized again:
the 26-row summary explicitly labels their values LAST_KNOWN. No convergence
or global optimum is established. All 216 protected historical/source/model
artifacts are unchanged. The pre-existing frozen-spec hash discrepancy and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS lifecycle remain recorded.

Artifacts are in `results/theta10_D55_alt_opt_convergence_validation/`:

- `provenance_audit.json`, `provenance_audit.md`
- `ao_stopping_criteria_audit.md`
- `missing_source_priorities.csv`, `new_exact_source_evaluations.csv`
- `ao_convergence_summary.csv`, `ao_iteration_history.csv`
- `ao_boundary_closure.csv`, `previous_vs_validated_alt_opt.csv`
- `validation_report.json`, `validation_report.md`
- `objective_compatibility_manifest.json`, `protected_input_manifest.json`
- `regression_tests.txt`, `script_snapshots/`, `probe_results/`

The initial pilot script/report are separately preserved. Updated runner:
`scripts/run_theta10_D55_alt_opt_convergence_validation.py`. No physical or
security functional, source-moment definition, training/test access, baseline
selection or threshold approval changed.

## EVID-0123 - Independent ALT_OPT versus numerical-search execution audit

Date: 2026-10-08

Status: CURRENTLY_VERIFIED_PASS FOR ALTERNATING EXECUTION; FAILED STRICT SOURCE-BYTE IDENTITY; GLOBAL CONVERGENCE INCONCLUSIVE

The read-only audit reconstructed all 279 iterations / 558 coordinate stages,
crosschecked every stage candidate against the 1357-row objective ledger, and
independently recovered every final multi-start selection. The reported totals
are consistent: 4147 calls = 1357 unique exact evaluations + 1954 objective
cache hits + 836 missing-source attempts; all 558 coordinate invocations remain
unresolved, 280 report open boundaries, and no monotonicity violation occurred.

The two algorithms share 136 available MB source pairs. Numerical search
compares all of them per distance; ALT_OPT follows successive VA-at-fixed-nu
and nu-at-updated-VA slices, evaluating 37--78 pairs per distance (81 in the
union). The previous final-result CSV supplies comparison/copying/provenance
only. Eight controlled scenarios at L=21.9393102292 and 25 km, with four starts
in forward/reverse order and cold/compatible objective caches, denied reads
of prior final-result inputs and blocked source generation. All 32 start
histories executed their own coordinate updates. Cold cases performed 272
fresh deterministic SKR evaluations in total; selected pairs/SKR were stable
across order/cache modes and reproduced the corresponding original rows.
All 26 original final rows agree with numerical search on the tested catalog.

Strict current implementation byte identity fails for all 136 registered MB
sources: stored gram_moments.py and full_support_c4_worker.py hashes are CRLF
hashes, whereas current files are LF. Computing current bytes with CRLF
newlines reproduces stored hashes exactly; the other source-identity fields
and full-support metadata agree. This is verified newline equivalence, not
evidence of different source mathematics. However, candidate_from_payload
does not check implementation/settings identity, so prior unqualified claims
of strict current-byte source-cache validation require this correction.
Source moments and production code were not changed.

Numerical search's boundary_probe_points returns the unchanged pool, and its
closure comparison aggregates across distances; it is not a per-distance
continuous boundary certificate. ALT_OPT correctly preserves
INNER_SEARCH_FAILURE for this sweep. Neither catalog agreement nor unchanged
iterates proves continuous/global optimality. The historical frozen-spec hash
discrepancy is recorded separately and no lifecycle promotion follows.

Authoritative audit artifacts:

- `results/alt_opt_vs_numerical_audit_20261008_verified/alt_opt_vs_numerical_audit.md`
- `results/alt_opt_vs_numerical_audit_20261008_verified/alt_opt_vs_numerical_comparison.csv`
- `results/alt_opt_vs_numerical_audit_20261008_verified/alt_opt_iteration_evidence.csv`
- `results/alt_opt_vs_numerical_audit_20261008_verified/alt_opt_independence_test.json`
- `results/alt_opt_vs_numerical_audit_20261008_verified/counterfactual_iterations.csv`
- `results/alt_opt_vs_numerical_audit_20261008_verified/audit_alt_opt.py`

The earlier raw audit is preserved under
`results/alt_opt_vs_numerical_audit_20261008/`; the verified report refines its
strict-hash failure with independent newline-equivalence evidence. Hashes of
423 protected prior artifacts, source/cache/config files and producer scripts
were verified unchanged. No physical/security functional, source moments,
training/test access, baseline selection or threshold approval changed.

## EVID-0122 - Full-distance ALT_OPT continuation at theta10/D55

Date: 2026-10-07

Status: BLOCKED_BY_ENVIRONMENT; BEST AO EXACT-TESTED CANDIDATE ONLY

The cache-only continuation reused the validated physical/security evaluator,
direct-`Z_minus` Holevo calculation, deterministic heterodyne MI, and exact
source moments over the full 26-point distance grid. The physical setup was
unchanged: `theta_div=10 urad`, `w0=.0986760647169751 m`, `D_r=.55 m`, AO and
phase noise OFF, peak and common-modulation constraints OFF. Uniform and fixed
MB rows were copied from the existing exact CSV; only the optimized-MB rows
were replaced in a new combined CSV. Four starts (`.1`, `.15`, `.3`, `.8`)
plus the previous-distance warm start were used at each distance. New source
generation was not enabled (`--allow-new-source` was not supplied).

The validated `21.9393102292 km` row matches exactly:
`(nu_raw,V_A)=(.165,5.5)`, `I_AB=.6341892631163653`,
`beta I_AB=.6024797999605470`, `chi_BE=.5244988060866094`, and
`K=.07798099387393764`. The selected optimized-MB pair and `K` match the
previous optimized-MB curve at all 26 distances (`max abs delta K=0`). The
source CSV hash is unchanged and the exact source cache remains at 165 rows.

The result remains diagnostic-only: every distance is marked
`BEST_AO_EXACT_TESTED_CANDIDATE_ONLY;INNER_SEARCH_FAILURE;UNRESOLVED_BOUNDARY`
because missing exact source moments leave inner and boundary directions open.
The selected `nu_raw` sequence is non-monotone; `V_A` is non-increasing but
has catalog jumps, so no continuous/global optimum claim is made. The
renderer uses a conventional base-10 log axis and plots only positive exact
rows: Uniform has 7 displayed points through 25 km, while both MB curves have
26 displayed points through 40 km. No interpolation, absolute value, zero
replacement, or physical/security rerun was used by the renderer.

Artifacts:

- `results/theta10_D55_alt_opt_distance_sweep/run_report.json`
- `results/theta10_D55_alt_opt_distance_sweep/run_report.md`
- `results/theta10_D55_alt_opt_distance_sweep/mb_alt_opt_distance_summary.csv`
- `results/theta10_D55_alt_opt_distance_sweep/ao_multistart_summary.csv`
- `results/theta10_D55_alt_opt_distance_sweep/ao_iterations.csv`
- `results/theta10_D55_alt_opt_distance_sweep/ao_objective_evaluations.csv`
- `results/theta10_D55_alt_opt_distance_sweep/three_scheme_alt_opt.csv`
- `results/theta10_D55_alt_opt_distance_sweep/skr_vs_distance_three_scheme_log10.png`
- `results/theta10_D55_alt_opt_distance_sweep/skr_vs_distance_three_scheme_log10.pdf`
- `results/theta10_D55_alt_opt_distance_sweep/skr_vs_distance_three_scheme_log10_report.json`
- `scripts/run_theta10_D55_alt_opt_distance_sweep.py`

The previous three-scheme artifacts were not overwritten. Publication
lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0121 - ALT_OPT optimization-layer diagnostic at theta10/D55

Date: 2026-10-07

Status: BLOCKED_BY_ENVIRONMENT; BEST EXACT-TESTED CANDIDATE ONLY

The new `ALT_OPT` driver keeps the existing MB ensemble construction, exact
source-moment cache, deterministic heterodyne MI, direct-`Z_minus` evaluator,
and theta10/D55 channel model unchanged. It runs four independent starts
(`.1`, `.15`, `.3`, `.8`) at the assumed baseline distance
`21.9393102292 km`, using context-bound exact caching and adaptive endpoint /
midpoint probes without interpolation.

The best exact-tested candidate is `(nu_raw,V_A)=(.165,5.5)` with
`I_AB=.6341892631163653`, `beta I_AB=.6024797999605470`,
`chi_BE=.5244988060866094`, and `K=.07798099387393764` bits/use. The first
three starts reach this same exact-tested point; the `.8` start terminates at
`(.4,3.0)` with `K=.06912585821984563`. All runs are marked
`INNER_SEARCH_FAILURE`, not convergence, because 34 adaptive probes lack
hash-matched exact source moments; 20 inner directions remain unresolved and
6 boundary directions remain open. No numerical failures or monotonicity
warnings occurred.

The optional open-source attempt was stopped after the first arbitrary-
precision fallback remained CPU-bound for about 23 minutes. The exact source
cache remained at 165 JSON rows. The completed cache-only run used 232
requested calls, 74 unique exact SKR evaluations, and 124 cache hits. The
prompt reference `K=.0790419` is reported separately; the theta10/D55 exact
value at the same pair is lower because the supplied reference corresponds to
the separate `w0=.10` artifact. This is a diagnostic, not a continuous or
global optimum proof, and the publication lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

Artifacts:

- `results/theta10_D55_alt_opt/ao_report.json`
- `results/theta10_D55_alt_opt/ao_report.md`
- `results/theta10_D55_alt_opt/ao_summary.csv`
- `results/theta10_D55_alt_opt/ao_iterations.csv`
- `results/theta10_D55_alt_opt/ao_objective_evaluations.csv`
- `results/theta10_D55_alt_opt/ao_convergence.png`
- `results/theta10_D55_alt_opt/ao_convergence.pdf`
- `results/theta10_D55_alt_opt/ao_parameter_trajectory.png`
- `results/theta10_D55_alt_opt/ao_parameter_trajectory.pdf`
- `results/theta10_D55_alt_opt/run_theta10_D55_alt_opt.py`

Driver SHA-256: `e173c61fa35387c7dc263148404cb479916776a2257910b7daf0ba3cdd65b06c`.

## EVID-0120 - Theta10/D55 unconstrained three-scheme exact diagnostic

Date: 2026-10-07

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC ENVELOPE; STRICT FIXED-BINARY64 REFERENCE UNRESOLVED

The user-authorized diagnostic reran the positive theta10/D55 physical setup
over the exact 26-distance grid with AO and phase noise OFF, fixed
`tau_zen=.92`, `epsilon_ch=.0186`, `beta=.95`, and the current direct-
`Z_minus` evaluator. Peak-photon and common modulation-budget constraints were
disabled in the runtime config. It evaluated 165 hash-matched exact ensemble
rows at every distance (4,290 candidate rows) and selected 78 rows: 26 each
for independently optimized Uniform, fixed MB, and independently optimized MB.

Uniform remains positive through exact 25 km and is non-positive at exact
25.5 km. Fixed MB and optimized MB remain positive at the largest exact point,
40 km. The optimized MB ridge moves with distance: it reaches
`(nu_raw,V_A)=(.15,6.5)` at 20 km, then `.16,6.0`, `.165,5.5`, and declines
toward `.15,3.5548673904962893` by 29--40 km. No selected optimized-MB point
uses `V_A>=8`; exact `V_A=8` probes are below the selected envelope, so the
observed ridge does not push to the tested high-VA boundary. Exact `nu=.05`
and `.8` probes are also below the selected envelope.

The requested fixed decimal `V_A=1.3833230303` did not complete a new
binary64 source-moment calculation: the existing arbitrary-precision fallback
timed out. The fixed curve therefore uses the pre-existing hash-matched exact
row `V_A=1.3833230302980657`, which differs by `1.9342305535e-12` and matches
the requested value at the displayed ten-decimal precision. No `C,w` or SKR
interpolation was used. Strict exact compliance for the requested binary64
value remains unresolved.

The figure uses `ax.set_yscale("symlog", base=10, linthresh=1e-4)` and retains
all negative Uniform rows and the zero line. The run is diagnostic-only and
does not select a baseline or change the publication lifecycle.

Artifacts:

- `results/skr_vs_distance_theta10urad_D55cm_unconstrained_three_scheme/skr_vs_distance_three_scheme.png`
- `results/skr_vs_distance_theta10urad_D55cm_unconstrained_three_scheme/skr_vs_distance_three_scheme.pdf`
- `results/skr_vs_distance_theta10urad_D55cm_unconstrained_three_scheme/skr_vs_distance_three_scheme.csv`
- `results/skr_vs_distance_theta10urad_D55cm_unconstrained_three_scheme/run_report.json`
- `results/skr_vs_distance_theta10urad_D55cm_unconstrained_three_scheme/run_theta10_D55_unconstrained_three_scheme.py`

Experiment hash: `bac18c1750267dc8eea16a29d1d7974b1ece7d1c0dfc9d9634ef21986ef9a4aa`.
Publication lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0119 - Theta10/D55 three-scheme exact distance comparison

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC FIGURE; PUBLICATION LIFECYCLE UNCHANGED

The exact validated theta10/D55 configuration was rerun over the requested
20--40 km grid plus exact points at 25.5, 26.5, 27.5, 28.5, and 29.5 km. The
three curves use the same recomputed channel and direct-`Z_minus` evaluator:
optimized Uniform over the exact VA bank, fixed MB `nu=.2,
V_A=1.3833230303`, and best feasible exact candidate from the 145-point MB
bank. Uniform source moments `.02,.04,.06,.30,.50` were added by the exact
arbitrary-precision worker; all requested coarse VA source rows are now
available.

Uniform selects `V_A=1.5` at 20 km, `1.075` at 22 km, `.8` at 25 km, `.7` at
30 km, and `.5` at 35--40 km. Its exact sign bracket is `25 km` positive and
`25.5 km` non-positive. Fixed and optimized MB remain positive through the
largest exact-tested distance, 40 km. Optimized MB selects `(nu=.1,V_A=4.0)`
at 20/21 km and `(nu=.15,V_A=3.5548673905)` from 21.939 km onward.

At 20/22/25/30/35/40 km, optimized MB exceeds optimized Uniform by
`0.106027, 0.065380, 0.032224, 0.011539, 0.005265, 0.002956` bits/use;
fixed MB gains are `0.065215, 0.043788, 0.023295, 0.008849, 0.004135,
0.002348`. The decomposition is beta-I_AB dominated except at 20 km for
fixed MB, where its lower chi_BE is the main contribution.

Artifacts:

- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/skr_vs_distance_three_scheme.png`
- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/skr_vs_distance_three_scheme.pdf`
- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/skr_vs_distance_three_scheme.csv`
- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/skr_vs_distance_three_scheme_report.json`
- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/uniform_optimized_candidates.csv`
- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/mb_fixed_results.csv`
- `results/skr_vs_distance_theta10urad_D55cm_three_scheme/mb_optimized_candidates.csv`
- `scripts/run_theta10_D55_three_scheme.py`

No baseline selection, training, final-test access, or publication claim follows.
Publication lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0118 - Transition-region theta/D_r Uniform frontier

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR TRANSITION DIAGNOSTIC; NO 30--40 KM SOLUTION

The continuation searched only `theta_div={15,20,25,30,35,40,45,50} urad`
and `D_r=.30--.80 m`, with exact screening at 20 and 25 km. All physical and
security parameters remained frozen, and the exact Uniform VA bank was expanded
with fresh arbitrary-precision source moments at `.14,.18,.20`.

Positive transition branches are:

| theta | Dcrit(20) | Dcrit(25) | interpretation |
|---:|---:|---:|---|
| 15 urad | 0.553045 m | 0.642847 m | needs very-large aperture for 25 km |
| 20 urad | 0.654944 m | 0.766989 m | needs very-large aperture |
| 25 urad | 0.756441 m | no positive point at 25 km below 0.80 m | boundary-limited |
| 30--50 urad | no positive point at 20 km below 0.80 m | unresolved | no transition candidate |

At every exact bisection boundary, `T_eff` is
`0.0898274551` (variation below 1e-9), confirming the previous critical-
transmittance behavior. Full-distance refinement of four representative
frontier candidates found no target 30--40-km crossing: theta15 with `.60 m`
is positive only at 20 km; theta15 with `.65/.70 m` and theta20 with `.80 m`
are positive through 25 km but non-positive at 30 km.

All transition candidates require `D_r>0.55 m` for positivity at 25 km and
therefore belong to the very-large airborne-terminal tier. No category-C/D
candidate exists; MB was not run because the Uniform optical frontier does not
contain a 30--40-km candidate.

Artifacts:

- `results/transition_theta_dr_frontier/transition_theta_dr_frontier_report.json`
- `results/transition_theta_dr_frontier/transition_screen_summary.csv`
- `results/transition_theta_dr_frontier/transition_aperture_bisection_exact.csv`
- `results/transition_theta_dr_frontier/transition_pareto_frontier.csv`
- `results/transition_theta_dr_frontier/transition_refined_distance_exact.csv`
- `results/transition_theta_dr_frontier/transition_refined_summary.csv`
- `scripts/run_transition_theta_dr_frontier.py`

No publication figure, baseline selection, or MB evaluation occurred.
Publication lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0117 - Joint theta-divergence/receiver-aperture coarse search

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR COARSE DIAGNOSTIC; NO PRIMARY-DOMAIN SOLUTION

The joint diagnostic searched the full-angle divergence set
`{50,75,100,125,150,175,200,223,250} urad` and receiver diameters
`{.10,.15,.20,.25,.30,.35,.40,.45,.50,.55} m` at exact distances
`{20,25,30,35,40} km`. For every pair it derived
`w0=2 lambda/(pi theta_div)`, recomputed the full channel, and evaluated the
Uniform exact direct-`Z_minus` path. The search kept epsilon `.0186`, beta `.95`,
AO/phase OFF, peak 30 photons, and no artificial `V_A<=1.5` budget.

All 90 optical pairs were `NONPOSITIVE_AT_20`; no `CROSSING_20_30`,
`TARGET_CROSSING_30_40`, or `POSITIVE_THROUGH_40` candidate exists in the
primary domain. The best exact-tested K at 20 km is `-3.3000236312e-5`
(`theta=50 urad`, `D_r=.10 m`); the best at 30/40 km is
`theta=250 urad`, `D_r=.10 m`, with `K(30)=-3.7407493759e-5` and
`K(40)=-2.3503457542e-5`. The largest coarse `T_eff` is only about
`0.01577`, below the previous theta10 aperture critical-transmittance region.

Exact source moments `.14,.18,.20` were generated with the arbitrary-precision
fallback and retained with support 256. The resulting Uniform bank has 17
exact VA rows; no source interpolation was used. Continuous VA closure remains
unresolved for the remaining missing rows, but it cannot change the stated
cache-bound “no solution” result without additional exact source generation.

Because no Uniform crossing candidate exists, MB evaluation, local optical
refinement, and full-distance refinement were not run; this is the prescribed
fail-closed stop condition, not a missing result.

Artifacts:

- `results/joint_theta_dr_optical_search/joint_theta_dr_uniform_report.json`
- `results/joint_theta_dr_optical_search/uniform_coarse_exact.csv`
- `results/joint_theta_dr_optical_search/uniform_coarse_summary.csv`
- `results/joint_theta_dr_optical_search/uniform_coarse_top_candidates.csv`
- `scripts/run_joint_theta_dr_optical_search.py`

No model/security/noise/divergence parameter outside the declared search was
changed. No publication figure, baseline selection, training, or final-test
evaluation occurred. Publication lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0116 - Theta10 receiver-aperture Uniform diagnostic

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR CACHE-BOUND DIAGNOSTIC; CONTINUOUS VA UNRESOLVED

The controlled aperture run changed only receiver diameter for the current
full-angle `theta_div=10e-6 rad` baseline. It kept `w0=0.0986760647169751 m`,
fixed altitudes, `tau_zen=.92`, `epsilon=.0186`, beta `.95`, AO/phase OFF,
direct `Z_minus`, peak 30 photons, and the common `0<V_A<=1.5` budget. The
channel was recomputed for every `(D_r,L)` pair; no `T_eff` reuse or SKR
interpolation occurred.

The first exact diameter sweep covered 11 diameters and 5 distances, with 11
current exact Uniform source rows in the allowed VA budget. The best exact
tested candidate remains cache-bound because requested VA source moments
`{.02,.04,.06,.20,.30,.50,.75,1.0,1.25,1.5}` are missing.

Exact channel bisection brackets for `K_max=0` over the available exact VA
bank are:

| distance | lower nonpositive D_r | upper positive D_r | V_A* |
|---:|---:|---:|---:|
| 20 km | 0.4918111434 m | 0.4918111435 m | 0.8 |
| 22 km | 0.5124720303 m | 0.5124720304 m | 0.8 |
| 25 km | 0.5446439748 m | 0.5446439749 m | 0.8 |

The sweep is not monotone at small apertures: `D_r=.12--.45 m` remains
negative and can be more negative than `D_r=.10 m`, even though `T_eff`
increases, because the direct security term changes with the channel. Positive
exact-tested points first appear at `D_r=.50 m` for 20 km and at `D_r=.55 m`
for 22 and 25 km. At `D_r=.55 m`, the current theta10 run reproduces the old
positive-Uniform sign pattern at 19, 20, 22, and 25 km; differences in values
are due to the old `w0=.10 m` versus current theta10-derived waist.

Representative exact-grid operational endpoints are: no positive point for
`D_r=.10,.15,.20,.30 m`; `D_r=.50 m` remains positive only through 20 km;
`D_r=.55 m` remains positive through 25 km and is negative at 26 km.

Artifacts:

- `results/theta10_receiver_aperture_uniform_diagnostic/theta10_receiver_aperture_uniform_report.json`
- `results/theta10_receiver_aperture_uniform_diagnostic/aperture_sweep_exact.csv`
- `results/theta10_receiver_aperture_uniform_diagnostic/threshold_bisection_exact.csv`
- `results/theta10_receiver_aperture_uniform_diagnostic/representative_aperture_distance_exact.csv`
- `results/theta10_receiver_aperture_uniform_diagnostic/diameter_055_vs_old_provenance.csv`
- `scripts/run_theta10_receiver_aperture_uniform_diagnostic.py`

No security evaluator, divergence, noise, AO, phase, or pointing parameter was
changed. No publication figure, baseline selection, training, or final-test
evaluation occurred. Publication lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0115 - Provenance audit of the historical positive-Uniform figure

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR PROVENANCE DIAGNOSTIC; NO REPLACEMENT FIGURE

The historical figure is
`results/revised_hap_uav_optical_baseline_figure/skr_vs_distance_redraw_symlog.png`,
rendered by `scripts/render_skr_vs_distance_redraw_symlog.py` from the exact
table `skr_distance_table_extended.csv`. Its source contains 83 distances and
166 rows, with a symlog axis, Uniform last exact positive at 25 km, first exact
negative at 26 km, and MB last exact positive at 800 km/first negative at 810 km.

The recovered physical baseline is `h_HAP=20 km`, `h_UAV=1 km`,
distance-dependent `zeta=acos(19000/L)`, `w0=0.10 m`, full divergence
`9.867606471697512 urad`, receiver diameter `0.55 m` (radius `0.275 m`),
`tau_zen=0.92`, `epsilon_ch=0.0186`, beta `.95`, AO OFF, phase noise OFF,
and peak guard 30 photons. It additionally enforced the common diagnostic
`V_A<=1.5` SNU budget. The Uniform curve is not one fixed VA: its sparse exact
envelope uses `1.075` through 24 km, `.8` at 25--27 km, `.7` at 28--30 km,
`.6` through 75 km, and `.1` from 80 km onward. MB uses the fixed exact row
`nu_raw=.2`, `V_A=1.3833230302980657` in the common-feasible envelope.

Every distance-dependent channel quantity in the source was recomputed; the
source report records `channel_recomputed_at_each_distance=true`,
`fixed_T_eff_reused=false`, and no interpolation or new source moments. The
current exact evaluator uses deterministic heterodyne MI and direct `Z_minus`
with the same hash-matched C,w rows. Ten short-distance reproductions pass with
maximum absolute SKR difference `0.0`.

The old positive points therefore come from the old optical baseline and its
sparse per-distance VA envelope, not from an obsolete security model. Relative
to the current theta10urad/D10cm run, the old `T_eff` is larger by about
`8.7e3`--`1.38e4` at 20--22 km (39--41 dB), primarily from the `0.55 m`
receiver aperture. Exact VA sensitivity at the old physical baseline was also
recorded for `.08,.10,.12,.13,.15`; all five are negative at 20, 22, 25, and
30 km, so the old positivity is not caused by `V_A=0.1`.

The source report's final-model hash is the pre-re-freeze `8ec018...01843`,
while the current model is `df83ea...78c15`; this is provenance context, not a
security-model substitution. The table hash matches the render report after
LF normalization; the working copy stores the CSV with CRLF line endings.

Artifacts:

- `results/positive_uniform_provenance_audit/positive_uniform_provenance_audit.json`
- `results/positive_uniform_provenance_audit/old_uniform_points.csv`
- `results/positive_uniform_provenance_audit/direct_reproduction_comparison.csv`
- `results/positive_uniform_provenance_audit/va_sensitivity_old_physical.csv`
- `results/positive_uniform_provenance_audit/migration_stage_summary.csv`
- `results/revised_hap_uav_optical_baseline_figure/skr_vs_distance_redraw_symlog.png`
- `results/revised_uniform_mb_common_feasible_extended_diagnostic/revised_uniform_mb_common_feasible_report.json`

No new parameter search, source-moment generation, MB rerun, or replacement
figure was performed. Publication lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0114 - Uniform modulation-variance verification at theta10urad/D10cm

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC; CONTINUOUS VA OPTIMUM UNRESOLVED

The Uniform-only diagnostic kept the theta10urad/D10cm physical and security
configuration unchanged: `theta_div=1e-5 rad`, derived
`w0=0.0986760647169751 m`, `D_r=0.10 m`, `epsilon_total=0.0186`, beta `.95`,
AO/phase noise OFF, direct `Z_minus`, and the 30-photon peak constraint with
no artificial `V_A<=1.5` budget. The implementation-derived peak domain is
`0 < V_A <= 22.666666666666668`, from
`max |alpha|^2=1.3235294117647058` at `V_A=1`.

The exact cache now covers 14 Uniform variances over all 23 requested
distances, for 322 exact rows:
`{0.05,0.08,0.10,0.11,0.12,0.13,0.15,0.60,0.70,0.80,1.075,2.05,3.025,4.0}`.
The requested values without exact source moments remain explicitly listed in
`uniform_va_missing_source_points.csv`; no `C,w` interpolation was used.
The best exact-tested envelope selects `V_A=0.12` through 31 km and
`V_A=0.13` from 31.5--40 km. Every selected exact SKR is negative; the least
negative value is `-4.655082460069959e-6` at 20 km. Hence there is no exact
positive point or exact sign crossing in 20--40 km.

The current distance curve's `V_A=1.075` is a fixed reference-bank row, not a
per-distance optimization (`source_cache_key=37ee8d498878bf3a4f2f351298ab603116798215645716cdcf2a66069fe8f52b`,
`ensemble_hash=58ceb118407aefed1b68f45de5422e33943f4e26dd5b37251c4f99329e7f2589`).
The exact `V_A=0.1` source is present
(`source_cache_key=ad776e1215e444b17184488853caf44339b37cd407b90a42579e650603780b9f`,
`ensemble_hash=ccd5dfd54a3405070ab3f519d65c8e6cbbff0a9de45e95dd5b7924a86f233ff4`).
At 30 km, the prior `-1.0552627311444242e-5` is exactly the `V_A=1.075`
row, while the prior `-5.64e-6` sensitivity value is the `V_A=0.1` row
`-5.644144701089094e-6`; the new best exact-tested row is `V_A=0.12`,
`-5.6363414056015415e-6`.

Strictly, `V_A=0.1` is not the best exact-tested variance, but its largest
gain to the exact-tested envelope is only `1.220287529912716e-8` bits/use,
below the frozen `1e-6` absolute SKR tolerance. The requested classification
is therefore `VA=0.1 NEAR-OPTIMAL WITHIN NUMERICAL TOLERANCE`, not a claim of
continuous global optimality. Optimizing `V_A` alone is insufficient to
produce positive Uniform SKR under theta_div = 10 µrad, D_r = 0.10 m.

Artifacts:

- `results/uniform_va_optimization_theta10_D10cm/uniform_va_verification_summary.json`
- `results/uniform_va_optimization_theta10_D10cm/uniform_va_evaluated_points.csv`
- `results/uniform_va_optimization_theta10_D10cm/uniform_va_selected_by_distance.csv`
- `results/uniform_va_optimization_theta10_D10cm/uniform_va_landscapes_20_30_35_40.csv`
- `results/uniform_va_optimization_theta10_D10cm/uniform_va_missing_source_points.csv`
- `scripts/run_uniform_va_optimization_theta10.py`

No MB was rerun and no publication figure was redrawn. Publication lifecycle
remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0113 - Divergence-angle sensitivity search: no Uniform 30--40 km crossing

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC SEARCH; NO TARGET DIVERGENCE SELECTED

The theta-divergence sensitivity runner evaluated the requested coarse range
`10--200 urad` and expanded probes at `5,250,300 urad`. It recomputed the
complete channel for each `(theta_div,L)` pair with `D_r=0.10 m`, derived
`w0=2 lambda/(pi theta_div)`, reused only peak-feasible exact source rows, and
optimized Uniform over the available exact bank without a `V_A<=1.5` cap.

Every tested divergence was `TOO_NARROW_RANGE` for the requested criterion:
Uniform was already non-positive at 30 km. No physically evaluated candidate
satisfied `K_Uni(30)>0` and `K_Uni(40)<0`; no theta was selected and no final
three-curve publication-style figure was generated by the sensitivity runner.

Artifacts:

- `results/skr_vs_distance_theta_sensitivity_D10cm/theta_sensitivity_table.csv`
- `results/skr_vs_distance_theta_sensitivity_D10cm/theta_sensitivity_exact_rows.csv`
- `results/skr_vs_distance_theta_sensitivity_D10cm/theta_sensitivity_report.json`
- `scripts/search_theta_div_uniform_crossing.py`

This is a diagnostic parameter search only. It does not alter the frozen model,
select a baseline, authorize training, or change publication lifecycle.

## EVID-0112 - Theta10urad/D10cm SKR-versus-distance rerun

Date: 2026-10-02

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC RERUN; PUBLICATION LIFECYCLE UNCHANGED

The new distance experiment changes only the full-angle divergence to
`theta_div=10e-6 rad`, derives `w0=0.0986760647169751 m`, and keeps
`D_r=0.10 m`, `r_r=0.05 m`, fixed altitudes, AO OFF, phase noise OFF,
`epsilon_total=0.0186`, beta `.95`, and the 30-photon peak guard. The former
`V_A<=1.5` guard was not used.

The runner recomputed channel moments at all 23 requested distances and loaded
the full 145-row resolved bank, retaining 84 peak-feasible exact ensembles
(9 Uniform, 75 MB). The output contains three curves: fixed Uniform
(`V_A=1.075`), fixed MB (`nu_raw=.2`, `V_A=1.3833230302980657`), and MB
optimized by exact-bank selection per distance. The figure is linear-y because
Uniform is negative over the tested range; no positive data were hidden.

Artifacts:

- `results/skr_vs_distance_theta10urad_D10cm/skr_vs_distance_clean.{png,pdf}`
- `results/skr_vs_distance_theta10urad_D10cm/skr_vs_distance_results.csv`
- `results/skr_vs_distance_theta10urad_D10cm/previous_200urad_comparison.csv`
- `results/skr_vs_distance_theta10urad_D10cm/skr_vs_distance_report.json`
- `results/skr_vs_distance_theta10urad_D10cm/validation.json`
- `scripts/run_skr_vs_link_distance_theta10urad.py`

At 10urad/D10cm, Uniform is non-positive from 20 km onward; fixed MB and MB
optimized remain positive through 40 km. This is a diagnostic exact-bank
comparison, not continuous re-optimization or a publication claim.

## EVID-0111 - Final local stability and exact high-nu closure

Date: 2026-10-01

Status: CURRENTLY_VERIFIED_PASS; GLOBAL_OPTIMUM_RESOLVED FOR THE FROZEN NUMERICAL REGION

The final continuation added 26 exact points: a local refinement around
`(nu_raw,V_A)=(0.165,5.5)` and low/intermediate/moderate VA probes for
`nu_raw={0.5,0.6,0.8}`, plus the missing `.4,3.0` slice point. Total exact
coverage is now 145 rows. The best exact candidate remains
`(0.165,5.5)` with `K=0.07904194520968355`.

The top-two exact gap is `3.1826895463e-7 bits/use`. GH orders 8/16/32/64
changed MI by at most `1.498e-10` across the top ten, so the ranking is stable.
The exact high-nu slice maxima are:

| nu_raw | best tested V_A | max exact SKR |
|---:|---:|---:|
| 0.4 | 3.0 | 0.0700162812 |
| 0.5 | 3.0 | 0.0638542433 |
| 0.6 | 3.0 | 0.0538106806 |
| 0.8 | 1.5 | 0.0465739506 |

The lower-VA and upper-VA boundaries remain closed, and the high-nu sequence
is decreasing through `nu_raw=0.8`. All lifecycle criteria in the user protocol
are satisfied. No model/hash/Holevo/constraint change, interpolation, training,
final-test access, or baseline selection occurred.

Final status: `GLOBAL_OPTIMUM_RESOLVED`.

Artifacts:

- `results/redesigned_baseline_global_mb_va/continuation_final_summary.json`
- `results/redesigned_baseline_global_mb_va/continuation_final_report.md`
- `results/redesigned_baseline_global_mb_va/evaluated_points.csv`
- `results/redesigned_baseline_global_mb_va/adaptive_domain_history.csv`

## EVID-0110 - Targeted upper-VA ridge continuation and sparse boundary closure

Date: 2026-10-01

Status: CURRENTLY_VERIFIED_PASS FOR 42 CONTINUATION POINTS; GLOBAL OPTIMUM UNRESOLVED

The continuation reused the frozen redesigned model/configuration and exact
cache. It added 42 exact rows without restarting a rectangular grid. Stage 1
evaluated all six requested `(nu_raw,V_A)` points at `nu={0.10,0.15}` and
`V_A={4.5,5,6}`. Stage 2 evaluated the `nu={0.05,0.075,0.10,0.125,0.15,
0.175,0.20}` ridge at `V_A=6` plus the `V_A=8` anchors. Stages 3/5/6/7
performed local exact refinement; Stage 4 evaluated seven sparse boundary
points.

The best exact candidate moved from `(0.15,6)` to
`(nu_raw,V_A)=(0.165,5.5)`:
`I_AB=0.639529447234013`, `beta I_AB=0.6075529748723123`,
`chi_BE(Z-)=0.5285110296626288`, `SKR=0.07904194520968355`.
The observed ridge moved toward both higher `nu_raw` and lower `V_A` relative
to the prior `(0.15,6)` point. The exact midpoint `(0.165,5.55)` was also
evaluated and did not exceed the winner.

Boundary evidence: `V_A=0.025` has three negative exact rows near `-0.01657`;
`V_A=8` has three exact rows below the winner; high-`nu` rows at
`nu={0.25,0.30,0.40}`, `V_A=5.5` decrease from `0.07604` to `0.05314`.
The expanded `nu_max=0.8` boundary has no exact point, so the final status
remains `GLOBAL_OPTIMUM_UNRESOLVED`.

Artifacts:

- `results/redesigned_baseline_global_mb_va/continuation_final_summary.json`
- `results/redesigned_baseline_global_mb_va/continuation_final_report.md`
- `results/redesigned_baseline_global_mb_va/evaluated_points.csv`
- `results/redesigned_baseline_global_mb_va/adaptive_domain_history.csv`
- `results/redesigned_baseline_global_mb_va/continuation_stage_*_new_points.csv`

Continuation hashes:

```text
continuation runner: 5430c888dc6f9741e64a0b5066d809aaceba930e65dcca21a96d52e2c7c48851
final summary:       22eed5995afef0ca23d1e7b985963995d0f81c014a3e1e00b7924ef97457ebd5
final report:        d3e4277d6a1e2bc66617b385169c7ac232b54dc3a602524de8693659b7003367
evaluated CSV:       08ef2c68447d1b9f08aab09d22710a5311856af6aab6066e0c00b6930b8627a7
domain history:      2665aa0bd75e26ea11286cd2f1b0f1f14adc8ee9b114559ea41c2fb42259fffc
```

No physical-model change, interpolation, full-Z evaluation, Adam, training,
final-test access, baseline selection, or publication-scale claim occurred.

## EVID-0109 - Redesigned-baseline re-freeze and cache-bound global MB/V_A search

Date: 2026-10-01

Status: CURRENTLY_VERIFIED_PASS FOR MODEL/CHANNEL AUDIT AND 77 EXACT POINTS;
GLOBAL_OPTIMUM_UNRESOLVED

The author-authorized experiment re-freezes `tau_zen=0.92`, `w0=0.10 m`,
`D_r=0.55 m`, AO OFF, phase noise OFF, constant
`epsilon_total=0.0186 SNU`, `beta=0.95`, no peak/budget constraint, no fixed
upper bound on `nu_raw` or `V_A`, and direct `Z_minus` Holevo. The dedicated
overlay is `configs/redesigned_baseline_global_mb_va.yaml`; historical configs
and results were not overwritten.

The canonical channel recomputation passed all regression checks:
`omega_L_eq=1.4180699494088576 m`, `A0=0.9981187282426919`,
`T_eff=0.20322737033662663`, and loss `6.9201780236409185 dB`. Constant
epsilon was checked at `V_A={0.05,1,3,12}`. Candidate construction accepted a
diagnostic peak above 30 photons, proving the old peak guard is inactive.

The exact cache-bound run recomputed deterministic GH MI and direct-Z-minus
Holevo/SKR for 77 exact ensemble/source-moment points under composite model
hash `a85cc9bd8f321b93f407eaf7e1c3589e71ed6df3fb036c7178a56a602eb7fd58`.
One new full-support AP point, `(nu_raw,V_A)=(0,0.05)`, completed in 1406 s;
all other rows reused only exact ensemble/source-implementation-matched C,w
and recomputed the new-channel SKR.

Best exact-tested rows are Uniform `(0,1.075)` with
`K=0.008551627907451953` and MB `(0.15,3.5548673904962893)` with
`I_AB=0.4441812201448716`, `beta I_AB=0.421972159137628`,
`chi_BE=0.346317801601816`, and `K=0.07565435753581196`. These are not global
optima. The expanded working domain `[0,0.8] x [0.025,6]` has no exact rows on
the upper-nu or upper-VA boundaries and insufficient global lower-VA coverage.
Only the `nu=0` boundary is closed. Final status is
`GLOBAL_OPTIMUM_UNRESOLVED`.

Primary hashes:

```text
runner:           28d38444990b210278eefad21971fe851a5f8098ab78ff13a870409698525763
freeze config:    8deb1aa04e4a64aa22cacce6ac8d3945231881ba5dc7ac435f2657aa8fc942aa
summary:          bbcafeb58b059758bfcbe3304e63c1cdd389ca9b30df1a4e7fed8fffdd3f1869
evaluated points: 31e7fa672d28c962dd4ec51407fa28520c4829a56fe72f5ea72e9f44ded9fe79
channel audit:    901185545b73abf52b9f3308f6c920b3dd2bdcfbea4cc525f992aceaa4267a6c
```

No Adam/SGD, interpolation, full-Z result, old-channel SKR, training,
final-test access, baseline selection, or publication-scale claim was used.

## EVID-0108 - Clean positive-SKR figure redraw

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR VISUALIZATION-ONLY REDRAW; NO NEW EVALUATION

A minimal clean figure was rendered from only the existing extended table and
redraw report. It contains Uniform 256-QAM and MB-shaped 256-QAM, positive
SKR rows only, circular exact-tested markers connected in tested order, a
standard logarithmic y-axis, a white background, a short title, and a clean
two-entry legend. It deliberately contains no diagnostic subtitle, budget or
configuration text, crossing labels, arrows, footer, inset, zero line, or
negative branch.

The renderer validated the unchanged 166-row source table and plotted 8
positive Uniform rows plus 63 positive MB rows. No channel/security rerun,
source moment, candidate, new distance, or interpolation occurred.

Hashes are:

```text
renderer:      13dae4eea621ed3b40b9ad57444b206a66cc9a01f0d3051202468c796d6824e6
clean PNG:     f16d70babb140e2cab906718ab39103e8ec28378be80fe459ce87ffa27594aca
clean PDF:     cd5e2775b89aaab583ffc270303db13d9a16a0dfcfca268d701980cb4a77ed42
clean report:  c6d3553c68f7dbba34f40be5f3b22401a5df023dc86a5c986001af764f55046e
```

This is a presentation-only diagnostic asset; the lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0107 - Positive-SKR-only logarithmic redraw

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR VISUALIZATION-ONLY REDRAW; NO NEW EVALUATION

The current diagnostic figure was redrawn from only the existing
`skr_distance_table_extended.csv` and
`skr_vs_distance_redraw_extended_report.json`. The new figure retains only
rows with `SKR > 0`, uses a standard logarithmic y-axis, and contains only
Uniform 256-QAM and MB-shaped 256-QAM. It plots 8 positive Uniform rows and
63 positive MB rows; zero negative rows are plotted.

The useful exact-tested endpoints remain Uniform through 25 km and MB through
800 km. The first-negative distances 26 km and 810 km appear only as short
text annotations; no negative point, zero line, crossing interpolation, new
distance, channel/security rerun, source moment, or candidate was added. The
figure spans 18--820 km so the positive MB endpoint and both crossing labels
remain visible.

Hashes are:

```text
renderer:       bcc7d347698de6ae390e03379633fea3301e326427d32afa8bf737cb00d62ae7
positive PNG:   239592be235d21a1c63477bc6e8a0f2e671fc6b729d33b232168d24e5442ab05
positive PDF:   a68e518b391879fbde7275b7dfb0708823725a615fd3670478be78779d29a094
positive report:9217ba67a2de8373a3228741743b212c461512f963d54a6d9ed258fe5b22f956
```

The MB 800-km point remains a very-low-rate diagnostic value, not convergence,
operational, or publication evidence. Lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0106 - Clean symlog redraw from the existing extended exact table

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR VISUALIZATION-ONLY REDRAW; NO NEW EVALUATION

The extended SKR figure was redrawn using only the existing
`skr_distance_table_extended.csv` and
`skr_vs_distance_redraw_extended_report.json`. The new figure has the exact
title `Positive-SKR vs Link Distance`, the requested diagnostic subtitle, a
symlog SKR axis with `linthresh=1e-11`, exact-tested markers connected in
distance order, a `SKR = 0` line, short 25/26-km and 800/810-km endpoint
annotations, and a minimal `MB sign bracket` inset covering 790--820 km.

The renderer validated 83 distances and 166 rows, the common `0 < V_A <= 1.5`
budget, exact/hash identifiers, and the existing report's no-interpolation and
no-new-moments provenance. It did not rewrite the source table and did not
recompute a channel, security term, source moment, or candidate.

Input and output hashes are:

```text
renderer:       da207f0cfbefe8d37a3a900c902eec797ee10e72e4dbc1754bbd9adddeead9e8
source table:   2ab2c66d1db367a08ef3fe23c975d7b492a12479ab80b6b5a13ef4fc8a1a11d1
source report:  b83c0a4cade1b1c2188615d63421b37f1655db3aea07b8fe17850bb4e406479d
symlog PNG:     5601fb40b63a672817f8f831abc75d018f92e37d43d824d58f70c8285c0046e0
symlog PDF:     b55c64a139bcee3d430b631c945f9b0cc16ba903882cc8aeaee27da5bc43fe36
symlog report:  4558d3971c8b1fc34ee9c59cc18d1473cbe3edde898b3b30c7d365280b674a18
```

The 800/810-km MB values remain O(1e-11) bits/use and are low-rate
diagnostic observations, not convergence, operational, or publication
evidence. The lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0105 - Extended common-feasible distance diagnostic and redraw

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC-ONLY EXTENSION; LOW-RATE ENDPOINTS REQUIRE NUMERICAL CAUTION

The common-feasible exact-cache diagnostic was extended without changing the
baseline or candidate set. It retained `w0=0.10 m`, `D_r=0.55 m`,
`epsilon_ch=0.0186 SNU`, `beta=0.95`, heterodyne reverse reconciliation, AO
OFF, phase noise OFF, `0 < V_A <= 1.5 SNU`, and `n_peak=30`. The same 5
feasible Uniform and 5 feasible MB exact/hash-matched candidates were used;
Binomial remained absent. The channel was recomputed at every one of 83
tested distances, producing 166 Uniform/MB envelope rows.

The exact-tested endpoint results are:

```text
Uniform: last exact-positive = 25 km; first exact-negative = 26 km
MB:      last exact-positive = 800 km; first exact-negative = 810 km
```

Thus the MB exact-tested positivity-loss bracket is 800--810 km, and its
last positive tested endpoint is 775 km farther than Uniform's 25-km endpoint.
No crossing was interpolated. The MB bracket is a very-low-rate numerical
diagnostic: `SKR(800 km)=3.19264614745e-12` and
`SKR(810 km)=-1.30785160479e-11` bits/use. It is not convergence evidence,
an operational range, or a publication claim.

The new redraw assets are `skr_vs_distance_redraw_extended.png`,
`skr_vs_distance_redraw_extended.pdf`, `skr_distance_table_extended.csv`,
and `skr_vs_distance_redraw_extended_report.json`. The line plot connects
only existing exact-tested points; an inset shows the 750--1000-km sign
bracket. The extension report and source runner hashes are:

```text
extension runner: 114a1f43bede7076203f0713a137245e771d1d4c02854a05c9be08fd462f4249
renderer:         0a51eaba948d31a3c3a1d09569253fabdef1828cb9a2fdb897087ae9e4c49b6c
source report:    b44cb570a8dfe80f31aab604715b6046f2bcc1e86e1e3256f11e9519f1db1cc1
redraw PNG:       c83e0da4e0a1c2ae2287c6ff908e08f52f1d0e14436a0b6edc1f62c88b8eaa61
redraw PDF:       39b2606386981f34a16cd61ad967006a8bcad425eadde24888a25df56e01897a
extended table:   2ab2c66d1db367a08ef3fe23c975d7b492a12479ab80b6b5a13ef4fc8a1a11d1
redraw report:    b83c0a4cade1b1c2188615d63421b37f1655db3aea07b8fe17850bb4e406479d
```

No source moments, candidate generation, C,w interpolation, security-formula
change, or publication-scale workflow was performed. Lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0104 - Exact-point line redraw of common-feasible SKR figure

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC-ONLY VISUALIZATION REDRAW; NO NEW EVALUATION

The SKR figure was redrawn using only the existing
`results/revised_hap_uav_optical_baseline_figure/skr_distance_table.csv`,
the common-feasible `diagnostic_distance_envelope.csv`, and
`protocol_summary.csv`. The redraw contains only Uniform 256-QAM and
MB-shaped 256-QAM. It connects adjacent exact-tested points in distance order
with straight visual segments and circular markers; no intermediate points,
smooth fit, extrapolation, channel evaluation, security evaluation, source
moments, or C,w interpolation were added.

The new outputs are `skr_vs_distance_redraw.png` and
`skr_vs_distance_redraw.pdf`. The figure includes the exact endpoint
annotations: Uniform last exact-positive at 25 km, Uniform first
exact-negative at 26 km, and MB positive through the largest exact-tested
distance at 30 km. It also displays the 22-km and 25-km SKR/gain values, the
common-feasible baseline note, and
`Binomial omitted: no safe current-compatible exact C,w dataset.`

The redraw script rechecked the source report lifecycle, required distances,
26-row table/envelope identity, exact/hash identifiers, `V_A <= 1.5`, and the
protocol-summary endpoint records. Script, PNG, PDF, and redraw-report hashes
are respectively:

```text
52b9be5d7937568b418c13a11b37dc95522282410761a59614d86443d0820c69
6d659f7f304ae6e2e5a5be8cd46b814285c793c7ef074450f2ece0c2d5c5218f
b4a1c99822d52535ab47673befb8042cc5f0ebca494743b7f52786763cd51ca6
6ba677379a1e680f5e0cc9f9d6dd97ccec7b8d504c5978e203caf36a87e788e1
```

This is a visualization-only diagnostic redraw and remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0103 - Revised-baseline diagnostic figure export

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC-ONLY FIGURE EXPORT; NO NEW EVALUATION

The requested named figures and table were rendered from the verified
EVID-0102 common-feasible exact envelope. The renderer first checked the
diagnostic-only lifecycle, channel recomputation flag, no-new-moments flag,
no-interpolation flag, exact/hash status, common `0 < V_A <= 1.5 SNU`
budget, and the `n_peak_photons=30.0` feasibility flag for every retained
row. It then wrote 26 rows covering Uniform and MB at the 13 exact-tested
distances; Binomial remains omitted because no safe current-compatible exact
`C,w` dataset exists.

The main outputs are `results/revised_hap_uav_optical_baseline_figure/`
`skr_vs_distance.png`, `skr_vs_distance.pdf`, and
`skr_distance_table.csv`. The optional security-term outputs are
`betaIAB_vs_distance.{png,pdf}` and `chiBE_vs_distance.{png,pdf}`. The main
figure contains the exact requested title and common-budget note, exact
markers only, the `SKR = 0` line, and the annotation
`Binomial omitted: no safe current-compatible exact C,w dataset`.

No source moments, C,w interpolation, channel/security rerun, continuous
optimization, or precise zero-crossing interpolation was performed in this
export. The renderer hash is
`b6e8fc15335d849e3941ac7a10f982f7854fa2dd070a350879a4acd919615452`.
The main PNG/PDF/table hashes are respectively
`c46ac929e9138cd1eb9570408f8a27cdd080ae4754a8053605adbb5d028a1b41`,
`18d94eda755c0a1809010d2a8f31863d83c5abbd848c4e6aeaaf5272248b2dd8`, and
`556456536b3a9676e98c3d4b55b70956ffa7a749d58d4756079093d515f5db62`.
Lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0102 - Common-feasible Uniform/MB distance diagnostic

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC-ONLY COMMON-BUDGET COMPARISON; NO PUBLICATION CLAIM

The diagnostic enforced the same common modulation-variance budget
`0 < V_A <= 1.5 SNU` for Uniform 256-QAM and MB-shaped 256-QAM under the
revised optical fixture `w0=0.10 m`, `D_r=0.55 m`, `tau_zen=0.92`,
`epsilon_ch=0.0186 SNU`, `beta=0.95`, AO OFF, heterodyne detection, and
reverse reconciliation. The previous MB row at `V_A=3.5548673905` was
excluded. Existing `n_peak_photons=30.0` ensemble validation and the explicit
peak guard were applied identically to both protocols; all included rows
passed.

The run used only current hash-matched exact C,w rows: 8 safe Uniform rows
were available and 5 remained within the budget; 30 safe MB rows were
available and 5 remained within the budget. The 3 over-budget Uniform rows and
25 over-budget MB rows were recorded in `excluded_candidates.csv`. Binomial
was not evaluated because no safe current-compatible exact C,w dataset exists.
No source moments were generated, C,w values were interpolated, or global
optimization was run.

The channel was recomputed at every exact-tested distance
`{19,20,21,21.9393102292,22,23,24,25,26,27,28,29,30} km`; the 21.9393102292-km
point is the existing 30-degree fixture. The SKR figure uses exact markers
only, a zero line, and no connecting curve or zero-crossing interpolation.

The common-budget results are:

```text
Uniform: last exact positive = 25 km, SKR= 5.9111913793e-4, V_A=0.8
         first exact negative = 26 km, SKR=-2.9334046616e-4, V_A=0.8
MB:      last exact positive = 30 km, SKR= 7.8782598116e-3,
         V_A=1.3833230303, nu=0.2
         first exact negative = none in the tested distance set
```

MB has higher SKR than Uniform at all 13 exact-tested distances. The gains
are `0.0442303289` bits/use at 22 km and `0.0238529688` bits/use at 25 km.
The best feasible exact MB row at both distances is
`nu=0.2`, `V_A=1.3833230303`, with source hashes recorded in the CSV and
report.

At 22 km:

```text
Uniform: I_AB=0.1474215841, beta I_AB=0.1400505049,
         chi_BE=0.1317712050, SKR=0.0082792999
MB:      I_AB=0.1870755901, beta I_AB=0.1777218106,
         chi_BE=0.1252121817, SKR=0.0525096288
```

At 25 km:

```text
Uniform: I_AB=0.0580954986, beta I_AB=0.0551907236,
         chi_BE=0.0545996045, SKR=0.0005911191
MB:      I_AB=0.0990286303, beta I_AB=0.0940771988,
         chi_BE=0.0696331108, SKR=0.0244440880
```

The exact decomposition is
`delta_SKR = delta_(beta I_AB) - delta_chi_BE`. At 22 km the MB advantage
contains a larger-`beta I_AB` contribution of `0.0376713056` and a lower-
`chi_BE` contribution of `0.0065590233`. At 25 km the larger-`beta I_AB`
contribution is `0.0388864752`, while MB has *higher* `chi_BE` by
`0.0150335063`, which offsets part of the gain. Across the tested distances,
the summed positive contributions are `0.4530127708` from larger `beta I_AB`
versus `0.0604597970` from lower `chi_BE`; the primary observed driver is
larger `beta I_AB`, with lower `chi_BE` helping only at shorter distances.

### Evidence and provenance

- `scripts/run_revised_uniform_mb_common_feasible_diagnostic.py`, SHA-256:
  `44D17F7D10921E18F5F66D3363C7F9DF0700AACD275201A38CE5F4D88CAF3367`
- `results/revised_uniform_mb_common_feasible_diagnostic/revised_uniform_mb_common_feasible_report.json`, SHA-256:
  `08F20FC2605F586A583E2D45CC91980DAA77E9E063168BADC30805DAAB3CD621`
- `results/revised_uniform_mb_common_feasible_diagnostic/diagnostic_candidate_details.csv`, SHA-256:
  `458B7B9CC9FF137BE723129EB11A2E3880DFB91EDE032C7CB3C4B8DE4B3BAD36`
- `results/revised_uniform_mb_common_feasible_diagnostic/diagnostic_distance_envelope.csv`, SHA-256:
  `112A1000BDF705E37DB5C44EEBD63BDA717CBAA576EA6AAE7DE937F501A0E363`
- `results/revised_uniform_mb_common_feasible_diagnostic/protocol_summary.csv`, SHA-256:
  `455A02D447AE5A7830C5A9C489399C5D117AC775DD52C99E838D54BDCB4DBD63`
- `results/revised_uniform_mb_common_feasible_diagnostic/security_term_attribution.csv`, SHA-256:
  `C89786BFAF706D947E5320ABB348F8A90CEDD968E788F3B793A64C7365BEBF34`
- `results/revised_uniform_mb_common_feasible_diagnostic/availability.csv`, SHA-256:
  `B0CDC7CB706A7C3715F8D13282D65307F94E16368E1B36656EAE2BD6897B9CF7`
- `results/revised_uniform_mb_common_feasible_diagnostic/excluded_candidates.csv`, SHA-256:
  `714B961A114AF2FEA813198E6C02FCC55CF77D4FA4E985504B3EDEC8EC08D722`
- `diagnostic_skr_vs_distance.{png,pdf}`, SHA-256:
  `9E2984119FC139615426B69F3FA47D438D994B8DDC4AC79E21309309F6EFAA26`,
  `4D0715D81F63212DA16CB9D3501886880D49620E5CB134C5FDA1CAB2EAA7043D`
- `diagnostic_beta_iab_vs_distance.{png,pdf}`, SHA-256:
  `009B07D049A0F4CB039ABCF03A94C93A35C4661232AB5B1D190913424455707A`,
  `EF2D0A82586BC2884692894EF5C3C43D00EC1F22D7E996DAE8DCF4826FD0C626`
- `diagnostic_chi_be_vs_distance.{png,pdf}`, SHA-256:
  `B6024E895303321F327BAB6DF8D29F268A67505D9CCE66F96AF46E9F27B8B3D4`,
  `8C09CC883F10C369C80B8E53F1058126B87AB7FEC3BC13B37570696EA7D8A926`
- Verification: runner exit code 0, `py_compile`, JSON/CSV inspection, and
  visual inspection of all three marker-only plots passed. Lifecycle remains
  `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`; `FINAL_MODEL_SPEC.md` remains
  unmodified and hash-mismatched against the historical expected hash.

## EVID-0101 - Revised Uniform/MB distance diagnostic

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR DIAGNOSTIC-ONLY EXACT-CACHE COMPARISON; NOT PUBLICATION EVIDENCE

The diagnostic compared Uniform 256-QAM and MB-shaped 256-QAM under the
revised optical fixture `w0=0.10 m`, `D_r=0.55 m`, `tau_zen=0.92`,
`epsilon_ch=0.0186 SNU`, `beta=0.95`, AO OFF, and phase noise OFF. The channel
was recomputed at each of the exact-tested distances
`{19,20,21,21.9393102292,22,23,24,25,26,27,28,30} km`; no fixed `T_eff` was
reused. The 21.9393102292-km point is the existing 30-degree geometry
fixture.

Security evaluation used all 8 current hash-matched historical Uniform C,w
rows and all 30 current hash-matched historical MB C,w rows at every distance.
Each envelope point is therefore the best exact-tested available candidate,
not a continuous optimization result. No source moment was generated,
interpolated, or migrated. Binomial was excluded because no safe
current-compatible exact C,w dataset is available.

The exact sign endpoints are:

```text
Uniform: last exact positive  = 25 km, SKR= 5.9111913793e-4, V_A=0.8
         first exact negative  = 26 km, SKR=-2.9334046616e-4, V_A=0.8
MB:      last exact positive  = 30 km, SKR= 1.0681535110e-2, V_A=3.5548673905, nu=0.15
         first exact negative  = none in the tested distance set
```

At 22 km, the best exact-tested rows are Uniform
`(V_A=1.075, I_AB=0.1474215841, beta I_AB=0.1400505049,
chi_BE=0.1317712050, SKR=0.0082792999)` and MB
`(nu=0.15, V_A=3.5548673905, I_AB=0.4391429305,
beta I_AB=0.4171857840, chi_BE=0.3427631298, SKR=0.0744226542)`.
At 25 km they are Uniform
`(V_A=0.8, I_AB=0.0580954986, beta I_AB=0.0551907236,
chi_BE=0.0545996045, SKR=0.0005911191)` and MB
`(nu=0.15, V_A=3.5548673905, I_AB=0.2419497735,
beta I_AB=0.2298522848, chi_BE=0.1961988655, SKR=0.0336534193)`.

Within this exact-tested cache envelope, MB is above Uniform at all 12 tested
distances. The SKR gap is `0.0661433544` bits/use at 22 km and
`0.0330623002` bits/use at 25 km. This is a qualitative diagnostic result
only; it does not establish an optimized-MB result, a common feasible grid, a
continuous Uniform optimum, or an operation-distance interpolation.

### Evidence and provenance

- `scripts/run_revised_uniform_mb_distance_diagnostic.py`, SHA-256:
  `DFE2C6BE25F79D9CF8AC9F893750726E952DE928B90BDCEE2B6894CC11BCD0E3`
- `results/revised_uniform_mb_distance_diagnostic/revised_uniform_mb_distance_report.json`, SHA-256:
  `569A2137FACA704C751F867E2C75CC63FEF9DA0B63BEC466BF0FA14A1C39B9DA`
- `results/revised_uniform_mb_distance_diagnostic/diagnostic_candidate_details.csv`, SHA-256:
  `D6FDBE452BB2A8EBF018E043EBA3BBFDD4E446D7628AE7A06B520F9EAEB9B8E5`
- `results/revised_uniform_mb_distance_diagnostic/diagnostic_distance_envelope.csv`, SHA-256:
  `A530D6DC0439C113266B0EFD4AB8EFA3350A0C90CCE2179DF30E606E8501FF03`
- `results/revised_uniform_mb_distance_diagnostic/protocol_summary.csv`, SHA-256:
  `94168B3E6CF797B6F86EDAFC3C475D8DBCDF46003D7229D20641E976DFAF5D06`
- `results/revised_uniform_mb_distance_diagnostic/availability.csv`, SHA-256:
  `B55D6B62B13ED86F8F278ED81BEAC55A99E0E4C43CBE9089407E6D9F9BDB30DD`
- `results/revised_uniform_mb_distance_diagnostic/channel_by_distance.csv`, SHA-256:
  `1D195BFE128E46DFF6FF7EA9BC1646AB6404C8452199460C4C3CBCBFF7907EF0`
- `diagnostic_skr_vs_distance.{png,pdf}`, SHA-256:
  `36F8F98814B96D5111C4B2A28C11A693D91F8DD992F9342CC4409BAC48E42C11`,
  `00EAB80EC7014C1FE6651301E837BF3A848A5F09C4E6BBC3B9591F5121933F02`
- `diagnostic_beta_iab_vs_distance.{png,pdf}`, SHA-256:
  `7CA9C715485923BCE6D2CAFAAB5CF8916F1E0C08EB531EE024AF5141EDBE82B0`,
  `01FFD2DDF7F0D3938006EE08C14F6E9E6128A299055FC21BF4DF13493A1F3195`
- `diagnostic_chi_be_vs_distance.{png,pdf}`, SHA-256:
  `7EF44EBF4A7F9657CC8D929D4C94F8233CB66566A84BBFA39D1BB9192F7D7CF0`,
  `CBAED752A80FB0D87E7708C810F3ADE0A863870D112D0B48779A8095A3C7F7D7`
- The SKR figure contains exact markers, a zero line, and the title phrase
  `Diagnostic-only, exact-available candidates`; all three figures were
  visually inspected.
- Verification: runner exit code 0, `py_compile`, JSON/CSV inspection, plot
  inspection, and final `git diff --check` passed.

The current `FINAL_MODEL_SPEC.md` hash remains
`8EC018616B27C41104B8BD6D1B5025C2DB99D09A14F64409F43DFC60EFA01843`, which
differs from the historical expected hash in `AGENTS.md`. The diagnostic is
conditional/cache-only, does not select a baseline, and leaves lifecycle at
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0100 - Revised Uniform optical baseline diagnostic

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR CACHE-ONLY OPTICAL DIAGNOSTIC; FULL REQUESTED V_A SWEEP UNRESOLVED

The diagnostic recomputed the active optical channel for the requested
`w0=0.10 m`, `D_r=0.55 m` baseline and all controlled geometry rows, while
keeping `tau_zen=0.92`, `epsilon_ch=0.0186 SNU`, `beta=0.95`, AO OFF, and phase
noise OFF. It used the existing HAP-UAV channel model, including the unchanged
pointing, turbulence, scintillation, AoA, and outage treatment. Security used
only the 8 current hash-matched historical Uniform C,w rows; no source moment
was generated, interpolated, or migrated.

The requested Uniform V_A list has exact coverage only at
`{0.6,0.7,0.8,1.075}`. The other requested values
`{0.4,0.5,0.9,1.0,1.2,1.4,1.6,1.8,2.0,2.5,3.0}` are explicitly recorded as
`MISSING_EXACT_CW`. The extra exact cache rows are `V_A=0.1,2.05,3.025,4.0`.
No adaptive V_A refinement was run because its new points would also require
exact C,w source moments.

For the primary revised baseline at 30 degrees, the independently recomputed
channel is:

```text
z_R                   20268.3397006 m
omega_L               0.1473662629 m
omega_L,eq            1.4180699494 m
A0                    0.9981187282
chi                   0.6707878497
<T_raw>               0.2812610962
<sqrt(T_raw)>         0.4508074648
T_eff                 0.2032273703
total loss            6.9201780236 dB
atmospheric loss      0.4181421526 dB
finite-aperture loss  0.0081779543 dB
pointing loss         6.4906654078 dB
scintillation loss    0.0017170273 dB
AoA/outage loss       0.0014754817 dB
```

On the 8 exact Uniform candidates, the new baseline has best tested
`V_A=1.075`, `I_AB=0.1492882582`, `beta I_AB=0.1418238453`,
`chi_BE=0.1332722174`, and `SKR=0.0085516279` bits/use. The positive
requested exact rows are `V_A=0.6,0.7,0.8,1.075`; this is not a statement
about the missing requested V_A points or a continuous optimum.

The controlled cases show the receiver aperture is decisive in this fixture:

```text
case A old w0, old D_r: SKR=-4.3454249142e-5, V_A=0.1
case B new w0, old D_r: SKR=-3.0763786627e-6, V_A=0.1
case C new w0, new D_r: SKR= 8.5516279075e-3, V_A=1.075
```

Relative to the old baseline, the new channel has `T_eff` ratio
`797.3865010110`, recovers `29.0166887920 dB`, and changes the best-tested
Uniform SKR by `0.0085950821566` bits/use. The nearby aperture rows first become
positive at the tested `D_r=0.525 m`; sparse exact bisection estimates the
zero crossing at `D_r=0.5113500300 m`, with `T_eff=0.0898274551` and
`V_A=0.8` at the crossing. The nearby waist rows peak among the tested
values at `w0=0.10 m`; `0.075 m` is slightly negative and `0.15 m` is
negative again.

For the revised baseline distance diagnostic, the exact-candidate SKR is
positive at 19, 20, 22, and 24 km, then negative at 26 km and above. Direct
sparse-candidate bisection estimates the zero crossing at
`25.6127085762 km`, with `V_A=0.8` at the crossing. The distance sweep
recomputes zenith angle from the fixed 19-km vertical separation; it does not
extend geometry below 19 km.

The truncation audit gives `D_t/w0=2.5` for `D_t=0.25 m` and `D_t/w0=3.0`
for `D_t=0.30 m`, enclosing about 95.6% and 98.9% of Gaussian power in the
corresponding aperture-radius convention. Thus `w0=0.10 m` is a physically
reasonable 0.25--0.30 m-class Gaussian transmitter geometry, subject to the
separate pointing/aperture engineering assumptions.

### Evidence and provenance

- `scripts/run_revised_uniform_baseline_diagnostic.py`, SHA-256:
  `36BB459B56FF3309696E42992F7EA4367D93135934EFCAFB85967BAF37099459`
- `results/revised_uniform_baseline_diagnostic/revised_uniform_baseline_report.json`, SHA-256:
  `D1C5E32CE9C3E8458D84CC98575F6075AA48C5D8A0CA0AD3D9B88E142FAE5AEB`
- `results/revised_uniform_baseline_diagnostic/table1_revised_channel.csv`, SHA-256:
  `49619723695D473EE73A2517E9C55F8760E42D88FE87B9627CF1A825815429CF`
- `results/revised_uniform_baseline_diagnostic/table2_uniform_va_sweep_exact_available.csv`, SHA-256:
  `AF9B154F986AB82452B3D472BB2F14BC7A14CFA540071A0F240BF1498652DED9`
- `results/revised_uniform_baseline_diagnostic/table2_requested_va_status.csv`, SHA-256:
  `27E72D40F65AD5D41CB730515758F36D27DD132597CEF3EFD92B3C073D125BDC`
- `results/revised_uniform_baseline_diagnostic/table3_nearby_receiver_aperture.csv`, SHA-256:
  `C8C4D1091B82493306236694CD7C66CB9AF1A945709E1259F8BF49D61A0756BB`
- `results/revised_uniform_baseline_diagnostic/table4_nearby_beam_waist.csv`, SHA-256:
  `16FD32961294A37C5331DDF2A1A80C6870A2E6958673F92D4C56186BB0A3E78C`
- `results/revised_uniform_baseline_diagnostic/distance_sweep.csv`, SHA-256:
  `3669B741CE0248DB57348A0B23585C74519356F33E727D46C76C9F092E731CC8`
- `results/revised_uniform_baseline_diagnostic/receiver_crossing.csv`, SHA-256:
  `8F8C2071D7F7BCB6C3E86995CA261E2631DB61613078C72D324AEEDF9FE4D761`
- `results/revised_uniform_baseline_diagnostic/distance_crossing.csv`, SHA-256:
  `81845F66A7050EA7693C04E333ACB8DB500D7CE72183F5DB17BC40456A706CB1`
- Verification: runner exit code 0; `py_compile`, JSON inspection, visual plot
  inspection, and `git diff --check` passed.

The current `FINAL_MODEL_SPEC.md` hash is
`8EC018616B27C41104B8BD6D1B5025C2DB99D09A14F64409F43DFC60EFA01843`, which
differs from the historical expected hash in `AGENTS.md`; the diagnostic
records this as `BLOCKED_BY_HASH_MISMATCH` and does not modify the file.
This evidence is conditional/cache-only and does not select a baseline,
certify a continuous optimum, authorize source-moment generation, or support
publication-scale evaluation. Lifecycle remains
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0099 - Uniform transmitter beam-waist and receiver-aperture diagnostic

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR CACHE-ONLY OPTICAL DIAGNOSTIC; CONTINUOUS UNIFORM OPTIMUM UNRESOLVED

The diagnostic recomputed the active HAP-UAV optical channel for every tested
transmitter beam waist and receiver diameter, with `tau_zen=0.92`, `zeta=30
deg`, `D_r=0.08 m` for the primary sweep, `epsilon_ch=0.0186 SNU`,
`beta=0.95`, AO OFF, and phase noise OFF. It changed neither the security
formula nor the channel baseline default. It used only the 8 current
hash-matched historical Uniform C,w rows at
`V_A={0.1,0.6,0.7,0.8,1.075,2.05,3.025,4.0}`; no new C,w/AP/Fock/Gram
source moment was computed, interpolated, or migrated.

At the current `w0=0.00442493563753 m`, the independent optical recomputation
returned:

```text
z_R                   39.6855214128 m
theta_G (half angle)  111.500 microrad
theta_div (full)      223.000 microrad
omega_L               2.44623709264 m
omega_L,eq            2.44691984518 m
A0                    5.34602875255e-4
chi                   1.15746342562
<T_raw>               2.77967277202e-4
<sqrt(T_raw)>         1.59645491849e-2
T_eff                 2.54866830676e-4
loss                  35.9368668156 dB
```

The fixed `D_r=0.08 m` beam-waist sweep found no positive best-tested exact
Uniform SKR from `4.4 mm` through `150 mm`, including the requested points and
adaptive log-grid refinement. The best tested row over that sweep was still
negative, approximately `K=-3.069622e-6` at `w0=105.3968 mm`, `V_A=0.1`.
The channel transmittance is non-monotone in `w0`: the requested `7.5 mm`
row has lower optical loss than the current row, but its pointing penalty and
security result remain unfavorable. Increasing `w0` alone therefore does not
rescue Uniform at the existing receiver.

The coarse `(w0,D_r)` control had positive rows only at `D_r=1.0 m` for the
tested grid. The first positive coarse combination was
`w0=30 mm, D_r=1.0 m`, with `T_eff=0.1230022139`, loss `9.1008707 dB`,
`V_A=1.075`, and `K=0.00169054475` at the 21.94-km fixture. Receiver
threshold bisections using the same sparse exact candidates gave approximate
thresholds `D_r=0.952970 m` at `w0=30 mm`, `0.693360 m` at `50 mm`,
`0.551410 m` at `75 mm`, `0.511350 m` at `100 mm`, and `0.561141 m` at
`150 mm`. These are sparse-candidate diagnostic thresholds, not a continuous
optimization or selected receiver design.

For the coarse-positive pair `(w0=30 mm,D_r=1 m)`, the requested distance
rows are positive at 19 and 22 km and negative at 25 km and above. Direct
cache-only bisection gives the historical-candidate operation-distance
estimate `23.6922059451 km`, with `V_A=0.8` on both sides of the bracket.

The Gaussian truncation audit uses `D_t=2 m_trunc w0` with
`m_trunc={1,1.25,1.5}`, corresponding to 86.5%, 95.6%, and 98.9% enclosed
power. A `D_t=0.3 m` transmitter corresponds to approximately `w0=0.12 m`
at `2.5 w0` or `w0=0.10 m` at `3 w0`. The current full-angle divergence is
`43.1613` times `lambda/0.3 m`; this comparison is optical context only and
does not change the active transmitter configuration.

### Evidence and provenance

- `scripts/run_uniform_beam_waist_diagnostic.py`, SHA-256:
  `002683AA00530FAD0A118F2137EAF13BE94743765867EDB5D4549FDF08C86A49`
- `scripts/calculate_channel_pdf_and_moments.py`, SHA-256:
  `D504F531EB92C20A9D1A1CDD63B80DC4FFC636977EB808B6416CE129690F4E41`
- `tests/test_closed_form_channel_moments.py`, SHA-256:
  `E94B937D3EA831C4836D30D78A8CFADE1FADB5B78279FAF170C4DFC8F5C95461`
- `results/beam_waist_diagnostic/beam_waist_report.json`, SHA-256:
  `6484062AF148E376F832CD009FA37E6E1F70DFBB04F6A36282D846FE8E658FE1`
- `results/beam_waist_diagnostic/beam_waist_sweep.csv`, SHA-256:
  `D49F461C91751158B816FB126B5B56884C25200EFEB4C066DCF3B8296ECE8FCD`
- `results/beam_waist_diagnostic/beam_waist_receiver_heatmap.csv`, SHA-256:
  `93D2919A2FFD2F862A91A0F40D81851618ABE0B2817BCF8023464CFF660C7ED3`
- `results/beam_waist_diagnostic/beam_waist_receiver_thresholds.csv`, SHA-256:
  `2F2909D7E1E449998E46D77FC34E3F0D8401306AD5660F98270EFB71380F6B81`
- `results/beam_waist_diagnostic/beam_waist_distance_skr.csv`, SHA-256:
  `A775508F8CAFEC411271141812F969A6517904BC5E0B124EED506580AB17C389`
- `results/beam_waist_diagnostic/beam_waist_distance_crossing.csv`, SHA-256:
  `50510A01A2F0DCF7A63C86599E3D8716B809B91093CB8B326AE19E696F0FFA85`
- Verification: runner exit code 0; 11 focused channel tests passed; `py_compile`, JSON validation, and `git diff --check` passed.

No continuous Uniform optimum, production `w0`, receiver selection, baseline
selection, training, final-test access, or publication-scale evaluation is
claimed. Lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

This register is mostly append-only. Evidence status describes the evidence,
not lifecycle authorization. `QUARANTINED` evidence must not support approval.
Machine-readable JSON artifacts currently exist locally under `results/` but
are ignored by `.gitignore`; see EVID-0013.

## EVID-0001 — Frozen model identity and security scope

Date: 2026-08-30

Status: ACTIVE

Scope: Scientific model and permitted security claims.

### Claim

`FINAL_MODEL_SPEC.md` is the authoritative frozen model and has SHA-256
`561fecc97cdf9967034ffd6865c1605804b624b98f47a091e47f17e520a2a7b1`.
The implemented claim is an asymptotic oracle-CSI covariance-based DM-CV-QKD
rate functional; no attack class is assigned to the adaptive fading average.

### Evidence

- `docs/FINAL_MODEL_SPEC.md`
- `docs/SECURITY_SCOPE_FREEZE.md`
- `src/cvqkd/protocol.py`
- `src/cvqkd/secret_key_rate.py`

### Provenance

Producer hash: not applicable; frozen Markdown specification.

Config hash: not applicable.

Input/roster hash: not applicable.

Repository commit: `0ced45a6ed0004267f34e66e7638d7e7d28bc93d`.

Schema version: not applicable.

### Reproduction / verification

Run `Get-FileHash docs/FINAL_MODEL_SPEC.md -Algorithm SHA256` from the project
root and compare the lowercase digest above.

### Limitations

This identity does not certify numerical convergence or a complete security
proof.

### Supersedes / Superseded by

Supersedes pre-freeze unrestricted-PMF/weighted-centering descriptions.

### Current status note (2026-09-10)

EVID-0001 preserves the former implementation-spec hash as historical evidence.
The current edited specification hash and its documentation-only scope are
recorded in EVID-0054; old artifacts must not be reused as evidence for the new
target model.

## EVID-0002 — Frozen C4 transmitter implementation

Date: 2026-08-30

Status: ACTIVE

Scope: Physical transmitter architecture and normalization.

### Claim

The source implements 64 C4 orbit masses expanded to 256 tied probabilities,
one global unit-RMS GS prototype set, an independent adaptive-VA branch, and
the statewise scalar normalization
`alpha = sqrt(V_A/(2 sum_k q_k |z_k|^2)) x`. The same ensemble object is
passed to MI and Holevo paths.

### Evidence

- `src/modulation/probabilistic_shaping.py`
- `src/modulation/geometric_shaping.py`
- `src/modulation/joint_ps_gs.py`
- `src/modulation/normalization.py`
- `tests/test_frozen_transmitter.py`
- `tests/test_normalization.py`
- `tests/test_pipeline_consistency.py`
- `docs/FINAL_MODEL_SPEC.md`

### Provenance

Producer hash: current source tree; inspect Git diff before use.

Config hash: `dc2a9a5af8028c0f22cb6e8600a12a60f023ccc7d274f95c7557c134802ab015`
for `configs/default.yaml` at reconstruction.

Input/roster hash: not applicable to architecture.

Repository commit: `0ced45a6ed0004267f34e66e7638d7e7d28bc93d`, dirty worktree.

Schema version: not applicable.

### Reproduction / verification

Inspect the cited source and run the cited tests in the locked environment.

### Limitations

The tests are present, but the current environment cannot execute them because
PyTorch is unavailable. Architecture does not imply numerical certification.

### Supersedes / Superseded by

Supersedes the legacy unrestricted 256-logit and weighted-centering path.

## EVID-0003 — Mutual-information sample count selected at 2048

Date: 2026-08-27

Status: ACTIVE

Scope: Finite preregistered MI certification roster only.

### Claim

The sequential MI artifact has status `CONVERGENCE_SELECTED` and selects
`N_MC=2048` after the preregistered global refinement and replication rules.
The roster hash is
`e91c2f9ded0c665e781a450286ffc01633e310a95d77e923efb3b9516791b531`;
the validation-state realization hash is
`247b428bb5dcbaf5e532ecd15a3b46efdf07bdcc47759348a8625576c2c4c500`.

### Evidence

- `results/mi_convergence.json`
- `docs/MI_CERTIFICATION_ROSTER.md`
- `docs/NUMERICAL_CONVERGENCE_PREREGISTRATION.md`
- `src/cvqkd/mutual_information.py`
- Artifact SHA-256:
  `6fb7134690ecfc5c17f427ea348f0b951ea0df0cbe19b1d9d6db2279c19b10a4`

### Provenance

Producer hash: recorded inside the artifact's generation chain.

Config hash: artifact records resolved-config hash
`92ec2f2f3630ee65dff0a2b4d2d7eb6f13c884685f36552ba066692b5ef7994c`;
the current raw config hash is different and is recorded in PROJECT_STATE.

Input/roster hash:
`e91c2f9ded0c665e781a450286ffc01633e310a95d77e923efb3b9516791b531`.

Repository commit: not embedded as a complete Git provenance record.

Schema version: `mi-sequential-convergence-v2`.

### Reproduction / verification

Verify the artifact hash, status, `minimum_common_sample_count`,
`convergence_selected_sample_count`, roster hash, and all per-stage rules.

### Limitations

Finite fixtures do not certify future learned checkpoints, the continuous
policy domain, Holevo support, or publication performance. The JSON is locally
ignored by Git.

### Supersedes / Superseded by

Supersedes earlier runtime-only MI estimates. Not superseded.

## EVID-0004 — Fock/support convergence gate failed

Date: 2026-08-28

Status: ACTIVE

Scope: Preregistered finite numerical fixture suite.

### Claim

`results/fock_convergence.json` has status `FAILED_FROZEN_TOLERANCE` and no
selectable cutoff because `near_coincident_pseudoinverse_stress` fails. The
stress-only extension through nonselectable cutoff 256 also has no stable
suffix. The failure is support/pseudoinverse conditioning, not density-trace
tail loss.

### Evidence

- `results/fock_convergence.json`, SHA-256
  `1ed980bf1bb033147f245c9a04dd0e3d0de55bf39260bb32563714dd4bfcd8dd`
- `results/near_coincident_fock_diagnostic.json`, SHA-256
  `b70f480475ea5bbe354354e346044286aef47da5417445ab40f3b1f785854287`
- `docs/NUMERICAL_DOMAIN_SCOPE.md`
- `docs/GRAM_ORACLE_DIAGNOSIS.md`

### Provenance

Producer hash: recorded in each artifact.

Config hash: Fock artifact records resolved-config hash
`92ec2f2f3630ee65dff0a2b4d2d7eb6f13c884685f36552ba066692b5ef7994c`
as written in its provenance; verify the artifact directly before reuse.

Input/roster hash: same finite fixture roster described by EVID-0003.

Repository commit: not fully embedded.

Schema version: `fock-convergence-evidence-v2` and
`near-coincident-fock-diagnostic-v1`.

### Reproduction / verification

Verify `status`, `failed_fixtures`, null common cutoff, and the fixed
tolerances in the artifacts and preregistration.

### Limitations

This failure does not prove all physically realized ensembles fail. The active
production backend is now cutoff-independent C4 Gram, but its support rule is
still blocked by the same stress evidence.

### Supersedes / Superseded by

`results/fock_cutoff_certification.json` is deprecated and noncertifying.

## EVID-0005 — Full-support arbitrary-precision stress oracle

Date: 2026-08-28

Status: ACTIVE

Scope: One named near-coincident stress fixture on three validation states.

### Claim

The independent coherent-state Gram oracle resolves all 256 mathematical
modes at 1250 digits and confirms them at 1450 digits. The smallest positive
eigenvalue is approximately `1.722e-1099`. The selected full-support values are
`C=2.0611991664468614` and `w=0.25553407612253914`; successive full-support
differences are far below the frozen tolerances.

### Evidence

- `results/near_coincident_gram_oracle.json`, SHA-256
  `2db2388d53052c228fcc0bd96b69d90803d3545da270619f390d03ed5b60b2d1`
- `docs/GRAM_ORACLE_DIAGNOSIS.md`
- `scripts/oracle_near_coincident_gram.py`

### Provenance

Producer hash:
`a0237188cd5a4d771820e44fa51490f160bec9cebe313400eeac9d265cb3cb4b`.

Config hash:
`cc2a9e401e2cabe3303b2bb31f50741cc257b8f99c40f9b3e61dfcd215a5868e`
as embedded by the oracle artifact.

Input/roster hash: the artifact names the fixture but does not bind a current
semantic ensemble hash; this is a provenance limitation.

Repository commit: not embedded.

Schema version: `near-coincident-gram-oracle-v1`.

### Reproduction / verification

Verify the artifact digest, `full_mathematical_support_oracle_obtained`,
support sizes `[64,64,64,64]`, selected/confirmation precision, and successive
differences.

### Limitations

Only one stress fixture is covered. It does not establish full-support error
control for the other pilot fixtures or continuous PS/GS policies. Its config
hash predates the current raw config, and its semantic fixture binding is
incomplete.

### Supersedes / Superseded by

Supersedes cutoff-256 float64 as a stress-fixture ground truth.

## EVID-0006 — Production C4-Gram backend integration

Date: 2026-08-29

Status: ACTIVE

Scope: Implemented backend and prospective finite diagnostic replay.

### Claim

The public production Holevo path uses cutoff-independent C4 Gram source
moments; dense Fock is explicit diagnostic-only. The production diagnostic
binds current config, MI, oracle, Gram source, and Holevo source hashes. It
reports 16 canonical fixtures, all observable plateaus passing, and 12 local
gradient coordinates passing, but its formal support-identity gate fails and
`all_required_gates_pass=false`.

### Evidence

- `src/cvqkd/gram_moments.py`, SHA-256
  `f13e256887476eb67762be410ed77219b837c7b07367622899260115ce7358a3`
- `src/cvqkd/holevo.py`, SHA-256
  `06c38b43d6ee30d39857b57868adcfcf15a90188e60cd2ef24af38d9e4fa7679`
- `results/production_gram_certification.json`, SHA-256
  `694e5237ccbbf2fe231361dd9ef05303cc72c8b215fa47e6bb40d5bf5c3685ab`
- `tests/test_gram_moments.py`
- `tests/test_holevo.py`

### Provenance

Producer hash:
`3d4d2e5bae4496ee4d75c157d51a453fd38cf6295cac1024080e07e91527a8b6`.

Config hash:
`dc2a9a5af8028c0f22cb6e8600a12a60f023ccc7d274f95c7557c134802ab015`.

Input/roster hash:
`e91c2f9ded0c665e781a450286ffc01633e310a95d77e923efb3b9516791b531`.

Repository commit: source hashes match the current files; artifact does not
embed a complete Git revision.

Schema version: `production-c4-gram-certification-v1`.

### Reproduction / verification

Verify every embedded source/input digest and inspect
`formal_threshold_certification`, `formal_support_identity_gate_passes`, and
`all_required_gates_pass`.

### Limitations

Artifact status is `PROSPECTIVE_DIAGNOSTIC_NOT_READY`, not certification. No
selected checkpoint roster exists. Current dynamic tests are environment-
blocked.

### Supersedes / Superseded by

Supersedes the dense-Fock production wiring. Dense Fock remains historical
diagnostic evidence.

## EVID-0007 — Candidate 1e-13 forward and gradient diagnostics

Date: 2026-08-29

Status: ACTIVE

Scope: Outcome-informed pilot diagnostics only.

### Claim

At candidate `1e-13` versus float64 `1e-14`, all declared observables pass on
the 16-fixture pilot roster, and 12/12 local fixed-support PS/GS/VA coordinates
pass the preregistered finite-difference rule. The near-coincident stress `w`
error versus the full-support oracle is `2.79635e-7`, consuming 78.652% of its
allowance. Formal support identity fails.

### Evidence

- `results/production_gram_certification.json`
- `results/float64_gram_comparison.json`, SHA-256
  `e63abd39e944f4362df36620f4d74ce03afab121337f8d66cdf40981f898cdf6`
- `docs/PROPOSED_NUMERICAL_CERTIFICATION_PROTOCOL.md`

### Provenance

Producer/config/input hashes: see EVID-0006 and the artifacts.

Repository commit: source hashes match the current Gram/Holevo files.

Schema versions: `production-c4-gram-certification-v1` and
`float64-c4-gram-comparison-v1`.

### Reproduction / verification

Verify `all_observable_plateaus_pass`, `all_coordinates_pass`, and the false
formal support gate in the production artifact.

### Limitations

Local fixed-support differentiability is not continuous-segment stability.
Candidate `1e-13` was selected after pilot outcomes and is not approved.

### Supersedes / Superseded by

The proposed protocol was rejected by DEC-0006; diagnostics remain pilot
evidence.

## EVID-0008 — Cross-threshold support audit

Date: 2026-08-29

Status: ACTIVE

Scope: Pilot comparison of `1e-13` against truncated float64 `1e-14`.

### Claim

Twelve fixtures change retained support. All declared observable differences
pass relative to the truncated `1e-14` pilot calculation; the worst normalized
tolerance use is 3.5728% from deterministic-GS `w`. This does not establish
agreement with the physical full-support functional.

| Fixture | Rank at `1e-14` | Rank at `1e-13` | Between-threshold eigenvalue(s) |
|---|---:|---:|---:|
| Uniform low | 9/9/9 | 8/8/8 | `3.33933e-14` |
| Uniform high | 18/18/18 | 17/17/17 | `4.47760e-14` |
| Binomial low | 11/11/11 | 10/10/10 | `1.39005e-14` |
| Binomial high | 30/30/30 | 29/29/29 | `3.47091e-14` |
| Fixed MB low | 9/9/9 | 8/8/8 | `4.16837e-14` |
| Fixed MB high | 18/18/18 | 17/17/17 | `7.58444e-14` |
| Optimized MB 0.3 low | 9/9/9 | 8/8/8 | `6.47828e-14` |
| Optimized MB 0.3 high | 19/19/19 | 18/18/18 | `1.87681e-14` |
| Untrained full | 14/14/13 | 13/13/13 | `1.01911e-14,1.06292e-14` |
| Deterministic PS | 18/18/18 | 17/17/17 | `4.23250e-14..4.26333e-14` |
| Deterministic GS | 19/19/19 | 18/18/18 | `7.50936e-14` |
| Deformed full | 15/15/15 | 14/14/14 | `8.07223e-14..9.62772e-14` |

### Evidence

- `results/support_threshold_protocol_audit.json`, SHA-256
  `673b957234cebaa349340cdadac0ea25f016d01f2189ab5861a137b0bf3cab5b`
- `docs/PROPOSED_NUMERICAL_CERTIFICATION_PROTOCOL.md`

### Provenance

Producer hash:
`d08be1bb0389bd2d3ed1778bee53fd304e38f56ea3bfaf506b0b690817996a6f`.

Config hash:
`dc2a9a5af8028c0f22cb6e8600a12a60f023ccc7d274f95c7557c134802ab015`.

Input/roster hash:
`e91c2f9ded0c665e781a450286ffc01633e310a95d77e923efb3b9516791b531`.

Repository commit: artifact binds current Gram/Holevo sources by hash.

Schema version: `support-threshold-protocol-audit-v1`.

### Reproduction / verification

Verify all 12 rows, per-state tolerances, and
`candidate_threshold_assessment.status=PROPOSED_NOT_APPROVED`.

### Limitations

The `1e-14` reference retains only 8–30 modes, not mathematical rank 256.

### Supersedes / Superseded by

Not superseded; restricted to pilot evidence.

## EVID-0009 — Energy and peak-domain evidence

Date: 2026-08-27

Status: ACTIVE

Scope: Author-approved finite physical domain and fixed-baseline checks.

### Claim

Current config freezes `V_A in [0.1,4.0] SNU`, average `V_A<=1.5 SNU`, and
hard `max_i|alpha_i|^2<=30` photons over complete preregistered realizations.
The amplitude artifact passes fixed-baseline checks and leaves learned selected-
roster replay pending.

### Evidence

- `configs/default.yaml`
- `docs/AMPLITUDE_DOMAIN_DECISION.md`
- `results/amplitude_domain_certification.json`, SHA-256
  `6a73374ffd41fc87f490bdb12071cacf3799898c9ada80b5c9935238fdfe16a5`
- `tests/test_physical_peak_domain.py`
- `tests/test_energy_budget.py`

### Provenance

Producer: `scripts/certify_amplitude_domain.py`.

Config hash: artifact records
`48019b65376607341fd2f3c90c64f1c63bec96ad56125d3a54968f882d35bc1f`;
current raw config is `dc2a...`, so the artifact is not by itself current-
config lifecycle proof.

Input/roster hash: fixed analytic families plus declared finite scope.

Repository commit: not embedded.

Schema version: `amplitude-domain-certification-v1`.

### Reproduction / verification

Compare approved values in current config and document, then verify the
artifact status and analytic fixed-family rows.

### Limitations

No continuous-domain bound or learned selected-roster certificate is claimed.

### Supersedes / Superseded by

Supersedes the earlier unbounded/soft-penalty-only domain.

## EVID-0010 — Boundary and rollback diagnostics

Date: 2026-08-29

Status: ACTIVE

Scope: Pilot PS/GS/VA boundary incidence and mobility diagnostics.

The bisection aggregate within this evidence group is `QUARANTINED`.

### Claim

Direct sweeps observe PS `5/1512`, GS `6/1512`, and VA `44/420` admissible
crossings; 84 extra VA probes leave the box. Random proposals reject `0/960`,
and objective-free trajectories accept `768/768`. Native persistent outward
VA rollback accepts `0/50`, `5/50`, and `50/50` from three starting offsets,
showing possible trapping. Cross-runtime boundary values are not certified.

### Evidence

- `results/direct_support_boundary_sweep.json`, SHA-256
  `983e2b4eb7e19bd543ecf17083375762eb3c7e737aa5a90cd51ab32b9d262c73`
- `results/support_rollback_feasibility.json`, SHA-256
  `dceba618fe4ad76a24cfb47d849d1d8c20c836e754a9d5048114ea3c589b3460`
- `results/support_boundary_bisection_crn.json`, SHA-256
  `2d57ab236541d523dfca484478b86e724e2a7391b1ed2df105ab4e3791908418`
  — **QUARANTINED**

### Provenance

Corrected boundary producer hash:
`e3e0dbb80993e7e0dd24c0a8c141015cf8bedaf325943b5448db20a9e3ec0f09`.

Quarantined artifact embeds old producer hash:
`ea6d112dd7762364c105938bf0dcc8f8c7b0b8553525db49b1ee65f3a1c8159f`.

Config/input hashes: recorded in each artifact; verify before reuse.

Repository commit: corrected producer is an uncommitted worktree edit.

Schema versions: `direct-support-boundary-sweep-v1`,
`support-rollback-feasibility-v1`, and
`support-boundary-bisection-crn-v1`.

### Reproduction / verification

Verify direct/rollback artifact hashes and lifecycle guards. Do not use the
quarantined bisection artifact for approval. Regeneration requires a matching
environment, raw per-environment artifacts, and fresh provenance.

### Limitations

Finite probes do not prove continuous-segment stability or nontrapping.
Independently reported boundary span `7.54732e-7` and rollback differences are
unbound pilot observations.

### Supersedes / Superseded by

The corrected producer supersedes the old producer; no replacement artifact
exists yet.

## EVID-0011 — Baseline, training, and final evaluation not run

Date: 2026-08-30

Status: ACTIVE

Scope: Lifecycle dependencies.

### Claim

The 31-by-15 optimized-MB grid, validation baseline selection, publication
training, learned checkpoint selection, final-test access, and held-out
publication evaluation have not occurred. No checkpoint files are present.

### Evidence

- `results/mb_grid_numerical_precertification.json`, status
  `NOT_RUN_FOCK_DEPENDENCY`, SHA-256
  `04bb848f25758b66ac8300ca00d7100e50d78d02c1ef9459e458869058cbd6fd`
- `results/validation_baseline_selection.json`, status
  `NOT_RUN_NUMERICAL_DEPENDENCY`, SHA-256
  `842b5b38b9cfd7b75140c552fbb6dd25d2412ca4b1eff785e876c689f4b56800`
- Empty run directories under `experiments/`; no `*.pt`, `*.pth`, `*.ckpt`, or
  `*.safetensors` files found at reconstruction.
- `configs/default.yaml` records baseline selections as blocked.

### Provenance

Producer/config/input hashes: dependency-blocker artifacts reference upstream
evidence; no selection outcomes exist.

Repository commit: `0ced45a6ed0004267f34e66e7638d7e7d28bc93d`, dirty worktree.

Schema versions: `mb-grid-numerical-precertification-dependency-blocker-v1`
and `validation-baseline-selection-dependency-blocker-v1`.

### Reproduction / verification

Inspect both artifacts and search experiment/checkpoint paths without opening
or generating test data.

### Limitations

Absence of local checkpoints is a current workspace observation; it is not a
claim about external storage.

### Supersedes / Superseded by

Not superseded.

## EVID-0012 — Current verification environment

Date: 2026-08-30

Status: ACTIVE

Scope: Current worktree verification only.

### Claim

Current dynamic test status is `BLOCKED_BY_ENVIRONMENT`: CPython 3.12.10 is
available, but `import torch` fails with `ModuleNotFoundError`. No current
full-suite PASS or exact historical full-suite count is repository-supported.

### Evidence

- `requirements-publication.lock`, SHA-256
  `47d7a39962914a2ad0d22e44cfb4f9dced6684e56ab35a9d0b4d8efd53b29e62`
- Current command: `python -c "import torch"`.
- Individual smoke artifacts under `results/`; none is a complete-suite test
  manifest.

### Provenance

Producer hash: not applicable to local environment probe.

Config hash: not applicable.

Input/roster hash: not applicable.

Repository commit: `0ced45a6ed0004267f34e66e7638d7e7d28bc93d`, dirty worktree.

Schema version: not applicable.

### Reproduction / verification

Run the import command. Do not install dependencies as part of documentation
reconstruction.

### Limitations

This is machine-local and may change in another environment. Historical smoke
artifacts are not a current-worktree dynamic pass.

### Supersedes / Superseded by

Replace with a hash-bound full-suite result when one is actually generated in
the locked environment.

## EVID-0013 — Result-artifact portability limitation

Date: 2026-08-30

Status: ACTIVE

Scope: Repository persistence and handoff reliability.

### Claim

Scientific JSON artifacts are locally present under `results/` but
`.gitignore` excludes `results/*` except `.gitkeep`. Therefore their hashes and
summaries are persistent in this Markdown register, but a clean Git clone does
not contain the JSON payloads.

### Evidence

- `.gitignore`
- `git check-ignore -v results/mi_convergence.json`
- `git check-ignore -v results/production_gram_certification.json`
- Artifact hashes in EVID-0003 through EVID-0011.

### Provenance

Producer/config/input hashes: see individual evidence entries.

Repository commit: `0ced45a6ed0004267f34e66e7638d7e7d28bc93d`.

Schema version: not applicable.

### Reproduction / verification

Run `git status --ignored --short results` and confirm the local files/hashes.

### Limitations

Markdown summaries cannot replace full machine-readable evidence for future
approval. Artifact retention/versioning policy remains unresolved and must be
decided without altering scientific outcomes.

### Supersedes / Superseded by

Superseded by EVID-0014 once the staged allowlist is committed.

## EVID-0014 - Minimal portable certification artifact set

Date: 2026-08-30

Status: SUPERSEDED REPOSITORY STATE

Scope: Evidence persistence and clean-clone reconstruction.

### Claim

The repository now has a narrow `.gitignore` allowlist and a machine-readable
manifest for 19 non-quarantined payloads totaling 16,984,424 bytes. The files
are staged in the current dirty worktree, but are not portable from commit
`0ced45a6...` until these changes are committed.

### Evidence

- `docs/CERTIFICATION_ARTIFACT_MANIFEST.json`
- `.gitignore`
- `git ls-files --stage results`

### Provenance

Each payload's SHA-256 and byte count are embedded in the manifest.

### Reproduction / verification

Recompute every listed file hash and size, then verify each listed result is
not ignored and is present in the Git index.

### Limitations

This does not promote quarantined, deprecated, benchmark, smoke, or unlisted
payloads. A staged-but-uncommitted set is not yet available to a clean clone.

### Supersedes / Superseded by

Superseded by EVID-0020. Commit `8daba301...` contains this original
19-payload foundation; the current worktree manifest extends it to 22.

## EVID-0015 - Outcome-uninspected independent confirmation roster

Date: 2026-08-30

Status: ACTIVE FOUNDATION

Scope: Prospective numerical confirmation only; not final held-out data.

### Claim

Before evaluating candidate outcomes, a disjoint certification channel and
18-fixture roster were frozen with `OUTCOME_INSPECTION_STATUS=NOT_INSPECTED`.
The high-precision oracle subset contains four predeclared fixtures.

### Evidence

- `results/independent_confirmation_roster.json`, SHA-256
  `a9362ee752be5e9eeb5c0152574d0909a95bf7927e48be727ad9a9534600c1de`
- Roster payload SHA-256
  `b5c25689c3634c5bf9f525bc7366b8661174f628077d92f128b3feaa5ae09762`
- `configs/independent_confirmation_roster.yaml`, SHA-256
  `b8205459bf186ce662a649fb819c5d80f8c75c5eba443a12db94d2dc138e70eb`

### Provenance

Producer SHA-256:
`fb2dcb8c19ee45b28e5d5c192db0d982cbc861e3c24afe1c49d5f04e4c62ecb4`.
Schema SHA-256:
`04dc4a082d7171edfb85eb0b8d7f9460d638955696a2e8b3b044cb1f1d0836ee`.
Repository commit: `0ced45a6...`, dirty worktree.

### Reproduction / verification

Run `scripts/freeze_independent_confirmation_roster.py` only under its
fail-closed no-overwrite semantics and validate against the declared schema.

### Limitations

This freezes membership; it does not approve a support threshold. The
certification channel seed is 202701 and fixture seed is 27083001. Its 384
samples are disjoint from train, validation, test, and pilot.

### Supersedes / Superseded by

Supersedes the missing-roster blocker in the prior project snapshot.

## EVID-0016 - Restored locked environment and current dynamic suite

Date: 2026-08-30

Status: ACTIVE

Scope: Current worktree verification.

### Claim

The exact publication lock was installed into the ignored project `.venv`.
The repository-native `unittest` discovery command ran 124 tests with exit
code 0 in 5.932 seconds under CPython 3.12.10 and torch 2.13.0+cpu.

### Evidence

- `results/current_environment_manifest.json`, SHA-256
  `78c35983aaf7fe9fbc636c80d39b9271ea7930c588b28c4d02703c2e2bce5ff9`
- `results/current_test_suite.json`, SHA-256
  `6709db5bcaec5345281832201075ca9b34a26611c5bb22cf8ed6954d7bb324fe`
- Command: `python -m unittest discover -s tests -v`

### Provenance

Test producer SHA-256:
`2b76ea628ef6cd06d0f9804c6f5a904e1ac8c7e24a11daac473bd27334599fb5`.
Test schema SHA-256:
`f7175cbb21b7dd9d213f8cbdc09da40acf46c8ad67787c69f1c926fd1492b35e`.
Requirements lock SHA-256:
`47d7a39962914a2ad0d22e44cfb4f9dced6684e56ab35a9d0b4d8efd53b29e62`.

### Reproduction / verification

Use `.venv/Scripts/python.exe scripts/run_current_test_suite.py`.

### Limitations

This is a current code-test pass, not threshold certification or publication
authorization. The environment is machine-local; its manifest is portable.

### Supersedes / Superseded by

Supersedes EVID-0012's environment-blocked observation.

## EVID-0017 - Experimental whole-segment support enclosure

Date: 2026-08-30

Status: HISTORICAL EXPERIMENTAL FOUNDATION, SUPERSEDED NUMERICAL BACKEND

Scope: Foundation for prospective C4-Gram segment certification.

### Claim

Outward-expanded value intervals and derivative bounds now propagate through
affine/ReLU, softmax, sigmoid/log-VA, GS unit-RMS gauge, physical energy
normalization, and analytic coherent overlaps. Synthetic no-crossing and
known-crossing cases behave correctly, and all 12 realized endpoint changes
are enclosed. However, 0/12 realized paths has a support certificate because
a validated initial Gram/Hermitian eigensystem enclosure `eta_num` is absent.

### Evidence

- `results/whole_segment_support_enclosure_validation.json`, SHA-256
  `6e26ce424d96eb0fa1d99d6749d7e743dc27b69e8cabb13a71a9b8de840879ec`
- Bound/observed endpoint ratios: 7.97955 to 52.60276.
- Finite-node threshold gaps, diagnostic only: `8.0414e-14` to
  `8.2549e-14`.
- Known crossing rejected with 768 unresolved subintervals; obvious
  no-crossing synthetic case certified.

### Provenance

Producer SHA-256:
`cee8b09d474aabf2597d4f7d99854eefde70d4f7b4d059be4125301cefecf936`.
Module SHA-256:
`045b3220292bde6c5f44faea02339bac216cd645e10ae8e23e956e0076e5fd39`.
Config SHA-256:
`9fab65a89e9083196c9505fbc24b8489c043bfbb3c09bf0fdb3cd67593401237`.

### Reproduction / verification

Run `scripts/validate_whole_segment_support_enclosure.py` in the locked
environment and validate the artifact against its schema.

### Limitations

`numpy.nextafter` expansion is not a formally validated directed-rounding
eigensolver. No verified Gram assembly/inertia bound exists, and the logic is
not integrated into transactional Adam acceptance with optimizer/RNG rollback.
Finite-node ranks are diagnostics, not proofs.

### Supersedes / Superseded by

Superseded for validated-arithmetic status by EVID-0021 and for current
realized-path outcome by EVID-0022. Its derivative-bound diagnostic remains
historical evidence only.

## EVID-0018 - Regenerated boundary diagnostic with complete provenance

Date: 2026-08-30

Status: ACTIVE DIAGNOSTIC, NOT FROZEN

Scope: Proposed-threshold boundary characterization only.

### Claim

The corrected producer regenerated the boundary/CRN diagnostic with complete
source, config, roster, environment, schema, precision, and lifecycle
provenance. The old artifact remains quarantined. The bad-state boundary is
centered at `0.002889168901951052` with final width
`6.984920454533583e-13`, separating retained ranks 14 and 15. Rollback accepts
0/50, 5/50, and 50/50 proposals at the three predeclared starting offsets.

### Evidence

- `results/support_boundary_bisection_crn_regenerated.json`, SHA-256
  `a1d780dc76e251662cadbe99e6f8277e7b59a75d13590b85527beda83fc0af67`
- Runtime: 209.567 seconds.
- Candidate threshold under evaluation: `1e-13`.

### Provenance

Producer SHA-256:
`c1042faccf809b665e1fd2ba1b02e33a5c638f2520bf70aa290248e1a180977c`.
Schema SHA-256:
`f85990620cdc5a50ff5469dd7426ee9c8b4357179e47eb1bc0159461d0e02f06`.
Roster and environment hashes match EVID-0015 and EVID-0016.

### Reproduction / verification

Run the corrected producer in the locked environment and validate all embedded
dependency hashes against current files.

### Limitations

Bisection and finite-node CRN evidence do not prove continuous-segment support
stability and do not approve the candidate threshold.

### Supersedes / Superseded by

Supersedes only the provenance defect of the quarantined boundary payload.

## EVID-0019 - Four-fixture independent full-support Gram oracle

Date: 2026-08-30

Status: ACTIVE NUMERICAL ORACLE, NOT THRESHOLD APPROVAL

Scope: Predeclared independent high-precision subset.

### Claim

All four predeclared oracle fixtures resolve mathematical rank 256 at two
successive precisions and converge below `1e-10`. Uniform and Binomial require
600/800 digits; the two near-coincident fixtures require 1250/1450 digits.
Maximum successive full-support differences range from about `3.12e-361` to
the largest value, `2.39e-256`.

### Evidence

- Final artifact `results/independent_confirmation_gram_oracles.json`,
  SHA-256
  `b566049ec70588e6112c4d3d327b8af6e60d81c4a04f47f41444ac54490c61b6`
- Frozen incomplete precursor, SHA-256
  `26442175e622d304b35b4ff9cef077310eca67d614fa550f469199d5ae7d5b8d`
- Final smallest positive eigenvalues: uniform `3.17025e-573`, Binomial
  `3.76132e-380`, phase-step `5e-8` `2.02444e-1137`, and phase-step
  `2e-7` `1.46509e-1061`.

### Provenance

Producer SHA-256:
`287da3958450fb411be7280a34fbe94231c4e7c623abce24f217fb843d8b2d8f`.
Config SHA-256:
`1afa75778205bb624b628fc74f51d354d9426931b006162e1e119ac086d6e9c2`.
Schema SHA-256:
`f9c04f8c16a712ea1dd23ae43622771b3e446db1a2c3cc5ca8d10b070123b123`.

### Reproduction / verification

Run `scripts/oracle_independent_confirmation_gram.py` with the frozen roster
and precision schedule. The analytic weighted coherent-state Gram/operator
chain is independent of Fock cutoff and float64 threshold selection.

### Limitations

The regular-fixture precision extension was frozen for rank resolution only;
it did not inspect candidate-threshold observables. Included raw K uses the
certified `N_MC=2048` estimator on certification-only states, not final test.
This oracle does not supply a verified float64 whole-segment enclosure or
approve any support threshold.

### Supersedes / Superseded by

Extends EVID-0005 from one stress fixture to four prospectively selected
fixtures.

## EVID-0020 - Repository checkpoint reconstruction

Date: 2026-08-31

Status: ACTIVE REPOSITORY-STATE EVIDENCE

Scope: Phase-0 portability/checkpoint audit only.

### Claim

At task start, branch `feat/pre-scale-run` was clean at commit
`8daba301cdcb7cc3737323454e6507094848f788`. That commit already tracks the
19-payload independent-confirmation foundation declared by the then-current
manifest. There was no staged 44-path foundation set to commit, so no second
or misleading checkpoint commit was created.

### Evidence

- `git status --short --branch`: clean at task start.
- `git diff --cached --stat` and `git diff --cached`: empty at task start.
- Commit `8daba301...`, message `feat: pre scale + history implement`.
- All 19 former manifest payloads are tracked at that commit.

### Limitations

The commit is broader than a certification-foundation-only commit. The frozen
roster and completed oracle first enter Git history together, so Git history
alone cannot prove prospective ordering. New Arb artifacts added by this task
are present in the worktree portability manifest but are not claimed to be in
the pre-task commit.

### Subsequent checkpoint verification (2026-08-31)

Commit `34c5eaa632cf7425fb844f82a4d02d3f29d4e6a3` subsequently committed exactly
the 22-path failed Arb-cycle/state set from the clean parent. Its message is
`feat: get the real difference to 0 so dont update more`, not the suggested
historical-checkpoint message, but the tree content preserves the prior 0/12
artifact and portable inputs. The threshold-shifted-inertia task started from
a clean index and worktree at this commit; no redundant checkpoint or history
rewrite was performed.

## EVID-0021 - Isolated Arb certification backend and exact path fixtures

Date: 2026-08-31

Status: ACTIVE EXPERIMENTAL NUMERICAL FOUNDATION, NOT THRESHOLD APPROVAL

Scope: Certification-only validated arithmetic and regression evidence.

### Claim

An isolated python-flint backend now propagates Arb/acb balls through the exact
binary64 PS, bounded log-VA, GS unit-RMS gauge, energy normalization, and C4
weighted coherent-state Gram path. The certification environment contains
python-flint 0.9.0 / FLINT 3.6.0 and uses a separate hash-pinned lock. Eleven
requested certification regression classes pass in that environment.

### Evidence

- `results/certification_flint_environment.json`, SHA-256
  `47f6c51f9c76be1ec7cd7411bb3c638dd6d117c4d592ec25de1c988b60db745b`.
- `results/rigorous_segment_fixture_bundle.json`, SHA-256
  `1a29b45266c4fa3f0dd8a3773c31665dd49679c64466835a9a92a8b767dd2149`.
- `requirements-certification-flint.lock`.
- `src/validation/rigorous_flint_support.py`.
- `docs/RIGOROUS_ARB_CERTIFICATION.md`.
- Isolated command `python -m unittest -v tests.test_rigorous_flint_support`:
  `CURRENTLY_VERIFIED_PASS`, 11/11, 0 failures, runtime 0.935 seconds.
- Production command `python -m unittest discover -s tests -v`:
  `CURRENTLY_VERIFIED_PASS`, 135 discovered: 124 passed and 11
  certification-only skips, runtime 8.761 seconds.

### Method and limitations

Every float endpoint is reconstructed as its exact IEEE-754 dyadic. Ambiguous
ReLU states use the full interval hull. Sector perturbation radii use rigorous
Frobenius upper bounds, and `algorithm=approx` is forbidden. This establishes
an inclusion-producing arithmetic path, not an approved threshold, a uniform
continuous-domain theorem, or optimizer integration.

## EVID-0022 - Realized Arb whole-segment attempt fails closed at endpoint spectra

Date: 2026-08-31

Status: ACTIVE EXPERIMENTAL FAIL-CLOSED RESULT

Scope: Three certification-only channel states times PS/GS/VA/mixed paths.

### Claim

The standalone certifier evaluated all 12 preregistered realized paths under
the prospectively fixed 160/256/384-bit schedule and work limits. It certified
0/12, proved 0 crossings, and left 12/12 unresolved. Each path stopped before
subdivision because the validated FLINT eigensolver could not isolate the
start or end C4-sector spectra at any scheduled precision, despite
`multiple=True`. No unresolved result was promoted to pass.

### Evidence

- `results/rigorous_whole_segment_certification.json`, SHA-256
  `0b09b2d11c1c645fce882cb5d7403161d98973043bb6dce6a9257c3aa0360cd6`.
- Aggregate: 12 segments; 0 certified; 0 rigorous crossings; 12 unresolved;
  maximum subdivision depth 0; runtime 1061.9827932000626 seconds.
- Each endpoint records failed validated isolation at 160, 256, and 384 bits.
- Synthetic regressions: obvious no crossing passes, known crossing is
  rigorously identified, near-boundary non-crossing passes.

### Limitations

The result does not establish a threshold-relative endpoint rank or a
whole-segment support certificate. Because endpoint isolation failed, realized
Weyl leaves, certified spectral margins, and interval-depth statistics beyond
depth zero do not exist. No realized interval was entered, so realized
perturbation-radius/observed-endpoint-change ratios are unavailable rather
than inferred. The next proof method must count eigenvalues relative to the
threshold without requiring isolation of every extremely clustered
eigenvalue, for example validated Hermitian inertia. Candidate `1e-13`
remains proposed/unapproved and configured `1e-12` remains invalid/unapproved.

## EVID-0023 - Threshold-shifted block-LDL* certifies all realized endpoints

Date: 2026-08-31

Status: ACTIVE EXPERIMENTAL POINT CERTIFICATION, NOT THRESHOLD APPROVAL

For Hermitian `G`, numerical support above proposed `tau` equals the positive
inertia of `G - tau I`. A validated Arb/acb 1x1/2x2 block-LDL* recursion
certified 24/24 endpoint rows (15 unique points), with zero unresolved endpoint
dimensions and support count 13 at both ends of every realized path. All used
160 bits; the minimum signed pivot/block margin was
`8.628156120464208e-14`; runtime was `63.32869829982519` seconds.

Evidence: `results/shifted_inertia_environment_v1.json` SHA-256
`053e6bf516729f44a960ae8e5c433d9531690257ebd878945d51c21ac49d6b61`
and `results/shifted_inertia_endpoint_certification_v1.json` SHA-256
`45b509a94ac94ae92f7c9c03d67465d068d426dcb4da10777e613ab3f0152b5d`.
The isolated certification suite passed 32/32; the production suite discovered
156 tests, with 124 passes and 32 certification-only skips.

Strictly signed scalar pivots and determinant/trace-certified Hermitian 2x2
blocks are eliminated by validated Schur complements; Sylvester inertia
additivity supplies the proof. Floating-point pivot quality selects only among
already certified candidates. Endpoint equality is not a whole-segment proof.
The config/result chronology is hash-bound and supported by file creation
order, but was not committed before execution, so Git history alone does not
prove preregistration.

## EVID-0024 - Direct interval guard-band inertia remains unresolved on 12/12 paths

Date: 2026-08-31

Status: ACTIVE EXPERIMENTAL FAIL-CLOSED RESULT; V1 NOT ACCEPTABLE FOR A PASS

The endpoint gate permitted a deterministic whole-segment attempt, but direct
Arb interval propagation, midpoint Frobenius guard bands, and dyadic
subdivision certified 0/12 paths, proved 0/12 crossings, and left 12/12
fail-closed. No zero-containing enclosure or guard-count disagreement was
promoted to a crossing.

Evidence: `results/shifted_inertia_whole_segment_certification_v1.json`,
SHA-256 `07d61fe810691f7276fc61005224d405a5ab794f380353e0d9386cc8912a6635`.
Median/max depth was 13/20 and median/max precision was 512/512 bits. There
were 299 attempted nodes, 260 resource-limit leaves, and zero accepted leaves.
Final available lower/upper guard counts differed by 61--63 modes (median 62),
with observed interval Frobenius radii about `1.668e-10` to `1.352e-2`.
Runtime was `12302.942093300167` seconds (`3.4175` hours), `11.5849x` the
previous `1061.9827932000626`-second 0/12 cycle. Good/VA alone recorded
`7425.47932009981` seconds because work-limit checks are cooperative;
good/mixed was not started after the total limit.

Adversarial review found that V1 records but does not enforce the frozen
fixture-bundle and environment hashes, so a hypothetical V1 pass could not be
accepted automatically. Its generic endpoint-rank-difference crossing branch
also lacks a prior whole-path domain/continuity proof; that branch was dormant
because current endpoints all had equal counts. Unresolved dimensions must be
reported by guard-count gaps and unattempted sectors, not only by
`n_zero_or_unresolved`, which can be zero when two certified guard counts
differ. These defects do not create a false pass in this 0/12 artifact, but a
new producer version is mandatory before future acceptance.

## EVID-0025 - Oracle fixtures confirm point machinery and rank/support distinction

Date: 2026-08-31

Status: ACTIVE DIAGNOSTIC CROSS-CHECK, NOT INDEPENDENT THRESHOLD-SUPPORT ORACLE

The validated point routine certified proposed-threshold supports 17, 29, 7,
and 8 for the four frozen oracle fixtures, all at 160 bits and matching
complex128 diagnostics. All four fixtures independently have mathematical
rank 256 at two high-precision settings. This confirms that mathematical rank
and threshold-dependent numerical support are distinct.

Evidence: `results/shifted_inertia_oracle_crosscheck_v1.json`, SHA-256
`d03ee8b33f7ad308a2f8e05aa22058341f7abb5adb4a58775c8eafcb0d9c24e5`;
4/4 point certificates and rank-256 fixtures; runtime
`14.061144800158218` seconds.

The high-precision artifact stores rank/extreme-eigenvalue evidence, not full
eigenvalue lists or independent counts above exact binary64 `tau`. Therefore
17/29/7/8 are validated Arb point results corroborated by complex128, not an
independent high-precision threshold-support confirmation. The two
near-coincident fixtures lack prior candidate-count rows. Such a claim would
require high-precision counts above exact `tau` or validated threshold-gap
isolation.

## EVID-0026 - Exact-dyadic oracle independently certifies support and nearest gaps

Date: 2026-09-01

Status: ACTIVE VALIDATED POINT EVIDENCE, NOT THRESHOLD APPROVAL

The hash-frozen V2.2 oracle reconstructed the four roster fixtures from exact
binary64 dyadics. Arbitrary-precision mpmath spectra proposed dyadic brackets
only. Arb/acb shifted block-LDL* inertia independently proved support counts
above exact `0x1.c25c268497682p-44`, the counts below it, and one-eigenvalue
brackets immediately on both sides.

The certified above/below/unresolved counts are respectively:

- Uniform high-VA: `17 / 239 / 0`;
- Binomial high-VA: `29 / 227 / 0`;
- near-coincident `5e-8`: `7 / 249 / 0`;
- near-coincident `2e-7`: `8 / 248 / 0`.

All exact-threshold inertias passed at 160 bits. Certified lower bounds on the
distance from `tau` to the closest eigenvalues below/above are approximately
`5.5224e-14 / 4.5299e-13`, `6.5291e-14 / 3.1807e-14`,
`5.3588e-14 / 5.9219e-14`, and `9.9999999968e-14 / 6.4259e-13`.
The scientific runtime was `694.6966014998034` seconds; the outer worker
completed before its 3600-second hard deadline.

Evidence:

- `results/exact_tau_oracle_v2_2.json`, SHA-256
  `57da0dfc9bb040774f053498935b692f99360c254cd7c700619a707be17e1bda`;
- `results/exact_tau_oracle_v2_2_watchdog.json`, SHA-256
  `1b7279a1f5c102a9bd99216af3fc6acabd8d0cb6f10b95783f9cda0f923af259`;
- V2.2 freeze manifest SHA-256
  `2bd9f865ebe0f191ec5b5e1e5df8b4e628c24afb0e13d1fd3d050600d8fdd08e`.

The initial V2 producer failure and V2.1 partial result are preserved. V2
failed before scientific output because it called nonexistent
`mpmath.eigvalsh`. V2.1 rigorously certified the same four counts but failed
nearest-gap brackets because bracket-center arithmetic fell back to 15-digit
mpmath precision. Both defects received new code/config/manifest revisions
and regression tests before re-execution; neither `tau` nor numerical limits
changed.

## EVID-0027 - Taylor/eigencluster feasibility gate fails closed under hard budgets

Date: 2026-09-01

Status: ACTIVE EXPERIMENTAL FAIL-CLOSED RESULT; FULL 12-PATH RUN PROHIBITED

The prospectively selected SHA-ranked subset was `medium/ps`, `good/gs`,
`medium/va`, and `medium/mixed`. The V2.3 parent verified the frozen bindings,
the live FLINT environment, and the certified exact-tau oracle before starting
segment work. The frozen gate failed:

- whole segments certified: `0/4`;
- proven crossings: `0/4`;
- resource-limit rows: `4/4`;
- provenance failures: `0/4`;
- accepted segment artifacts/path-domain rows: `0/4`;
- total parent runtime: `1800.0382972999942` seconds.

Three workers wrote durable checkpoints before termination. Medium/PS and
good/GS completed four nodes and reached depth 3; medium/VA completed three
nodes and reached depth 2. Their last node used 512 bits, exhausted the fixed
cluster cap 24, and failed to certify the combined far block. Last-node Taylor
Frobenius radii were `4.1878038679e-5`, `1.6073560576e-6`, and
`2.0905619381e-5`, with about 89--92 seconds per completed node. No mixed-path
worker was started after the total budget was exhausted.

The checkpoints can exist only after the worker's path-domain routine returned
`PATH_DOMAIN_CERTIFIED`, but the worker did not durably journal that result
before node evaluation. Because killed workers produced no final segment row,
the aggregate correctly reports zero accepted machine-readable path-domain
certificates. This control-flow implication is diagnostic, not a substitute
for the required persistent Phase-3 artifact.

The hard-timeout implementation also failed its strict acceptance contract:
medium/PS recorded `1004.2271167999133` seconds against a 450-second segment
limit. On Windows, terminating the immediate Python process did not bound the
post-termination wait; the exact process-tree/pipe cause was not independently
traced. Good/GS recorded 450.012 seconds and medium/VA received only 345.791
seconds from the remaining total budget.

Evidence:

- `results/taylor_eigencluster_feasibility_v2_3.json`, SHA-256
  `b7430af4831d96a7b94d88383aab3a64190aecf4ad50099bc3e6a8901921fd1d`;
- versioned checkpoint/watchdog files under
  `results/taylor_eigencluster_feasibility_v2_3_work/`;
- config SHA-256
  `a3ee9c1afcfb35b4422265057ef2635fd61479317af9b47bae725c7df9b68406`;
- V2.3 freeze-manifest SHA-256
  `57e3f7692fcd86c8f31ce70daf7b82a2a8dfa757064a3c44a3be6e6eb426fb1b`.

V2 validates common scalar-path Taylor propagation through the actual
transmitter and C4 Gram construction, but then collapses cross-entry Taylor
correlation to independent matrix balls before fixed-basis congruence/Schur
work. The observed radii remain many orders of magnitude larger than `tau`.
Rounded-Q nonsingularity did certify, with Frobenius defects about
`9.48e-15`--`1.13e-14`, but each last far block certified only 2 positive
modes and left 38/40 dimensions unresolved; no Schur solve was reached. The
quantitative gate failed every acceptance check, so no all-12 V2 cycle ran.

## EVID-0028 - V3 coefficient-congruence feasibility fails the decisive gate

Date: 2026-09-01

Status: ACTIVE EXPERIMENTAL FAIL-CLOSED RESULT; CURRENT HARD-SUPPORT METHOD STOPPED

V3 was frozen in two prospective phases. Source, numerical rules, the new
selection namespace, schemas, and tests were committed at
`b0ff03b963a50219bcee3439fd9175a9891e39a3`. The preselection manifest was
then committed before fixture IDs were resolved. Its SHA-256 is
`660ea716bc05b933d5b4b342c0fd8b1a5aa9584f3bdc41a93c77577664c210b5`.
Only afterward did the outcome-blind resolver select `bad/ps`, `bad/gs`,
`bad/va`, and `bad/mixed` under namespace
`whole-segment-v3-feasibility`; the selection artifact SHA-256 is
`1ea89229c267c395842757bdee2793d4acfd44946266d9b1b41162c347bdf8ba`.
The final execution manifest SHA-256 is
`5057cbd443c1d5aa37206fd282a8de949559b03ed39ba41e88c3cb5c898b202b`.

The complete repository suite passed 259 tests before execution. The frozen
20-case synthetic preflight passed 20/20; its real Windows descendant-tree
timeout had 0.0012818-second overshoot. The preflight artifact SHA-256 is
`81fe173259071b3124d13da13cd7618564e566e32c7cba7a4a9ea300acb87b50`.

The realized feasibility result failed closed:

- complete fixed-inertia segments: `0/4`;
- proven crossings: `0/4`;
- resource-limit rows: `4/4`;
- path-domain certificates persisted: `4/4`;
- attempted/completed nodes reconstructed from journals: `7/3`;
- successful Schur eliminations durably recorded: `52`;
- total runtime: `2438.1743897000006 s` against the frozen `1800 s` limit.

| Segment | Limit (s) | Return (s) | Overshoot (s) | Nodes attempted/completed | Schur events |
|---|---:|---:|---:|---:|---:|
| bad/ps | 420.000 | 420.002312 | 0.002312 | 2/1 | 14 |
| bad/gs | 420.000 | 420.001134 | 0.001134 | 2/1 | 24 |
| bad/va | 420.000 | 751.528187 | 331.528187 | 2/1 | 14 |
| bad/mixed | 207.136480 | 844.915756 | 637.779276 | 1/0 | 0 |

All four Job records eventually report zero active processes and complete tree
termination. The first two met the frozen two-second return bound. The latter
two are `WATCHDOG_CONTRACT_BREACH`: Job termination did not bound parent
return. The implementation calls `TerminateJobObject` synchronously; the
artifact does not independently locate where the long return was spent, so a
blocking termination call under active native computation is a source-
supported hypothesis, not a proven operating-system cause.

The three completed root nodes all stopped in C4 sector 0 at 512 bits with
`RESIDUAL_INERTIA_UNCERTIFIED`. Their true-near cluster stayed exactly eight.
Coefficient-level congruence reduced the paired root enclosure radius to
`0.0265262`, `0.0264878`, and `0.0231441` of the entrywise-then-congruence
radius. Sequential Schur reduction executed 2, 3, and 2 successful
eliminations in those completed nodes. Nevertheless, terminal unresolved far
counts were `53,52,53` (median 53 versus V2.3's representative 38), and final
reduced dimensions were `61,60,61` (median 61 versus V2.3's approximately
62). Dependency tightening worked, but did not make the proof practical.

All path artifacts were committed before spectral work. Their critical lower
bounds include orbit mass at least `0.0155679464`, positive VA-to-bound
margins at least `0.521169873` and `3.378347420`, raw GS gauge energy at least
`1.4166666559`, physical normalization energy at least `0.996348573`, and
physical scale at least `0.557314046`; every coherent amplitude was finite.

Evidence:

- `results/taylor_eigencluster_feasibility_v3.json`, SHA-256
  `5427c6828254f79deb954f096122a26dc8ae2038c686adca42513378ed567483`;
- hash-chained journals, path-domain artifacts, and watchdog records under
  `results/taylor_eigencluster_feasibility_v3_work/`;
- config SHA-256
  `878a17f51734e2c1565276b5ee13d8a0cf2b7bfedfab5f6a7749409b0ee57a20`;
- V3 environment artifact SHA-256
  `75ecb123dff9b9df94c7cb0b2a2f9f4a258007e637b8e35417756933704ca6a1`.

The full 12-segment run is prohibited. Candidate `1e-13` remains proposed and
unapproved. No V4 is authorized automatically.

## EVID-0029 - Provenance reconciliation and method-review authorization

Date: 2026-09-01

Status: ACTIVE REPOSITORY-STATE EVIDENCE; POINTWISE DESIGN ONLY

### Claim

The frozen-model and reported certification provenance mismatches were audited
at the byte level. Every mismatch was CRLF/LF normalization only; canonical
UTF-8 LF bytes matched the historical recorded digests and semantic payloads
were unchanged. Explicit `eol=lf` attributes now cover the frozen model,
current hash-bound source/config/schema files, the MB dependency-blocker
payload, and the V3 text chain. The historical portability manifest remains
unchanged and a new current V3 manifest is authoritative for EVID-0026--0028.

The read-only numerical/security review concluded that whole-segment support
invariance is an additional condition for differentiability through the hard
support operation, not a prerequisite for the adopted statewise security
functional at a validated realized point. Existing pointwise support/gap and
local-gradient evidence is finite and diagnostic. A prospective transactional
pointwise guard may therefore be designed without changing the physical model,
MI functional, Holevo functional, or SKR evaluator. It may only restrict the
optimization domain and remains subject to a future threshold/protocol freeze.

### Evidence

- `results/provenance_reconciliation_v1.json`, SHA-256
  `5e50caf7171e88d2455eeaf10847804bb1b211cbeb679c65536633dad8c6e70f`
- `docs/CERTIFICATION_ARTIFACT_MANIFEST_CURRENT.json`, SHA-256
  `4de0b1cddbb3533b93c3e8b80b88667b921a37ff2852a0cc34a6eb36b01493b3`
- `.gitattributes`
- `tests/test_independent_confirmation_roster.py` (2/2 pass after policy fix)
- EVID-0026, EVID-0027, EVID-0028
- DEC-0018

### Provenance

Producer: repository byte-policy audit and deterministic hash checks.

Repository commit at audit: `e29d55850e7a6cf5c49f0917eb7ea96e167989ba`.

Current dynamic full-suite status: `BLOCKED_BY_ENVIRONMENT`; the locked
CPython 3.12.10 / torch 2.13.0+cpu environment is not installed locally.

### Limitations

This evidence authorizes implementation of the frozen design as the next task.
It does not approve `1e-13`, reactivate `1e-12`, certify whole segments,
authorize training/evaluation, or authorize publication-scale execution. The
security claim remains oracle-CSI, asymptotic, covariance-based DM-CV-QKD with
no attack class assigned to the fading average.

## EVID-0030 - Pointwise guard protocol design freeze

Date: 2026-09-01

Status: ACTIVE PROPOSED PROTOCOL; IMPLEMENTATION RECORDED IN EVID-0031

### Claim

The pointwise spectral guard protocol is prospectively frozen as a design
contract. Its certification unit is one unique realized statewise physical
ensemble, deduplicated by exact canonical hash; Monte Carlo noise samples and
intermediate optimizer interpolation points are excluded. The threshold is
parametric and remains unapproved. Validated shifted-Hermitian block-LDL*
inertia with nearest-eigenvalue brackets is required; raw complex128 distance
is not certification.

The guard accepts only when the certified lower distance
`min(tau-upper_below, lower_above-tau)` strictly exceeds twice the maximum
validated bracket half-width. Equality or insufficient margin rejects. The
four statuses are exactly `POINTWISE_ADMISSIBLE`,
`POINTWISE_GUARD_BAND_REJECT`, `POINTWISE_CERTIFICATION_FAILED`, and
`PROVENANCE_FAILURE`. Local gradients are permitted only after
`POINTWISE_ADMISSIBLE`. The transaction requires complete rollback equivalence
for model/optimizer/dual/RNG/generator state and does not prove any segment.

### Evidence

- `configs/pointwise_guard_protocol_v1.yaml`, SHA-256
  `54a0c46bfb1eab9e00c3e5320489f2c0de8a9fd7541363fed440c21d3d90c979`
- `schemas/pointwise_guard_protocol_v1.schema.json`, SHA-256
  `5950ee485526b69a1656402d8cb88f38408a63e20568f6673d7661446471bca2`
- `docs/POINTWISE_GUARD_PROTOCOL.md`, SHA-256
  `96fc8c251db8cb0967cf7c0d1cbd67d61f07633814db279a4fd3c261534d3cb8`
- `tests/test_pointwise_guard_protocol_design.py`, SHA-256
  `491fa2f1504c71ca68d5f95cb08f6ce3b30587aeae87a9a0aae55e121f040297`
- Design regression suite: `7/7` pass (`CURRENTLY_VERIFIED_PASS`).
- DEC-0019.

### Provenance

The protocol binds repository commit, canonical frozen-model hash, protocol
config/schema, point-certification producer, environment, confirmation roster,
trainer, and eventual rollback implementation. All lifecycle guards are false;
the prospective smoke test is `PROPOSED_NOT_RUN`.

### Limitations

This design does not approve `1e-13`, reactivate `1e-12`, change the security
functional, establish continuous-domain support, or authorize training,
baseline selection, final-test access, or smoke execution. Its implementation
is recorded separately in EVID-0031.

## EVID-0031 - Pointwise guard implementation scoped pass

Date: 2026-09-01

Status: ACTIVE IMPLEMENTATION EVIDENCE; SMOKE NEXT

### Claim

The frozen pointwise protocol is implemented in a small guard module and
integrated into the existing trainer. It performs exact final-ensemble hash
deduplication, injected validated-certifier/provenance checks, pre-update
rejection before backward, endpoint validation, deferred dual updates, and
complete rollback. No raw complex128 support fallback or interpolation proof
was added. The implementation matrix passed in the current environment; the
broader suite remains environment-blocked by missing pytest/locked runtime.

### Evidence

- `results/pointwise_guard_implementation_v1.json`, SHA-256
  `0c73104e4c5625b402f004aa5a8215093066756a13a631a12a4e217fbe27e144`
- `src/optimization/pointwise_guard.py`, SHA-256
  `12c887e6b1896d62b2aac28990463e650ac990c24df9469f74e13423e71971c8`
- `src/optimization/trainer.py`, SHA-256
  `42a2ca2e61fc3a0b1f54a759bd522603f92985af864fc792142f5eba9b5cfa37`
- `tests/test_pointwise_guard.py`: `8/8` pass (`CURRENTLY_VERIFIED_PASS`).
- Related scoped suite: `64/64` pass (`CURRENTLY_VERIFIED_PASS`).
- Full discovery: `BLOCKED_BY_ENVIRONMENT`.
- DEC-0020.

### Limitations

The production validated point-certifier adapter is injected and the threshold
remains unapproved. The six-step smoke test is frozen but was not run in this
task. No publication training, baseline selection, or test access is allowed.

## EVID-0032 - Pointwise smoke blocked by certification environment

Date: 2026-09-01

Status: BLOCKED_BY_ENVIRONMENT; NO SMOKE OUTCOME

### Claim

The frozen six-step pointwise-guard smoke test was not executed. The current
environment has Torch `2.8.0+cu128` and CUDA available but cannot import the
required validated Arb/python-flint backend. No repository smoke runner or
repository-backed `certify_point` adapter exists; the injected certifier used
by unit tests is not a scientific smoke substitute. Therefore no optimizer
update, certification check, rollback, or determinism metric was attempted.

### Evidence

- `results/pointwise_guard_smoke_v1.json`, SHA-256
  `4149cc220e41428382f5432255da09414e5de5e7d1eddce6ca2cd9e3ae78e825`
- `schemas/pointwise_guard_smoke_v1.schema.json`, SHA-256
  `62d18591ec493d99b894a81121b6775fdf391979b736e212a6c5fb3ab49395ea`
- `configs/pointwise_guard_protocol_v1.yaml`
- `src/optimization/pointwise_guard.py`
- `DEC-0021`

### Limitations

This is an execution blocker, not a usability result. No threshold was
approved and no scientific/security functional changed. The next action is to
restore the hash-pinned certification environment and provide a validated
repository-backed point adapter before rerunning the same frozen smoke.

## EVID-0033 - Certification environment restore blocked

Date: 2026-09-01

Status: BLOCKED_BY_ENVIRONMENT; ADAPTER NOT STARTED

### Claim

The required certification environment could not be restored on this machine.
The repository lock requires CPython 3.12.10, python-flint 0.9.0/FLINT 3.6.0,
PyYAML 6.0.3, and Windows x86-64. Only CPython 3.13.7 is installed; the
Python 3.12 launcher/interpreter, repository-local certification virtual
environments, and `python-flint` import are absent. Dependency pins were not
changed. The validated adapter and smoke runner were therefore not attempted.

### Evidence

- `results/certification_environment_restore_v1.json`, SHA-256
  `1fd40556a71790d06e087126b3802143d657bb6aca19431776e50ce293dc1557`
- `schemas/certification_environment_restore_v1.schema.json`, SHA-256
  `555b87ef24c4d9781b8956bc9a8ffa06d7ec25fc2860b76a81916a7609abcae0`
- `requirements-certification-inertia.lock`, SHA-256
  `dd03ee6c033b268c6aba1d2e589a5f408e7f872bbd8d8a33d3bec9f77ec4b607`
- `requirements-certification-flint.lock`, SHA-256
  `cfc1bab0f88ec71776fd4430be0f81d0aae3acf5b7fe9f143b796c5853080450`
- EVID-0032
- DEC-0021

### Limitations

No smoke outcome, adapter result, or optimization-usability decision exists.
The exact frozen smoke remains unrun and the original blocked smoke artifact
is preserved.

## EVID-0034 - Hash-pinned certification environment restored

Date: 2026-09-01

Status: CURRENTLY_VERIFIED_PASS; ADAPTER NOT STARTED

### Claim

The exact repository certification environment was restored in `.venv-cert`
using CPython 3.12.10 and only the hash-pinned certification dependencies.
Verified versions are python-flint 0.9.0, bundled FLINT 3.6.0, PyYAML 6.0.3,
and NumPy 2.5.2 on Windows x86-64. The environment identity matches the
repository lock and frozen model hash. The real Arb/acb point-certification
regressions and shifted-inertia point/segment unit tests pass 32/32.

### Evidence

- `results/certification_environment_restore_v2.json`, SHA-256
  `0a3849805e5795547aa65302794404f128df712de9fee4bac29de7aaa2ec01cd`
- `requirements-certification-inertia.lock`, SHA-256
  `dd03ee6c033b268c6aba1d2e589a5f408e7f872bbd8d8a33d3bec9f77ec4b607`
- `scripts/capture_taylor_eigencluster_environment_v3.py`
- `.venv-cert\\Scripts\\python.exe -m unittest -v tests.test_rigorous_flint_support`:
  `CURRENTLY_VERIFIED_PASS`, 11/11.
- `.venv-cert\\Scripts\\python.exe -m unittest -v tests.test_rigorous_shifted_inertia tests.test_rigorous_shifted_inertia_segment`:
  `CURRENTLY_VERIFIED_PASS`, 21/21.

### Limitations

This verifies only the certification environment and existing numerical
preflight. No pointwise adapter or smoke runner was implemented, and the
frozen smoke remains unrun.

## EVID-0035 - Real point-certifier adapter verified

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; REAL BACKEND

### Claim

The production final physical ensemble now crosses an explicit subprocess
boundary into the restored `.venv-cert` Arb/FLINT runtime. All 256
probabilities and complex amplitudes are serialized as exact binary64
`float.hex` values in canonical JSON. The worker reconstructs C4 sectors
without centering, clipping, reordering, or renormalization and uses validated
Arb eigenvalue balls or shifted-Hermitian inertia for proof decisions. NumPy
complex128 values may seed bracket candidates only and never establish support
or admissibility.

Uniform and Binomial historical fixtures reproduce support counts 17 and 29;
a near-coincident fixture executes the real backend and returns only certified
or explicit fail-closed output. Exact production probability/amplitude
round-trip tests pass.

### Evidence

- `results/pointwise_certifier_adapter_v1.json`, SHA-256
  `03cf353c27bdd10e572ec52a727c16f7596a8f152962b63670859a190c304ed5`
- adapter commit `1f172be1bbfa3189d5e4e39e6330e38daf397a2e`
- pointwise runtime/adapter tests: `12/12` (`CURRENTLY_VERIFIED_PASS`)
- real Arb/shifted-inertia suite: `32/32` (`CURRENTLY_VERIFIED_PASS`)

### Limitations

No smoke outcome was consumed. The threshold remains proposed/unapproved and
the adapter does not change the production security functional.

## EVID-0036 - Frozen pointwise smoke runner and execution manifest

Date: 2026-09-02

Status: PROSPECTIVE_FROZEN_BEFORE_SMOKE_OUTCOMES; EXECUTION NOT RUN

### Claim

The minimal no-override runner reads the committed pointwise protocol and
representative-state roster, uses the production transactional trainer plus
the real subprocess adapter, and writes the required two-repetition trace. A
prospective execution manifest binds the stable adapter commit, runner,
worker, certifier, trainer, schemas, protocol, restored environment, lock,
roster, default config, and frozen model before execution. The runner was not
invoked.

### Evidence

- `configs/pointwise_guard_execution_manifest_v1.json`, SHA-256
  `03273a5dc6b58669853d7d7bac2078312e0276b78924ca502273e8a643723006`
- initial runner freeze commit `dfc655b7313c6e1dcd860bd3f82c4f0b64b0cb10`; final runner source hash is bound in the manifest
- runner freeze tests: `2/2` (`CURRENTLY_VERIFIED_PASS`)
- DEC-0023

### Limitations

The execution manifest authorizes only the already frozen six-step
certification-only smoke. It does not approve a threshold or publication-scale
execution.

## EVID-0037 - Completed V1 pointwise smoke is optimization-effectively-frozen

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; V1 OUTCOME PRESERVED

### Claim

The prospectively frozen V1 guard smoke completed under the real restored
Arb/FLINT adapter and the hash-bound execution manifest. Both six-step
repetitions are byte-identical after excluding only repetition and runtime.
All 12 steps rejected at the pre-update V1 guard, so no backward pass,
proposal, rollback, or commit occurred. All three unique realized ensembles
returned `CERTIFIED_POINT` support count 13; the batch status was always
`POINTWISE_GUARD_BAND_REJECT` because the V1 certified margins did not exceed
the frozen `2 * uncertainty_upper` buffer.

Under the prospectively frozen V1 outcome rule, zero committed updates with
every rejection explained by a frozen guard status is
`OPTIMIZATION_EFFECTIVELY_FROZEN`. This is an outcome of V1, not permission to
retune or rerun it.

### Evidence

- `results/pointwise_guard_smoke_v2.json`, SHA-256
  `4a914944aecb09204187040e461e84cd67e34f4c254647eea8ece2e625854360`
- execution manifest SHA-256
  `03273a5dc6b58669853d7d7bac2078312e0276b78924ca502273e8a643723006`
- manifest file-binding mismatches: `0`
- trace hashes: two identical
  `a7daf2245e7624f63e487d5f32835bf28e04b05405f84c56296aaf55f0bdcebb`

### Limitations

The result tests only the fixed three-state, six-step, two-repetition smoke.
It does not approve `1e-13`, establish a continuous-domain theorem, or
authorize publication training. The earlier blocked
`results/pointwise_guard_smoke_v1.json` is also preserved.

## EVID-0038 - Prospective pointwise guard V2 methodology review

Date: 2026-09-02

Status: PROPOSED V2 FROZEN BEFORE IMPLEMENTATION; IMPLEMENTATION ONLY

### Claim

Arb eigenvalue balls rigorously enclose eigenvalues, and validated
inertia-count changes rigorously bracket the adjacent eigenvalue. However, the
current direct-eigenball path selects its alleged nearest balls by binary64
midpoint without proving interval order. Its selected ball is rigorous for an
eigenvalue, but the exported `nearest` label is not uniformly proved. Ordinary
float conversion also does not preserve a directed-outward endpoint contract.

When the inward-facing endpoints are rigorous, the quantity

`min(tau - max_i(U_i below tau), min_j(L_j above tau) - tau)`

already includes interval uncertainty and is a rigorous distance lower bound.
Strict positivity proves separation. The V1 `2 * uncertainty_upper` condition
therefore adds a second buffer; it is not required for support or distance
certification. The repository's 12/12 finite-difference evidence requires
fixed plus/minus support masks and three adjacent stable step pairs, but it
does not justify any Arb-width multiplier.

The proposed V2 rule is consequently:

`support_is_rigorously_certified AND certified_margin > 0`.

Any engineering margin is fixed at zero. V2 implementation must use global
inward-facing Arb endpoints or certified adjacent inertia brackets, decide
strict positivity before non-directed serialization, and fail closed.

### Evidence

- `results/pointwise_guard_v2_methodology_review.json`, SHA-256
  `dbf1b4dc369195f8ee94bd8870f3a6142a69bba7e3130f2a2d8822e699d5ad77`
- `configs/pointwise_guard_protocol_v2.yaml`, SHA-256
  `6eb21147336e4ca4c305abdf2532fe03eaa8e4bb570a4c8918bdb91638727845`
- `schemas/pointwise_guard_protocol_v2.schema.json`, SHA-256
  `2ec0b6e24929d4c0275e88da79b4a46e15a2787059d0c31d44efaa06ecf84f44`
- `docs/POINTWISE_GUARD_PROTOCOL_V2.md`, SHA-256
  `1bc1959b80b592227eaa671a4204a6dc3eec5110fe1064c03ecc88865c918a35`
- fixed-support gradient evidence:
  `results/production_gram_certification.json`, SHA-256
  `694e5237ccbbf2fe231361dd9ef05303cc72c8b215fa47e6bb40d5bf5c3685ab`

### Limitations

V2 is proposed and inactive. No V2 runtime, adapter, smoke execution,
threshold approval, security-functional change, or frozen-model change
occurred.

## EVID-0039 - V2 implementation and smoke manifest freeze

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; V2 SMOKE AUTHORIZED NOT RUN

### Claim

The V2 Arb-side strict-separation certificate, V2 guard mode, real worker
protocol, and no-override smoke runner pass the scoped implementation tests.
The V2 execution manifest is hash-bound to the tested source, protocol,
schemas, restored certification environment, roster, trainer, and frozen model.
The manifest authorizes only the later six-step, two-repetition smoke; that
smoke was not run in this task.

### Evidence

- `results/pointwise_guard_implementation_v2.json`, SHA-256
  `7c6c64ae34e7acdd3e7af5a586fd808e70c2476b4755e82b177d51128913dc01`
- `configs/pointwise_guard_execution_manifest_v2.json`, SHA-256
  `d27d7fd6be10121b4217e8cc72af88481e994acb89d30787cfa7c8c9b5e4f568`
- `scripts/run_pointwise_guard_smoke_v2.py`
- production scoped tests: `31/31` pass
- pinned Arb/FLINT tests: `34/34` pass
- V2 manifest binding mismatches: `0`

### Limitations

At the time of this pre-execution freeze, no V2 smoke outcome existed;
subsequent EVID-0040 records the completed outcome. Candidate `1e-13` remains
unapproved; publication training, baseline selection, optimized-MB search, and
final-test access remain unauthorized.

## EVID-0040 - Completed V2 pointwise guard smoke is optimization-usable

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; REAL BACKEND; V2 OUTCOME PRESERVED

### Claim

The authorized V2 smoke completed once under the frozen V2 execution manifest.
Both six-step repetitions are byte-identical after excluding only repetition
and runtime. All 12 steps attempted and committed an optimizer update. Every
pre-update and post-update pointwise check was `POINTWISE_ADMISSIBLE`; all 12
gradient-finite checks passed; there were zero rollbacks, rollback-equivalence
failures, certification failures, or provenance failures. The three unique
realized ensembles carried support count 13 and strictly positive Arb-certified
spectral margins.

The preregistered V2 usability criterion therefore passes:
`OPTIMIZATION_USABLE`.

### Evidence

- `results/pointwise_guard_smoke_v3.json`, SHA-256
  `321b6dc4fd28168878d84e511478c209379b6c0aa36da5d9e794092317ca36f6`
- `configs/pointwise_guard_execution_manifest_v2.json`, SHA-256
  `d27d7fd6be10121b4217e8cc72af88481e994acb89d30787cfa7c8c9b5e4f568`
- protocol config SHA-256
  `6eb21147336e4ca4c305abdf2532fe03eaa8e4bb570a4c8918bdb91638727845`
- trace hash, repeated twice:
  `63d8a4a860f62f4ab2e768fc88e1c97c256052acc528608d485cf829c613020f`
- attempts/commits/rollbacks: `12/12/0`
- pre/post admissibility: `12/12` and `12/12`
- finite gradients: `12/12`
- rollback-equivalence failures: `0`
- certification/provenance failures: `0/0`
- lifecycle guards: all `false`

### Limitations

This is a finite, three-state, six-step, two-repetition smoke result. It does
not approve `1e-13`, establish continuous-domain support stability, or
authorize publication-scale training. All V1 negative evidence remains
preserved, including the V1 guard-band rejection artifact.

## EVID-0041 - Threshold and numerical approval gate review

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; THRESHOLD APPROVAL BLOCKED

### Claim

The active production Holevo implementation is cutoff-independent C4 Gram, so
the `fock_cutoff` configuration label is stale as a production backend
dependency. The dense-Fock stress study did fail its frozen suffix and remains
preserved diagnostic evidence; it is not silently upgraded or deleted.

The active numerical blocker is the threshold-dependent C4-Gram support rule:
the `1e-14` versus `1e-13` support masks change on 12 fixtures, the production
formal support-identity gate is false, and the existing comparison was
outcome-informed. The `BLOCKED_NUMERICAL_DEPENDENCY` baseline-selection label
is downstream of this unresolved numerical decision.

Existing evidence satisfies the exact tau binding, environment/backend,
active C4-Gram implementation, high-precision stress oracle, finite
complex128/high-precision observable comparison, fixed-support gradient audit,
and V2 optimizer-usability gate. It is not sufficient to approve `1e-13` for
publication-scale experiments.

### Minimum required prospective validation

Authorize design only for a new outcome-independent finite validation protocol:
independent full-support arbitrary-precision Gram oracles for every declared
ill-conditioned production fixture, comparison of `C,w,Z`, symplectic
eigenvalues, `chi_BE`, and raw `K` against those oracles under the existing
frozen tolerances, and explicit author approval before changing threshold
status. No smoke, training, baseline selection, optimized-MB search, or test
access is authorized.

### Evidence

- `results/threshold_numerical_gate_review_v1.json`, SHA-256
  `3f75ddb9325ee8a15af2b05039232aec0d76088fff2b1e86a3ab3137b1d008de`
- `results/fock_convergence.json`, SHA-256
  `1ed980bf1bb033147f245c9a04dd0e3d0de55bf39260bb32563714dd4bfcd8dd`
- `results/near_coincident_gram_oracle.json`, SHA-256
  `2db2388d53052c228fcc0bd96b69d90803d3545da270619f390d03ed5b60b2d1`
- `results/production_gram_certification.json`, SHA-256
  `694e5237ccbbf2fe231361dd9ef05303cc72c8b215fa47e6bb40d5bf5c3685ab`
- `results/float64_gram_comparison.json`, SHA-256
  `e63abd39e944f4362df36620f4d74ce03afab121337f8d66cdf40981f898cdf6`
- `results/exact_tau_oracle_v2_2.json`, SHA-256
  `57da0dfc9bb040774f053498935b692f99360c254cd7c700619a707be17e1bda`
- `results/pointwise_guard_smoke_v3.json`, SHA-256
  `321b6dc4fd28168878d84e511478c209379b6c0aa36da5d9e794092317ca36f6`

### Limitations

`1e-13` remains `PROPOSED_UNAPPROVED`; `1e-12` remains
`INVALID_UNAPPROVED`. The active security claims and frozen model are
unchanged.

## EVID-0042 - Frozen 12-fixture prospective threshold validation

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; EXECUTION NOT RUN

The manifest binds the 12 production fixtures with observed support-mask
differences, their ensemble hashes, a full-support arbitrary-precision C4-Gram
oracle at 600/800 digits, production `tau=1e-13`, required observables, and
the existing moment/information tolerances. The oracle determines support from
full mathematical support and convergence only; it does not apply production
tau. The runner requires its explicit execution flag and was not invoked.

- Manifest: `configs/threshold_validation_execution_manifest_v1.json`, SHA-256
  `20002a34598afd2b0a9673bb73318601ec53bc89f4315503d9c7b74151b917b7`.
- Config SHA-256: `bb6425290286f02a849149eac5cc234babefd0fdcdd5c6cf17d7110beb8b95c7`.
- Frozen model SHA-256:
  `561fecc97cdf9967034ffd6865c1605804b624b98f47a091e47f17e520a2a7b1`.

## EVID-0043 - Threshold fixture hash mismatch is a harness failure

Date: 2026-09-02

Status: CURRENTLY_VERIFIED_PASS; VALIDATION NOT RERUN

`untrained_full_initialization` deterministically reconstructs to frozen hash
`f7128dc210719de3942c4af8e2a47811d6994b746b06c1001dea542b39fbe8c4`
from the frozen production seed and three validation states. The failed harness
instead checked independent-roster hash
`55126c105b839e4ec6a13737abdc1886b128ba7d56958bbcd32cb6dbf984ce88`.
The correction passes the already-frozen production hash through the reusable
oracle harness. No threshold evaluation or scientific fixture change occurred.
Diagnosis artifact SHA-256:
`8e0c89a5e219d4df44295db7975e996a3c465d8f7561c6b7284513d5c18ab528`.

## EVID-0044 - Full-support C4-Gram backend protocol freeze

Date: 2026-09-03

Status: CURRENTLY_VERIFIED_PASS; IMPLEMENTATION NOT RUN

The frozen protocol removes `tau` only from source-moment support selection,
retains all 256 mathematical C4-Gram modes, requires residual-norm `w`, and
freezes deterministic complex128-or-fallback routing. The fallback is exact
binary64 serialization to a 1050/1250/1450-digit arbitrary-precision C4
worker and is evaluation-only until an analytic VJP is independently validated.
All 12 threshold fixtures remain included.

- Freeze artifact: `results/full_support_c4_gram_backend_protocol_freeze_v1.json`.
- Freeze artifact SHA-256:
  `b422f97cad1a4873b6ba07d87098fd72850fb7a7ed0e1e9c23d8fea5e9f8ea4e`.
- Protocol config SHA-256:
  `9955b5d09e6219ba4b19b702bec3747a8d5a3b42de63d1af5d9e23c9575761d2`.

## EVID-0045 - Full-support C4-Gram evaluation backend implemented

Date: 2026-09-03

Status: CURRENTLY_VERIFIED_PASS; VALIDATION NOT RUN

The C4 source path now retains full mathematical support, has deterministic
complex128-or-arbitrary-precision routing, and rejects fallback gradients.
`tau` is diagnostic metadata only at this interface. Focused production tests
pass 5/5 and pinned Arb/FLINT tests pass 13/13. The 12-fixture validation is
frozen but was not invoked.

- Implementation artifact SHA-256:
  `53c8159629e81630b6948225baacbbf4fe1c89c140f01d44d53047495be2503c`.
- Validation manifest SHA-256:
  `194afcaccf0d1eeec250b25faadeb9b923baa19e7d225e536b1ae53268d88537`.

## EVID-0046 - Gradient/VJP validation protocol freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; PROTOCOL NOT EXECUTED

The fast-path-only analytic-VJP protocol is hash-bound to EVID-0029. It reuses
the frozen deterministic Full transmitter, representative states, CRN seed,
coordinates, finite-difference ladder, and derivative tolerance. Any fallback
route is an evaluation-only fail-closed result. No gradient implementation,
protocol execution, training, selection, threshold approval, or test access
occurred.

- Freeze artifact: `results/gradient_vjp_validation_protocol_freeze_v1.json`,
  SHA-256 `e4ce779092d837974a094b109f0de03fec434bd1382662f4df91fcd0ea149721`.

## EVID-0047 - Spectral Fréchet amendment freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; AMENDMENT NOT EXECUTED

EVID-0031 freezes a basis-invariant Fréchet/VJP definition for the positive
definite inverse square root used on the complex128 fast route. It resolves the
pre-certification repeated-eigenvalue definition blocker without changing the
security functional or EVID-0030's non-spectral settings. Synthetic derivative
preflights pass; no analytic VJP implementation or gradient certification ran.

- Freeze artifact: `results/gradient_vjp_spectral_frechet_amendment_freeze_v1.json`,
  SHA-256 `484e18f87ce10d9d0ecea82e829735a4eee65f4e7b69c724c42382823f98fb9d`.

## EVID-0048 - Analytic gradient/VJP implementation freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; CERTIFICATION NOT EXECUTED

The complex128 fast route now uses whole-matrix cluster-safe Loewner Fréchet
boundaries for Hermitian square root and inverse square root. C and residual-w
are expressed in the original sector bases, so native eigenvector backward is
absent from the differentiable graph. The no-override runner loads every probe,
CRN, step, and tolerance from EVID-0030 and fails closed on any non-fast route.
Thirty cheap tests pass. The AP fallback remains non-differentiable.

- Implementation artifact: `results/gradient_vjp_implementation_v1.json`,
  SHA-256 `23ee572c1644ad7dbd765d6cf31e2e599b9be4b8007115456944e5dc865fc84b`.
- Execution manifest SHA-256:
  `455eea2e195ed1509283314d8f7e60e578fc26240961f6c31689bc12019603cf`.

## EVID-0049 - Fast-route gradient/VJP feasibility amendment freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; AMENDMENT NOT EXECUTED

The frozen untrained Full center is a mathematical-full-support AP-only
evaluation fixture, with positive arbitrary-precision modes near `10^-675` but
negative complex128 roundoff-scale eigenvalues. EVID-0033 retains that fixture
without relaxing the fast gate and makes it gradient-ineligible. A separate
algebraic synthetic C4-sector preflight is frozen to validate only the
fast-domain Fréchet/VJP machinery. No gradient certification, training, or AP
differentiation occurred.

- Freeze artifact: `results/fast_route_gradient_vjp_feasibility_amendment_freeze_v1.json`,
  SHA-256 `7117ae0b7235c51df018bddb772bb461a3cb5084ee2dc9cb05555e3548f8354a`.

## EVID-0050 - Synthetic fast-route VJP harness freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; SYNTHETIC VALIDATION NOT EXECUTED

The separate algebraic 4-by-64-sector harness constructs the frozen HPD
synthetic fixture, verifies the existing fast gate, exercises Fréchet matrix
functions plus C/residual-w and bounded downstream preflights, and writes only
the dedicated future result artifact. It never substitutes the frozen Full
center, permits AP differentiation, or claims training validity.

- Harness artifact: `results/synthetic_fast_route_vjp_validation_harness_v1.json`,
  SHA-256 `866c1a76aee6e4dc5d0e09944b31f9f081b232c4660786d8f23b5e4f89bf6b8a`.
- Execution manifest SHA-256:
  `efd92b3f86344695b15cce59a543d30139deeafafb6ce00ebbb4c8dea452884e`.

## EVID-0051 - Synthetic fast-route VJP harness repair freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; V2 EXECUTION NOT RUN

The v1 synthetic validation failed before evaluation because the runner read
nonexistent tolerance keys. The failed v1 result is preserved unchanged. The
repaired runner reads the frozen `absolute_tolerance` and `relative_tolerance`
fields exactly, writes a separate v2 result path, and emits an explicit runtime
attempt fact. Lifecycle guard values remain pre-execution authorization state.

- Repair audit: `results/synthetic_fast_route_vjp_validation_repair_audit_v1.json`,
  SHA-256 `75363a93461f9c4359b3a58890e03427631bf27dad681a1f87ab2e409a97b932`.
- V2 execution manifest SHA-256:
  `a5c677d138de8da98b3e67ce4973044485aaa6ac31f7f2938a25b2df962edc22`.

## EVID-0052 - Manifold-consistent C/w VJP amendment freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; AMENDMENT NOT EXECUTED

The v2 synthetic failure is preserved as an invalid independent-sector
direction. Fixture A remains spectral-only. Fixture B now freezes a uniform
`p_0`, deterministic `z_k=k+1`, and radial `dz=z` prototype direction; all
four sectors are regenerated through the production mapping for every endpoint.
The center and both frozen-step endpoints pass all existing fast gates before
any VJP comparison. No production code or gate changed.

- Freeze artifact: `results/manifold_consistent_cw_vjp_validation_amendment_freeze_v1.json`,
  SHA-256 `77900c988d8898f950e14b17cab5184ed9f5a27b0ffc39a36b78ef684341d4af`.

## EVID-0053 - Manifold-consistent synthetic VJP harness freeze

Date: 2026-09-04

Status: CURRENTLY_VERIFIED_PASS; VALIDATION NOT EXECUTED

The dedicated runner keeps Fixture A spectral-only and regenerates all four
Fixture B sectors from the exact frozen `(p,z)` at center and both endpoints.
It provides detailed gate failures, separate C and residual-w directional rows,
and a bounded downstream raw-K preflight. The runner is frozen but was not
invoked; neither historical synthetic failure was modified.

- Harness artifact: `results/manifold_consistent_synthetic_vjp_harness_v1.json`,
  SHA-256 `e2e8d88916305a90fd49696055bce06ce8b23891fd594a608527053f5b9dbcec`.
- Execution manifest SHA-256:
  `dd81a21bb77acb133278a8c39f342f3c821dca135b5882b9728bb2d5aa9d529a`.
## EVID-0054 - Current model/code documentation alignment audit

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; DOCUMENTATION AUDIT ONLY

### Claim

The documentation audit inspected all 45 Markdown files, the source tree,
tests, configs, numerical entry points, available result metadata, and
manuscript/PDF availability without modifying scientific source or tests and
without running an experiment. The current source implements the C4
PS/GS/adaptive-\(V_A\) transmitter, raw-SKR loss, average-energy dual, and
finite-realization hard peak guard. It does not implement the target
scintillation/AoA/raw-\(T\) path, post-action phase-noise chain, or full
correlation-interval Holevo maximization.

### Evidence

- docs/FINAL_MODEL_SPEC.md
- docs/EQUATIONS.md
- docs/ASSUMPTIONS.md
- docs/CHANNEL_STATE_DISTRIBUTION.md
- docs/SECURITY_SCOPE_FREEZE.md
- docs/PAPER_CODE_ALIGNMENT.md
- src/channel/fso_channel.py
- src/channel/state_distribution.py
- src/modulation/joint_ps_gs.py
- src/cvqkd/mutual_information.py
- src/cvqkd/holevo.py
- src/optimization/trainer.py
- configs/default.yaml
- tests/ and results/current_test_suite.json were inspected read-only

### Provenance

Repository HEAD at audit start: 08cba9e743b249e439bfa8c899e5476e23003e62.
Initial FINAL_MODEL_SPEC SHA-256:
561fecc97cdf9967034ffd6865c1605804b624b98f47a091e47f17e520a2a7b1.
Current edited FINAL_MODEL_SPEC SHA-256:
8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843.
No test, training, publication-scale Monte Carlo, certification, or final-test
access was performed by this audit.

### Limitations

This is documentation/source inspection evidence, not a scientific result,
security certification, or authorization to run the target model.

## EVID-0055 - Causal phase/post-action noise implementation

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; TARGET PARAMETER READINESS BLOCKED

### Claim

The implementation now samples and names the exogenous channel quantity as
(\epsilon_{\mathrm{base}}), passes it to the adaptive transmitter, computes
the canonical scenario-level phase coefficient and
(\epsilon_{\mathrm{total}}=\epsilon_{\mathrm{base}}+c_\phi V_A) after the
transmitter action, and passes the same derived tensor to MI and the existing
lower-endpoint Holevo interface. No (C_{n,\phi}^2) production value was
invented; the default target configuration remains null and target entry
points fail closed.

### Verification

- Command: `.\\.venv\\Scripts\\python.exe -m unittest tests.test_phase_noise tests.test_pipeline_consistency tests.test_channel_state_distribution tests.test_baseline_development_workflow tests.test_baseline_cached_source_moments -v`
- Result: 27 tests passed in 2.015 seconds; a supplemental 8-test PS/GS/
  gradient/controller selection also passed in 0.541 seconds.
- Additional static checks: targeted `py_compile` passed and `git diff --check`
  passed.
- The adaptive-(V_A) regression test exercised the SKR gradient through
  (V_A\rightarrow\epsilon_{\mathrm{total}}); the direct algebra test
  verified (d\epsilon_{\mathrm{total}}/dV_A=c_\phi).

### Scope and limitations

The existing Holevo (Z_-)-only algorithm was not modified. Composite
scintillation/AoA/raw-(T), full-(Z) maximization, training, publication-scale
Monte Carlo, certification, and final-test access were not run or implemented.
This entry is implementation evidence, not target-model numerical or
publication evidence.

## EVID-0056 - Full physically admissible Z-interval Holevo implementation

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; TARGET NUMERICAL REBINDING BLOCKED

### Claim

The active Holevo path now computes `Z_minus`, `Z_plus`, `Z_phys`, and their
closed physical intersection using the already-derived post-action
`epsilon_total`. It fails closed with `SecurityDomainError` and structured
interval diagnostics when the intersection is empty or a candidate covariance
fails physicality. For valid intervals it evaluates the existing standard-form
covariance and entropy functional over a deterministic fixed grid plus bounded
golden-section refinement in every grid cell, retains both boundaries, and
returns the selected `Z_star` and `chi_BE_ub`. The covariance cross block uses
the selected Z directly, with no additional `sqrt(T)` factor.

### Verification

- Command: `.\\.venv\\Scripts\\python.exe -m unittest tests.test_holevo_interval -q`
- Result: 11 tests passed.
- Command: `.\\.venv\\Scripts\\python.exe -m unittest tests.test_holevo_interval tests.test_phase_noise tests.test_pipeline_consistency tests.test_channel_state_distribution tests.test_baseline_development_workflow tests.test_baseline_cached_source_moments -q`
- Result: 38 tests passed in 3.969 seconds.
- Selected gradient and C4 backend command: 11 tests passed in 1.949 seconds.
- Selected cached shared-source downstream command: 2 tests passed.
- Targeted `py_compile`, `git diff --check`, and the current
  `FINAL_MODEL_SPEC.md` SHA-256 check passed; the hash remains
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`.

### Known pre-existing test blockers

- A 12-test legacy C4 backend selection ran 11 tests and encountered one
  pre-existing `NameError` because `test_fast_path_vjp_is_finite_at_repeated_sector_spectrum`
  references an undefined local `result`.
- A 25-test legacy gradient/optimizer selection ran 22 tests and encountered
  three pre-existing `FULL_SUPPORT_FALLBACK_EVALUATION_ONLY` errors. The
  arbitrary-precision fallback remains evaluation-only and was not changed.

### Scope and limitations

The fixed grid/refinement maximum is a deterministic numerical implementation;
it is not a new continuous-domain or numerical-certification theorem. Existing
MI/Gram evidence remains bound to the prior scalar-epsilon/lower-endpoint path
and must be rebound before target security/SKR claims. No C_n_phi2 value was
invented, and no training, certification, publication-scale Monte Carlo,
final-test access, or held-out evaluation was performed.

## EVID-0057 - Cn_phi2 scientific and configuration freeze audit

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; AUTHOR FREEZE BLOCKED

### Claim

`channel.cn_phi2_m_minus_two_thirds` is a scenario-level effective phase
turbulence input in `m^(-2/3)`. The repository provides no validated mapping
from the altitude-dependent `C_n^2(h)` scenario to this effective scalar, so
the phase and scintillation quantities remain distinct derived representations
of one physical source. The
production value remains `null`; no author-approved or literature-derived
phase value was found. `c_phi` is derived from the canonical `Cn_phi2`, SI
wavelength, and `LinkGeometry` link distance rather than configured independently.

### Candidate audit

The only `Cn_phi2` numeric values found were explicit test fixtures: `0`,
`1e-16`, and `2e-16 m^(-2/3)`. They are classified `TEST_ONLY` and are not
publication candidates. The active `cn2_m_minus_two_thirds=1e-16` value is a
separate legacy compatibility input and was not promoted to `Cn_phi2`.

### Verification

- Command: `.\\venv\\Scripts\\python.exe -m unittest tests.test_phase_parameter_freeze tests.test_phase_noise tests.test_pipeline_consistency tests.test_holevo_interval tests.test_baseline_development_workflow tests.test_baseline_cached_source_moments -v`
- Result: 42 focused tests passed in 7.517 seconds.
- Command: targeted `py_compile` over all changed Python entry points/modules/tests.
- Result: `CURRENTLY_VERIFIED_PASS`.
- `git diff --check` and the current `FINAL_MODEL_SPEC.md` SHA-256 check were
  run after the audit; the frozen specification remained unchanged.

### Scope and limitations

The freeze template proposes no weak/nominal/strong numeric scenarios because
the repository contains no defensible approved values. Provenance is recorded
alongside existing scalar coefficients and existing resolved-config hashing is
retained. No training, target/publication Monte Carlo, certification,
final-test, held-out evaluation, or numerical approval was performed.

## EVID-0058 - PRE-Numerical composite-channel alignment

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; PRODUCTION MAPPINGS BLOCKED

### Claim

The active channel architecture now composes deterministic Beer--Lambert
atmospheric loss, normalized lognormal scintillation, generalized Rician
pointing, and a hard AoA gate as
T_raw = eta_atm H_sc H_p B_AoA. Active physical admission rejects raw values
above one rather than clipping or flooring them, retains an outage zero, and
records p_out, p_in, p_above_one, raw/physical means, delta_T, and provenance.
The active sampler does not call the legacy constant-C_n^2 beam-wander
variance; sigma_z is excluded from pointing and yaw from AoA variance.

### Scientific blockers

No supported Hufnagel--Valley/profile parameter set, aperture-averaging
mapping from sigma_R0^2 to v_sc, turbulence-induced AoA mapping, or validated
profile-to-effective-C_n,phi^2 mapping was found. Production configuration
therefore remains unresolved/null and fails closed.

### Verification

- tests.test_composite_channel, tests.test_channel_provenance, and
  tests.test_holevo_resolution: CURRENTLY_VERIFIED_PASS.
- Existing channel/state/diagnostic, phase, pipeline, and full-Z focused
  suites: CURRENTLY_VERIFIED_PASS.
- Scoped command covering those modules plus the existing MI, SKR,
  invalid-input, and cached-baseline invariants: CURRENTLY_VERIFIED_PASS;
  90 tests passed in 2.744 seconds.
- Targeted py_compile over changed Python files: CURRENTLY_VERIFIED_PASS.
- git diff --check and frozen FINAL_MODEL_SPEC SHA-256 check:
  CURRENTLY_VERIFIED_PASS; SHA-256 remains
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`.
- The broader legacy gradient/optimizer selection remains separately
  `FAILED` with seven `FULL_SUPPORT_FALLBACK_EVALUATION_ONLY` errors; the
  evaluation-only full-support guard was not weakened.
- Worker-backed pointwise/full-support certification tests: `NOT_RUN` to
  completion under the lifecycle restriction.
- Training, publication-scale Monte Carlo, certification, held-out evaluation,
  and final-test access: NOT_RUN by policy.

### Scope

The 17/33/65/129 full-Z cases are numerical-resolution diagnostics only.
Existing numerical artifacts remain bound to their prior provenance and do not
certify this composite target.

## EVID-0059 - Outage-aware active-state SKR plumbing

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; EXPLORATORY PIPELINE FIX

### Claim

Mixed batches now keep AoA-outage states at exact \(T=0\), skip the policy and
the \(\log_{10}(T)\) feature for those rows, assign outage raw SKR exactly zero,
and preserve gradients through active rows. The composite diagnostics now expose
the signed mean_difference_T alongside the manuscript-relative delta_T.

### Verification

- python -m unittest tests.test_pipeline_consistency tests.test_composite_channel -v
  — 20 tests passed.
- Targeted py_compile for changed source/tests — pass.
- git diff --check — pass.

### Scope

The all-outage training batch fails closed because it has no active gradient
source. No security formula, phase ordering, PS/GS/VA architecture, or lifecycle
gate changed.

## EVID-0060 - Four exploratory composite-channel cases

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; EXPLORATORY_ONLY; NOT_PUBLICATION_APPROVED

### Claim

Cases A--D were sampled with \(N=1000\) each using explicit development
settings. Case A was deterministic atmospheric attenuation; B used
v_sc_override=0.25; C added Rician pointing with
sigma_hap_ang_rad=5e-6; D added an external-validated zero-turbulence AoA
gate with theoretical outage 0.25. Phase was explicitly zero and is not a
publication-approved parameter.

The channel behaved as expected: A had deterministic positive \(T\); B
broaded \(T\) with active mean \(H_{\rm sc}\approx1.029\); C reduced mean
pointing collection; D produced 268/1000 exact outage states versus theoretical
0.25. MI preflight values were finite. The paired manuscript delta_T is zero
for these retained raw/physical pairs; the prior nonzero discrepancy is retained
as proposal_delta_T because proposal and admitted populations differ.

### Evidence

- Artifact: results/exploratory_cases_20260910.json
- Pre-supersession artifact SHA-256:
  355ac90e98cd1c2e723a64e2d7fe8af68b360e5a09a64422bffd1870cc0be212
- Direct one-off Python runner from the project root; no training or
  publication entry point was invoked.

### Security limitation

Full-Z Holevo/K was not completed. The complex128 fast gate failed on the fixed
256-QAM fixture with minimum sector eigenvalue approximately
\(-1.57\times10^{-16}\); the arbitrary-precision fallback is evaluation-only
and was not run for this exploratory batch. Therefore all chi_BE, active-K,
and outage-weighted-K fields are intentionally null, not zero or inferred.

## EVID-0061 - Gram/full-support root-cause audit

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; NUMERICAL EVALUATION BLOCKED

### Claim

The exact exploratory uniform 256-QAM ensemble has 256 strictly positive
probabilities, 256 unique coherent amplitudes, minimum pairwise distance
0.1084652289, maximum amplitude 1.15044748, mean \(|alpha|^2=0.5\), and
\(V_A=1\). The complex128 full Gram and all C4 sectors are Hermitian to the
reported float64 residual, but are severely ill-conditioned: singular minima
are approximately \(10^{-20}\), with condition numbers \(10^{17}\)–\(10^{19}\).

Arbitrary-precision sector eigensolves on the same binary64 ensemble gave
minimum residuals of approximately \(10^{-52}\), \(10^{-103}\), \(10^{-203}\),
\(10^{-403}\), and \(10^{-604}\) at 50, 100, 200, 400, and 600 decimal digits.
The 600-digit resolution count was 254/256. This establishes floating-point
roundoff plus extreme numerical ill-conditioning as the root cause; no
duplicate constellation, zero probability, or sector-indexing bug was found.

### Verification

- Float64 sector/full-Gram diagnostic: 256 positive probabilities and unique
  states; Hermiticity residual 0.0 at reported precision.
- Existing fast gate reproduced a negative eigenvalue at approximately
  \(-1.573e-16\) and infinite condition number.
- Existing AP worker was run only on the one exact state at 400 and 600 digits
  before the bounded diagnostic was stopped; no \(C,w,\chi_{BE}\), or K result
  was promoted from that run.
- No Gram/Holevo production code or numerical gate was changed.

### Limitations

The mathematical full-support conclusion follows from the distinct coherent
states and positive probabilities, but the tiny eigenvalue scale was not fully
resolved to 256/256 within the bounded exploratory budget. This is not
numerical certification and does not authorize training or target SKR claims.

## EVID-0062 - One bounded AP-backed Case A full-Z security evaluation

Date: 2026-09-10

Status: SUPERSEDED_WRONG_AP_W

### Claim

The exact Case A uniform 256-QAM ensemble completed one bounded
arbitrary-precision-backed source-moment evaluation at 800 decimal digits.
Full support resolved at 256/256 with minimum positive eigenvalue approximately
\(3.973e-618\). The resulting \(C,w\) were transferred to the existing float64
covariance/full-Z evaluator without changing its equations or gate.

The physical interval was valid:

\[
[Z_L,Z_U]=[0.2910038617,\;0.2938938663],
\]

and the full-Z maximum occurred at the lower boundary:

\[
Z_\star=0.2910038617,\qquad
\chi_{BE}^{ub}=0.01562624349,
\qquad
K=0.00432058203.
\]

### Evidence

- Artifact: results/exploratory_case_A_full_security_20260910.json
- Pre-supersession artifact SHA-256:
  4e12de13919931a0f54ec9dbc895be5249f1194c408bfe3c322239089031dfad
- AP worker runtime: 290.929 seconds for the one exact state.
- MI used 64 samples per symbol; \(I_{AB}=0.02099665844\).

### Limitations

This entry is retained as historical evidence only. Its AP worker used the
wrong (w) definition and all downstream interval/Holevo/K values are stale.
The corrected Case A result is recorded in EVID-0066.

## EVID-0063 - Exploratory B-D full-Z security subset

Date: 2026-09-10

Status: SUPERSEDED_WRONG_AP_W

### Claim

After exact ensemble identity and C/w stability were established, Cases B-D were
evaluated on deterministic active security subsets of 16 states using the
verified 900-digit Case A source moments. No AP calculation was repeated per
state; no training path was enabled.

Results:

| Case | Mean MI | Mean chi_BE | Mean K active | Mean K all | p_out | Domain failures |
|---|---:|---:|---:|---:|---:|---:|
| B | 0.0291497460 | 0.0204856716 | 0.0072065872 | 0.0072065872 | 0 | 0 |
| C | 0.0267353449 | 0.0188097272 | 0.0065888504 | 0.0065888504 | 0 | 0 |
| D | 0.0236421496 | 0.0167342180 | 0.0057258242 | 0.0041913033 | 0.268 | 0 |

Case D satisfies the sampled outage identity:
\(0.732\times0.0057258242=0.0041913033\).
All 16/16 optima in B-D were at the lower interval boundary; no upper-boundary,
interior, or security-domain failures occurred.

### Evidence

- Artifact: results/exploratory_cases_BD_full_security_20260910.json
- Artifact SHA-256:
  e493bbdeda8ce8913862b8336a859dc2458a16dd444f392882d9b2389e39cc74
- Exact ensemble hash reused for all cases:
  c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3

### Limitations

The security subset is 16 active states per case, not a full-channel estimate.
In addition, the reused AP (w) was superseded by the corrected worker. These
values are historical only and are not current evidence or certification.

## EVID-0064 - Differentiable complex128 source-moment investigation

Date: 2026-09-10

Status: CURRENTLY_VERIFIED_PASS; DIFFERENTIABLE_PATH_BLOCKED

### Claim

The complex128 instability occurs at the C4 eigendecomposition/gate, before
matrix square-root, inverse-square-root, C, or w evaluation. Sector matrices
are finite and Hermitian with zero reported Hermiticity residual, but their
smallest float64 eigenvalues are roundoff-scale negative and their singular
condition numbers are approximately \(10^{17}\)–\(10^{20}\). Both existing
Hermitian square-root functions fail closed on the exact Case A sectors because
they require positive-definite input.

The same fast-gate failure persists for fixed \(V_A=0.5,1,2,4\), a mildly
nonuniform strictly-positive PS fixture, and a perturbed valid GS fixture.
No exact differentiable complex128 C/w formulation was found or implemented.

### Verification

- Exact Case A stage diagnostic: sector construction finite, Hermitian,
  eigensolver finite; sqrt/inverse-sqrt fail at the positive-definite guard.
- Existing gradient selection: four
  FULL_SUPPORT_FALLBACK_EVALUATION_ONLY errors; no AP gradient claim.
- No production Gram/Holevo/security code changed.

### Classification

FLOATING_POINT_ROUNDOFF plus NUMERICAL_ILL_CONDITIONING. This is not classified
as constellation collapse, probability support loss, or implementation indexing
bug. Differentiable training remains blocked.

## EVID-0065 - AP custom-backward feasibility audit

Date: 2026-09-10

Status: SUPERSEDED_BY_EVID-0066; PENDING_CORRECTED_AP_DIRECTIONAL_VALIDATION

### Claim

The requested square-root/inverse-square-root implicit adjoint was derived and
implemented as an isolated experimental AP VJP in
`src/cvqkd/ap_custom_backward.py`. On a small positive C4 fixture, the
combined (aC+bw) reverse VJP agrees with an 80-digit central difference to
the recorded test tolerance. The exact Case A ensemble was reconstructed with
row hash
`c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3`.

At 800 decimal digits the experimental AP run resolved all 256 modes and
matched the stored (C) value, but its current-formula (w) was
`0.018327610474963502...`, whereas the stored AP worker/reference value is
`0.036100542613870033...`. The discrepancy is 0.017772932138906531... (about
49.23% of the stored reference), so the requested Case A directional VJP
validation was stopped before it could produce a valid claim.

### Evidence

- Artifact: `results/ap_custom_backward_case_A_20260910.json`
- Artifact SHA-256:
  `dc11c998f755d328906558b949444e4bf45a088657938f7b4b1c1a13daaf58d4`
- Experimental derivation/plan:
  `docs/superpowers/plans/2026-09-10-ap-custom-backward.md`
- Focused AP custom tests: `tests/test_ap_custom_backward.py`, 2/2 passed.
- Case A AP custom runtime: 1364.634083500001 seconds at 800 decimal digits.
- Existing AP forward reference runtime: 290.9291875362396 seconds; the
  additional reverse work is estimated at 1073.7048959637614 seconds. Linear
  total-cost estimates are 10917.072668 seconds for batch 8 and
  43668.290672 seconds for batch 32; neither batch was run.
- Resolved minimum positive eigenvalue:
  `3.9730108272405810054e-618`.

### Root cause and limitations

At the time of this audit, `scripts/full_support_c4_worker.py` formed
`aa=sr*x2.T`; the current C4 implementation required
(G_s D G_{s-1}^{-1}=x2.T). EVID-0066 corrected the worker and rebound the
bounded Case A result. The custom-backward directional suite remains pending
against the corrected AP oracle.

No Case A AP central-difference directional validation, torch PS/GS/\(V_A\)
chain, full-Z backward, optimizer step, training, certification, final-test,
or publication-scale evaluation was run.

## EVID-0066 - Corrected AP worker and Case A full-Z rebind

Date: 2026-09-11

Status: CURRENTLY_VERIFIED_PASS; CORRECTED_AP_FORWARD_VALIDATED; EXPLORATORY_ONLY

### Claim

The AP worker now matches the frozen production C4 (A_s=G_sDG_{s-1}^{-1})
definition: `aa=x2.T`. The prior `aa=sr*x2.T` expression multiplied the
production block by an extra (S_s) and produced the wrong (w).

Three explicit 20-digit fixture checks passed for uniform, mildly nonuniform
positive PMF, and perturbed real geometry. The exact Case A ensemble hash is
`c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3`.

Corrected AP forward results:

| Digits | Modes | lambda_min | C | w | Runtime (s) |
|---:|---:|---:|---:|---:|---:|
| 800 | 256/256 | 3.973010827240581e-618 | 0.85985110654649868138 | 0.01832761047496350205 | 367.3323453 |
| 900 | 256/256 | 3.973010827240581e-618 | 0.85985110654649868138 | 0.01832761047496350205 | 416.6573139 |

The displayed 50-digit C and w values agree between 800 and 900 digits; the
reported difference is below (10^{-49}).

Using corrected (C,w), the bounded Case A full-Z result is:

\[
[Z_L,Z_U]=[0.2914192733053753,;0.2934784546975139],
\]

with interval width `0.002059181392138565`,
(Z_\star=0.2914192733053753),
(chi_{BE}^{ub}=0.01518919002933572), and raw
(K=0.004757635492383283). The maximizing branch was evaluated by the full
interval solver and occurred at the lower boundary for this state.

### Evidence

- `results/ap_worker_corrected_case_A_20260911.json`, SHA-256
  `f81dfd9c713a796b3314268a1e1897ec35ff63e390810df015d4cdd943f69d44`
- `results/exploratory_case_A_full_security_corrected_20260911.json`, SHA-256
  `a3b7aaa23635ac5e01e08f3486d4131fe9d17580c51b32ef9b498324fa5723fa`
- Worker SHA-256:
  `2cd1feeeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`
- Corrected Case A full-security artifact records old-vs-corrected values and
  marks the old result `SUPERSEDED_WRONG_AP_W`.
- Superseded artifacts: `exploratory_case_A_full_security_20260910.json`,
  `exploratory_cases_BD_full_security_20260910.json`,
  `baseline_cached_uniform.json`, `baseline_cached_binomial.json`,
  `baseline_cached_mb.json`, `baseline_cached_source_moments_smoke.json`,
  and `full_support_c4_gram_evaluation_validation_v1.json`.

### Limitations

Cases B-D were not recomputed. The corrected Case A result remains bounded,
exploratory, and evaluation-only. Custom backward directional validation is
pending against this corrected AP oracle.

## EVID-0067 - Corrected B-D bounded full-Z security rebind

Date: 2026-09-11

Status: CURRENTLY_VERIFIED_PASS; CORRECTED_A_TO_D_EXPLORATORY_SECURITY_COMPLETED; EXPLORATORY_ONLY

### Claim

Cases B, C, and D were recomputed through the existing physical channel,
statewise MI, corrected source moments, full physical-Z interval Holevo
maximization, and signed raw SKR path. The run used the exact uniform
256-state ensemble row hash
`c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3`,
corrected
`C=0.85985110654649868138037962728289179096834048571987`, and corrected
`w=0.018327610474963502048823295065766568532781601388489`.

The bounded security subset contains 16 evenly spaced active rows per case.
The prior ignored B-D artifact and its exact indices were unavailable in this
checkout, so the runner records the deterministic reconstruction rule and new
index/state-pair hashes rather than claiming historical-index reuse.

| Case | mean T | std T | p_out | mean I_AB | mean chi_BE | mean K_active | mean K_all | positive-K fraction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B | 0.029744159058456707 | 0.016634846625299900 | 0 | 0.021431275288813056 | 0.021120154675722480 | -0.000760443151350077 | -0.000760443151350077 | 0.375 |
| C | 0.026411389634989624 | 0.015289139587414003 | 0 | 0.020185924876130967 | 0.019927263946943247 | -0.000750635314618829 | -0.000750635314618829 | 0.375 |
| D | 0.018873208422052853 | 0.016631411472660677 | 0.268 | 0.018074194289578682 | 0.019002584302762596 | -0.001832099727662848 | -0.001341097000649205 | 0.375 |

Case D has active fraction `0.732`, outage fraction `0.268`, and exactly
`268/1000` outage samples. Outage rows were excluded from MI/Holevo and
assigned exact raw `K=0`; the recorded mean-all identity discrepancy is
`0.0`.

For every evaluated case, all 16 full-Z optima were at the lower boundary;
there were zero upper-boundary or interior optima and zero security-domain
failures. Minimum interval widths were B `0.003086232377970677`, C
`0.0029270446367630765`, and D `0.0037002532899432783`; mean widths were B
`0.008015264181052232`, C `0.007714133290954911`, and D
`0.008364188796830796`. The minimum symplectic physicality diagnostics were
B `1.0003897834020814`, C `1.0003379486510962`, and D
`1.000706473068511`.

Negative statewise raw K values were retained; no positive clipping was used.
The corrected-vs-old-w comparisons are stored in the artifact. The corrected
mean chi_BE changes are +`0.000634483075722480`, +`0.001117536746943247`, and
+`0.002268366302762596` for B, C, and D respectively. Corrected mean K_active
changes are -`0.007967030351350077`, -`0.007339485714618829`, and
-`0.007557923927662849` respectively.

### Evidence and provenance

- New artifact: `results/exploratory_cases_BD_full_security_corrected_20260911.json`
- Artifact SHA-256:
  `c7c88940e5219a191277f358318eb756dcdeea61d6a6e546d0286af42a3c2ba0`.
- Producer: `scripts/recompute_corrected_bd_security.py`, SHA-256
  `7ed8327a7389b2ec3f1babba3ef5e4f682f95ca538d4bf4918eb4c79b2a6904c`.
- Corrected worker SHA-256:
  `2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`.
- Corrected AP artifact SHA-256:
  `f81dfd9c713a796b3314268a1e1897ec35ff63e390810df015d4cdd943f69d44`.
- Corrected Case A artifact SHA-256:
  `a3b7aaa23635ac5e01e08f3486d4131fe9d17580c51b32ef9b498324fa5723fa`.
- Superseded old B-D artifact SHA-256:
  `e493bbdeda8ce8913862b8336a859dc2458a16dd444f392882d9b2389e39cc74`.

The run used `N_channel=1000`, channel seed `20260910`, derived epsilon seed
`4542851964011138592`, AWGN seed `20260911`, 64 noise samples per symbol,
`V_A=1`, beta `0.95`, phase coefficient `0`, and explicit `v_sc=0.25`.
Producer runtimes were B `2.45327990000078 s`, C `2.1217880999902263 s`, and
D `2.2559983000101056 s`, for total `6.839092400012305 s`.
No AP eigendecomposition, training, optimizer step, final-test access, or
publication-scale evaluation was performed. The current FINAL_MODEL_SPEC
hash remains `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`.

### Verification and limitations

- Focused numerical/regression command: 44/44 tests passed.
- `tests.test_ap_worker_equivalence`: `BLOCKED_BY_ENVIRONMENT`; 1 test passed,
  1 slow test was skipped, and 3 tests errored because ignored historical or
  corrected-A JSON fixtures are absent from this checkout.
- Targeted `py_compile` passed.
- The result is a bounded exploratory rebind, not a publication, certification,
  target-model, or adaptive-training result. Corrected AP custom-backward
  directional validation remains pending.

## EVID-0068 - Corrected AP custom-backward cheap validation and bounded PS failure

Date: 2026-09-11

Status: CURRENTLY_VERIFIED_CHEAP_PASS; TARGET_DIRECTIONAL_VALIDATION_FAILED; EXPLORATORY_ONLY

### Claim

The isolated `source_moments_vjp` forward path matches an independent corrected
arbitrary-precision C4 oracle on four well-conditioned four-state fixtures.
Separate C and w directional components, the combined
`J=1.7*C-0.8*w` VJP, and real- and imaginary-alpha convention checks all pass
at 80 digits. The cheap h sweep uses
`1e-3, 3e-4, 1e-4, 3e-5, 1e-5` and reaches a central-difference plateau.

| Fixture | custom/AP C abs. error | custom/AP w abs. error | combined VJP relative error | Status |
|---|---:|---:|---:|---|
| uniform | 1.5431942360347756e-15 | 3.2995049782161180e-17 | 8.40796455182627e-12 | PASS |
| nonuniform positive | 1.3525230168992008e-15 | 5.4567820514094683e-17 | 3.65192560699911e-12 | PASS |
| perturbed real | 1.5657513429009646e-15 | 1.2421912587767274e-17 | 6.73185627518239e-12 | PASS |
| perturbed imaginary | 1.2576776804968873e-15 | 2.3831893654227314e-17 | 1.11326675514486e-11 | PASS |

The exact Case A mapping constructors also pass preflight structure checks
for PS, GS-real, GS-imag, and V_A: positive probabilities, probability sum
`1.0`, 256 unique states, zero-sum probability tangents to floating-point
roundoff, and nonzero geometry/variance tangents.

A single bounded 800-digit PS target attempt then failed the custom reverse
comparison. Corrected AP plus and minus endpoints both resolved `256/256`
with minimum eigenvalues `3.9787561820e-618` and `3.9672737490e-618`.
The corrected AP reference at `h=1e-4` was:

| AP dC | AP dw | AP dJ (`1.7*dC-0.8*dw`) |
|---:|---:|---:|
| 0.0005009242276532432925 | -0.0011532623528549834635 | 0.0017741810692945003680 |

The custom combined result was `3.3995565604790261e+102`, with relative
error `1.9161271751314836e+105`; this is a material failure, not a tolerance
reinterpretation. The custom VJP took `25653.3898618 s`; the two AP endpoints
took `392.6064219 s` and `297.1369369 s`, total target-attempt time
`26348.3480433 s`. GS-real, GS-imag, V_A component tables and full-Z backward
were not started after this fail-closed stop.

The conditioning probe independently shows reverse error increasing as the
smallest Gram eigenvalue approaches the full-support scale, while the forward
remains resolved. This supports a numerical reverse-stability blocker, but
does not validate the 256-state custom gradient.

### Evidence and provenance

- Cheap artifact: `results/ap_custom_backward_corrected_directional_validation_20260911.json`
- Cheap artifact SHA-256:
  `60d6da12dc23bb8d4d086fef6ab3a349201c33745d0a930ba37be8b76203bc14`
- Bounded target-attempt artifact:
  `results/ap_custom_backward_ps_target_attempt_20260911.json`
- Target-attempt artifact SHA-256:
  `3c8b87793b76abc82e0ecc89a5e33fb9c513dec749cdbbd2e4e2f5b4f3856d2a`
- Producer SHA-256:
  `6fa71c0d1d055627a4fa93af79e12617d166712bd0ed14534319d394190e8db9`
- Target-attempt runner SHA-256:
  `3f24854ccf9906a42bde8132f8e6d175ca7a49c928c2caf32027c5914a767244`
- Custom-backward SHA-256:
  `f9b15ae2134fa8aa5137bd9ff298baac98a2a35148431636c644c25c28ae2b92`
- Corrected worker SHA-256:
  `2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`
- Corrected AP source-moment artifact SHA-256:
  `f81dfd9c713a796b3314268a1e1897ec35ff63e390810df015d4cdd943f69d44`
- Exact ensemble SHA-256:
  `c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3`
- Current FINAL_MODEL_SPEC SHA-256:
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`

The prior custom-backward artifact SHA-256
`dc11c998f755d328906558b949444e4bf45a088657938f7b4b1c1a13daaf58d4`
is `SUPERSEDED_WRONG_AP_W`; it is not used as a forward or gradient oracle.
No training, optimizer step, final-test access, channel change, security
equation change, clipping, jitter, support truncation, or full-Z backward was
performed.

### Verification

- `python scripts/validate_corrected_ap_custom_backward.py --phase cheap`:
  `CHEAP_FIXTURE_VALIDATION_PASS`.
- Focused custom/spectral/gradient/protocol suite (including the cheap
  corrected-backward regression): `20/20` passed; the
  parser-negative `--seed` usage line is expected.
- `tests.test_ap_worker_equivalence`: `1` passed, `1` skipped, `3` errored
  because ignored historical/corrected-A artifacts are absent locally;
  classification `BLOCKED_BY_ENVIRONMENT`.
- `py_compile`, JSON parsing/hash checks, and `git diff --check` passed.

### Consequences

Classify the isolated prototype as `AP_CUSTOM_BACKWARD_NOT_VALIDATED`.
Adaptive training remains `NOT_READY_FOR_ADAPTIVE_TRAINING`; the next task is
one root-cause investigation of full-support AP reverse stability/precision.

## EVID-0069 - Full-support differentiable source-moment research audit

Date: 2026-09-11

Status: CURRENTLY_VERIFIED_RESEARCH_ONLY; NO_LIFECYCLE_CHANGE

### Claim

The bounded research audit confirms that the frozen C4 C/w equations are
consistent with the analytical finite-constellation DM-CV-QKD source objects,
and that the proposed forward tangent is the correct diagnostic boundary.
The target custom VJP remains invalid and impractical: corrected AP gives
\(dJ=0.0017741810692945003680\), while the custom reverse gives
\(3.3995565604790261\times10^{102}\) after approximately 7.1 hours.

The target \(\lambda_{\min}\approx3.9730108272405810054\times10^{-618}\)
implies inverse-square-root and Frechet-derivative scales beyond binary64 and
supports a numerical-cancellation hypothesis. This does not, by itself,
exclude a reverse implementation bug.

The primary recommended research path is an exact C4 operator/tangent
reformulation using the solve constraints
\(B_sS_{s-1}=S_sD\) and
\(A_sG_{s-1}=G_sD\), followed by a compiled multiprecision backend only
after the forward tangent and local adjoint identities pass. No security
surrogate, spectral repair, or training was introduced.

### Evidence and provenance

- Research artifact:
  docs/FULL_SUPPORT_DIFFERENTIABLE_SOURCE_MOMENTS_RESEARCH.md
- Research artifact SHA-256:
  6624e6451c1cec060853d2101e5f3dd247d9ec2c73ae416414d59ed1e29d5ad6
- Bounded workflow plan:
  docs/superpowers/plans/2026-09-11-full-support-differentiable-source-moments-research.md
- The report cites Denys et al. for \(\tau\), \(a_\tau\), \(w\), and QAM
  context; Higham and related matrix-function references for Frechet and
  Sylvester theory; and Arb/FLINT/MPFR references for backend limitations.
- Existing numerical values and hashes are inherited from EVID-0068; no
  target AP job was rerun for this report.

### Verification

- Equation audit covers forward tangents for \(H_d,G_s,S_s,R_s,J_s,A_s,B_s,
  Q_s,T_s,C,w\).
- Reverse audit covers product, inverse, Hermitian projection, ordinary
  transpose, Hermitian transpose, Sylvester, and raw-sector adjoints.
- The report records exact-vs-approximate security error propagation and
  full-Z branch nonsmoothness.
- git diff --check passed after the artifact was created.

### Consequences

Keep the classification
AP_CUSTOM_BACKWARD_NOT_VALIDATED and lifecycle
NOT_READY_FOR_ADAPTIVE_TRAINING. The next permitted numerical task is the
isolated exact forward tangent and three-way PS diagnostic at an adaptive
precision ladder. Do not begin adaptive training, full-Z backward, or
publication-scale evaluation.

## EVID-0070 - Exact C4 constrained-solve forward tangent

Date: 2026-09-11

Status: CURRENTLY_VERIFIED_PASS; DIAGNOSTIC_ONLY

### Claim

An isolated arbitrary-precision C4 forward tangent for the exact full-support
source moments is implemented and validated for the prior Case-A PS direction.
The implementation returns C, w, dC, and dw and differentiates the full
support construction through dH, dG, the square-root Sylvester equation, the
constrained B/A solves, Q/T/u/E, and the C/w product rules. It does not import
or call the old custom reverse and is not connected to autograd or training.

The constrained equations are

    B_s S_(s-1) = S_s D,
    A_s G_(s-1) = G_s D,

with tangents

    dB_s S_(s-1) = dS_s D + S_s dD - B_s dS_(s-1),
    dA_s G_(s-1) = dG_s D + G_s dD - A_s dG_(s-1),

and S_s dS_s + dS_s S_s = dG_s. No clipping, jitter, epsilon identity,
pseudoinverse, rank reduction, or support truncation was used.

### Machine-readable artifact and provenance

- Artifact:
  `results/c4_constrained_forward_tangent_20260911.json`
- Artifact SHA-256:
  `023fb41db59a079314f639ff47513890445c7a7b885c17273a5f3df52b71ddcb`
- Diagnostic module:
  `src/cvqkd/c4_constrained_tangent.py`
- Module SHA-256:
  `a42141951a0afec655398868c35f08cad0a6a69cf204f451d6495ebf144c6258`
- Runner:
  `scripts/validate_c4_constrained_tangent.py`
- Runner SHA-256:
  `de7f5e9c6ec9060c5135092aba89864b46bcd019884f10c34514af86405b6c70`
- Focused tests:
  `tests/test_c4_constrained_tangent.py`
- Focused-test SHA-256:
  `6763a7c82c74929a4e4ba3b06df4376fbf027abc417d3dc69a2a4fe711f59c09`
- Prior corrected PS target artifact SHA-256:
  `3c8b87793b76abc82e0ecc89a5e33fb9c513dec749cdbbd2e4e2f5b4f3856d2a`
- Corrected worker SHA-256:
  `2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`
- Exact ensemble SHA-256:
  `c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3`
- Recovered prior Case-A PS direction SHA-256:
  `e274073c5038308b521bd1a348c932a4a249cd5fc59a006b7611911e2be6dd87`

### Cheap fixtures

Uniform, nonuniform-positive, perturbed-real, and perturbed-imaginary
four-prototype fixtures all passed. Direct explicit R/J products and the
constrained products agree below 1e-40 relative; solve and Sylvester residuals
are below 1e-45 relative. At h=1e-5, the largest central-difference relative
errors were 6.53e-12 for dC, 6.73e-11 for dw, and 8.95e-12 for combined
dJ. The corrected AP forward C/w values also agree below 2e-50 relative.

### Recovered target direction and precision ladder

The deterministic direction reproduces the prior failed-PS artifact: 64
positive prototype probabilities, sum 1.0, 256 unique states, directional
z-norm 0.15669108927249908, and the direction hash above. The bounded target
ladder recorded the following:

| AP digits | resolved modes | minimum eigenvalue | runtime (s) | result |
|---:|---:|---:|---:|---|
| 200 | 184/256 | -9.3548858387e-203 | 38.5077 | fail closed |
| 400 | 227/256 | -8.0583390027e-403 | 64.8990 | fail closed |
| 600 | 254/256 | -9.1586922129e-604 | 113.5961 | fail closed |
| 800 | 256/256 | 3.9730108272e-618 | 1181.1304 | resolved |

At 800 digits, the constrained tangent produced

    C   = 0.85985110654649868138037962728289179096834048571987
    w   = 0.018327610474963502048823295065766568532781601388489
    dC  = 0.00050092422832962377222627091862944921206718683231693
    dw  = -0.0011532623534953207533476618573511008283277382475422
    dJ  = 0.0017741810709566170444324223035415062817078761571016

Relative to the prior corrected AP central difference at h=1e-4, the errors
are 2.70e-51 for C, 1.88e-51 for w, 1.35e-9 for dC, 5.55e-10 for dw, and
9.37e-10 for dJ. All are below the 1e-8 directional target. The largest
800-digit constrained solve/Sylvester relative residual was below 8e-735;
the B/dB residuals were below 9e-800.

### Conditioning and runtime boundary

The target constrained path's largest materialized A and dA magnitudes were
approximately 9.83e68 and 7.13e68. On the uniform cheap fixture, the old
explicit path materialized R, J, dR, and dJ at approximately 2.27e2,
5.45e4, 4.58e2, and 2.10e5 respectively. The target explicit-intermediate
comparison was attempted but terminated after an approximately 16-minute
runtime window without a completed row. The target constrained-only row took
1181.1304 s, far above the proposed one-minute practicality gate.

### Verification and consequences

- `tests.test_c4_constrained_tangent` and the existing corrected AP regression:
  5/5 passed.
- `py_compile` for module, runner, and tests passed.
- `git diff --check` passed.
- No reverse VJP, GS-real, GS-imaginary, V_A, full-Z backward, optimizer step,
  training, final-test access, publication-scale evaluation, or security-model
  change occurred.

Classify the bounded forward tangent as
`CONSTRAINED_TANGENT_VALIDATED`. This is a local Case-A PS source-moment
diagnostic, not a claim that an adaptive-training gradient is practical or
that the old reverse is repaired. Adaptive readiness remains
`NOT_READY_FOR_ADAPTIVE_TRAINING`. The next permitted derivative task is to
validate the remaining source directions and then separately design a
practical exact reverse boundary; do not start training or full-Z backward.

## EVID-0071 - Bounded full-support forward tangent for remaining source directions

Date: 2026-09-11

Status: CURRENTLY_VERIFIED_PASS; DIAGNOSTIC_ONLY

### Claim

The same isolated arbitrary-precision C4 constrained-solve forward tangent
passed bounded target validation for GS-real, GS-imaginary, and \(V_A\), in
that order, using the existing physical transmitter mapping and the corrected
AP worker for central finite differences. Together with EVID-0070, all four
source directions (PS, GS-real, GS-imaginary, and \(V_A\)) have a validated
forward tangent at the 800-digit target. This does not validate the old
reverse, establish a production gradient, authorize adaptive training, or
change the security model.

No manual 256-alpha perturbation was used. The GS-real path perturbs
`coordinates[0,0]` in the existing 64-prototype representation; GS-imag
perturbs `coordinates[0,1]` through an independent mapping call. Both retain
unit-RMS gauge removal and V_A=1. The V_A path fixes the uniform PMF
and relative constellation and uses (V_A=1+	heta). All target endpoints
use the existing physical normalization

    E_z=sum q|z|^2; s=sqrt(V_A/(2 E_z)); alpha=s*i^r*z,

with phase disabled (`c_phi=0`). The AP finite difference evaluates the
production map at (	heta=-h,+h), rather than linearly perturbing 256
amplitudes.

### Machine-readable artifact and provenance

- Artifact:
  `results/c4_remaining_forward_tangents_20260911.json`
- Artifact SHA-256:
  `471e04862ef5cfaaa3ee65c01d229285ce43f93cb4c08ca8bfc4a198a4414566`
- Runner:
  `scripts/validate_remaining_c4_forward_tangents.py`
- Runner SHA-256:
  `a829e608a73d91a08222753f7660a8303186f9d6b618c26d640331b19641534a`
- Tangent module SHA-256:
  `a42141951a0afec655398868c35f08cad0a6a69cf204f451d6495ebf144c6258`
- Focused tests SHA-256:
  `a6b8024aece7257b803c20fdc8ba48cd046d13b012b80f09888ae8c375d08c78`
- Existing production-map source SHA-256:
  `6fa71c0d1d055627a4fa93af79e12617d166712bd0ed14534319d394190e8db9`
- Corrected worker SHA-256:
  `2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`
- Exact ensemble SHA-256:
  `c0e576b1ad55ddd6b5167b3011a5ace9104e2b8d81821b8c0d43b0844a581ab3`
- FINAL_MODEL_SPEC SHA-256:
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`
- Prior PS tangent artifact SHA-256:
  `023fb41db59a079314f639ff47513890445c7a7b885c17273a5f3df52b71ddcb`

### Cheap directional preflight

All 12 combinations of the three direction families and four small,
well-conditioned fixtures passed at 70 AP digits with h=10^{-5}. The
largest relative errors over the four fixtures were:

| direction | max rel. dC | max rel. dw | max rel. dJ | result |
|---|---:|---:|---:|---|
| GS-real | 7.34e-12 | 1.00e-9 | 2.45e-11 | pass |
| GS-imaginary | 8.66e-12 | 1.24e-10 | 1.46e-11 | pass |
| V_A | 8.88e-12 | 3.39e-10 | 6.29e-12 | pass |

The preflight passed before any 800-digit target computation.

### Target tangent and corrected AP finite difference

Each row used 800 AP digits and one primary h=10^{-4}. The reported
relative target is 10^{-6} for non-near-zero references; all nine target
derivative references were non-near-zero.

| direction | FD dC | tangent dC | rel. dC | FD dw | tangent dw | rel. dw | rel. dJ | tangent s | minus s | plus s | total s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GS-real | -1.23446476359084e-4 | -1.23446476967690e-4 | 4.9301e-9 | 3.47998923826786e-4 | 3.47998925288747e-4 | 4.2010e-9 | 4.5144e-9 | 1406.56 | 297.11 | 297.06 | 2001.04 |
| GS-imaginary | -1.23446476359084e-4 | -1.23446476967690e-4 | 4.9301e-9 | 3.47998923826786e-4 | 3.47998925288747e-4 | 4.2010e-9 | 4.5144e-9 | 1085.59 | 1497.54 | 295.52 | 2878.94 |
| V_A | 5.70250419269228e-1 | 5.70250418939442e-1 | 5.7832e-10 | 1.24889153232869e-2 | 1.24889153193817e-2 | 3.1270e-10 | 5.8108e-10 | 1081.90 | 299.22 | 414.53 | 1795.96 |

All target rows passed. The endpoint-minus and endpoint-plus structures were
positive, normalized, 256-state unique, and full support resolved. The
GS endpoints have physical energy 0.5 for V_A=1; the V_A endpoints
have physical energies 0.49995 and 0.50005 for V_A=0.9999,1.0001.

### Support, residual, and magnitude diagnostics

| direction | central min eigenvalue | minus min eigenvalue | plus min eigenvalue | central/minus/plus rank | max B rel. residual | max dB rel. residual | max A rel. residual | max dA rel. residual | max Sylvester rel. residual |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| GS-real | 3.9730e-618 | 3.9600e-618 | 3.9861e-618 | 256/256/256 | 8.08e-800 | 1.59e-799 | 7.66e-735 | 1.07e-799 | 3.72e-800 |
| GS-imaginary | 3.9730e-618 | 3.9600e-618 | 3.9861e-618 | 256/256/256 | 8.08e-800 | 1.29e-799 | 7.66e-735 | 1.14e-799 | 3.64e-800 |
| V_A | 3.9730e-618 | 3.8730e-618 | 4.0756e-618 | 256/256/256 | 8.08e-800 | 4.64e-800 | 7.66e-735 | 2.11e-798 | 6.14e-800 |

The largest central constrained magnitudes, reported as log_{10} of
the maximum absolute entry, were:

| direction | H | dH | G | dG | S | dS | B | dB | A | dA | Q | dQ | T | dT | u | du | E | dE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GS-real | -2.408 | -2.833 | -1.809 | -2.252 | -1.709 | -1.963 | 1.202 | 1.941 | 68.993 | 70.368 | -0.806 | -1.060 | -0.540 | -0.765 | 0.337 | -0.034 | -1.471 | -1.811 |
| GS-imaginary | -2.408 | -2.833 | -1.809 | -2.252 | -1.709 | -1.963 | 1.202 | 1.941 | 68.993 | 70.368 | -0.806 | -1.060 | -0.540 | -0.765 | 0.337 | -0.034 | -1.471 | -1.811 |
| V_A | -2.408 | -2.637 | -1.809 | -2.201 | -1.709 | -2.008 | 1.202 | -0.740 | 68.993 | 69.057 | -0.806 | -1.105 | -0.540 | -0.674 | 0.337 | -0.320 | -1.471 | -1.394 |

### Verification and consequences

- `.venv\Scripts\python.exe -m unittest tests.test_c4_constrained_tangent tests.test_ap_custom_backward_corrected -v`: 7/7 passed.
- `.venv\Scripts\python.exe -m py_compile scripts\validate_remaining_c4_forward_tangents.py tests\test_c4_constrained_tangent.py`: passed.
- `.venv\Scripts\python.exe scripts\validate_remaining_c4_forward_tangents.py --phase cheap`: 12/12 cheap directional rows passed.
- `git diff --check`: passed after the implementation checks; rerun after this evidence update.

No reverse VJP, full-Z backward, optimizer step, training, B-D/Holevo
backward, final-test access, publication-scale evaluation, or security-model
change occurred. The existing corrected `w` definition and source-moment
functional are unchanged. The target study total was 6677.63 seconds,
including 1.69 seconds of cheap preflight; target-direction totals were
6675.94 seconds.

Classify the combined four-direction diagnostic as
`FULL_SOURCE_FORWARD_TANGENT_VALIDATED`. This remains diagnostic-only and
does not make the path computationally practical for adaptive training.
Adaptive readiness remains `NOT_READY_FOR_ADAPTIVE_TRAINING`. The single
remaining blocker is a validated and computationally practical reverse/adjoint
of the constrained C4 source-moment system. The next permitted task is a
separately scoped practicality study of that boundary; do not execute reverse,
full-Z backward, or training as part of this evidence.

## EVID-0072 - Constrained reverse practicality study

Date: 2026-09-11

Status: CURRENTLY VERIFIED PASS; DESIGN ONLY; NO REVERSE EXECUTED

### Claim

The exact C4 constrained-solve reverse is mathematically sound as a
solve-based adjoint of the validated forward graph. Its minimal expensive
solve count is eight cached primal right solves, eight adjoint right solves,
and four self-adjoint square-root Sylvester solves. It needs no explicit
inverse matrices and has a manageable sub-GB tape estimate, but the target
conditioning and current Python/multiprecision runtime model fail the
practicality gates for an mpmath training backend.

The separately scoped report therefore selects exactly
SKIP_MPMATH_REVERSE_AND_BUILD_COMPILED_MULTIPRECISION_PROTOTYPE.
Adaptive readiness remains NOT_READY_FOR_ADAPTIVE_TRAINING; no reverse VJP,
full-Z backward, optimizer step, training, final-test access, or
publication-scale evaluation occurred.

### Evidence

- docs/CONSTRAINED_REVERSE_PRACTICALITY_STUDY.md
- Report SHA-256:
  5a8bfb0444d1658fed55ad6f1a13cf29c7b4c53bf3614e676db1a97a3a3c0f16
- docs/FULL_SUPPORT_DIFFERENTIABLE_SOURCE_MOMENTS_RESEARCH.md
- src/cvqkd/c4_constrained_tangent.py, SHA-256
  a42141951a0afec655398868c35f08cad0a6a69cf204f451d6495ebf144c6258
- results/c4_remaining_forward_tangents_20260911.json, SHA-256
  471e04862ef5cfaaa3ee65c01d229285ce43f93cb4c08bfc4a198a4414566
- FINAL_MODEL_SPEC.md, SHA-256
  8ec01861627c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843

### Boundary

The report is a derivation and planning artifact, not a reverse-validation
result. Primitive adjoint identities, a complete reverse VJP, compiled
multiprecision timing, full-Z backward, and training remain unrun. The next
permitted task is one narrow C++17 64x64 one-sector primitive benchmark at
1250, 1450, and 1650 decimal digits with residual and inner-product gates.

## EVID-0073 - Deep research refinement of the reverse-gradient boundary

Date: 2026-09-11

Status: CURRENTLY VERIFIED PASS; RESEARCH/DESIGN ONLY; NO REVERSE EXECUTED

### Claim

The current full-support reverse-gradient blocker has been expanded into a
37-section literature-backed decision report. The report derives the exact
right-solve and square-root Sylvester adjoints under the real Frobenius
pairing, preserves complex \(u\) and weighted \(w\), compares MPFR/MPC with
Arb/FLINT and Julia/Nemo, gives conservative \(C,w\) error propagation into
the \(Z\) interval, and rejects unannounced spectral truncation. It selects
the compiled C++17 MPFR/MPC constrained reverse as the primary point
prototype, with Arb/acb_mat as a certification/reference mode.

This is a research and engineering recommendation. It does not validate a
reverse VJP, certify an approximate gradient, authorize adaptive training,
or broaden the project's asymptotic security scope.

### Evidence

- docs/DEEP_RESEARCH_SOURCE_MOMENT_REVERSE_GRADIENT.md
- Report SHA-256:
  f6bc18fe28747ee123514d69171f55f49383975e732f51e8dd5a40785bd97996
- docs/CONSTRAINED_REVERSE_PRACTICALITY_STUDY.md, SHA-256:
  5a8bfb0444d1658fed55ad6f1a13cf29c7b4c53bf3614e676db1a97a3a3c0f16
- results/c4_remaining_forward_tangents_20260911.json, SHA-256:
  471e04862ef5cfaaa3ee65c01d229285ce43f93cb4c08bfc4a198a4414566
- src/cvqkd/c4_constrained_tangent.py, SHA-256:
  a42141951a0afec655398868c35f08cad0a6a69cf204f451d6495ebf144c6258
- docs/FINAL_MODEL_SPEC.md, SHA-256:
  8ec01861627c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843
- External theorem, numerical-linear-algebra, arbitrary-precision, and
  DM-CV-QKD references are listed in the report's Sources section.

### Boundary

No primitive adjoint identity, compiled benchmark, full reverse VJP,
full-\(Z\) backward, optimizer step, training run, final-test access,
publication-scale evaluation, or security approval occurred. The next
permitted action remains the one-sector C++17 multiprecision benchmark at
1250, 1450, and 1650 decimal digits, with residual, inner-product, factor
reuse, and timing gates.

## EVID-0074 - Bounded training-surrogate analysis figures and exact anchors

Date: 2026-09-11

Status: CURRENTLY VERIFIED PASS; ANALYSIS ONLY; NEGATIVE FULL-METHOD OUTCOME

### Claim

An isolated `TRAINING_SURROGATE_ONLY` complex128 source-moment path passed the
predeclared Case-A directional calibration and four nearby full-support
ensemble checks. It was used only to search six bounded analysis methods on a
deterministic 16-active-state representative grid with explicit AoA outage
mass. The exact corrected AP worker and existing full-physical-Z Holevo chain
then evaluated MB and seven Full anchors. All eight AP anchor jobs converged;
all 21 exact-vs-surrogate anchor orderings were rank-consistent; the maximum
relative C, w, and K discrepancies were `6.16e-9`, `2.16e-6`, and `2.18e-6`,
respectively.

The figures are analysis-grade and phase-disabled. They do not establish a
positive security result: every active exact raw-K anchor is negative, and the
Full exact-bin estimate (`-0.0015155352`) is worse than the fixed MB baseline
(`-0.0011516261`). The weighted surrogate search-proxy values are marked
`OPTIMIZATION/ANALYSIS ESTIMATE` and are not security certificates.

### Evidence

- `docs/ANALYSIS_FIGURES_REPORT_20260911.md`
- Report SHA-256:
  `b9f0d1f2edb78ec4d9ef02cb4dea063ea175591050c1d7a436f731dfeb1a02c5`
- `src/cvqkd/training_surrogate.py`, SHA-256:
  `266100eb00b8108e7b4738fc6489a697a09c099f76a147895df78579464819be`
- `scripts/run_analysis_figures.py`, SHA-256:
  `9f9b085c2ddddb9acf484070e5b32eddf2d883d7dcd040416df506b048da549f`
- `results/training_surrogate_calibration_20260911.json`, SHA-256:
  `7a299f20e7948819ee5f27a737b27669df9f337e7ed9356c288df3bb12b8a8f0`
- `results/training_surrogate_nearby_calibration_20260911.json`, SHA-256:
  `333147ffcccee3adff4ce4da23eb40043ca213b0709edc7d16182149bc0b4a60`
- `results/analysis_channel_grid_20260911.json`, SHA-256:
  `973b282bf62f6b908dd6fabde98947f04e633aca6862870f7e4f54a5bb370c58`
- `results/analysis_training_checkpoints_20260911.json`, SHA-256:
  `c512d37be22890cbbbeef8a6dba0fac38f1bd549a51c7b674956f415c02110eb`
- `results/analysis_candidate_ensembles_20260911.json`, SHA-256:
  `cf46ac546f61cea46bf8b89a12b50045cf90e120faf88a9d087e26347e24c057`
- `results/analysis_exact_ap_security_anchors_20260911.json`, SHA-256:
  `b24d230f5c120fb978636e3f38b244dd48e3f11e9bf911e9777ad6a740aaa637`
- `results/analysis_figure_data_20260911.json`, SHA-256:
  `239d3da2a8cd318d92eab77108f28afd36109cfdd068dc56332d5776b679e699`
- `results/analysis_figures_artifact_20260911.json`, SHA-256:
  `4918fad14ab9a59ede0ac8e4392bc0130df99d1f2fd1a26e6785a59366dc3292`
- Exact corrected worker SHA-256:
  `2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`
- Grid hash:
  `af2f912e81000a4b09d1942f28ac03078ddc6602774e9b772ba020c4557c5ad2`

### Boundary and verification

The channel grid is a reconstructed exploratory Case-D representative grid,
not a frozen production channel scenario: 1000 sampled realizations, 16
active representatives, active mass `0.732`, and outage mass `0.268`. Phase
was deliberately disabled with `c_phi=0` and
`epsilon_total=epsilon_base`. The active environment had no matplotlib/PIL or
other raster/PDF backend, so six pure-stdlib SVG figures were produced; no
PNG/PDF claim is made.

The smoke and 50-step analysis optimizations passed finite-gradient, PMF,
constellation, V_A-bound, energy, and 256-state uniqueness checks. Uniform and
MB were fixed baselines; `nu=0.1` was not selected as a new formal MB optimum.
The runner took approximately 3654.46 seconds, dominated by the bounded exact
AP anchor rows. A post-write stale print reference was corrected after the
artifact was synthesized; the final artifact provenance is rebound to the
current runner hash above.

No production security implementation, exact C/w definition, full-Z equation,
channel equation, outage rule, phase mapping, final-test data, publication
training, publication-scale evaluation, or lifecycle authorization changed.
The analysis result is `ANALYSIS_FIGURES_READY` but remains
`NOT_PUBLICATION_CERTIFIED`. The scientific classification is
`MIXED_PRELIMINARY_SUPPORT`: the search surrogate is well supported as a
local optimization aid, while the Full method has no meaningful exact
full-Z advantage over the simple baseline in this scenario.

## EVID-0075 - Full-Z objective and aggregation mismatch audit

Date: 2026-09-11

Status: CURRENTLY VERIFIED PASS; DIAGNOSTIC ANALYSIS ONLY; NO SECURITY CLAIM

### Claim

The saved analysis objective audit identifies a decisive mismatch between the
smooth search proxy and the frozen full-Z target. The proxy's `tanh` mapping
places `Z_proxy` below the source-moment lower endpoint `Z_L` in all 16 active
representative states for every tested method mode. The ratio `Z_proxy/Z_L`
is approximately `0.767--0.790`. The proxy is therefore not an
interval-preserving approximation to `max_{Z in [Z_L,Z_U]} chi_BE(Z)` and can
change method rankings.

The fixed-grid aggregation arithmetic passes: active mass is `0.732`, explicit
outage mass is `0.268`, each active representative has unconditional weight
`0.04575`, and all weights sum to one within floating-point roundoff. Active
conditional normalization is a common factor and cannot explain a rank
reversal. The raw negative-rate convention remains intentional under the
frozen specification.

For the fixed baselines, exact full-Z weighted raw K is `-0.0011904563`
(Uniform) and `-0.0009584152` (MB), while the proxy reports
`-0.0273018358` and `-0.0273036361`; exact positive active cells are 5/16
and 7/16 respectively, versus 0/16 for both proxy rows. A first Uniform grid
state has exact interval approximately `[0.1888606775, 0.1919762611]` but
`Z_proxy=0.1449848007`; its exact raw K is `+0.0006380156` and proxy raw K is
`-0.0211091475`.

The saved learned-candidate full-Z recheck is explicitly an analysis estimate
because it uses saved surrogate `C,w`, not corrected AP source moments. It
reverses the proxy ranking: MB is above Uniform, `V_A`, Full, PS+`V_A`, and
PS. Current exact Full anchors also remain worse than MB except at one small
lowest-T difference; the exact-bin Full estimate is `-0.0015155352` versus MB
`-0.0011516261`.

### Evidence and provenance

- `docs/DEEP_RESEARCH_FADING_FULL_Z_BLOCKER_20260911.md`, SHA-256:
  `2cc9f30119903c858304567d8abf962930ce845327db70c35ef9715094d5bc99`
- `scripts/audit_analysis_objective.py`, SHA-256:
  `cabc201737aa3292d528e1cc616a64f3dff1beb25ebf9532fd8f24845f6be80`
- `results/analysis_objective_audit_20260911.json`, SHA-256:
  `bbf6389997941e8447a51261405e45fbfb0b6653a210207f8dda7d070acd6b69`
- Input figure data SHA-256:
  `239d3da2a8cd318d92eab77108f28afd36109cfdd068dc56332d5776b679e699`
- Analysis runner SHA-256:
  `9f9b085c2ddddb9acf484070e5b32eddf2d883d7dcd040416df506b048da549f`
- Frozen model specification SHA-256:
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`
- Representative-grid hash:
  `af2f912e81000a4b09d1942f28ac03078ddc6602774e9b772ba020c4557c5ad2`

### Boundary

The producer is read-only analysis code. It did not modify the production
security implementation, frozen model, channel model, final-test data, or
lifecycle authorization. It performed no publication-scale training, final-
test access, reverse VJP, full-Z backward, baseline selection, or security
certification. The 1000-sample/16-representative grid is exploratory, phase is
disabled, and the current fading average remains an oracle-CSI analysis
functional rather than an operational fading security proof.

### Next action supported by this evidence

Repair the search objective with an interval-preserving `Z` parameterization
or the exact bounded full-Z functional, then run only a bounded baseline/rank
audit and short candidate recheck. Defer exact PS+`V_A`, Full-minus-GS causal
controls, and any larger training until the repaired objective agrees with the
exact full-Z reference. Keep `NOT_READY_FOR_PUBLICATION_SCALE_RUNS` and
`NOT_READY_FOR_ADAPTIVE_TRAINING`.

## EVID-0076 - Interval-preserving full-Z search objective repair

Date: 2026-09-11

Status: CURRENTLY VERIFIED PASS; ANALYSIS ONLY; EXACT PS+V_A RANKING FAIL-CLOSED

### Claim

The isolated repaired search objective reuses the existing full-physical-Z
Holevo path and its deterministic bounded maximizer with surrogate `C,w`
only during search. The old smooth `tanh` proxy was reproduced first and was
outside the source-moment interval in all `96/96` mode-state rows. The repaired
path had `0/96` interval violations, passed the corrected Case-A reference,
matched the existing Uniform/MB/Full exact AP/full-Z anchor orderings, and
passed finite PS/GS/V_A gradient smoke.

The bounded PS+V_A and Full 50-step analysis checks both passed their 20-step
smoke. On the three selected poor/median/good states, new Full exact AP source
rows converged and Full exceeded MB at all three states; the equal-weight
three-state Full-minus-MB raw-K difference was `+0.0006754022`. The optimized
PS+V_A exact AP rows all failed closed at the full-support worker gate, so no
PS+V_A exact K or complete PS+V_A-versus-Full ranking is claimed.

### Evidence and provenance

- `docs/REPAIRED_FULL_Z_OBJECTIVE_REPORT_20260911.md`, SHA-256:
  `b6077b4942390ea90840b463d495a3199a85fa332f21ede11e604868265b3a5c`
- `scripts/run_repaired_full_z_objective.py`, SHA-256:
  `cd8e4080f5ec859c7466b252a236a88804e01a0c62aa4641e12b1c7a1d6409b3`
- `src/cvqkd/holevo.py`, SHA-256:
  `2380cd196238a06438e86d767f4cb342361ae5054d5154df7f398556e4b0b3c5`
- `tests/test_repaired_full_z_objective.py`, SHA-256:
  `e979927fcfd06e4296d31f8f51b2825b9668ec20615256503a41d497312692da`
- `results/repaired_full_z_objective_analysis_20260911.json`, SHA-256:
  `aa94fc2032ab9d1421c3f4256cf3a7a4be6526c612797f4b162c1c8c85d98f23`
- `results/repaired_full_z_exact_jobs_20260911.json`, SHA-256:
  `52eafe5ee42af34a53b2280ddf10639fe77d50f87702ddc754ababbb06b5ad5c`
- `results/repaired_full_z_ps_va_exact_failure_20260911.json`, SHA-256:
  `27b6474a67b26755f076d3ed7569fe5fe22b3f0758df0242e059ccf4333b997f`
- Existing figure input SHA-256:
  `239d3da2a8cd318d92eab77108f28afd36109cfdd068dc56332d5776b679e699`
- Frozen model specification SHA-256:
  `8ec01861627c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`

### Verification

The corrected Case-A exact raw K was `0.004757635492383283`; the repaired
surrogate/full-Z value was `0.004757636501528051`, with absolute difference
`1.0091e-9`. Existing anchor comparison had maximum absolute K error
`5.2219e-9`, maximum relative error `2.1818e-6`, and consistent ordering on
all seven anchors. Focused `unittest` ran `16` tests with `OK`.

The repaired artifact records the fixed-candidate rank change from
old-proxy order
`PS+V_A > Full > PS > V_A > Uniform > MB` to repaired order
`MB > V_A > Uniform > Full > PS+V_A > PS`. The selected full-Z points are
inside `[Z_L,Z_U]` and the added scalar-evaluator assertion fails closed on
non-finite or out-of-interval candidates.

### Boundary and consequences

This is `ANALYSIS_ESTIMATE` evidence on the existing phase-disabled,
exploratory 16-state grid. It is not a security certification, baseline
selection, adaptive-training authorization, or publication result. No
publication-scale training, final-test access, MPFR/MPC implementation,
corrected AP worker change, C/w definition change, channel/beta/phase/epsilon
change, K clipping, or full-Z equation change occurred.

The exact PS+V_A failure is recorded separately and is not converted to a K:
the 100/150/200-digit diagnostic ranks were below the required 256 full
support in all three states, and the required 800/900-digit attempts returned
`FAIL_CLOSED`. The remaining lifecycle status is
`NOT_READY_FOR_PUBLICATION_SCALE_RUNS`; novelty remains
`CURRENT_NOVELTY_NOT_SUPPORTED`.

## EVID-0077 - PS+V_A full-support blocker root-cause audit

Date: 2026-09-12

Status: CURRENTLY_VERIFIED_PASS; DIAGNOSTIC_ONLY; BLOCKER_UNRESOLVED

### Claim

The focused research audit tests the remaining corrected-AP blocker without
changing the model or opening a lifecycle-gated run. It records PMF, logit,
scale, geometry, serialization, and precision observations for the optimized
PS+V_A checkpoint and matched Full anchors. PS+V_A has positive probabilities
with q_min between 0.00652427 and 0.00912075, p_min between 0.00163107 and
0.00228019, q_max/q_min between 2.66088 and 4.4995, and observed logit ranges
below 1.51. The repository MB reference at nu=0.1 has p_min
0.003306576946... and q_min 0.01322630778....

The weighted-Gram q_min bounds therefore do not support ordinary probability
concentration as the primary explanation for the PS failure. PS and Full also
have nearly equal V_A in the repaired step-50 comparison, and PS has the
larger anchor physical scale and minimum pair separation. A small Full GS
perturbation can still alter an extremely small Gram mode, but its causal
effect is unmeasured.

A read-only 300-digit probe resolved rank 206 for both PS median and Full
median and failed closed at the expected near-zero eigensolver floor. Full
then converged at 800/900 digits, while the PS high-ladder attempts at the same
digits failed closed. This establishes a precision/conditioning contribution
but does not distinguish a PS-specific worker/solver failure from genuinely
worse conditioning. The selected next category is exactly
INVESTIGATE_AP_WORKER_BUG.

### Evidence and provenance

- results/ps_va_full_support_blocker_diagnostic_20260912.json, SHA-256:
  8a44ca9330cca61d8a15d2457b6c1d8445b560b5776935e184de15e550f5255d
- docs/DEEP_RESEARCH_PS_VA_FULL_SUPPORT_BLOCKER_20260912.md, SHA-256:
  c4031394281b6529887f86fa93d7516b6d7ab7c07ce3a5f55c402f3c0a866251
- results/repaired_full_z_ps_va_exact_failure_20260911.json, SHA-256:
  27b6474a67b26755f076d3ed7569fe5fe22b3f0758df0242e059ccf4333b997f
- results/repaired_full_z_exact_jobs_20260911.json, SHA-256:
  52eafe5ee42af34a53b2280ddf10639fe77d50f87702ddc754ababbb06b5ad5c
- scripts/full_support_c4_worker.py, SHA-256:
  2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1
- scripts/run_analysis_figures.py, SHA-256:
  9f9b085c2ddddb9acf484070e5b32eddf2d883d7dcd040416df506b048da549f
- src/modulation/probabilistic_shaping.py, SHA-256:
  89e60be5b7ce3de863918f03a6f036287aafc0688a8e24718869784c5b0832b7
- src/modulation/joint_ps_gs.py, SHA-256:
  3760b7c2677c9c88361eb444778f5955beff4529a69472df927647cfac384d8f
- src/modulation/normalization.py, SHA-256:
  88dd777f6ce2f64117dc64cbcebc1335337aaa73f5b597410618d0581fd47ce2
- src/modulation/qam256.py, SHA-256:
  34238f2958943016fac82766e464c3dbacb797a60a2df55566d41afee4a145fa
- src/cvqkd/gram_moments.py, SHA-256:
  bbad4c303a71ae69be99a4fffba90d968de35f34242977bad03dc1b3e6c5c551
- docs/FINAL_MODEL_SPEC.md, SHA-256:
  8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843

### Interpretation

The mathematical support of the current finite positive PS ensemble is not
shown to be lost. The exact PS source moments are still unavailable, so the
worker gate remains correctly fail-closed. The next permitted numerical task is
one median-checkpoint worker decomposition with direct binary64 hex replay,
captured 300/400/600/800/1000/1200-digit rows, and an independently implemented
sector or factorization cross-check using Full median as a positive control.

No training, final-test access, baseline selection, publication-scale evaluation,
C/w equation change, channel change, or support-floor amendment is authorized.
Lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS and adaptive readiness
remains NOT_READY_FOR_ADAPTIVE_TRAINING.

## EVID-0081 - Frozen PS+V_A source moments converged and median full-Z evaluated

Date: 2026-09-12

Status: CURRENTLY_VERIFIED_PASS; RESEARCH-ONLY; MEDIAN-ONLY

### Claim

The authorized `DIRECT_HIGHER_PRECISION_SECTOR_RUN` was completed for exactly
one frozen repaired-objective optimized PS+V_A median candidate. The 1050
decimal-digit diagnostic resolved all four 64x64 C4 sectors with total rank
256 and well-behaved residuals. The 1250 and 1450 acceptance rows both
resolved all 256 modes, passed the frozen C/w convergence criterion, and
produced the authoritative source moments

```text
C_PSVA = 0.8610813007552428909072445071897962976560950806268
w_PSVA = 0.0067220381757562110710871873472856506670610666856165
```

The exact single median full-Z evaluation used the existing 33-grid/12-
refinement implementation, frozen `T`, `epsilon_base`, phase-disabled
`epsilon_total=epsilon_base`, learned `V_A`, `beta=0.95`, and the converged
AP C/w values. It passed `Z_L <= Z_star <= Z_U` and returned

```text
Z_L       = 0.25403343722167576
Z_U       = 0.258948630366243
Z_star    = 0.25403343722167576
I_AB      = 0.01569902141495305
beta I_AB = 0.014914070344205398
chi_BE    = 0.014533912528089
raw K     = 0.0003801578161163992
```

The resulting exact median classification is
`PS_VA_MEDIAN_BEST`, with the existing exact median values ordered
PS+V_A > Full > MB. This is a one-state analysis result, not a three-state
adaptive or publication claim.

### Candidate and numerical provenance

- `results/PS_VA_SOURCE_MOMENTS_CONVERGED_20260912.json`, SHA-256:
  `9b3b269c1c1ae81e027bb8864fb1ccf711551327a2497530602f37bf252f6115`
- `docs/PS_VA_SOURCE_MOMENTS_CONVERGENCE_REPORT_20260912.md`, SHA-256:
  `d1e39435c27063bae978348bedd733a28bc4eb32da86d79e5f1b6b2c3937714a`
- `results/ps_va_source_moments_1050_20260912.json`, SHA-256:
  `dd4d70a0483c8502ffefe1d81a6efa42a6b0adec64619da1d0c532cbc9720f97`
- `results/ps_va_source_moments_1250_1450_20260912.json`, SHA-256:
  `52f446062110e7a21e8138bcf7bfa8c3d11d94904bb80efde17ad43a4c5db474`
- frozen checkpoint SHA-256:
  `1c5d49d1a562c558a18a76994399b09c4bee88ddbebf35370ae9cb690e3ca8d`
- direct input hash:
  `4589747c3ae1cf3d8ce996d13f591a0e8f2aae7dd64df402a81507255dd43a99`
- canonical q probability hash:
  `cb54155a394cad8ce7c162fdfd43e620bf89e7da366a241bd2a6aa7574bee47b`
- orbit constellation hash:
  `3e56859fb805f8f445c6ec8c465fc435b1b5706a025e67f673c649f30498fcab`
- full constellation hash:
  `ee71ed4bbd636ac5418ded90f9762a1ef6f9c0b61a7954f4621ca59332b2ee96`
- `scripts/full_support_c4_worker.py`, SHA-256:
  `2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1`
- `scripts/replay_instrumented_current_worker.py`, SHA-256:
  `5dc9832511129dbcdd9a24468fd634924e8e9d6211e6fbe58e1a80a2b5514434`
- `scripts/record_ps_va_median_authority.py`, SHA-256:
  `cb4a387d533ae9b87d3460e3c70479550f66cf356956e37a40c08c7ad1c4ffd8`
- existing exact MB/Full median reference
  `results/repaired_full_z_objective_analysis_20260911.json`, SHA-256:
  `aa94fc2032ab9d1421c3f4256cf3a7a4be6526c612797f4b162c1c8c85d98f23`
- `docs/FINAL_MODEL_SPEC.md`, SHA-256:
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`

### Interpretation

EVID-0081 consumes the DEC-0064 execution authorization and supersedes the
previous `INSUFFICIENT_AP_PRECISION` interpretation for this frozen median
candidate. It does not authorize the unrun poor/good ranking, adaptive
training, baseline selection, final-test access, publication-scale work, or a
novelty claim. The next recommended numerical task is a separately authorized
exact poor+good ranking only because the adaptive method beats MB at this
median state.

The 1050 row took `844.7600824` seconds. The 1250/1450 acceptance process
took `2009.1630606` seconds combined; separate full-row wall times for those
two rungs were not captured, while solve-only totals were `152.2347689` and
`217.5061456` seconds respectively. The explicit corrected C/w fixture
regression remains limited by the existing complex128 production gate on its
perturbed-geometry fixture (`1.343480882098902e-12` versus the `1e-12` gate),
and this is retained as a verification limitation rather than silently
repaired.

Lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS and adaptive readiness
remains NOT_READY_FOR_ADAPTIVE_TRAINING.

## EVID-0078 - Dense-global spectrum necessity decision audit

Date: 2026-09-12

Status: CURRENTLY_VERIFIED_PASS; DIAGNOSTIC_ONLY; RESEARCH-ONLY

### Claim

The research-only numerical-analysis memo determines that a dense
256-by-256 arbitrary-precision eigensolve at the 700--900 digit support
precision is not scientifically necessary for the current PS-versus-Full
worker question. Exact weighted-Gram/source-spectrum equivalence and exact C4
Fourier block diagonalization show that the global spectrum is the union of
the four sector spectra. An independently constructed direct 256-state
weighted Gram at 100 decimal digits has zero reported Hermiticity,
Fourier-off-block, and sector-match residuals for both the median PS+V_A case
and the matched Full control. The global spectrum field in that artifact is
explicitly NOT_RUN.

The unchanged current worker independently reaches rank 256 in every sector
for PS at 800/900 and 1000/1200 digits and for Full at 800/900 digits. The
successive rows have stable C,w and positive minimum resolved modes. This
reclassifies the earlier PS fail-closed attempt as
INSUFFICIENT_AP_PRECISION for the present blocker decision; it does not
support AP_WORKER_PS_SPECIFIC_BUG or AP_FAIL_GATE_BUG. The three-state exact
adaptive ranking remains incomplete.

The dense-check decision is exactly
LOW_PRECISION_GLOBAL_PLUS_HIGH_PRECISION_SECTORS_SUFFICIENT. A bounded
independent low-precision global spectrum audit remains the next numerical
task, but the expensive dense high-precision target is STOPPED.

### Evidence and provenance

- docs/DEEP_RESEARCH_DENSE_GLOBAL_SPECTRUM_DECISION_20260912.md,
  SHA-256: a6fe26730bfdd874155264d6829674c4004e6007707d8ba0258f0f9e95c47e92
- results/ps_va_ap_worker_localization_20260912.json,
  SHA-256: b068f2fc5a83d9acf269cff532e1f3cf218c640319b3a26bd6c4cea5876e7908
- results/ps_va_worker_instrumented_800_900_20260912.json,
  SHA-256: 3d7dc1024f022a5a4b1121fc6ce98c5c618e6abe46c91b7adcf662c4a75e43a6
- results/ps_va_worker_instrumented_1000_1200_20260912.json,
  SHA-256: 649ff8f2a1a8022d4eef6afa1f6be2b003e34818291a89b1bde01c28a6c927dd
- results/full_worker_instrumented_800_900_20260912.json,
  SHA-256: 08510463a9a57c1e002129805e6f2f25c5dbf216258614623d7467650bb90bde
- scripts/diagnose_ps_va_ap_worker.py,
  SHA-256: dda92c7d9e5070eede104c229b04b1a776445280005d6aea6d9e8f397ac128d7
- scripts/replay_instrumented_current_worker.py,
  SHA-256: 49e78ba130c1ba6aa6de41275a417ed7102d9245a30f5954619cd92d9c39385294
- scripts/full_support_c4_worker.py,
  SHA-256: 2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1
- scripts/run_analysis_figures.py,
  SHA-256: 9f9b085c2ddddb9acf484070e5b32eddf2d883d7dcd040416df506b048da549f
- results/repaired_full_z_checkpoint_ps_va_20260911_step_50.pt,
  SHA-256: 1c5d49d1a562c558a18a76994399b09c4bee88ddbebf35370ae9cb690e3ca8d
- results/repaired_full_z_checkpoint_full_20260911_step_50.pt,
  SHA-256: 9e5bf3fb8534cbf2640ca0feb99810518c110c283931d701c44ee52e16622e51
- docs/FINAL_MODEL_SPEC.md,
  SHA-256: 8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843

### Interpretation

No production worker, C/w equation, model family, security definition, or
lifecycle gate was changed. The 100-digit direct matrix audit is structural
evidence only; its approximately 10^-102 negative tail is a numerical
resolution floor. The 800--1200 digit sector rows are diagnostic source
moment evidence only. The next permitted numerical task is
RUN_INDEPENDENT_LOW_PRECISION_GLOBAL_BLOCK_AUDIT on the frozen median PS and
Full inputs at 80/120/200 digits, with a 15-minute total budget. Do not run
the dense high-precision target unless a surviving independent mismatch or
explicit external audit requirement creates a new hypothesis.

Lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS and adaptive readiness
remains NOT_READY_FOR_ADAPTIVE_TRAINING. No security, novelty, publication,
or adaptive-ranking claim follows.

## EVID-0079 - Independent bounded low-precision global block audit

Date: 2026-09-12

Status: CURRENTLY_VERIFIED_PASS; DIAGNOSTIC_ONLY; BOUNDED_PARTIAL

### Claim

The authorized independent global weighted-Gram audit ran under the hard
900-second total budget. It completed the frozen median PS+V_A row at 80
decimal digits, timed out the PS 120-digit child at the remaining budget, and
did not start PS 200 or any Full row. The watchdog finished in
899.0290027 seconds with `budget_compliance=true` and status
`DENSE_LOW_PRECISION_COST_BOUNDED_SKIP`.

The completed PS 80-digit row independently formed the 256-state weighted
Gram from serialized binary64 inputs, checked Hermiticity, trace,
Frobenius, trace-square, Fourier off-block structure, and production-sector
agreement, and then compared the dense eigenvalues with the Fourier-sector
union. It resolved 48 modes above the diagnostic 1e-60 threshold; the
maximum global/sector-union absolute discrepancy was approximately
4.22e-81 and the eigendecomposition residual was approximately 1.89e-80.
The result supports the existing C4 block reduction and provides no evidence
for `AP_WORKER_PS_SPECIFIC_BUG` or `AP_FAIL_GATE_BUG`. It is not a support
certificate and does not complete a PS-versus-Full six-row global audit.

The audit helper's reported Fourier-unitarity field was corrected after the
run: an mpmath callable matrix initializer had produced a zero reporting
matrix, while the explicit W transform was unaffected. The corrected nested-
list construction was checked by the focused Fourier test, and the artifact
records the correction transparently in `posthoc_correction`.

### Evidence and provenance

- docs/INDEPENDENT_GLOBAL_BLOCK_AUDIT_REPORT_20260912.md,
  SHA-256: bf2f0d9b8c2f6b98e50ea0ab90620bb05941475c3b2400be8bc54dda28029b7f
- results/independent_global_block_audit_20260912.json,
  SHA-256: 4adebde66edc194d1097c900f2cffffdb5302278f194c04fd8253fd2fddc292e
- input results/ps_va_ap_worker_localization_20260912.json,
  SHA-256: b068f2fc5a83d9acf269cff532e1f3cf218c640319b3a26bd6c4cea5876e7908
- scripts/diagnose_ps_va_ap_worker.py,
  SHA-256: f771d77ba42282820b2c240637c11563811c1e37b621745264b4d8d4fcb347ba
- scripts/run_independent_global_block_audit.py,
  SHA-256: 2936c65d885a9fce3505ef4235d1f9bbfec6debceecab03087f340fe334d183f
- tests/test_ap_worker_equivalence.py,
  SHA-256: f15d44737e672f4cffe89bd108b037c88b2c21b0dcd2b91a018aceae9fa4568e
- scripts/full_support_c4_worker.py,
  SHA-256: 2cd1feeb3e1d6e734fd36df9928878f378a55dc3b1a5d58c7f816302c26859e1
- scripts/run_analysis_figures.py,
  SHA-256: 9f9b085c2ddddb9acf484070e5b32eddf2d883d7dcd040416df506b048da549f
- docs/FINAL_MODEL_SPEC.md,
  SHA-256: 8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843

### Interpretation

EVID-0079 accepts the bounded partial audit as structural diagnostic
evidence. It does not reopen the stopped dense high-precision global target,
does not change the model or security definitions, and does not authorize
training, baseline selection, final-test access, or publication-scale work.
The exact dense decision remains
`LOW_PRECISION_GLOBAL_PLUS_HIGH_PRECISION_SECTORS_SUFFICIENT`; the immediate
AP diagnosis remains `INSUFFICIENT_AP_PRECISION`.

The next permitted numerical task is to determine the minimum sector-level AP
precision for frozen PS+V_A, compute exact C,w, and then evaluate only the
median full-Z security point. That task was not executed here.

Lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS and adaptive readiness
remains NOT_READY_FOR_ADAPTIVE_TRAINING.

## EVID-0080 - Deep research decision for minimum PS+V_A sector precision

Date: 2026-09-12

Status: CURRENTLY_VERIFIED_PASS; RESEARCH-ONLY; DECISION-SUPPORT

### Claim

The research-only numerical-analysis investigation selects
`DIRECT_HIGHER_PRECISION_SECTOR_RUN` as the cheapest defensible path for the
remaining frozen optimized PS+V_A source-moment blocker. The next fixed
source-moment ladder should start at 1050 decimal digits, with acceptance at
1250 and confirmation at 1450 digits, followed by only the median full-Z
point. The repository's frozen `1050,1250,1450` ladder and full-support
acceptance rule remain unchanged.

The current PS median has a high-precision diagnostic minimum eigenvalue of
approximately `5.5183e-598` (`-log10` approximately `597.26`). Existing
800/900 and 1000/1200 rows already show stable `C,w` and rank 256, so the
1250/1450 recommendation is a provenance and protocol decision rather than a
claim that 1250 digits are mathematically required for this particular
printed eigenvalue. A mixed outcome-driven sector ladder is not selected
because the frozen protocol forbids outcome-based precision changes and the
cross-sector `w` residual needs a stated error budget.

The investigation proves the weighted-Gram lower bound
`lambda_min(P^(1/2) G P^(1/2)) >= p_min lambda_min(G)`, estimates the PS
probability penalty at about 0.30 decimal orders relative to uniform for the
same geometry, and derives first-order `C,w` to `Z` error propagation. It
finds no evidence that a dense high-precision global eigensolve, an Arb
backend, or a source-moment reformulation is needed for the current blocker.

### Evidence and provenance

- `docs/DEEP_RESEARCH_MINIMUM_PS_VA_SECTOR_PRECISION_20260912.md`,
  SHA-256:
  `5d9a58d8d437fe0f14756316c14a2128ce429c4d2b162204d4f7cfe3d1cc65d4`
- `results/ps_va_worker_instrumented_800_900_20260912.json`,
  SHA-256:
  `3d7dc1024f022a5a4b1121fc6ce98c5c618e6abe46c91b7adcf662c4a75e43a6`
- `results/ps_va_worker_instrumented_1000_1200_20260912.json`,
  SHA-256:
  `649ff8f2a1a8022d4eef6afa1f6be2b003e34818291a89b1bde01c28a6c927dd`
- `results/full_worker_instrumented_800_900_20260912.json`,
  SHA-256:
  `08510463a9a57c1e002129805e6f2f25c5dbf216258614623d7467650bb90bde`
- `results/ps_va_ap_worker_localization_20260912.json`,
  SHA-256:
  `b068f2fc5a83d9acf269cff532e1f3cf218c640319b3a26bd6c4cea5876e7908`
- `docs/FULL_SUPPORT_C4_GRAM_BACKEND_PROTOCOL.md`
- `docs/NUMERICAL_CONVERGENCE_PREREGISTRATION.md`
- `docs/FINAL_MODEL_SPEC.md`, SHA-256:
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`

### Interpretation

EVID-0080 is a decision-support memo, not a numerical result. No AP run,
dense eigensolve, source-moment rebind, full-Z evaluation, training, final
test access, or lifecycle transition occurred. The exact next permitted task
remains the bounded frozen PS+V_A 1050/1250/1450 sector ladder followed by one
median full-Z diagnostic, subject to the existing fail-closed gates. Lifecycle
remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS` and adaptive readiness remains
`NOT_READY_FOR_ADAPTIVE_TRAINING`.

## EVID-0082 - Manuscript HAP-UAV channel PDF implementation audit

Date: 2026-09-16

Status: CURRENTLY_VERIFIED_PASS; CHANNEL-ONLY DIAGNOSTIC; NOT PUBLICATION CERTIFIED

### Claim

The attached manuscript channel was implemented and audited without changing
the security model or running training. The active default configuration now
derives the scintillation variance from the Hufnagel–Valley profile and the
finite-aperture mapping, uses the generalized pointing law, preserves the
exact AoA outage atom at (T=0), and admits active (T_{raw}\le1) states by
rejection/resampling rather than clipping.

The derived values are
`sigma_R0^2=0.04145444025152738`, `A_A=0.3460413382535926`, and
`v_sc=0.01434494998119213`. The channel PDF diagnostic reports
`<T>=0.019220202427078496`, `<sqrt(T)>=0.1196294585088479`, and
`<T xi>=0.0003940141497551092`, with `P(X>1)=6.269417070431365e-195`.

### Evidence and provenance

- `scripts/calculate_channel_pdf_and_moments.py`, SHA-256:
  `3a448d85147a1f7596d9d2b0e62f405c208432f9244725e72325ca23b5409b03`
- `results/channel_pdf_and_moments.json`, SHA-256:
  `9d791747510e6d2d662492b69d947943a0d096d24d0bc3a0dc1c68dbb5310d76`
- `results/figures_preliminary/channel_transmittance_pdf.png`
- `results/figures_preliminary/channel_transmittance_pdf.pdf`
- `tests/test_channel_pdf_and_moments.py`
- Focused channel/PDF/pipeline/phase suite: 63 tests passed.

### Scope and limitations

The attached PDF is external manuscript input, not a repository security
specification. The Hufnagel–Valley and zero-turbulence AoA values are
scenario-level channel inputs; common-turbulence phase mapping remains null in
the production phase configuration. No training, SKR/security evaluation,
baseline selection, final-test access, or publication-scale run occurred.

Lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`; adaptive training
remains `NOT_READY_FOR_ADAPTIVE_TRAINING`.

## EVID-0083 - Latest manuscript channel consistency correction

Date: 2026-09-25

Status: CURRENTLY_VERIFIED_PASS; CONDITIONAL CHANNEL-ONLY DIAGNOSTIC;
ATMOSPHERIC SCENARIO UNSELECTED

### Claim

The active channel/PDF implementation now uses direct MODTRAN zero-zenith
transmittance `eta_atm=tau_zen**sec(zeta)`, the Table-III Hufnagel--Valley
ground value `C_n^2(0)=1e-14`, the receiver diameter `D_r=0.08 m` derived
once from the configured radius `0.04 m`, the manuscript finite-aperture
factor with `lambda*Phi*sec(zeta)` in its denominator, finite-curvature beam
propagation, and the manuscript `G_d`, `A0`, and equivalent-beam-width
pointing path. Legacy Kruse/visibility and generalized-pointing calls remain
explicit compatibility fixtures only.

The production configuration deliberately leaves `tau_zen: null`; no one of
the manuscript's `0.92`, `0.89`, or `0.75` scenarios was selected. Active
configuration-driven paths fail closed with an atmospheric-scenario decision
error. The explicit conditional diagnostic used `tau_zen=0.92` only as a
reproducible formula/PDF check.

### Evidence and provenance

- `results/channel_pdf_and_moments_20260925.json` (local ignored artifact)
- Artifact SHA-256: `8abeac6c5713a2459b80e279055831d22855db0302be6440383f73828757fa2e`
- `results/channel_pdf_validation_20260925_v2/` (local ignored figures)
- `tests/test_composite_channel.py`
- `tests/test_final_hap_uav_baseline.py`
- `tests/test_channel_pdf_and_moments.py`
- Focused channel/state/PDF/phase/pipeline/numerical-freeze suite: 84 tests
  passed.
- `docs/FINAL_MODEL_SPEC.md` SHA-256 remains
  `8ec018616b27c41104b8bd6d1b5025c2db99d09a14f64409f43dfc60efa01843`.

### Conditional diagnostic values

For explicit `tau_zen=0.92`: `L=21939.310229205777 m`,
`eta_atm=0.9082089654181442`, `sigma_R0^2=0.053962077796191735`,
`Phi=9200.562528132386 m`, `AA=0.7307070923781438`,
`sigma_R,D^2=0.039430472965138456`, `sigma_X^2=0.009857618241284614`,
`G_d=0.0002781635150138471`, `A0=0.0005346028752556014`, and
`omega_L,eq=2.446919845177366 m`. The closed-form and independent integral
PDFs differed by at most about `8.7e-12` on the meaningful density region;
the reported normalizations were `1.000000000000008` for both closed/product
active integrals, and the conditional Monte Carlo comparison passed.

### Limitations

This is channel-only conditional diagnostic evidence. It does not select the
atmospheric baseline, certify the security/SKR path, authorize training,
baseline selection, final-test access, or publication-scale work. Existing
historical Kruse/homogeneous artifacts remain legacy evidence and are not
rebound to this target.

## EVID-0084 - Supplied MB C,w applied to the new conditional channel

Date: 2026-09-25

Status: SUPERSEDED_INVALID_COMMON_ENSEMBLE; DIAGNOSTIC_ONLY

### Claim

The supplied ten historical Maxwell--Boltzmann source-moment pairs were
applied unchanged to the new conditional channel with `tau_zen=0.92`,
`zeta=30 deg`, `V_A=2`, and the legacy AO diagnostic `eta_AO=0.95`.
The current channel moments give
`T_eff=0.0002548668306761576` and
`epsilon_eff=0.13479156643649148`. The existing DM-CV-QKD MI/Holevo/SKR
pipeline was used; no Gaussian security approximation or optimizer was added.

All ten rows passed PMF normalization, `V_A=2`, covariance physicality, and
finite MI/Holevo/SKR checks. All raw SKRs were negative. The numerical maximum
of this supplied grid is at `nu_MB=0.20` with
`K=-0.00018194195597724065` bits/symbol.

### Evidence and provenance

- `results/mb_sweep_fixed_zeta30_VA2.csv`, SHA-256:
  `aadf089c6050c89c0671b7fa7f8e16ad41fa28c8e165ee3a3503f6f07e6e56dd`
- `figures/skr_vs_mb_fixed_zeta30_VA2.pdf`, SHA-256:
  `563119f3560fd5d740362caf2f803c76a2aa82bef3a05f48f0a3c40fce7bb732`
- `figures/skr_vs_mb_fixed_zeta30_VA2.png`, SHA-256:
  `f9a9657a0bd650fe707f12ef5b0a50bbc1701e791437f2aae1fed768f0e7a874`
- Producer: `scripts/run_cached_mb_cw_new_channel.py`, SHA-256:
  `45941de275d26bff57f21968964ffcc471f14dc3eda3b936fbf5bf9d1585e76d`
- Supplied C,w table: `results/mb_nu_threshold_va2/mb_nu_threshold_va2_refined.json`.

### Scope limitations

The supplied C,w rows are historical source-moment evidence under the prior
MB convention and precision policy; they were not recomputed for the new raw
channel realization. This result is therefore a conditional diagnostic, not
a newly certified baseline selection or publication result. The fixed AO phase
fixture uses `C_n,phase^2=1e-16`; production `tau_zen` remains unresolved in
configuration and the lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

## EVID-0085 - MB C,w sweep rebound with reduced phase turbulence strength

Date: 2026-09-25

Status: SUPERSEDED_INVALID_COMMON_ENSEMBLE; DIAGNOSTIC_ONLY

### Claim

EVID-0084 was rebound with the user-selected diagnostic phase turbulence
strength `C_n,phase^2=9.4e-18 m^-2/3`. The channel, supplied ten C,w rows,
`tau_zen=0.92`, `zeta=30 deg`, `V_A=2`, AO `0.95`, and beta `0.95` were held
fixed. All ten rows passed the same PMF, VA, covariance, MI, and Holevo checks.

The resulting `epsilon_eff` is `0.029382316951626387`. All SKRs are positive;
the maximum is at `nu_MB=0.20` with
`K=0.00004194428949251256` bits/symbol.

### Evidence and provenance

- `results/mb_sweep_fixed_zeta30_VA2.csv`, SHA-256:
  `95df645156d14cc3beadd1c63b0b9a6b533fbb3ac1dc05a9819cdbccc0bdfaa1`
- `figures/skr_vs_mb_fixed_zeta30_VA2.pdf`, SHA-256:
  `27a5a574799887adcb1e5942956067f79835d41883688f303d7b2a878870aed5`
- `figures/skr_vs_mb_fixed_zeta30_VA2.png`, SHA-256:
  `fb96d5324633bfa31a4ff3a5d36916cf941dd946c63ba3fee8f49266f559f001`
- Producer SHA-256:
  `4df50ac8a154bc7a8e89753ca9c66c2c606a065e6988c5ca836d2e68e616ca54`

### Limitations

The C,w rows remain supplied historical source moments and were not recomputed
under the new phase value. This remains a conditional diagnostic, not a
production MB baseline selection or publication result. Production phase
configuration remains null/unresolved.

## EVID-0086 - Adam plus central finite-difference diagnostic

Date: 2026-09-26

Status: CURRENTLY_VERIFIED_PASS FOR SYNTHETIC TEST; PHYSICAL TEST NOT RUN

### Claim

A new diagnostic runner exercised the same central finite-difference, sigmoid
chain rule, minimize-`-K` sign, Adam update, and rollback implementation on the
known synthetic objective. From `(nu,V_A)=(0.10,2.0)`, it reached
`(0.1702060383,2.201044144)` after 80 iterations, increasing the objective
from `-0.0249` to `-5.8757e-7`. The `dK/dnu` check at `(0.15,2.0)` was stable
at approximately `0.04` for `h={0.01,0.005,0.001,0.0005}`.

Physical Test 2 was not run: the requested 59-point dense grid and FD stencils
lack exact ensemble-matched C,w at 52 grid points and all requested stencil
neighbors. Interpolation/substitution was deliberately rejected. Therefore
joint physical Test 3 was also not run.

### Evidence and provenance

- `scripts/diagnose_mb_va_adam.py`, SHA-256:
  `4518377caf2ef5d56d93d01f972956752629f1d2a15f40b1bc71150772925788`
- `results/diagnostic_mb_va_adam/synthetic_adam_trace.csv`, SHA-256:
  `1caba1175922d6c7a98c59fa6a5d7e51f61aaadf91379b3e10ef4d780cc4d62b`
- `results/diagnostic_mb_va_adam/diagnostic_report.json`, SHA-256:
  `94977f115c65d4a867d1c397452630b74aceca0c07142511b49fa3fd375fdc3f`
- Focused diagnostic regression: 1 test passed.

### Interpretation

The optimizer machinery appears functional on the synthetic objective. No
claim is made that it optimizes the physical SKR, and no physical optimum,
baseline selection, training authorization, or publication result follows.

## EVID-0087 - Exact common-ensemble MB evaluator and bounded TEST2 readiness

Date: 2026-09-27

Status: CURRENTLY_VERIFIED_PASS FOR EVALUATOR/COARSE LANDSCAPE; FD FAILED; TEST2 NOT RUN

### Claim

`scripts/run_exact_mb_test2.py` now evaluates one physical MB ensemble through
MI, exact C4-Gram source moments, full-interval Holevo, and raw SKR. It enforces
`nu_mb_repo=42.5*nu_mb_raw`, hashes exact binary64 probabilities, amplitudes,
and declared `V_A`, and asserts that the MI, source-moment, and Holevo hashes
are identical. Exact-source cache keys additionally bind the convention,
source implementation hashes, numerical settings, and precision ladder. No
C,w interpolation or nearest-nu lookup is present.

At `V_A=2`, `tau_zen=0.92`, `zeta=30 deg`, `eta_AO=0.95`, and
`C_n,phase^2=9.4e-18 m^-2/3`, the seven-point exact coarse landscape is:

| nu_raw | I_AB | C | w | chi_BE | raw SKR |
|---:|---:|---:|---:|---:|---:|
| 0.10 | 0.00042842019939310917 | 1.4141975446461088 | 3.538218842527366e-05 | 0.0003322232140663406 | 7.477597535711312e-05 |
| 0.13 | 0.00043072331515805475 | 1.4142120065471502 | 3.6250314541869922e-06 | 0.0003291386390917861 | 8.004851030836592e-05 |
| 0.14 | 0.0004309175142386934 | 1.414212851188367 | 1.6856391238553004e-06 | 0.00032868367480354266 | 8.068796372321605e-05 |
| 0.15 | 0.000430916803569481 | 1.414213237782491 | 7.818684597230892e-07 | 0.00032837360185977715 | 8.099736153122978e-05 |
| 0.16 | 0.00043076173163427713 | 1.4142134144018956 | 3.618335204129278e-07 | 0.00032816236469268567 | 8.106128035987757e-05 |
| 0.17 | 0.000430485164097405 | 1.4142134949830283 | 1.6709139201083476e-07 | 0.00032801854487995996 | 8.094236101257479e-05 |
| 0.20 | 0.000429166963560057 | 1.4142135560377151 | 1.62655009052083e-08 | 0.00032780900654927336 | 7.989960883278077e-05 |

The coarse numerical maximum is `nu_raw=0.16`; it is not a continuous optimum
or baseline selection. Known exact rows at 0.10, 0.15, and 0.20 matched. The
prior 0.173421 terminal audit was not imported because it had no hash-bound
cache artifact.

The exact FD check around 0.16 failed readiness. For `h=0.01`,
`dK/dnu=-2.7500259327498024e-06` with paired CRN stderr
`2.3106529029621325e-04`. For `h=0.005`,
`dK/dnu=-3.42140000064565e-06` with stderr
`2.313213344921552e-04`. Both derivatives are unresolved and the two rows do
not meet the frozen local stability tolerance. Adam TEST2 therefore remained
`NOT RUN`; TEST3 remained `NOT RUN`.

### Historical correction

EVID-0084/EVID-0085 used raw-grid C,w rows but passed raw `nu` directly to the
repository canonical PMF. Their MI and source moments came from different
ensembles. Those cached-sweep SKRs are now
`SUPERSEDED_INVALID_COMMON_ENSEMBLE` and cannot support comparison or baseline
selection. The historical artifacts are preserved.

### Evidence and provenance

- `scripts/run_exact_mb_test2.py`, SHA-256:
  `645b2792b0d9eb38609d4e94a165f94b8a927f3d18997671099c4057bc21b2d4`
- `tests/test_exact_mb_test2.py`, SHA-256:
  `6cf5077f53e623f026f7c7fb7f18887c03ade1e63dd418dc66c2df13163fc775`
- `results/exact_mb_test2/run_report.json`, SHA-256:
  `48878f3e9783c465e3001ede06070a7a44e1d8910e06ecbe28434c4e26caadd7`
- `results/exact_mb_test2/coarse_landscape.csv`, SHA-256:
  `07b4c26636344fa5482a6e7dcb41c93ef9f7a89d92c28f2a9a0d70f12f841370`
- `results/exact_mb_test2/finite_difference.json`, SHA-256:
  `e0afe0a3735ce77fc5d440daa6b0b223a3808967871b8e7e0b936128a023dc38`
- Focused verification: 5 tests passed; `py_compile` passed.

### Scope

This is a bounded diagnostic under a conditional channel fixture. It changes
no source-moment mathematics, Adam implementation, security functional,
physical channel model, lifecycle gate, or baseline selection.

## EVID-0095 - Historical exact C,w distance envelope diagnostic

Date: 2026-09-29

Status: CURRENTLY_VERIFIED_PASS FOR HISTORICAL-EXACT DIAGNOSTIC; NOT FINAL FIGURE

Using only current-compatible exact C,w rows from EVID-0094, the distance
diagnostic evaluated 8 Uniform candidates and 30 MB pairs with
`0.05 <= nu_raw <= 0.20`. No new C,w/AP/Fock/Gram calculation was run.

The channel/phase fixture was explicit and recorded in the report:
`tau_zen=0.92`, `C_n,phi^2=9.4e-18`, `eta_AO=0.95`, and
`T_eff=<sqrt(T_raw)>^2`; primary Holevo used `maximize_full_interval=False`.

Results:

```text
Uniform:       no sign change over 19--100 km; SKR remains negative
MB with AO:    bracket [31,33] km; linear estimate 31.409924920888173 km
MB without AO: no sign change over 19--100 km; SKR remains negative
```

The MB AO winner changes V_A with distance (for example, `V_A=2.15` at
19 km, `V_A=1.3833230303` near the zero crossing, and
`V_A=0.7416615151` from 37 km onward), while `nu_raw=0.20` remains the
winning historical MB parameter on the evaluated envelope.

This remains a diagnostic precursor: Uniform V_A coverage is sparse and not
globally optimized, PCS is represented by MB only, and Binomial has no safe
current-compatible exact C,w.

### Evidence and provenance

- `scripts/run_historical_exact_skr_vs_link_distance.py`, SHA-256:
  `aebcf0e39a285dc2c999fdced5fa7eba8028cba0c3611301b5c6b3c511880d94`
- `results/skr_vs_link_distance/historical_exact_distance_plot.png`, SHA-256:
  `0cc2e5b62bd64a7944a28316e1466c0fdf315f44f42dbba27651f2974e5011bf`
- `results/skr_vs_link_distance/historical_exact_distance_plot.pdf`, SHA-256:
  `9b9f05a5bf85613bfcbdeb176f6d603ba53803d6c67b1da11db5d0d17e92ada0`
- `results/skr_vs_link_distance/historical_exact_operation_distance_summary.csv`, SHA-256:
  `1bb3df27ee3f2040dd626180448a2dadba6d4601a249fb8346f3d5837bf51474`
- `results/skr_vs_link_distance/historical_exact_distance_report.json`, SHA-256:
  `0f421a9b75a027c61d2938039f7e2742bf1420fc124a2ae2bd54ab4e6ee1d1e6`

## EVID-0094 - Historical C,w source-moment inventory and reuse audit

Date: 2026-09-29

Status: CURRENTLY_VERIFIED_PASS FOR READ-ONLY AUDIT; NO NEW SOURCE MOMENTS

The repository-wide audit searched structured text artifacts, CSV/JSON/YAML
records, source/cache directories, historical summaries, checkpoints, and
binary metadata without invoking the AP/Fock/Gram evaluator. It found:

```text
C,w records indexed:                 6876
hash-identifiable unique hashes:       77
unhashable C,w records:              6547
duplicate hash groups:                 75
current source-semantics exact rows:   79 (71 MB, 8 Uniform)
known superseded/wrong-AP-w rows:     148
```

The current `run_skr_vs_link_distance.py` roster contains 162 planned
family/parameter/V_A combinations; 146 are feasible ensembles under the
current peak constraint. Seven have safe current hash-bound source matches:
three Uniform rows and four MB rows. There are no safe Binomial matches. Thus
historical recovery covers `7/162 = 4.32098765%` of the planned combinations
(`7/146 = 4.79452055%` of feasible combinations) without new C,w work.

The seven current distance-roster matches are:

```text
Uniform: V_A = 0.1, 0.6, 4.0
MB:      (nu_raw,V_A) = (0.10,0.1), (0.10,4.0), (0.20,0.1), (0.20,2.1)
Binomial: none
```

Seventy-five duplicate groups show repeated source-only C,w copies across
summaries/distance-or-optimization artifacts; every audited duplicate group
has one unique C and one unique w (`max abs delta C = 0`, `max abs delta w = 0`).
This supports treating C,w as ensemble-bound rather than distance-bound, but
does not authorize migration of any historical row with missing or superseded
semantics.

### Reuse boundary

- `SAFE_EXACT_REUSE`: only the seven current hash-bound roster matches.
- `SAFE_AFTER_HASH_RECONSTRUCTION`: none.
- `NEEDS_ONE_POINT_VALIDATION`: historical records with partial metadata; not
  imported into the active cache.
- `UNSAFE_SEMANTICS_MISMATCH`: 148 rows carrying superseded/wrong-AP-w status,
  including the old cached Uniform/Binomial/MB smoke artifacts.
- `NO_MATCH`: the remaining current candidates.

### Evidence and provenance

- `scripts/audit_historical_source_moments.py`, SHA-256:
  `21f7eafbf4603f163773a97b28a4f89c09e4492c292e3a1c68a0893c76f89d82`
- `results/skr_vs_link_distance/historical_source_moment_audit.csv`, SHA-256:
  `a135056fdd33439911a490b617b5f4ba9d70ac423af1bb93e4052a8aa2e04269`
- `results/skr_vs_link_distance/historical_source_moment_matches_current.csv`, SHA-256:
  `17ad3e71d2d70c65e2bea672c29bb5a4cb7aaa7442d033d8ec1a4b9234a3b6a7`
- `results/skr_vs_link_distance/historical_source_moment_duplicates.csv`, SHA-256:
  `079cd22c72794bc402c437c0d6637ba36eaa41328f4448c3123d32a922ef3edd`
- `results/skr_vs_link_distance/historical_source_moment_audit.json`, SHA-256:
  `d2d9bad14f933b15ddbb60d5d9fd6a701c9d2102190f5dfa9e6dbf987aaa7d06`
- `scripts/report_historical_mb_exact_pairs.py`, SHA-256:
  `e06a0647776873fd62ca2b23646bc883ef5caac9f19811e1bda57b02a480ea36`
- `results/skr_vs_link_distance/historical_mb_exact_pairs.csv`, SHA-256:
  `e87e7f5a3c278f2a2a73bddc3c1a3a5e6ccbcb2e856aeb9c3d14d8d9cfd31e7e`
- `results/skr_vs_link_distance/historical_mb_exact_nu_summary.csv`, SHA-256:
  `51a50140da44ac48ceaf29560f6cfc2fad07019ff5da58e5bb0b8e3522b43b55`

No active exact cache was modified. No new C,w, AP/Fock/Gram evaluation,
training, baseline selection, or publication-scale run occurred.

## EVID-0093 - Exact AP coverage batch with fail-closed timeout ledger

Date: 2026-09-28

Status: BLOCKED_BY_ENVIRONMENT; GLOBAL OPTIMUM UNRESOLVED

The authorized exact AP coverage runner processed the high-priority local,
boundary, and uniform rosters using the shared hash-bound source cache. It
preserved the frozen channel, positive-PMF MB convention, V_A-dependent noise,
deterministic GH MI, exact C4/AP source moments, full Holevo, and common
ensemble identity. No interpolation, surrogate, Monte Carlo production MI,
Adam, or model/security change was used.

The completed exact coverage after the batch is:

```text
global grid:   19 / 143 exact
local mesh:    26 / 59 exact
boundary:       9 / 18 exact
uniform:        8 / 43 exact
cache files:   76 exact source JSON files
```

The remaining AP jobs failed closed or remain absent. The source path has a
fixed one-hour subprocess timeout (`timeout=3600` in
`src/cvqkd/gram_moments.py`); completed failures report
`full-support fallback failed closed: fallback timeout`. The runner now emits
per-stage `*_failed_or_incomplete.csv` ledgers and keeps all successful source
files restartable in the shared cache.

The best exact interior point remains:

```text
(nu_raw,V_A) = (0.24,1.95)
SKR          = 2.1544608008872113e-05
P_peak       = 26.325014686064186
```

The best exact boundary point currently available is:

```text
nu_raw       = 0.275
V_A          = 1.939393833980765
SKR          = 2.1507318654867557e-05
P_peak       = 30.0
```

The best exact uniform point currently available remains `V_A=0.1` with
`SKR=-4.485409326324686e-05`; it is not an optimized uniform baseline.
Therefore the classification remains `GLOBAL_OPTIMUM_UNRESOLVED` and no
boundary scalar refinement or baseline gain claim is valid.

### Evidence and provenance

- `scripts/run_joint_mb_va_ap_coverage.py`, SHA-256:
  `bae177f79fdb5790f3cb4b0b354edb53eb74eace10e9086cce7d82e507ff733c`
- `results/joint_mb_va_global/run_report.json`, SHA-256:
  `38c803ce37174de555f604d2eec38b48a4f3cd068f6ae41b3c0023c13e9cf227`
- `results/joint_mb_va_global/global_landscape.csv`, SHA-256:
  `d184d35f96bf3739d9e04b95dedc08d686bf149752d0a55ea2a17efa761767b4`
- `results/joint_mb_va_global/boundary_search.csv`, SHA-256:
  `077e4d79ffc15f2c82a29638678eef43364c580991e6b722430fc697b226ae02`
- `results/joint_mb_va_global/uniform_optimized_baseline.csv`, SHA-256:
  `bf59204a7bbeb4d1e27a3b4d60d868d2e3c511f370413cb78d13b6a2b62bb464`
- `results/joint_mb_va_global/ap_coverage/local_report.json`, SHA-256:
  `bb69aed93bc94f78b7272110de5afd30e132e0ae23764b12f461238d90f5c031`
- `results/joint_mb_va_global/ap_coverage/local.csv`, SHA-256:
  `af291a9f83410d8f0b1dcad834a39a1e3915052a1d1031c4de7f21282f47808c`
- `results/joint_mb_va_global/ap_coverage/local_failed_or_incomplete.csv`, SHA-256:
  `003d75de01f2e21a72fb6f0f5331a98a3768d0f269b70448f2fe6c9b5663144c`
- `results/joint_mb_va_global/ap_coverage/ap_batch_timeout_summary.json`, SHA-256:
  `6b67d48013bbeb36b78316a7e9c9f45e1d60842fc197dc434e41c4b4a8e68d66`
- `results/joint_mb_va_global/ap_coverage_boundary/boundary_report.json`, SHA-256:
  `277b01f6577632d214db7c9f33e4838e374d40721c2200a5f6edd8c4a6b5e50b`
- `results/joint_mb_va_global/ap_coverage_boundary/boundary.csv`, SHA-256:
  `ced0f31666f0f49a443d78f15c4244beca9c569705ad9b6a32ce188f1eb70f9f`
- `results/joint_mb_va_global/ap_coverage_boundary/boundary_failed_or_incomplete.csv`, SHA-256:
  `943080f16165f80a761ad2cdc29d489803e9515682364daa833bfdd71a004733`
- `results/joint_mb_va_global/ap_coverage_uniform/uniform_report.json`, SHA-256:
  `7d92d8bd1d47264e50a2535e8bd8155ee543643206e1b4a7ec7561332022e2b0`
- `results/joint_mb_va_global/ap_coverage_uniform/uniform.csv`, SHA-256:
  `b8ae1a66220747a92b824398ed73d28280fac017a9e54cb84ee7dfe74eeee388`
- `results/joint_mb_va_global/ap_coverage_uniform/uniform_failed_or_incomplete.csv`, SHA-256:
  `04e839f9f0a547ab9748c118b4e6b53c4512dc2db40a46421ec4b15fbf903776`

15 focused tests passed (9 exact-MB/reconciliation and 6 global-joint), and
the AP coverage runner compiled. No physical/security equation, precision
ladder, peak limit, PMF positivity rule, or lifecycle state changed.

## EVID-0092 - Fail-closed global joint MB/V_A coverage diagnostic

Date: 2026-09-27

Status: CURRENTLY_VERIFIED_PASS FOR CACHE-BOUND DIAGNOSTIC; GLOBAL OPTIMUM UNRESOLVED

The authorized follow-up ran a deterministic feasible-domain cache-bound scan
for the exact joint objective. It retained the frozen `nu_repo=42.5*nu_raw`
MB convention, recomputed `epsilon_total=epsilon_base+c_phi*V_A`, used
deterministic GH MI and exact hash-bound C4/AP source moments, and preserved
the common MI/source/Holevo ensemble. No interpolation, surrogate, Gaussian
capacity, or Adam was used.

The runner emitted the required global artifacts, but deliberately stayed
cache-only because an exact source-moment miss is not silently substituted.
Coverage is:

```text
global feasible grid: 143 requested / 15 exact
boundary grid:        18 requested / 5 exact
uniform scan:         43 requested / 5 exact
fresh AP points:       0
classification:        GLOBAL_OPTIMUM_UNRESOLVED
```

The best exact point available across the prior joint landscape/local
refinement and this diagnostic remains:

```text
(nu_raw,V_A) = (0.24,1.95)
SKR          = 2.1544608008872113e-05
I_AB_GH      = 3.5845686947766353e-4
chi_BE       = 3.189894179949082e-4
P_peak       = 26.325014686064186
```

The best exact boundary point currently available is `(0.25,2.133332719960486)`
with `SKR=2.1311057548123425e-05`; the best exact uniform point currently
available is `(nu_raw,V_A)=(0,0.1)` with negative `SKR=-4.485409326324686e-05`.
Neither is a certified global boundary or optimized uniform baseline because
the requested surrounding exact points are missing.

Gauss-Hermite orders 8, 16, 32, and 64 agree at the retained targets to
absolute differences no larger than `1.7763568394002505e-15` in the emitted
convergence artifact. The 6 focused tests pass; compilation and
`git diff --check` pass.

### Evidence and provenance

- `scripts/run_joint_mb_va_global_certification.py`, SHA-256:
  `4d73d6cf62c3a159b9be86193c9f42460fcbb9a71a6a2ff27e8fbb8823111778`
- `scripts/run_joint_mb_va_optimization.py`, SHA-256:
  `50a3e2b2d29c6bffb6b7ca95fd6a06e76e36675a0cfc7a4843ca184b58118f06`
- `tests/test_joint_mb_va_global_certification.py`, SHA-256:
  `707e9ff7d906f6adc5bcb087c72a644fe85fc265293f286e152dcfb196a6e316`
- `results/joint_mb_va_global/run_report.json`, SHA-256:
  `d2b5fb0f1eb7c8ae98b5ca386a883b9c1bff0c7aa8ab070435b9598e7045d7a7`
- `results/joint_mb_va_global/global_landscape.csv`, SHA-256:
  `a31007ffa9dd16c86f4a8434513dcc8470495abec3583a50abc4da2a243bc7b3`
- `results/joint_mb_va_global/feasible_boundary.csv`, SHA-256:
  `e755f0ce697e496daa65c943a73949007db568dad4581de2dee0ad228c7fe96c`
- `results/joint_mb_va_global/boundary_search.csv`, SHA-256:
  `0f30db2964fec0eed13e36e8430b6a78d7932607ab4162001ba2eea416bed75c`
- `results/joint_mb_va_global/interior_search_log.csv`, SHA-256:
  `fea7714606a7011436dd44fd00d567f48a43e63cbc22b6400661a856febd3001`
- `results/joint_mb_va_global/uniform_optimized_baseline.csv`, SHA-256:
  `a9c7a93c6c45518e90034d1094a37577c1238edfd7a8da1d85c8d1b935bf210`
- `results/joint_mb_va_global/local_refinement.csv`, SHA-256:
  `65474704c8f529801669cc7697d84297fb1858b7420c0383cd20937369e1edc8`
- `results/joint_mb_va_global/optimum_certification.csv`, SHA-256:
  `b3e0945c012b366775bd7f0845a214ed760fa5bf71ade1c4118f306891ffa35`
- `results/joint_mb_va_global/objective_decomposition.csv`, SHA-256:
  `ce5dbac070860cea2298b910a58d18d68d72e915a9aa6c2ca33095d06bb937fa`
- `results/joint_mb_va_global/gh_convergence.csv`, SHA-256:
  `054d224259ae0493498dfca5cee2ac37521665f5d06b4216595a3bd38142c0a6`

No physical/security equation, peak limit, PMF positivity rule, lifecycle
state, or baseline-selection claim changed.

## EVID-0091 - Authorized exact joint MB/V_A landscape and local refinement

Date: 2026-09-27

Status: CURRENTLY_VERIFIED_PASS FOR JOINT LANDSCAPE; GLOBAL OPTIMUM UNRESOLVED

The authorized joint stage evaluated the curved feasible region
`V_A,max(nu)=min(V_A_config_max, 2*n_peak*m2(nu)/|x_max|^2)` with deterministic
GH MI, V_A-dependent post-action noise, exact hash-bound C4/AP source moments,
and full-Z Holevo. No interpolation, surrogate, or Adam was used.

The sparse 25-point grid's best row was near `(nu_raw,V_A)=(.20,2.025)` with
`SKR=2.14336794e-05`. Exact local refinement found

```text
(nu_raw,V_A) = (0.24,1.95)
SKR          = 2.1544608008872113e-05
I_AB_GH      = 3.5845686947766353e-4
C            = 1.3876689082607805
w            = 1.0292981533840356e-9
Z_star       = 0.04430689348631826
chi_BE      = 0.0003189894179949082
epsilon_total=0.02911275902783573
peak_photon  = 26.325014686064186
```

The local stencil has lower SKR at `nu=.23,.25` with `V_A=1.95` and at
`V_A=1.925,1.975` with `nu=.24`. This supports a local interior candidate,
not a global optimum. The sparse global domain and uniform optimized baseline
are not fully certified.

The fixed-V_A=2 MB sweep is only a diagnostic slice: changing V_A materially
changes MI, phase noise, peak feasibility, C,w, and Holevo.

The author authorization is recorded in
`results/exact_mb_asymptotic/author_authorization.json`; global publication
lifecycle remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

### Evidence and provenance

- `scripts/run_joint_mb_va_optimization.py`, SHA-256:
  `7589d10311f62e10d2065f00f0a9643860c4b021dde162cdc50748c4708a100f`
- `scripts/run_joint_mb_va_local_refinement.py`, SHA-256:
  `8f01b4362f688d7c170dd4c6110824dfcb1829a48ae308b9d396aba894fea997`
- `results/joint_mb_va/run_report.json`, SHA-256:
  `d1bb963343216014a47fb3c949ae0228815668c885a2875941a6d5bfebfa7cad`
- `results/joint_mb_va/feasible_boundary.csv`, SHA-256:
  `47b88082288f58a6fdd4f23b7b3189b2c55b0582f49b98b56e82442689c1c67b`
- `results/joint_mb_va/joint_landscape.csv`, SHA-256:
  `4998143831eb0a10625c41dd619c7e4ead6c3aace6e875e4219e7905a3c7365a`
- `results/joint_mb_va/local_refinement.json`, SHA-256:
  `d3742a4bf340d52899139acc9e107c6920c155214ca2eaaa96c4a3882a0f7d65`
- Focused joint verification passed; no physical/security equations changed.

## EVID-0090 - Authorized exact-MB boundary/asymptotic landscape

Date: 2026-09-27

Status: CURRENTLY_VERIFIED_PASS FOR AUTHORIZED SUB-STAGE; FINITE OPTIMUM UNRESOLVED

### Authorization

The author explicitly authorized `EXACT MB OPTIMIZATION AND ASYMPTOTIC
CERTIFICATION` only. Publication-scale runs, physical/security model changes,
Adam, interpolation, surrogates, and broader optimization remain excluded.
The authorization is recorded in
`results/exact_mb_asymptotic/author_authorization.json`; the global lifecycle
remains `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

### Extended finite-positive-PMF landscape

Exact hash-matched source moments and deterministic GH MI were evaluated at
`nu_raw={0.20,0.22,0.25}`. SKR continued increasing:

| nu_raw | C | w | Z_star | chi_BE | SKR | H_X | N_eff |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 1.4142135560 | 1.62655e-08 | 0.0451540702 | 3.278090e-04 | 2.145554e-05 | 5.4161 | 42.70 |
| 0.22 | 1.4142135610 | 3.46869e-09 | 0.0451543360 | 3.277579e-04 | 2.150663e-05 | 5.2786 | 38.82 |
| 0.25 | 1.4142135618 | 1.60865e-09 | 0.0451544087 | 3.277439e-04 | 2.152061e-05 | 5.0942 | 34.16 |

At `nu_raw=0.30`, the unchanged hard peak constraint rejects the normalized
ensemble because `max|alpha|^2=33.75000034 > n_peak=30`. The same fail-closed
physical boundary rejects `.35`, `.40`, and `.50`; the raw-to-repo helper was
expanded to accept those finite nonnegative parameters so this is not an
artificial parameter-range stop.

No turnover was found before the physical boundary. A finite interior bracket
was not established; no bounded scalar optimizer was run.

### Asymptotic reduced-support diagnostic

The actual minimum-energy shell contains four points with raw coordinates
`(+-0.5,+-0.5)`. Under fixed `V_A=2`, the reduced-support diagnostic becomes
the QPSK-like physical geometry `(+-1/sqrt(2),+-1/sqrt(2))` with scale
`sqrt(85)`. A separate dense-Fock cutoff-64 diagnostic returned
`C=1.25985255`, `w=0.11873224`, `Z_star=0.03889244`,
`chi_BE=0.00124983`, and `SKR=-9.00561e-4`.

This is explicitly an `ASYMPTOTIC_DIAGNOSTIC_NOT_PRODUCTION_FINITE_NU` result.
It is not substituted for the strictly positive-PMF production C4/AP path.
The discrepancy from the finite-positive-PMF trend is retained as a support-
boundary discontinuity question; no asymptotic K-infinity claim is made.

### Evidence and provenance

- `scripts/run_exact_mb_asymptotic.py`, SHA-256:
  `d7993edb8f91db94ebe3222e76cb026ee85e9d954f5f153850e10d35713dae1c`
- `results/exact_mb_asymptotic/author_authorization.json`, SHA-256:
  `6a69ed33ec08fb02ac4dea99f25c9ddbd067bf886dac0e5ca30bdebca69b5be6`
- `results/exact_mb_asymptotic/extended_landscape.json`, SHA-256:
  `9f04348f55b3b7752f03da3c586a34baa89c65d76afba5ab3782ce4e71911442`
- `results/exact_mb_asymptotic/extended_landscape.csv`, SHA-256:
  `2302ae130efcd1ab2fb37947168b045c164671335531f7891c7c93e546d3d3c6`
- `results/exact_mb_asymptotic/asymptotic_four_state_diagnostic.json`, SHA-256:
  `d8e18dd368b9b597866805453599eedbd067bf886dac0e5ca30bdebca69b5be6`

## EVID-0089 - Same-point MI reconciliation and deterministic-SKR coarse correction

Date: 2026-09-27

Status: CURRENTLY_VERIFIED_PASS; RECONCILIATION_DIAGNOSTIC_ONLY

### MI reconciliation

The old seven-point coarse MI values were recomputed using the same physical
ensemble hashes, PMF, amplitudes, `T`, `epsilon_total`, `sigma_c2`, and
heterodyne convention as the deterministic GH evaluator. The old 2048-sample
means reproduced to floating-point precision. The old coarse MI variation was
not statistically resolvable: the maximum reconstructed deviation was
`2.742` standard errors, so the historical MI column is classified
`STOCHASTIC_COARSE_ONLY`.

The independent 65536-sample MC cross-check agrees with GH; the maximum
`(I_MC-I_GH)/stderr` magnitude is `0.3857`. The fixed-V_A low-SNR leading
term is nearly invariant across MB shaping: `I_AB_GH` stays approximately
`0.0003676468876` while entropy, fourth moment, C,w, and Holevo vary.

### Corrected deterministic-SKR coarse values

Replacing old stochastic MI with deterministic GH MI while retaining only
hash-matched C,w/Holevo rows gives:

| nu_raw | old SKR | deterministic SKR |
|---:|---:|---:|
| 0.10 | 7.4775975e-05 | 1.7041329e-05 |
| 0.13 | 8.0048510e-05 | 2.0125904e-05 |
| 0.14 | 8.0687964e-05 | 2.0580868e-05 |
| 0.15 | 8.0997362e-05 | 2.0890941e-05 |
| 0.16 | 8.1061280e-05 | 2.1102179e-05 |
| 0.17 | 8.0942361e-05 | 2.1245998e-05 |
| 0.20 | 7.9899609e-05 | 2.1455537e-05 |

The deterministic coarse maximum moves to `nu_raw=0.20`; this remains a grid
diagnostic, not a continuous optimum.

### Point-evaluator readiness and lifecycle boundary

The existing common evaluator can create arbitrary exact MB ensembles and
compute C,w,Z*,chi_BE through the exact cache/AP path, so
`FULL EXACT SKR POINT EVALUATION: READY`. A Holevo derivative is not required
for a derivative-free bounded scalar search. That search was nevertheless not
run because optimized-MB search/baseline selection is not authorized by the
current lifecycle state `NOT_READY_FOR_PUBLICATION_SCALE_RUNS`.

### Evidence and provenance

- `scripts/run_exact_mb_reconciliation.py`, SHA-256:
  `cfde6563ba9aeb61a2d445e13a368ce87982697ca5c74dabc5213e6f3952365a`
- `tests/test_exact_mb_reconciliation.py`, SHA-256:
  `3eaa8e2601fb52be127b87cf71147298179ba4a4a313ead0ff26fe98d3bac1be`
- `results/exact_mb_reconciliation/run_report.json`, SHA-256:
  `834a100f547e091800b96763fb97a236a67dc1ff6e719ac639ff511a32bd6e2f`
- `results/exact_mb_reconciliation/same_point_reconciliation.csv`, SHA-256:
  `74d9837cfae3c3ac1a13d635fd39a9045b179d512d8b08a3222e76ce6f31388b`
- `results/exact_mb_reconciliation/low_snr_diagnostics.json`, SHA-256:
  `5374c34a88b0842b1432ac8e995cca84656fa8b50bb8e369b239d2dc4d6a9376`
- `results/exact_mb_reconciliation/wide_gradient.json`, SHA-256:
  `94187fa17cef4c53727f73b6be286ca06ed5bbf4889bce6d39452148801a8cad`
- Focused verification: 15 tests passed; `py_compile` passed.

## EVID-0088 - Deterministic Gauss-Hermite MI and raw-nu autodiff certification

Date: 2026-09-27

Status: CURRENTLY_VERIFIED_PASS; DETERMINISTIC_MI_CERTIFIED; DIAGNOSTIC_ONLY

### Claim

The repository now has a deterministic float64 mutual-information evaluator in
`src/cvqkd/mutual_information.py`. It uses the existing conditional complex
Gaussian likelihood and Gauss-Hermite quadrature, with no random channel-noise
samples. The existing Monte-Carlo evaluator remains unchanged for independent
cross-checking.

The certified chain is

```text
nu_raw -> nu_repo=42.5*nu_raw -> canonical MB PMF
-> probability-dependent physical amplitude normalization
-> deterministic I_AB -> dI_AB/dnu_raw
```

The actual 256-state ensemble is exactly Cartesian 16-PAM x 16-PAM and its MB
PMF factorizes. Full 2-D deterministic MI and the exact 2x1-D product path
agreed at all tested `nu_raw={0.10,0.15,0.16,0.17,0.20}`; the largest absolute
difference was `2.702211284594247e-15`. The selected smallest converged
quadrature order was `N_GH=8` over tested orders `8,16,24,32,48,64`.

Autodiff derivatives at `nu_raw={0.15,0.16,0.17}` agreed with central
differences through `h=1e-4` under absolute tolerance `1e-9`; the derivative
is numerically near zero in this very-low-transmittance fixture, so relative
error is not used at the near-zero rows. The analytical PMF derivative and the
raw-to-repo factor `42.5` also passed.

The independent MC cross-check used the existing evaluator, the same five CRN
seeds, and `65536` samples per symbol only for validation. The largest
absolute GH/MC difference in standard-error units was `0.3857`.

### Required boundary

No C,w interpolation was added. No Holevo/security equation, phase model,
channel model, Adam implementation, or common-ensemble contract was changed.
The full-SKR bounded search and Adam remain `NOT RUN`; optimized-MB search is
still lifecycle-gated and this result does not select a baseline or continuous
optimum.

### Evidence and provenance

- `src/cvqkd/mutual_information.py`, SHA-256:
  `4c7d38d7f796dde0e24155117d17ca5758e9561527f4acb29fc24d9bb7e947b4`
- `scripts/run_exact_mb_test2a.py`, SHA-256:
  `946311e82e79a08803307b270b4de2df83ef026f4d27a713e96e6da868cbafd2`
- `tests/test_exact_mb_test2a.py`, SHA-256:
  `5049a2c2ec5f5a9b423e2ab41cc395cefb6a86765f6d929530714da5fcdc1c57`
- `results/exact_mb_test2a/run_report.json`, SHA-256:
  `abebb82fcf3090d8cac32f7d2fed13d370465972a4e4250238b728f12e2fba3a`
- `results/exact_mb_test2a/gh_convergence.csv`, SHA-256:
  `f96e8da220e5486b6e1f0f9763919aec0f4ae38cfc0d5e4d495d36c55ae18997`
- `results/exact_mb_test2a/autodiff_vs_fd.csv`, SHA-256:
  `63bcf5a42a2ff99b7b60352acf8f81a7e9de40c94b82f7d8f26cc233bde5c7e7`
- `results/exact_mb_test2a/mc_vs_gh.csv`, SHA-256:
  `4ebda74fb20b3386d26142dfa303aee6691f272eafb0ff0f197aa4ee4c7f98a4`
- Focused verification: 13 deterministic-MI/mutual-information tests passed;
  `py_compile` passed.
## EVID-0096 - Historical exact receiver-aperture sensitivity stop diagnostic

Date: 2026-09-29

Status: CURRENTLY_VERIFIED_PASS FOR APERTURE STOP DIAGNOSTIC; FULL SWEEP NOT RUN

Using only the audit-approved historical exact source moments, the diagnostic
tested receiver diameters `0.08, 0.10, 0.12, 0.14, 0.16 m` at the minimum
physical distance `L=19 km`. It evaluated 8 Uniform candidates and 30 MB
candidates with `0.05 <= nu_raw <= 0.20`; no new C,w/AP/Fock/Gram calculation
was run and no candidate evaluation failed.

The active fixture remained `tau_zen=0.92`,
`C_n,phi^2=9.4e-18`, `eta_AO=0.95`, `beta=0.95`,
`epsilon_ch=0.0186`, `T_eff=<sqrt(T_raw)>^2`, and
`maximize_full_interval=False`. The repository convention was preserved:
`aperture_radius_m` is the receiver radius and finite-aperture scintillation
receives diameter `D_r=2r`.

At `L=19 km`, no tested diameter made all three envelope SKRs positive:

```text
D_r (m)   Uniform SKR       MB with AO SKR       MB without AO SKR
0.08     -5.08556989e-05    3.26201781e-05      -6.03780295e-05
0.10     -7.60479161e-05    5.51461198e-05      -9.04189521e-05
0.12     -1.05488559e-04    8.43472085e-05      -1.25585354e-04
0.14     -1.38940590e-04    1.20500632e-04      -1.65604585e-04
0.16     -1.76201031e-04    1.63837593e-04      -2.10242997e-04
```

Consequently the requested full distance sweep was not launched, and no
selected aperture or operation-distance estimate was produced. The raw-tail
audit returned `P(T_raw>1)=0` for all five tested apertures at this distance.

### Evidence and provenance

- `scripts/run_historical_exact_aperture_diagnostic.py`, SHA-256:
  `cf1d5899436b9abd64f8b2926525cca7ebca7fc82ad4057767198935241b1423`
- `results/skr_vs_link_distance/aperture_all_positive_diagnostic/aperture_sensitivity.csv`, SHA-256:
  `0d4415e394c266badf6738b8a434e68dec1f7092a718b519a4555ce9be064bb4`
- `results/skr_vs_link_distance/aperture_all_positive_diagnostic/selected_aperture_metadata.json`, SHA-256:
  `7d17e443222385e1a32f859ac872de5f5f9a975224322a2e9a687ca3fb06c699`
- Verification: runner exit code 0; `py_compile` and `git diff --check` passed.
## EVID-0097 - Historical exact phase-noise sensitivity and stop diagnostic

Date: 2026-09-29

Status: CURRENTLY_VERIFIED_PASS FOR PHASE SENSITIVITY; ALL-POSITIVE THRESHOLD NOT FOUND

The receiver aperture was returned to the original baseline
`r_ap=0.04 m`, `D_r=0.08 m`. Using the same 8 historical exact Uniform and
30 historical exact MB candidates, the diagnostic changed only
`C_n,phi^2` and evaluated the 19-km point. No new C,w/AP/Fock/Gram source
moment was computed.

The fixed fixture was `tau_zen=0.92`, `epsilon_ch=0.0186`, `beta=0.95`,
`eta_AO=0.95`, `T_eff=<sqrt(T_raw)>^2`, and direct-Z
`maximize_full_interval=False`. The channel value was
`T_eff=2.9529598841299403e-4` and `P(T_raw>1)=0` at 19 km for every phase
value because the current channel path does not make attenuation depend on
`C_n,phi^2`.

At the current `C_n,phi^2=9.4e-18`, the winning rows were:

```text
Uniform      AO on   nu=0,   V_A=0.10  beta I_AB=2.02358416e-05  chi_BE=7.10915405e-05  K=-5.08556989e-05
MB with AO   AO on   nu=.20, V_A=2.15  beta I_AB=4.35004220e-04  chi_BE=4.02384041e-04  K= 3.26201781e-05
MB no AO     AO off  nu=.20, V_A=.10  beta I_AB=2.02358176e-05  chi_BE=8.06138471e-05  K=-6.03780295e-05
```

The phase-only sweep was:

```text
C_n,phi^2       Uniform K       MB+AO K        MB-noAO K
9.4e-18        -5.08557e-05    3.26202e-05   -6.03780e-05
7.0e-18        -5.05413e-05    3.88918e-05   -5.45644e-05
5.0e-18        -5.02793e-05    4.51464e-05   -4.97341e-05
3.0e-18        -5.00172e-05    5.16788e-05   -3.33088e-05
2.0e-18        -4.98862e-05    5.53004e-05   -1.61936e-05
1.0e-18        -4.97551e-05    5.89395e-05    1.03169e-05
```

Thus `C_nphi2_all_positive_threshold` was not found. At `1e-18`, Uniform
remains negative with `beta I_AB=2.0235842663529624e-05`,
`chi_BE=6.99909819751876e-05`, and
`K=-4.975513931165798e-05`; MB-with-AO and MB-without-AO are positive. The
requested full distance sweep was not run.

### Evidence and provenance

- `scripts/run_historical_exact_phase_sensitivity.py`, SHA-256:
  `84cbaa5a254cfecd79750b982491766d73673429c1c6411ee2a1c92c1cc6c4f2`
- `results/skr_vs_link_distance/phase_noise_sensitivity/phase_sensitivity.csv`, SHA-256:
  `0094339caa4a8f9ae0c21dfab2526207a2940ab705f8923c4a774cd6a6da5715`
- `results/skr_vs_link_distance/phase_noise_sensitivity/phase_sensitivity_report.json`, SHA-256:
  `c2348287a820005670da79fee4e4451f158c649bb358120665c29ee830898481`
- Verification: phase runner exit code 0; artifact assertions and `py_compile` passed.
## EVID-0098 - HAP-UAV versus Sayat 2024 forensic diagnostic

Date: 2026-09-30

Status: CURRENTLY_VERIFIED_PASS FOR FORENSIC DIAGNOSTIC; GLOBAL UNIFORM OPTIMUM UNRESOLVED

The phase-off, no-AO diagnostic reused 8 exact historical Uniform source
ensembles and 30 exact historical MB ensembles. No C,w/AP/Fock/Gram source
moment was computed. The current 30-degree channel has
`T_eff=2.548668306761574e-4`, or `35.936866815634886 dB` loss. Its dominant
terms are finite-aperture/beam coupling (`32.71968709806411 dB`) and
pointing jitter (`2.754750991241439 dB`).

Every available exact Uniform point is negative. The best tested point is
`V_A=0.1`, with `I_AB=1.8384594915765717e-5`,
`beta*I_AB=1.746536516997743e-5`,
`chi_BE=6.0919614311594206e-5`, and
`K=-4.3454249141616776e-5`. Direct-Z and full-interval evaluation agree at
all eight tested Uniform points.

Sparse-exact counterfactual thresholds are:

```text
T_eff threshold:        0.089827455162545 (10.4659090383 dB)
epsilon threshold:      0.005406665159761906 SNU
receiver diameter:      1.529311716556549 m
```

The existing historical MB set has a positive unconstrained diagnostic point at
`(nu_raw,V_A)=(0.15,3.5548673904962893)`, with
`K=5.389031300306879e-5` under the identical channel/security fixture. It
exceeds the current `V_A<=1.5` budget. The best tested budget-feasible MB row
is `(0.20,1.3833230302980657)` with `K=3.6522672467498285e-5`.

Sayat et al. Eqs. 29--33 were independently evaluated at zenith for the good
atmosphere. For `D_r=1 m`, total losses are approximately `3.874`, `7.396`,
`11.833`, and `17.854 dB` at 200, 300, 500, and 1000 km. Thus the current
22-km HAP-UAV channel is about 18.08 dB worse than the paper's 1000-km
1-m-receiver channel. The paper uses binomial/discrete-Gaussian QAM, not
Uniform QAM.

The requested exact `[0.01,5]` Uniform sweep is not complete: the active
domain is `[0.1,4]`, most points lack exact C,w, and baseline selection/AP
expansion remains lifecycle-gated. No C,w interpolation was used.

### Evidence and provenance

- `scripts/run_hap_uav_sayat_forensic_diagnostic.py`, SHA-256:
  `f0cb73f362fe377e9133247cad38c6c6f36a43dd6561a6cb4e9738a0e0f854ec`
- `results/hap_uav_sayat_forensics/forensic_report.json`, SHA-256:
  `d0234e715add6e2695a0b74710f935cb99115596c9e152d1baf7b7146f9850d0`
- `results/hap_uav_sayat_forensics/FORENSIC_DIAGNOSIS.md`, SHA-256:
  `fd4d412047abb859761a5210116142b25d188c2d1a486bec888f9a17aca7daa3`
- Sayat et al. preprint: `https://arxiv.org/html/2211.16862v3`
- Artifact assertions and `py_compile`: CURRENTLY_VERIFIED_PASS.
- Focused channel/normalization/MI suite: 17 tests passed.
- Focused Holevo-interval suite: 13 tests and 2 subtests passed.
- A broader legacy Holevo test selection was stopped as runtime-limited and is
  not used as pass evidence.

## EVID-0180 - isolated manuscript_corrected_3moments, 2026-10-13

User task attachment82ff4829 authorizes separate corrected Eq10/Eq20-preserving
mode, lightweight A-O tests and reporting only. Evidence:
results/manuscript_corrected_3moments/implementation_validation/attempt_2/validation.json
and final_integrity_receipt.json; detailed report
 docs/MANUSCRIPT_CORRECTED_3MOMENTS_REPORT_VI.md.
24 tests CURRENTLY_VERIFIED_PASS, 0failures/errors, 3643 protected hashes
unchanged; actual historical K=.07798099387393764, literal K=-2.454774809836829
and literal rawmass=.9841200272202841 reproduced. 26 original objective contexts
compatible. Original source/MB/normalization/literal/caches/catalog182 unchanged.
New raw wrapper rho0 conditions active only; rawretainedmass .9841200272202841,
Factive .9841173294426483, physicalmass .9999999999999999, discarded .015879972779715916.
Reference UNIT algebra m1=.23790886783673015,mh=.40114871429673266,mn=2.662230522819319;
Teff=.16092029098192165,Nout=.42786227764320994,b=2.312923878043779,
Zstar=2.575487382363995. No corrected reference MI/Holevo/SKR production run.
New discrete joint-fading MI exactphysicalsampling/positive likelihoodquadrature
has tinyfixtures including256symbols; notreference precision certification.
Ideal interval/refinement checks pass; selected trusted R=.7/xi_det=.0135
Holevo absent -> chi/K=null, BLOCKED_BY_SCIENTIFIC_MODEL. No ideal substitution.
Requested PDF(37)(2) notlocated; config distinguishes actualavailable(37)/request.
Frozen specification hash df83ea63af3b475ecca03a44d22d3240ab24d695ff0ebef31f0cd6747db78c15
unchanged; historical discrepancy persists. AP/AO/all182/full26/ObjectiveC restart,
training/heldout/final-test/publication/commit/push NOT_RUN. Entry --help only.

## EVID-0181 - ONE ideal-heterodyne corrected reference, 2026-10-13

Explicit usertask6abbafa6 switches only corrected reference to R=1,xi_det=0,
chi_het=1; xi_ch=.0186,beta=.95,phase/AO OFF. Onepoint21.9393102292/.165/5.5,
existing exactCw; separate idealconfig/entry/output, all previous modules/config
and results unchanged. Evidence results/manuscript_corrected_3moments/
ideal_heterodyne_reference_20261013/reference_result.json, preflight_tests.json,
required_validation_checks.json, integrity_receipt.json; report
 docs/MANUSCRIPT_CORRECTED_IDEAL_REFERENCE_REPORT_VI.md.
29 tests CURRENTLY_VERIFIED_PASS, 3663 protected files unchanged, M/Nregressions.
Actual physicalchannel recomputed: mass1,m1=.23790886783673015,
mh=.40114871429673266,mn=1.7665162371050331; Teff=.16092029098192165,
N_eff=.42786227764320994,Zstar=2.575487382363995. Ideal covariance valid.
chi(Zstar)=1.2195896239728028; justified interval[2.575487382363995,
2.5773603608169613], numericmax same atlowerendpoint; no monotonicity assumption,
257/515 grids/refinement pass; rigorous global error enclosure NOT_ESTABLISHED.
Actual mixtureMI .4652637991973034,4096samples/seed20261013,
SE=.019468676410223464 >target.002 =>SAMPLING_PRECISION_NOT_MET.
Likelihood32/64 convergence passed; sampling tolerance not relaxed, no extra run.
SignedpointestimateKstar=Kinterval=-.7775890147353646 diagnostic only.
Separate discrete effective-AWGN GH8/16/32 I=.4484184676941574,
Kstar=Kinterval=-.7935920796633533 approximation, no substitution for mixture.
Scientific status NOT_ESTABLISHED_MI_PRECISION, not a certifiedsecuritylowerbound.
Exactlyone production execution, ~6.016s; AP/AO/182/26/restartC/training/test/
publication/commit/push NOT_RUN. Frozenhash mismatch/lifecycle NOT_READY unchanged.

## EVID-0182 - one-point negative-SKR causal diagnostic, 2026-10-13

The explicit one-point diagnostic reads the historical D55 row and corrected
ideal `reference_result.json`, rechecks current physics/source provenance and
the unchanged historical evaluator at that same point, and reuses cached
mixture MI. It does not recompute C,w or generate Monte Carlo samples. Entry:
`scripts/run_negative_skr_diagnostic.py`. The receipt is
`results/manuscript_corrected_3moments/negative_skr_diagnostic_20261013/diagnostic_receipt.json`
and the Vietnamese report is `docs/NEGATIVE_SKR_DIAGNOSTIC_REPORT_VI.md`.

The common geometry, source cache key, ensemble hash, C, and w match exactly.
The derived PDF conventions do not: historical uses untruncated closed-form
raw moments with `(A0,w_eq,sigma_X^2)=(0.9980912504070394,
1.4111227269002553,0.00039536014503027954)`, while corrected Eq. (10) uses
`(A0,w_eq,sigma_R^2)=(0.9977339699934346,1.312921595852572,
0.0539620777961657)` and conditions active `0<eta<=1`. Corrected raw tail
above one is `0.015879972779715795`. Order-dependent moment stages:
historical full support .2011265222214531, changed aperture .171715967847831,
changed raw Rytov .1694819790377013, retained unnormalized .1558491966743379,
conditioned .16092029098192165. Full-support and retained raw moments are
distinguished; independent full-support quadrature agrees. Historical raw
mixed tail .00003653596377820733 is a new read-only diagnostic, not an input
to its objective. This establishes a convention mismatch, not rounding failure.

The corrected noise decomposition is `N_fading=0.42343717270144676`,
`N_channel=0.0044251049417631805`, `N_eff=0.42786227764320994`, so fading is
`98.9657642%` of effective output noise. Historical algebra reproduces
`Z=2.8802711769958247`, `chi_BE=0.5244988060866094`, and
`K=0.07798099387393764`; corrected algebra gives
`Z=2.575487382363995`, `chi_BE=1.2195896239728028`, and the stored mixture
diagnostic `K=-0.7775890147353646`. The largest entropy change is the
`lambda_2` term (`+0.858312209606888` bits/use). Physical covariance controls
show T-only chi decreases to .4429134296445705; adding fading to b increases
chi from .44982539612874195 to 1.2191436805518054; final Z penalty gives
corrected chi. Eight lightweight diagnostic tests CURRENTLY_VERIFIED_PASS,
including independent Gamma+iOmega/iOmegaGamma spectra and fail-closed checks.
Actual historical I/betaI/chi/K/Teff residuals and corrected producer residuals
are zero. 3663 protected hashes and 13 previous ideal output hashes verified
current and unchanged. Corrected MI remains `SAMPLING_PRECISION_NOT_MET`; no security
lower bound is established. Final diagnostic status: `CONFIGURATION_MISMATCH`.

No historical evaluator, Eq. (10), Eq. (20), source cache, catalog, AO/AP,
Objective C, sweep, training/test state, or publication state was changed.

## EVID-0183 - one-reference Gaussian mode without fading variance, 2026-10-13

Explicit user decision implements effective_channel_no_fading_noise as a new
module/config/entry/tests, outside historical channel/cvqkd hash namespaces.
Evidence: results/effective_channel_no_fading_noise/reference_20261013/
reference_result.json, validation_receipt.json, test_output.txt and startup_manifest.json.
Report: docs/EFFECTIVE_CHANNEL_NO_FADING_NOISE_REPORT_VI.md.

Exactly one candidate L21.9393102292/nuRaw.165/VA5.5, idealR1/xiDet0/chiHet1,
beta.95/xiCh.0186/phaseOFF/AOOFF. Physical Eq10/conditioning and all three
channel moments match corrected reference exactly; source cache C,w and
ensemble/producers verified unchanged. New mapping T=mh²,
xi_eff=.0186, N_eff=T*.0186=.0029931174122637422; a6.5,b1.8880547178128329,
Zstar2.576345544379474; lambdas5.615399951552535/1.0034546693653674/
4.201720703868558. Fresh discrete256 MI GH8/16/32 gives .527940610384956,
last refinement8.881784197001252e-16. chiStar=.4429134296445705;
signed diagnosticK=+.05863015022113771.

Five tests CURRENTLY_VERIFIED_PASS, including full256 complex MI cross-check,
independent uncertainty/symplectic/entropy, nonmutation and fail-closed inputs.
3217 prior protected files unchanged (bytecode/state files excluded), one
execution marker/result/candidate. New covariance intentionally differs from
full fading moments; effective Gaussian approximation ignoring fading-induced
variance, not an exact/operational/certified fading-channel security lower bound.
Old modes/caches/results/frozen spec unchanged. AP/AO/182/26/restartC/newMC/
training/heldout/final-test/publication/commit/push NOT_RUN. STOP.

## EVID-0184 - authorized reference-distance no-fading-noise multistart AO, 2026-10-13

Initial authorized preparation (historical within this entry). Current user attachment SHA256 26cc40e5cba079520feca769e9691f35d4365651db1c2195f1be07f68a99b511 explicitly
authorizes AO, catalog comparison, on-demand exact sources under controlled budgets,
Uniform optimization and Vietnamese reporting at only L21.9393102292km.
Preparation: results/ao_effective_channel_no_fading_noise_reference/ startup_manifest.json,
reference_regression.json, catalog_preparation.json, objective_identity.json,
preflight_receipt.json. Seven scoped tests CURRENTLY_VERIFIED_PASS.
Mandatory reference K=.05863015022113771; rounded-request residuals <=5e-12.
182/182 catalog MB and 29 Uniform records evaluated freshly under the selected
Gaussian Zstar objective, all exact source identities/hash-bound; best catalog
(.17,5),K=.05873317206754991. Eight exact-compatible starts.
No new source completion or AO convergence is claimed yet. Initial preparation
recovered from JSON encoding of infinite beam curvature; physical inputs,
regression/equations and protected files unchanged (preparation_recovery.json).
Default disclosed budget: new-source wall1800s, per-source<=720s, max3 attempts;
600s reserved for Uniform. Original 3600s internal evaluator and1050/1250/1450
precision ladder unchanged; external Windows Job deadline bounds descendants.
The old spec hash discrepancy/lifecycle/ObjectiveC USER_STOPPED remain.

Completion (same EVID-0184): actual run FINISHED AO_RESOURCE_LIMITED.
Artifacts: optimization_result.json,final_validation.json,comparison.csv,
AO_iteration_history.csv,source_attempts.csv,checkpoint.json and3PNG/PDFfigures
in results/ao_effective_channel_no_fading_noise_reference/. Vietnamese report
docs/AO_EFFECTIVE_CHANNEL_NO_FADING_NOISE_REPORT_VI.md. All8 original multistarts
executed P1/P2 and reached(.17,5),K=.05873317206754991. Best catalog equals
terminal AO; delta vsinitial .00010302184641219903 (+.17571479183257652%).
Uniform best exact VA1,K=.004586201522212313; shaping delta .0541469705453376.
211 unique exact objectives. On-demand(.17,4.75),(.17,5.25),(0,.9) all TIMEOUT
at720/480/600s;0 newCw. Sourcewall1800.016s,optimizationwall1807.765s.
20 distinct missing candidates/70 requests; localbrackets incomplete:
MBVA[4.5,5.5],nu[.165,.175];UniformVA[.8,1.075]. No convergence/global claim.
Winner unchanged GH8/16/32;top2gap2.3486533591299263e-6 exceeds GHchanges;
final-check maxK32-K8=2.7706774374802734e-10.7 scoped tests and independent
artifact assertions CURRENTLY_VERIFIED_PASS.3228 protected hashes unchanged;
no controller/source/oldC processes. Cache182/B/C/oldmodes/MI/Holevo/Eq10/20
and frozen spec unchanged. Scope is Gaussian Zstar diagnostic,not certified
fading security. Lifecycle NOT_READY_FOR_PUBLICATION_SCALE_RUNS persists. STOP.

## EVID-0185 - extended-timeout checkpoint AO continuation preparation, 2026-10-13

Explicit fresh user attachment CONTINUE AO FROM CHECKPOINT authorizes7200s
per exact source,43200s total,sequential1 job. Preparation/reference regression
CURRENTLY_VERIFIED_PASS:8 completed multistarts loaded without restart,211
objective rows inherited,currentbest(.17,5),K=.05873317206754991.
Exact oldtimeouts(.17,4.75),(.17,5.25),(0,.9) identified from prior machine log;
no compatible completed source or valid partial numeric data found.
6 scoped transport/partialprovenance tests CURRENTLY_VERIFIED_PASS;3275prior
protected hashes unchanged. New namespace results/
ao_effective_channel_no_fading_noise_reference_continuation/. preparation.json,
startup_manifest.json,continuation_identity.json,preflight_receipt.json authoritative.
Source/controller wrapper imports original math; APsubprocess watchdog3600
is extended to7200 only in this continuation. External source ceiling7200
(operational cleanup margin logged),total43200,reserve60,sequential1.
Original1050/1250/1450 precision ladder and acceptance unchanged. Durable
completed precision-row journals hashbind exactinput/mathproducer/mpmath/digits;
original _row and worker.main execute unchanged. No precision reduction.
Nonfinite auxiliary gate metadata serialized losslessly; C,w/results must
remain finite/physical. New-source caches separate,checkpoint on success/30s
heartbeat;resumable interrupted ownership checks. No source completion or
new SKR/convergence claimed at preparation. Gaussian approximation scope and
NOT_READY_FOR_PUBLICATION_SCALE_RUNS/frozen oldhash mismatch/oldCstop persist.

EVID-0185 execution observation:
Live execution: controller PID132, session17091, started2026-10-13T11:44:55.502233+00:00. Sequential probe1(.17,4.75) active under7200s deadline; inner AP command verified,new journal request64p/64z,1050/1250/1450 unchanged. No newCw/K yet.30s heartbeat/checkpoint.

EVID-0185 source1 COMPLETED_EXACT: (.17,4.75),wall3510.859s,CPU3363.546875s;
C2.831187684087093,w4.721535220342036e-7,I.4663552145180123,chi.38436025832091403,
K.05867719547119765.1050/1250/1450 rows rank256/stable; separate cache saved,
sourcehash5238c5e8a9e1db8c2afbcbbca6ad6b9ba48fc66f91d3bb7fd561423e4247e47a.
Source1Job/watch/sleeplease cleanup verified. Lower than priorbest,kept(.17,5),
K.05873317206754991. Probe2(.17,5.25) now running; no convergence claim.

EVID-0185 source2 COMPLETED_EXACT:(.17,5.25),wall3743.063s;C3.08474029904345,
w7.899204190247678e-7,I.5077028502134571,chi.423606073224883,K.05871163447790123.
1050/1250/1450 accepted;separate cache/checkpoint saved. BothVA4.75/5.25
are below currentVA5;bestunchanged(.17,5),K.05873317206754991.
Probe3 Uniform(0,.9) running; no local/global convergence yet.

EVID-0185 source3 COMPLETED_EXACT: Uniform(0,.9),wall4157.141s;C=.802315161606083,w=.017029525425882673,I=.10071471988347636,chi=.09122793341318625,K=.004451050476116283. Original1050/1250/1450 accepted, new source hash aa870e25183db8627a4fad5319881c46154ee2ca146f868148bc3e3a05b8c6e9. Receipt third_source_success_observation.json verifies3275protected files,changes=[]. All3oldtimeouts nowcompleted; best(.17,5),K=.05873317206754991 unchanged. P1 next exact(.17,4.875) running. No newiteration/convergence claim.

EVID-0185 source4 COMPLETED_EXACT:(.17,4.875),wall3331.422s;C2.894633792123773,w5.227124816005498e-7,I.47680374905782497,chi.394248305071617,K.05871525653331666. Source hash46d4f2a513f815611c3e0467438e9d9e40b178de5f1f6a2b25128ba594dfc46e;fourth_source_success_observation.json. Below currentbest. P1 counterpart(.17,5.125) running;no completed iteration/convergence.

EVID-0185 source5 COMPLETED_EXACT:(.17,5.125),wall2922.906s;C3.021407670742622,w6.762465340955627e-7,I.4974765056239354,chi.4138709517994372,K.05873172854330139. Source hashdba9bd7633d3e5284f7fd40f968204f1680582ecf378832367864b6dd398bd75;fifth_source_success_observation.json. BothVA4.875/5.125 belowVA5. P1 nextmidpoint(.17,4.9375) active;bestunchanged,no convergence claim.

EVID-0185 source6 COMPLETED_EXACT:(.17,4.9375),wall2833.204s;C2.926341573631268,w5.53668634723327e-7,I.4819997755923833,chi.3991731055936323,K.05872668121913183. Source hash5905818e14f0f0af641edf62f2506892c89f0459a5635267928e7bc2f1185941;sixth_source_success_observation.json. BelowVA5. P1 opposite neighbor(.17,5.0625) running;best unchanged, no convergence claim.

EVID-0185 first strictbest improvement,source7 COMPLETED_EXACT:(.17,5.0625),wall2385.906s;C2.9897282098657603,w6.297709551727822e-7,I.4923360212305594,betaI.46771922016903145,chi.4089843958099926,K.05873482435903887. Delta_vs_previous=1.6522914889627316e-6 (+.002813216842881236%). GH16/32 equal,GH8 Kgap2.6938225e-11. first_best_improvement_observation.json binds fullcandidate/source/protected3275,changes=[]. P1 next(.17,5.03125) active;no local/global convergence claim.

EVID-0185 source8 COMPLETED_EXACT:(.17,5.03125),wall2067.938s;C2.973885070414239,w6.087720548006772e-7,I.48975889413154405,chi.4065363521494283,K.058734597275538536. Source hash91abfbb5ea0308db9952486eb81c308a993fb55cbd8f689663a84dffa8170802;checkpoint/objective_evaluations.json source attempt8. BelowcurrentbestVA5.0625. P1 source9(.17,5.09375) active.

EVID-0185 source9 completed. Checkpoint source_attempts[8]={'attempt': 9, 'nu_raw': 0.17, 'V_A': 5.09375, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2058.3589999999967, 'C': 3.005569064680924, 'w': 6.52231031239426e-07, 'I_AB': 0.4949085529415891, 'chi_BE': 0.41142926081482134, 'SKR': 0.05873386447968826, 'source_hash': '8f0e400f2dbfe8a25eb05bb0c691904836db802a0924df33f5e4f6e789adf781'}. P1 source10(.17,5.046875) active;best remains(.17,5.0625),K=.05873482435903887.

EVID-0185 source10 completed. Checkpoint source_attempts[9]={'attempt': 10, 'nu_raw': 0.17, 'V_A': 5.046875, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2085.0780000000377, 'C': 2.9818069279923307, 'w': 6.190945650452507e-07, 'I_AB': 0.4910480331304301, 'chi_BE': 0.4077607715949032, 'SKR': 0.0587348598790054, 'source_hash': 'e6e1b9ef8be95c72e3328966edde7b7c9e3d9bb885d3171e4927cbcb13d70317'}. Currentbest={'nu_raw': 0.17, 'V_A': 5.046875, 'SKR': 0.0587348598790054}. P1 source11(.17,5.078125) active. No convergence claim.

EVID-0185 P1->P2 observation CURRENTLY_VERIFIED_PASS: P1 nu=.17,16exact points,4refinement stages,INTERIOR,range[2,6.5],bracket[5.03125,5.0625],REFINEMENT_LIMIT_REACHED (legacy INNER_SEARCH_FAILURE;missing=[];numerical_failures=[]). BestVA5.046875,K.0587348598790054;source11VA5.078125,K.05873449210235543 belowbest. P2 active(.1675,5.046875);asserted immediate newVA matchesafterP1. Receipt P1_to_P2_observation.json;protected3275changes=[]. No converged/bracketclosure claim.

EVID-0185 source12 P2 completed. Checkpoint source_attempts[11]={'attempt': 12, 'nu_raw': 0.1675, 'V_A': 5.046875, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2057.0470000000205, 'C': 2.9818069111355374, 'w': 6.417035177701382e-07, 'I_AB': 0.4910480328780329, 'chi_BE': 0.40776424416593215, 'SKR': 0.05873138706819908, 'source_hash': '220e99a290fffc93d8a8ae327a1030b617ebf2e5f1ed3ee81549c69b74e8e70f'}. Currentbest remains(.17,5.046875),K=.0587348598790054. P2 source13(.175,5.046875) active,same newVA.

EVID-0185 source13 P2 completed. Checkpoint source_attempts[12]={'attempt': 13, 'nu_raw': 0.175, 'V_A': 5.046875, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2083.375, 'C': 2.981806925958081, 'w': 6.496398314858066e-07, 'I_AB': 0.4910480334752094, 'chi_BE': 0.40776539690776303, 'SKR': 0.058730234893685895, 'source_hash': 'f6e3000aaab6e103cf5b2a59b4e5fe9f5e7e5991cc9d2147944607655b0c1a3e'}. Currentbest remains(.17,5.046875),K=.0587348598790054. P2 source14(.16875,5.046875) active, targeted bracket midpoint.

EVID-0185 source14 P2 completed. Checkpoint source_attempts[13]={'attempt': 14, 'nu_raw': 0.16875, 'V_A': 5.046875, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2065.0160000000033, 'C': 2.98180692106145, 'w': 6.272853210321136e-07, 'I_AB': 0.49104803301240096, 'chi_BE': 0.40776203883644246, 'SKR': 0.05873359252533844, 'source_hash': 'cd3ff7e232c9c6afb5b20b2a63bf21ba474929f77fcba52bc6729ca843ede366'}. Currentbest remains(.17,5.046875),K=.0587348598790054. P2 source15(.1725,5.046875) active;outer deadline clipped toremaining global budget5740.8s,unchanged7200s maximum/AP watchdog.

EVID-0185 source15 P2 completed. Checkpoint source_attempts[14]={'attempt': 15, 'nu_raw': 0.1725, 'V_A': 5.046875, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2059.2970000000205, 'C': 2.981806932952628, 'w': 6.215096392386831e-07, 'I_AB': 0.4910480333251206, 'chi_BE': 0.40776112860454505, 'SKR': 0.05873450305431949, 'source_hash': 'cc2f9d2c0d21c5fc8e532ab72a6f9664748fb11943691a4b209f1b766660f303'}. Currentbest remains(.17,5.046875),K=.0587348598790054. P2 source16(.169375,5.046875) active;outer deadline clipped toremaining globalbudget3681.2s. No numerical failure/convergence claim.

EVID-0185 source16 P2 completed. Checkpoint source_attempts[15]={'attempt': 16, 'nu_raw': 0.169375, 'V_A': 5.046875, 'status': 'COMPLETED_EXACT', 'elapsed_seconds': 2064.4379999999655, 'C': 2.9818069248990615, 'w': 6.22411556349827e-07, 'I_AB': 0.49104803307332734, 'chi_BE': 0.4077612864952922, 'SKR': 0.05873434492436874, 'source_hash': 'c4ef9324762bf79c2a285fa589d5f40828d05fd6cfb1c9957e0ce09a8934d6f2'}. Currentbest remains(.17,5.046875),K=.0587348598790054. P2 source17(.17125,5.046875) active;outer deadline1616.5s fromremaining global budget. Preserve completed precision rows ifglobal limit expires; no partial C,w/SKR acceptance.

## EVID-0185 completion - extended-timeout AO continuation

2026-10-14 Asia/Bangkok. Actual continuation complete: AO_RESOURCE_LIMITED.
Numerical elapsed43135.438s; checkpoint43136.579s; total ceiling43200s,
finalization reserve60s/shutdown margin5s. Loaded8old multistarts/211objectives;
restarted0. Three prior timeouts COMPLETED_EXACT (3510.859/3743.063/4157.141s).
New exactsource records16; attempts17; totalobjective rows227. Source17
(.17125,5.046875) TIMEOUT at the remaining-global deadline1616.515s; actual
1611.515s. Original precise_reason null; completion receipt derives the
GLOBAL_CONTINUATION_EVALUATION_BUDGET_WITH_RESERVES classification from the
unchanged controller/config and UTC/absolute deadline. No environmental abort
or numerical failure. Hash-bound1050/1250rows retained;1450 incomplete,
no accepted C,w/SKR for that candidate. No active research Python workers;
sleep lease released,watchdog cleanup verified.

One continuation iteration: P1 fixednu.17,VA5->5.046875,K .05873317206754991
->.0587348598790054. P2 fixedthe immediate newVA5.046875,nu remains.17.
P1 fourrefinement stages,16exactpoints,bracket[5.03125,5.0625],
REFINEMENT_LIMIT_REACHED (legacyINNER_SEARCH_FAILURE,missing=[],numericfailures=[]).
P2 two stages,6exactpoints,bracket[.169375,.1725],SOURCE_MISSING_REFINEMENT;
missingnu .17125 and boundary0 atVA5.046875. Coordinate brackets notclosed.
DeltaK=1.6878114554863544e-6 (+.0028736936829244926%);parameter change.046875.
Best exact C2.9818069279923307,w6.190945650452507e-7,I.4910480331304301,
betaI.4664956314739086,chi.4077607715949032,K.0587348598790054.
Sourcekey2f882cd70090cf960b9df07d66291c049da8546c0c06a517e0714fdfb6bc308f;
payloadhash e6e1b9ef8be95c72e3328966edde7b7c9e3d9bb885d3171e4927cbcb13d70317.
GH8/16/32 top10 winner stable; independent covariance uncertainty checks/
symplectic domain pass,repairs=[]. Provenance of allnew caches/journals passes.
Six scopedpreflight tests PASS;controller/config/test hashes stillmatch;
no repeatedAP/AO or unit-test rerun for finalreport. Protected3275changes=[].

Artifacts: continuation_result.json/checkpoint.json/objective_evaluations.json/
exact_source_results.csv/continuation_iterations.csv/three_previous_timeout_probes.csv/
final_validation.json/process_cleanup_check.json/completion_integrity_receipt.json
under results/ao_effective_channel_no_fading_noise_reference_continuation/.
Report docs/AO_NO_FADING_NOISE_CONTINUATION_REPORT_VI.md.
Scientificcontext77abb3f0ff944accb850da5f6e8ad68b4fec69dd702bd11b5b897681e6c7193c;
continuationcontext4fb404abbb81b41cadd49473d5bdfbc39e2da8dca061822b86817171ee6b2d0f.
Eq10/20/PDF/moments/source normalization/oldmodes/cache182/B/C/oldAO/frozen
bytes unchanged. Gaussian approximation only; source total-error enclosure,
continuous/global optimum and exact fading security notcertified.
NOT_READY_FOR_PUBLICATION_SCALE_RUNS and pre-existing frozenhash mismatch
unchanged. ObjectiveC USER_STOPPED. No training/testdataset access,baseline/
threshold approval,sweeps,trajectory,newmultistarts,commit/push. STOP.

## EVID-0186 preparation: updated no-fading-noise distance figure

2026-10-14. User explicitly selected best in validated C,w cache at each distance, no new AP/AO. New namespace results/skr_vs_distance_effective_channel_no_fading_noise_cache_20261014/. startup_manifest.json binds priorfiles/Git/model/input hashes; source_roster.csv has227 authenticated ensembles (30Uniform/197MB),including16 newcontinuation sources. New module imports unchanged normalizedPDF/moment/no-fading-noise/MI/Holevo kernels, only reevaluates existing sources at26old distance coordinates. FixedMB(.2,1.3833230302980657) unchanged. No source generation,AO,training/testdataset/publication/commit/push. Initial metadata export KeyError corrected without evaluator/source changes; metadata_repair_receipt.json binds producer revisions. Current numeric evaluation RUNNING; no finalfigure/convergence claim. Frozen pre-existinghash mismatch and NOT_READY_FOR_PUBLICATION_SCALE_RUNS remain.

EVID-0186 completion, DEC-0169, 2026-10-14: CURRENTLY_VERIFIED_PASS. All 5902 evaluations
(227 validated sources at 26 distances) succeeded; 78 selected rows exported.
The 30 Uniform and 197 MB sources were reused without AP, AO or source generation.
Fixed MB remains nu_raw=0.2, V_A=1.3833230302980657 with its original ensemble.
Each distance has freshly calculated normalized physical PDF moments, T_eff,
discrete 256-QAM MI and direct-Z_star Holevo under the same no-fading-noise mode.
GH8/16/32 select the same winner in all 52 family/distance comparisons.
Reference L=21.9393102292 km reproduces (nu_raw,V_A)=(0.17,5.046875),
K=0.0587348598790054. Uniform is positive at six sampled distances through
24 km and negative at the remaining 20, starting at 25 km. Signed values
remain in CSV; log10 display breaks at nonpositive values. Both MB curves
remain positive at all 26 distances through 40 km.

Artifacts under results/skr_vs_distance_effective_channel_no_fading_noise_cache_20261014/:
figure_receipt.json, completion_integrity_receipt.json, source_roster.csv,
channel_moments_by_distance.json, all_cached_candidate_evaluations.csv,
skr_vs_distance_three_scheme.csv and standalone PNG/vector PDF. Report:
docs/SKR_DISTANCE_NO_FADING_NOISE_CACHE_REPORT_VI.md. Producer:
scripts/redraw_no_fading_noise_three_scheme.py, SHA-256
c836bb6e1489512b233db7d4aee0d81b928a42d59bd46378cb65fe3f4112ab0e.
PNG is 3150x1950 at 300 dpi; PDF contains vector graphics without raster images.
Independent saved-data validation checks all source payload hashes, finite-bank
maxima, noise/covariance/Z/SKR identities, normalization and moment ordering.
Maximum symplectic-spectrum residual is 2.3092638912203256e-14;
maximum entropy residual is 1.7763568394002505e-15. All uncertainty matrices
are physical; 3423 protected old-file hashes match. No objective/source rerun
was needed for these final checks; no new unit-test count is claimed.
This is a Gaussian approximation ignoring fading variance and a finite-cache
comparison, with no continuous/global optimum or exact fading security claim.
Old scientific kernels, security functional, frozen specification, modes,
caches and results remain unchanged. No training/test dataset access, baseline
approval or threshold certification; lifecycle remains NOT_READY_FOR_PUBLICATION_SCALE_RUNS.
The pre-existing frozen-hash discrepancy remains. STOP; no commit or push.

## EVID-0187 preparation: mobility-aware source and UAV optimization

2026-10-14. User attached a complete implementation/diagnostic task. Audit artifacts
results/mobility_aware_skr_20261014/startup_manifest.json and audit.json bind Git,
3437 protected old files, reference documents, reused scientific modules and the
197-MB authenticated roster. docs/MOBILITY_AWARE_SKR_AUDIT.md records the explicit
synthetic HAP-coordinate embedding, cloud parameters and raw-before-conditioning
convention. Implementation adds separate geometry/DP, SKR integration, runner,
plotter, config and tests. Numerical tests/smoke/full results NOT_RUN at this
preparation checkpoint. No source generation, AP/AO or publication promotion.

EVID-0187 preflight: CURRENTLY_VERIFIED_PASS for 15 scoped tests and 30 smoke
evaluations (5 grid points, 3 sources, 2 cloud states). test_receipt.json and
smoke/experiment_receipt.json bind current hashes and output. Initial test
failures concerned dataclass metadata serialization and an unjustified all-grid
initially-clear expectation; fixed the serializer and assertion without
changing scientific inputs or formulas. Tests and smoke reproduce the current
reference. Full demonstration is now permitted by DEC-0170; not yet complete.

EVID-0187 completion, DEC-0170, 2026-10-14: CURRENTLY_VERIFIED_PASS for the
synthetic mobility diagnostic. Full run completed 39400 evaluations of 197
validated MB sources at 100 positions and two channel states; all original
182 source keys are present, no new C,w/AP/AO/interpolation. 30 slots of 20 s,
maximum step 300 m, freely selectable initial position, identical source
adaptation in S1-S4. Five cloud velocities and eight movement penalties were
actually evaluated from the completed binary-state table, without repeated
SKR computation. Six standalone 300-dpi PNG/vector PDFs were exported and
visually inspected. Fifteen scoped tests and 30 smoke evaluations passed
before the full run, which took 990.6047625000356 s excluding setup.

At the default synthetic cloud velocity 3 m/s and S4 lambda=0.001 bits/use:
S1 mean .033503391695769096, distance0 m; S2 mean .05349345891657229,
fixed position(950,950) m, distance0; S3 mean .061883253712551226,
distance2323.606797749979 m; S4 mean .061041913501481276, distance600 m,
penalized objective .06044191350148127. S2/S3/S4 gains versus S1 are
59.665801606968635/84.70742984617291/82.19622077602915 percent. Availability
is 100 percent of slots with positive computed K in all four schemes; this
is not physical no-outage probability or an operational security claim.

final_validation.json independently checks all source/state cache keys and
journal/CSV identities, the 200 finite-bank maxima, normalization/moment
ordering, covariance uncertainty/spectrum/entropy and P2/DP reconstruction.
GH8/16/32 winners are stable at all 200 states. Spectrum residual maximum
2.6645352591003757e-14; entropy residual 1.7763568394002505e-15; minimum
uncertainty eigenvalue .0002973234528223727. Old3437 protected files have
unchanged hashes. completion_integrity_receipt.json binds current producers,
reports, outputs and six visual checks. Full experiment_receipt.json is the
terminal evidence; checkpoint.json retains its last loop-progress snapshot.

Artifacts under results/mobility_aware_skr_20261014/: startup/audit/test/smoke/
full/final_validation/completion receipts, source and state tables, complete
objective journal, scheme time series, summary, velocity/penalty CSV and six
PNG/PDF figures. Report docs/MOBILITY_AWARE_SKR_REPORT_VI.md. User confirmed
the synthetic HAP embedding preserving the old 21.9393102292-km reference;
geometry_user_confirmation.json records it. External TeX/PDF are unchanged.
The attached distance-penalty task governs, not the TeX propulsion-energy
approximation. No energy quantities or bits/J are claimed.

Existing physical PDF/three-moment/source/MI/Holevo/security kernels and
frozen specification remain unchanged. Effective Gaussian approximation
ignoring fading variance only; no exact fading-security or continuous/global
physical optimum. No source generation, training/test dataset access,
held-out/final-test/publication evaluation, baseline/threshold approval,
commit/push. NOT_READY_FOR_PUBLICATION_SCALE_RUNS, pre-existing frozen-hash
mismatch and Objective C USER_STOPPED remain. STOP after delivery.

## EVID-0188 preparation: IEEE numerical-results package

2026-10-14. New attached task requests organization and targeted missing
comparisons without redesign or old39400 rerun. New namespace
results/mobility_numerical_results_package_20261014/. startup_manifest.json
binds3496 prior files/Git/frozen hash. audit/preparation receipts reproduce
the actual four-scheme summary and validate grid/speed/means; Figures1-6 and
explicit CSV plotting data generated in single/double-column sizes. Figure3
uses sum(S)/Nt, Figure4 only eight evaluated points, Figure6 comparesS2/S4.
scientific_validation_audit.json records omitted fading noise and incomplete
mixture precision/security/source-snapshot prerequisites; main results remain
PRELIMINARY_EFFECTIVE_GAUSSIAN_IGNORING_FADING_VARIANCE. Uniform30validsources
exist; only missing6000statesource evaluations may be added after tests/smoke.
No old kernel/source/cache/output edits, AP/AO, Cw, MC or publication promotion.

## EVID-0188 completion: numerical results and IEEE exports; STOP

2026-10-14. CURRENTLY_VERIFIED_PASS for the requested diagnostic package in
results/mobility_numerical_results_package_20261014/. package_receipt.json,
final_validation.json and completion_integrity_receipt.json bind current
producers/inputs, original cached outputs, tests and new exports. Reused all
39400 protected MB evaluations without rerunning them. Added only 6000 missing
Uniform evaluations (30 authenticated Uniform sources x 200 states), after
30 smoke evaluations and 25 CURRENTLY_VERIFIED_PASS tests (all original 15
preserved plus 10 saved-data tests). Own Uniform C,w/ensemble were authenticated;
no MB moment substitution, new C,w/AP/AO/MC, or scientific-kernel change.

Independent saved-data checks verify all Uniform cache keys, 200 finite-bank
maxima, common geometry/noise, signed K/positive utilities, covariance uncertainty,
symplectic spectrum and entropy. GH16/32 selected winners agree at all 200 states.
Maximum spectrum residual 1.7763568394002505e-14; entropy residual
8.881784197001252e-16. Minimum uncertainty eigenvalue .0003139027689850495.
All 3496 prior protected file hashes remain unchanged; original test file bytes
and branch/HEAD are unchanged. No commit/push or dataset access.

MB means S1/S2/S3/S4 are .033503391695769096/.05349345891657229/
.061883253712551226/.061041913501481276 bits/use; flights 0/0/
2323.606797749979/600 m. S4 retains 98.64043960103005 percent of S3 SKR with
74.17807519839421 percent less flight distance. Uniform means are
.0024459741451799003/.004525533061950683/.005221740888377324/
.0049276200583754405 bits/use. Controlled stationary/moving Uniform-MB
comparison independently optimizes each finite source bank; it does not isolate
shaping gain at matched modulation energy or certify a continuous source optimum.

Seven figures have single/double-column variants (14 vector PDFs and 14 PNGs at
300 dpi), explicit CSV sources, captions, two IEEE tables, Vietnamese report and
Numerical Results LaTeX. Every PNG layout was visually inspected. Fig1 shows
inverse-ray occlusion footprints, not clouds at UAV altitude; Fig2 preserves
slot jumps and places its legend outside data; Fig3 is sum(S)/Nt, not total bits;
Fig4 keeps all eight discrete penalty records; Fig6 is exact S2/S4 parameter
steps. Export typography revisions are archived and hash-bound in repair receipts.
The Overleaf ZIP has 48 byte-verified members; all 32 report links resolve.
LaTeX lexical/path checks pass, but compilation is BLOCKED_BY_ENVIRONMENT:
no pdflatex/latexmk/tectonic. No compiled manuscript or page-layout claim.

The separate optional sensitivity uses five fixed starting-position/direction
scenarios x five speeds x four schemes = 100 cached-state DP comparisons;
zero new SKR evaluations or random weather samples. Scenario mean/SD is
descriptive, not a confidence interval. Boundary audit finds actual stationary
optimum (950,950), five cloud-blocked slots; clear-only counterfactual is
(950,450), with fourteen blocked slots under the actual cloud schedule.

scientific_validation_audit.json and fading_omission_audit.csv identify omitted
(mean_eta-T_eff)VA plus (mean_eta-T_eff)xi_ch, while adopted noise is T_eff xi_ch.
Raw Eq10 PDF, active conditioning/outage atom, three moments and existing Eq20
kernels remain unchanged. Full-fading modules exist, but stored mixture MI
precision/security and coverage of 15 later MB sources remain unresolved;
full fading-aware rerun is NOT_RUN. The package remains
PRELIMINARY_EFFECTIVE_GAUSSIAN_IGNORING_FADING_VARIANCE; no exact fading security,
finite-size key-yield, physical propulsion-energy or continuous/global optimum.
NOT_READY_FOR_PUBLICATION_SCALE_RUNS, frozen-hash mismatch and Objective C
USER_STOPPED persist. External manuscripts, baseline/threshold approval, old
scientific caches/results are unchanged. STOP after delivery.


## EVID-0189 preparation: correlated binary-cloud diagnostic, 2026-10-15

Explicit user approval of the reviewed implementation plan. New isolated modules,
config, runner, verifier, exports and tests are being prepared.
results/binary_cloud_skr_20261015/startup_manifest.json binds branch cloud/implement,
HEAD fc80c8cd9f70e2c3adb75e79379a058f5fecf1ec, 3639 pre-existing files and the
pre-existing deleted diagnostic JSON. Frozen actual SHA256 df83ea63af3b475ecca03a44d22d3240ab24d695ff0ebef31f0cd6747db78c15
still differs from the historical AGENTS value; no frozen specification is changed.
Initial real-cache integration checks find 19700 MB/3000 Uniform clear-only rows,
zero physical-moment residual and valid covariance/entropy. Historical artifacts
remain read-only, and LF/CRLF aliases require proven byte equivalence. Final tests,
audit/smoke/full experiment and exports are pending; no completion claim yet.
Only synthetic correlated binary complete blockage and finite-catalog/grid diagnostics
are authorized; no source generation/AP/AO, training/test datasets, held-out/final-test,
publication evaluation or security/lifecycle promotion.

EVID-0189 preflight: test_receipt.json records23 CURRENTLY_VERIFIED_PASS tests
(20 new plus3 existing normalization), current producer hashes and actual log.
audit_receipt.json verifies22700 clear-source rows,200 P1 GH16/32 winners,
exactly preserved physical moments and512x64 independent cloud statistical
fixture. smoke_receipt.json verifies30 fresh clear evaluations against cache.
All3639 old hashes unchanged. Full synthetic missions are now permitted by
DEC-0172; no publication/security lifecycle promotion follows.


## EVID-0189 completion - binary-cloud diagnostic and IEEE exports, 2026-10-16

CURRENTLY_VERIFIED_PASS for the approved isolated implementation and numerical/export
scope. results/binary_cloud_skr_20261015/completion_integrity_receipt.json binds the
actual startup/input/audit/test/smoke/experiment/final/export/visual receipts and ZIP.
23 primary tests (20 new plus3 unchanged normalization) and3 verifier regression
tests pass. Cloud audit uses512 independent64-slot missions, independent of the
100-per-configuration experiment seeds. Exact full clear-only coverage is19700MB
and3000Uniform rows; source payload/ensemble identities, historical objective keys,
raw/LF/CRLF aliases, common MI/Holevo ensemble and200 P1 maxima were verified.
No cloud-attenuated old row was imported. Fresh30 clear smoke evaluations match
stored SKR with zero residual. No source moments, AP/AO or P1 rerun was needed.

16 scenarios x100 missions,30x20s slots, total1600 mission simulations completed;
common innovations pair configurations, so independent sampling is per mission
within each configuration. Full verification replays1600 cloud matrices and checks
all7600 Bellman objective profiles independently of the trajectory solver. Speed,
stationary/P1 maxima, threshold availability, zero-blockage rates, statistics and
paired contrasts pass. Plot-data checks1684, vector/DPI/width checks14PDF/14PNG,
30 byte-verified Overleaf archive members and visual review of14 main PNG layouts
plus the extra clear-sky map pass. All3639 protected old files remain unchanged.
Maximum spectrum/entropy residuals2.220446049250313e-14/1.8207657603852567e-14.

Default MB mean S1/S2/S3/S4=.0341053753030758/.061241610834007816/
.06319356562032614/.06310392183668584 bits/use. Mean flights0/0/
1417.5250281102574/216.48214515945114m. S4 retains99.85814412787072%
of S3 mean SKR with84.7281606415056% less mean flight (ratios of means).
Default Uniform means=.0026630543505646166/.005149801725585259/
.005432029394342155/.005351439300641405. Own exact finite source banks and
selected energies differ; this is joint source/position adaptation, not isolated
matched-energy shaping gain. S2 is selected per mission with full future cloud
knowledge; it is not one location frozen for independent future missions.

The first independent verification rejected one symmetric stationary-index tie:
C/F-contiguous summation differs by1.3877787807814457e-17 bits/use. The verifier
now accepts stationary maximality within8ULP, while three regression tests reject
genuinely suboptimal/nonstationary paths. No solver/result changed. First failure,
reconciliation and original export versions remain preserved. Export-only repairs
fix Fig1 tick clipping, Fig2 legend overlap and the extra diagnostic title.
All scientific output hashes are unchanged by those repairs.

Report docs/BINARY_CLOUD_SKR_REPORT_VI.md and exported NUMERICAL_RESULTS_REPORT_VI.md.
LaTeX compilation BLOCKED_BY_ENVIRONMENT (no pdflatex/tectonic); manuscript page
layout NOT_RUN. Scientific status remains
PRELIMINARY_EFFECTIVE_GAUSSIAN_IGNORING_FADING_VARIANCE. Fading variance/security,
finite-size/operational key yield and continuous/global optimum are not established.
Old optical/MI/Holevo kernels, frozen specifications, source caches and geometric
cloud results are unchanged. No training/test dataset access, publication evaluation,
production baseline/threshold approval, ObjectiveC restart, external manuscript edit,
commit or push. NOT_READY_FOR_PUBLICATION_SCALE_RUNS and frozen discrepancy remain.
Task complete; STOP after delivery.


## EVID-0190 preparation - moment-effective heterodyne evaluator, 2026-10-16

Explicit user task authorizes a separate fading-effective evaluator, existing
exact sources/physical moments, staged deterministic/MC tests then matched
binary P1-P3 comparisons. results/fading_effective_binary_cloud_20261016/
startup_manifest.json protects3954 pre-existing files, including prior binary
results/code; frozen actual hash remains df83ea63...78c15. PDF supplied is
(37).pdf SHA2560ea5d889ccd678de92a1a1a70b424af918794eac2e7f98106cbc5f785a43146b;
the requested (37)(3) variant is absent. Page3 visually verifies Eq11-21 and
its homodyne/total-noise discrepancies. model_audit.json records exact old/new
formulas; reuse corrected effective_fading_channel, not raw total noise as excess.

17 current tests PASS (14 focused plus3 unchanged normalization). Reference
receipt passes deterministic binary-exact delta reduction and30 new clear/small
binary evaluations. Fixed reference same nu.17/VA5.046875 changes rawK
+.0587348598790054 to-.7461405271953896; Delta_fad=.3885517238141117.
No Cw/source/kernel/physical law changes or production-default switch.
MC validation and full new-model catalog/mission comparisons remain pending.
Initial test guard/sampler-budget and provenance-variable errors are preserved;
legacy guards/caps unchanged, chunked validation only.

EVID-0190 validation gate: MC_receipt.json CURRENTLY_VERIFIED_PASS for
1310720 physical samples (5positions x262144,16replications each) plus512
instantaneous-rate diagnostic samples. All15 moment checks and5 same-evaluator
K comparisons pass prospective5SE bounds; analytical moments stay primary.
Sampler calls are bounded4096 chunks under unchanged legacy workload caps.
No trusted detector/model or source changes. Full new-model catalog and matched
mission comparison are now permitted by DEC-0173.


## EVID-0190 completion - effective fading-moment heterodyne comparison, 2026-10-16

CURRENTLY_VERIFIED_PASS for scoped numerical/software consistency only, supported
by results/fading_effective_binary_cloud_20261016/completion_integrity_receipt.json.
New evaluator reuses effective_fading_channel: Teff=mh^2, Vfad=m1-Teff,
N=Vfad*VA+m1*xi_ch, b_pre=1+m1*(VA+xi_ch). Existing mxi_total contains loss
vacuum and heterodyne added vacuum, so m_excess=mxi_total-(1+chi_het-m1).
Ideal heterodyne R1/xi_det0, beta.95, exact Cw/direct Zminus and complex GH8/16/32
MI remain. Conditional lambda3=a-Z^2/(b+1), not manuscript homodyne expression.
The physical active-conditioned(0,1] law and AoA atom are unchanged; cloud outage
is a separate mission mask. Normalization/receiver-version discrepancies are
explicit in model_audit.json and docs/FADING_EFFECTIVE_SKR_REPORT_VI.md.

17 tests pass (14 new scientific regressions plus3 unchanged normalization).
MC validation uses1310720 physical samples, 5positions x262144,16replications,
under unchanged sampler caps with4096 chunks; all15 moment checks and5 K checks
pass prospectively fixed5SE tolerances. Maximum moment z=.9550562585503326.
At fixed nu.17/VA5.046875, K_analytic=-.7461405271953896 and pooled-MC-moment
K=-.7449167771963204 (replicationSE .0007633000478619446). Deterministic reduction,
zero-transmission short circuit, two-quadrature normalization, same-ensemble,
full/product/batch/scalar consistency, physicality and smallT tests pass.

Reference legacy rawK=.0587348598790054 -> updated-.7461405271953896;
Vfad=.0769885768548085, Delta_fad=.3885517238141117,
N=.39297682875587486, xi_eff=2.44205889983149, b=2.2051214223052606,
I=.4215725849611287, chi=1.1466344829084618. Full22700 clear evaluations are
new-model computations (197MB/30Uniform x100 positions); zero legacy K reuse,
zero newCw/AP/AO. All200 P1 maxima/physically valid covariances and7600 Bellman
profiles over the same1600 mission/cloud schedules pass independent verification;
max spectrum/entropy residual2.6645352591003757e-14/1.8263168755083825e-14,
numerical repair rows0. All3954 pre-existing protected files remain unchanged.

Every finite-catalog/grid usable rate is zero. Maximum rawMB=-.02794200849103555,
Uniform=-.027593717758446212. Updated S1-S4 mean usable rate/availability/returned
flight are all0 for both families. Positive-lambda DP stays stationary; lambda0
paths are tied, so the selected zero-flight path is not a physical efficiency claim.
Raw negatives and least-negative catalog source choices remain in CSV; relative
improvements over zero reference are undefined. No mobility SKR gain is claimed.

The separate512-state fixed-source oracle diagnostic has meanK(T)=.16566320906524937,
SE=.011258341084902543; positive-part mean is the same for these samples, with0
negative samples and0 observed AoA events. This is not K(averaged covariance).
At matched historical nu.165/VA5.5, current Gaussian K=-.7935920796633524
reproduces the stored Gaussian branch within8.9e-16; stored pooled-mixture MC
K=-.7775890147353646 has MI SE=.019468676410223464 and did not meet its precision
gate. That historical MC was not rerun or promoted to current mixture validation.

New results include comparison tables, raw catalog, MC decompositions, matched
trajectories/statistics,3 reviewed PNG/vectorPDF figures and Vietnamese report.
A layout-only postprocessor corrects legend/annotation overlap and adds audited
optimized-source/historical-MC tables without touching numerical producer identity.
Initial deterministic-legacy sqrt guard, sampler budget call and reference metadata
errors are preserved; all are resolved without changing legacy guards/caps/model.
One transient checkpoint file lock was resumed from the exact-input journal;
no failed point was dropped and no source/kernel/scientific change was made.

Status PRELIMINARY_MOMENT_MATCHED_GAUSSIAN_FADING_APPROXIMATION. True pooled-fading
likelihood, rigorous approximation/error enclosure, operational fading/CSI/bin
security and finite-size proof remain unestablished. Nonideal/trusted detector
security remains unsupported, explicitly rejected. Production default, physical
model/source caches, old evaluators/results/cloud generator/DP, frozen specifications,
publication lifecycle and Objective C stop remain unchanged. No training/test dataset
access, publication evaluation, production baseline/threshold approval, external
manuscript edit or commit/push. Task complete; STOP after delivery.


## EVID-0191 preparation - channel-only moments and trusted heterodyne, 2026-10-16

Explicit user attachment bb825b02 authorizes audit/correction, independent tests,
reference/small validation then matched finite-catalog P1-P3 only after numerical
gates pass. results/trusted_heterodyne_skr_20261016/startup_manifest.json protects
4042 old files. baseline_receipt.json:40 existing tests PASS before changes.
noise_audit.json distinguishes historical literal total-noise misuse from the
already-correct ideal moment evaluator; the missing feature is nonideal trusted
receiver Holevo. Current binary config remains ideal; legacy corrected config
R=.7/xi_det=.0135 is used only as an explicitly labeled detector diagnostic.
Available manuscript(38).pdf differs from requested(38)(3); page3 visually checked.
Hosseinidehaj v1 Eq4-7/AppendixA verified by primary web text; raw PDF unavailable.
Frozen historical mismatch and NOT_READY remain. No default/source/kernel edits,
AP/AO, training/test datasets, publication or ObjectiveC restart.

EVID-0191 gate:71 current scoped tests PASS (14 new A-K plus57 regression);
validation_receipt.json passes60 small evaluations and327680 fresh physical
samples across5 positions/16 blocks each,15 channel-only moment checks.
Reference primary raw=-.74614052719539; trusted diagnostic R.7/xi_det.0135
raw=-.4528722259826575. Same channel-only moments/Wpre/Z in both cases.
The low-SNR test exposed entropy-difference MI cancellation; expm1/log1p
GH regrouping with antithetic nodes resolves it without changing likelihood.
Appendix A covariance and independent AB purification agree. Near unit efficiency
with electronic noise, ill-conditioned thermal ancilla is replaced by its
equivalent finite purification; no tolerance relaxation or Z clipping.
Finite matched primary catalog/P1-P3 numerical regression now permitted byDEC0174.


## EVID-0191 completion - explicit channel-only moments/trusted heterodyne diagnostic

CURRENTLY_VERIFIED_PASS for numerical/software scope, supported by
results/trusted_heterodyne_skr_20261016/completion_integrity_receipt.json
and final_validation.json. Separate src/trusted_heterodyne_skr.py uses
m_xi=E[eta xi_ch], N=(m1-mh^2)VA+m_xi, Wpre=1+m1VA+m_xi and
Z=2mhC-sqrt(2wN). Detector eta_B/nu_B are separate; chi_line/chi_tot
never enter Wpre/Z. Complex discrete MI gain sqrt(eta_B Teff), noise
1+nu_B+eta_B N/2. Trusted Holevo has AppendixA AFG conditioning,
independent AB-purification check and finite ideal/additive-noise limits.
Existing ideal moment evaluator was already correct; missing trusted
nonideal support is added without rewriting historical literal modes.

40 pre-change tests and71 current scoped tests PASS, including14 new A-K
tests. Independent166 covariance boundary checks extendVA to1e-12;
max Appendix/purification residual2.4868995751603507e-14. Five positions
x65536 physical samples/16 blocks each give15 channel-only MC checks
within prospective5SE+1e-10;60 small evaluations pass. Initial low-SNR
MI cancellation is fixed by expm1/log1p of the same GH integral; singular
thermal ancilla uses equivalent finite purification, without relaxing
tolerance or clipping Z/covariance. Initial failures remain traceable.

Recomputed22700 primary-ideal clear evaluations, zero legacyK reuse/newCw.
Independent200 P1 maxima,1600 matched missions and7600 Bellman profiles
PASS. Max ideal old/new difference4.574118861455645e-14. Catalog maxima
rawMB=-.027942008491032552, Uniform=-.027593717758446365; all usable0.
S1-S4 mean/availability/returned distance0; lambda0 tied paths imply
no unique physical trajectory/mobility gain. Cloud matrix/seed/config and
P1-P3 unchanged. No full nonideal catalog: primary config remains eta_B1/nu_B0.
At reference nu.17/VA5.046875, corrected ideal K=-.74614052719539;
explicit R.7/xi_det.0135 diagnostic K=-.4528722259826575, sameWpre/Z.
All4042 protected pre-task files keep their hashes. No source/AP/AO or old
code/cache/result edits. Report docs/TRUSTED_HETERODYNE_SKR_REPORT_VI.md
includes full old/new/alternate reference decomposition and noise function map.

Every new result remains UNVALIDATED_SECURITY_MODEL. Correct Gaussian
detector equations do not prove DM fading Gaussian-surrogate MI or
Denys/trusted covariance composition, finite-size/composable or operational
security. New diagnostic receiver functional only; production default,
production security functional, frozen model, source kernels and physical
probability law preserved. Frozen mismatch/NOT_READY/ObjectiveC STOP remain.
No training/test dataset access, publication evaluation, baseline/threshold
certification, external manuscript edit or commit/push. Deliver and STOP.


## EVID-0192 preparation - independent physical audit of negative SKR

2026-10-17 explicit user attachment d36a98d1 authorizes audit-only reference
call graph/provenance, independent MI/Holevo/entropy-bound calculations,
finite limits and report. results/negative_skr_independent_audit_20261017/
startup_manifest.json protects4094 existing files. No production/source
changes or full P1-P3 allowed. production_probe.json records32 fresh bounded
SKR calls for2 exact cached sources/2 detectors/reference and fixed-channel
limits. Historical producer/result receipts match; reference residuals0.
actual_call_graph.json confirms src/trusted_heterodyne_skr.trusted_holevo
and discrete deterministic_mutual_information product GH8/16/32 execute,
not a stale SKR cache. Independent script imports no production numerical
helpers. Numerical/physical audit outcome pending. Frozen mismatch and
NOT_READY remain; no AP/AO/source generation, training/test or publication.


## EVID-0192 completion - independent negative-SKR physical audit

2026-10-17 CURRENTLY_VERIFIED_PASS for the bounded independent physical/numerical
scope, supported by results/negative_skr_independent_audit_20261017/validation_receipt.json
and docs/NEGATIVE_SKR_INDEPENDENT_AUDIT_VI.md. Independent script imports no
production numerical helpers. Fresh32 production probes confirm the actual
trusted_heterodyne_skr call graph and prior input/producer/source hashes; no
cached SKR is reused as a fresh computation. Exact C,w/ensembles authenticated,
with independent binary64 ensemble/payload hash reconstruction for both sources.

213 checks PASS (201 main,5 self,7 supplemental), including40 physical entropy-bound
cases with0 actual HOLEVO_PHYSICAL_ENTROPY_BOUND failures. Reference mean_eta is
.23790886783673015, not order1e-4; Wpre=2.2051214223052606 and upper2S(B1)=
3.061425978931402. Independent S(AB)=3.6675057447539796; ideal conditional entropy
2.520871261845518 gives chi1.1466344829084623, I=.4215725849611298 and
rawK=-.7461405271953889. Trusted(.7,.0135) conditional2.9121493060753423 gives
chi=.7553564386786374, I=.3184044344168209, rawK=-.4528722259826576.
Both satisfy the physical upper bound with a large margin. Fading contributes
98.8739527071424% of effective output excess at this reference.

Independent70-digit closed/matrix symplectic calculations, explicit AppendixA
AFG blocks and two numerical discrete MI integrations agree with production:
max compared difference9.076073226310655e-15; direct2D/adaptive MI difference
3.9898639947466563e-16; conditional-matrix max difference4.440892098500626e-16.
Independent PDF integration reproduces current active-conditioned law/AoA moments;
no normalization/model change. Fixed T1e-2..1e-6/0, pure loss, coherent vacuum,
VA->0 MI, both exact sources and trusted->ideal limits pass. Raw70-digit zero-case
residuals and the initial diagnostic-export TypeError are preserved. A deliberately
mixed small-moment/large-Holevo fixture is correctly rejected, not a failure of the
actual configuration. No tolerance widening or Holevo/MI clipping to force PASS.

No production formula bug is established at the audited points. Passing necessary
entropy bounds is not proof of true fading MI/security. General Denys constraint
algebra is consistent with independent phase-tracked fading under stated assumptions;
full-Z worst case, Gaussian-surrogate MI lower bound/trusted DM composition and
operational/finite-size/composable security remain UNVALIDATED_SECURITY_MODEL.
All4094 protected existing files are unchanged. No production/source/config edits,
new Cw/AP/AO, full catalog/P1-P3, training/test access, publication evaluation,
production baseline/threshold certification, external edit, commit or push.
Frozen discrepancy/NOT_READY/ObjectiveC USER_STOPPED remain. Audit complete; STOP.


## EVID-0193 preparation - full geometry/fading/SKR audit

2026-10-17 user attachment b8e5bb91 explicitly authorizes audit-only runtime
configuration tracing, independent geometry/PDF/moments and fixed-source SKR
for four Dr/divergence combinations. results/full_geometry_fading_skr_audit_20261017/
startup_manifest.json protects4127 existing files. Runtime probe freshly rebuilds
4 channel states and8 SKRs; A uses binary overrides Dr.55/beam waist.0986760647,
not default.yaml Dr.08/theta223urad. Requested old-manuscript diagnostic uses233urad
explicitly. FreshA equals the historical saved physical state and both reference
SKRs have zero old/new residual. No geometry-deficient objective cache reused.
Independent geometry/PDF calculations pending; no production, source, config,
AP/AO, full catalog/mission/optimizer, training/test/publication or commit/push.


## EVID-0193 completion - full numerical geometry/fading/SKR audit

2026-10-17 audit COMPLETE with5 strict numerical comparison FAILs retained,
not an all-checks PASS. See results/full_geometry_fading_skr_audit_20261017/
validation_receipt.json and docs/FULL_GEOMETRY_FADING_SKR_AUDIT_VI.md (A-I).
CONFIGURATION_MATCH_CONFIRMED: reconstructed runtime Dr.55m, radius.275m,
full-angle10urad, w0=.0986760647169751m. Default.yaml remains Dr.08/theta223urad;
old-manuscript233urad is a separate diagnostic. Explicit binary overrides win.
FreshA physical state equals the saved state; both old/new reference SKRs have
zero residual.4 hardware cases x2 receivers are freshly evaluated, no objective
cache reuse/source builds/full catalog/missions. Geometry fingerprints and
arguments/return objects are recorded. No physics environment override path.

Independent70dps primitive-to-geometry/HV/Gd/PDF derivation and independent
quadrature reproduce same law. Raw sigma_R2 used, aperture-averaged v_sc not
used by active Literal PDF. Unbroadened pointing metadata A0/weq differs from
active from_physical recomputation using w_eff; both branches are identified.
RawA PDF retained total mass=.98412002722, active normalization=.98411732944;
conditioned current law preserves AoA atom. Raw Eq19 alone does not produce
conditioned m1. Source Cw and ensemble hash remain exact/authenticated.

94 initial comparisons:89 PASS,5 FAIL, unchanged. Independent high-precision
A m1=.2379088678213789 versus runtime .23790886783673015 (delta=-1.535124805052135e-11).
Root: src/channel/pointing_error.py:124-136 mu2 quad epsabs1e-18 at integral~5e-14.
Original mu2=5.0349262917105936e-14 vsMP=5.0349262957777165e-14; difference
-4.067122899811768e-23 is inside original error estimate2.381899496662549e-19.
Diagnostic tighter quadrature=5.034926295777721e-14. Gd delta=2.4221669808754953e-11.
Substituting only original mu2 in independent equations reconstructs all4 runtime
moment sets within1e-13.18 causal/metric/AoA checks pass; original5 FAILs are not
relabeled. D xi_f absolute delta5.157e-9 is relative2.184e-11; signed K delta~9e-15.

A independent idealK=-.7461405272043098 versus runtime-.74614052719539, difference
-8.919753824443433e-12; trustedK=-.4528722259878813 versus-.4528722259826575,
difference-5.2238213754662866e-12. All8 entropy bounds/physical covariances pass.
Fading output fraction98.87% remains correct. No noise/MI/Holevo error explaining
the negative sign is established. At same fixed source, independent m1 forB/C/D
is.00026403393702785954/.012392337848559115/.0006477631989111676; onlyA gives.2379089.

Verdicts are scoped: CONFIGURATION_MATCH_CONFIRMED; MOMENT_MISMATCH for strict
high-precision vs finite-quadrature comparison; NUMERICALLY_CONSISTENT for explicit
CF/quadrature/noise/MI/Holevo/signed-SKR checks within quantified errors;
UNVALIDATED_SECURITY_MODEL. No generic numerical/security PASS. Optional future
mu2 scaling/tolerance refinement is proposed only, not applied. All4127 protected
old files unchanged; production/source/config/frozen specs/defaults untouched.
No source/AP/AO, full22700/1600mission/P1-P3, training/test/publication, baseline/
threshold certification, ObjectiveC restart, external edit or commit/push.
Frozen historical mismatch/NOT_READY remain. Deliver audit and STOP.
