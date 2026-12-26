# Frozen model

The actual native B_pair_H1 checkpoint and its receipt are included as package
resources under `hap_uav_cvqkd/_resources/models/`. Keeping them inside the
wheel allows model inference without this repository or any original checkout.

```python
from hap_uav_cvqkd.learning.ranker import load_frozen

model = load_frozen()
```

SHA-256: `21e57d37a3a7fda34ae97872e28d5e619ab6f99ee7464c093e2f0342451f0467`.
Use the XGBRanker wrapper: best iteration25 means26 active prediction rounds,
despite41 stored rounds. The V1 hybrid threshold is exactly
`0.15176333487033844`, with policy1, H1 and the32-feature compact schema.
New fits go to exclusive output directories and never replace this model.

The checkpoint is included in the local author-review candidate; external
redistribution rights and the release license still require author approval.
