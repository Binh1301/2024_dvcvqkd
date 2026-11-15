# Color rendering, fewer labels

Presentation-only update: CLWC uses YlGnBu; binary colors are #eaf2f8/#226a9a.
Long title and footer paragraphs removed. Times, red windows, coordinate units,
CLWC scale and diagnostic0.1dB threshold retained.

Input is the unchanged sealed `results/cloud_panorama_16km_20261115_v2/panorama.npz`.
No field regeneration or scientific-model changes. All15 source-package files
retain their hashes; scientific producer functions have identical ASTs.
PDF remains vector with embedded fonts; PNG2880x1300/400dpi. Final render inspected.
Full/scientific test suites NOT_RUN for this cosmetic update; renderer/data/export
assertions and `git diff --check` passed. See verification.json.

Reproduce from paper_uav_hap_cvqkd/:

```powershell
.\.venv\Scripts\python.exe -X utf8 -B scripts/build_cloud_panorama_16km.py --render-only --receipt-directory results/cloud_panorama_color_20261116
```

The previous monochrome figure and producer are preserved in previous_render/.
Original source-package receipts/verifier describe that historical monochrome
rendering; this directory's receipts describe the current colored figure.
Frozen-flow reference and diagnostic-only interpretation remain unchanged.
