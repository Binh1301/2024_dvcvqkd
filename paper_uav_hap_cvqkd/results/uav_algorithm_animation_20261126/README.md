# Four online UAV policies: scientific explanatory animation

**Illustrative simulation, not a publication benchmark or a validated QKD result.**
Video: `uav_algorithm_comparison.mp4`, 1920x1080, H.264/yuv420p, 30fps, 42s,
no audio. Suitable for PowerPoint/Canva. The movie contains slow decision stages,
accelerated missions, a post-trajectory processing diagram and final four-map
comparison. Pauses are explanatory; physical time is explicitly displayed.

| Parameter | Value / assumption |
|---|---|
| Operating square | 2000x2000m, equal aspect |
| Initial UAV / center | (300,400)m / (1000,1000)m |
| UAV / HAP altitude | 1000m / 20000m |
| Slot / speed bound | 1s / 35m/s |
| Initial propulsion energy | 240000J, equal for all algorithms |
| Cloud screen altitude | 2000m, illustrative planar screen |
| Clouds | Same saved16km reference, wind(-5,0)m/s, no wrapping/regeneration |
| Binary communication gate | A>=0.1dB, illustrative; not confirmed QKD outage |
| Candidate radii | 0, .25vmax, .5vmax, .75vmax, vmax and minimum-power speed, times dt |
| Candidate directions | 16 fixed compass angles; plus reachable center-directed point |
| Candidate count | 82 proposals including hover; same generator for every policy |
| Feasibility | Inside square, movement<=35m, slot energy<=remaining budget |
| Tie breaking | Minimum primary cost within1e-10; smallest heading change, then ID |
| Combined weight | lambda=1; separate per-slot min-max over feasible candidates |

Stationary restricts its action to hover at Q0; the same raw proposals are logged
but never substituted for hovering. It terminates when hover is unaffordable.
Distance-Greedy minimizes D, Energy-Greedy minimizes E, and the combined policy
minimizes Dnorm+Enorm. A zero normalization range gives zero for that criterion.
Directions are never prescribed to force a zigzag/circle or favorable outcome.
The Energy-Greedy turns that emerge near boundaries follow the deterministic tie
rule. Clouds, future state, finite-size keys and later rewards never enter selection.

## Propulsion assumptions and source

The nonlinear profile/induced/parasite power follows Eq6 and TableI in
[Zeng, Xu and Zhang, Energy Minimization for Wireless Communication with Rotary-Wing UAV](https://arxiv.org/pdf/1804.02238).
Parameters: weight100N, air density1.225kg/m3, rotor radius.5m, angular speed400rad/s,
solidity.05, drag ratio.3, induced correction.1, profile-drag coefficient.012.
Disc area is pi*R^2; hover profile and induced powers and v0 are derived from these.
Minimum-power speed is numerically minimized on[0,35]m/s and included in proposals.

`E_min(d,dt)=dt*P(d/dt)` here means the energy of the **restricted straight,
constant-speed one-slot action**. It is not a global minimum over arbitrary
within-slot velocity profiles, looping or acceleration. Hover has positive power;
nonzero minimum-power speed consumes less than hovering. Acceleration, turn,
takeoff, landing, avionics and communications energy are omitted. Discrete
heading changes do not claim real flight-dynamics feasibility. Terminated UAV
icons mark the end of the simulated mission; post-termination airborne dynamics
are not simulated or charged.

## Communication accounting and QKD boundary

Trajectories are generated completely before communication evaluation. The HAP
ray intersects the illustrative2km cloud screen at
`q_screen=q+(z_cloud-z_uav)/(z_hap-z_uav)*(center-q)`.
The reference cloud coordinate is `q_screen_x+5t`. Clear residence time is integrated
exactly over cell-crossing intervals of each straight slot leg. The totals may be
fractional seconds because links can cross cloud edges within a slot. The same
partial-interval accounting drives the animated dashboard. The display uses a
smooth translucent texture only for appearance; gate calculations use original
piecewise-constant binary cells. Clouds affect communication, never flight feasibility.

This uses the diagnostic0.1dB cloud field as an illustrative erasure gate; physical
transmittance is not overwritten with zero. No channel PDF, aggregate PDF, clustering,
SKR or finite-size key calculation is executed. Those stages are marked Pending /
Under development in the movie. No numerical key values, superiority claims or
algorithm ranking are produced. Average center distance means the equally weighted
mean of completed-slot endpoint distances. Results describe this single scenario.

## Data and reproduction

- `configuration.json`, `summary.json`, `final_summary.csv`: exact assumptions/results.
- `simulation.npz`: positions, remaining energy, slot costs, travel/center distance,
  clear durations and all82 candidate values/masks/scores at every attempted slot.
- `candidate_evaluations.csv`, `trajectory_metrics.csv`: readable detailed records.
- `generation_producers/`: exact initial data producer snapshots; later presentation
  corrections are separately bound by render_receipt.json/current hashes.
- `tests.log`, `test_scope.json`, `verification.json`: actual checks and limits.
- `frame_*.png`, `storyboard.png`: images from the rendered timeline.

From paper_uav_hap_cvqkd/ (NumPy/SciPy/Pillow plus imageio-ffmpeg0.8.1):

```powershell
# Fresh directory; existing numerical outputs cannot be overwritten.
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_algorithm_animation.py --output results/uav_algorithm_animation_new
# Render the saved simulation only:
.\.venv\Scripts\python.exe -X utf8 -B scripts/make_uav_algorithm_animation.py --render-only
.\.venv\Scripts\python.exe -X utf8 -B -m unittest tests.test_uav_algorithm_animation -v
```

Full repository suite NOT_RUN. Existing cloud results, QKD implementation and
frozen specs remain unchanged. Frozen historical-hash discrepancy and existing
security/publication lifecycle gates are not resolved or promoted by this demo.
