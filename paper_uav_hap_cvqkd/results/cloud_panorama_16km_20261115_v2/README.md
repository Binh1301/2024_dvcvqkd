# Independent 16x2 km cloud panorama

User explicitly authorized a new 16x2 km domain to match the reference PDF's
two horizontal strips and red sampling windows. This is separate from every
old 2x2 km result and from the old 1000-frame stationary AR(1) sequence.

| Parameter | Value |
|---|---|
| Domain/grid | 16x2 km; 400x50 cells; 40 m/cell |
| Window | 2x2 km; 50x50 cells |
| Reference-window times | 0, 300, 1000 s |
| Window offsets | 0, 1500, 5000 m |
| Wind | vx=-5 m/s, vy=0 |
| Temporal interpretation | Frozen reference: G_t(x,y)=G_ref(x-vx*t,y); no AR steps |
| Seed | 20261111; new grid/domain, not the old saved samples |
| Spatial generator | Existing two-scale spectral Gaussian law, u=5, wf=0.35, wc=1 |
| CLWC mapping | Existing positive-part surrogate, L0=0.1 g/m3; old fixed gamma reused |
| Attenuation | Existing literal visibility law; N=100 cm^-3; slab0.5 km; 1550 nm |
| Binary | A>=0.1 dB, illustrative only; physical T remains 10^(-A/10)>0 |
| Figure | 7.2x3.25 inches, vector PDF and PNG400dpi |

Rightward red-window offsets are reference sampling coordinates under leftward
cloud advection, not a reversal of the wind. The overlap of the first two windows
is intentional. At1500m, the origin is37.5 cells: the latent field is evaluated
using its spectral definition, then CLWC/A/T/b are recomputed. Integer origins
use exact in-domain slices. No binary interpolation, wrapping or fictitious
1000th frame of the old AR sequence is used.

panorama.npz saves Gaussian/CLWC/A/T/b reference arrays and all three local windows.
metadata.json binds inherited source/configuration hashes and all assumptions.
generation_producer.py preserves the exact data producer. The CLWC scale follows
the generated values (maximum297.14mg/m3), not the reference PDF's15mg/m3 scale.
No parameters were tuned to mimic that external realization. No measured-cloud,
meteorological, finite-size SKR, official QKD outage or HAP-UAV geometry validation.

Reproduce from paper_uav_hap_cvqkd/:

```powershell
# Fresh independent dataset; never overwrite an existing numerical output folder.
.\.venv\Scripts\python.exe -X utf8 -B scripts/build_cloud_panorama_16km.py --output results/cloud_panorama_16km_new
# Redraw the delivered arrays only:
.\.venv\Scripts\python.exe -X utf8 -B scripts/build_cloud_panorama_16km.py --render-only --output results/cloud_panorama_16km_20261115_v2
# Dedicated tests and sealed-package verification:
.\.venv\Scripts\python.exe -X utf8 -B -m unittest tests.test_cloud_panorama_16km -v
.\.venv\Scripts\python.exe -X utf8 -B results/cloud_panorama_16km_20261115_v2/verify.py
```

74 scoped tests passed:7 new panorama tests plus67 existing cloud tests. Full
repository suite NOT_RUN. The prior binary package's read-only verifier confirms
its61 artifacts and2011 protected old files unchanged. Old six-panel figure and
producer are archived in figures/analysis/ieee_cloud_six_panels_before_panorama_20261115/.

The first new attempt remains in results/cloud_panorama_16km_20261115/ with its
failed test log. FFT integer translation introduced a2.75e-14 rounding discrepancy
against an exact spatial crop. v2 uses exact slices at integer offsets; its test
now requires bit-for-bit equality rather than relaxing the tolerance. The0.5-cell
case is independently checked against a full complex FFT. Original data unchanged.

Lifecycle/security/frozen-model status unchanged; frozen historical-hash conflict
and official0.55m threshold blockers remain. No QKD evaluation, source/AP work,
training/test/heldout/publication evaluation or official trajectory integration.
