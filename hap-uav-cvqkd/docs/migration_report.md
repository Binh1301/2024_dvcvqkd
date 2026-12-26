# Migration report

An explicit allowlist created this independent `hap-uav-cvqkd` repository beside
the original research checkout. No source/result/model was moved out of or
deleted from the original. Original historical experiments, datasets, trained
models, state documents, branch and commit were preserved.

## Source extraction

Native PDTE functions formerly under `results/pdte_finite_size_study/` now live
in `channel/`; exact bin integration is a normal module function. The original
homodyne receiver and mission PE/exposure calculations now live in `qkd/`.
The IEEE2019 energy class is in `energy/`; native candidate/benchmark/EACEG/LTR
selectors are in `planning/`. Cloud generation/current-mask prediction,
learning features/labels/teacher continuation and mission execution have their
own small modules. There is no runtime import of research code from `results/`
and no fallback lookup in the original checkout.

The original dynamic backend loader was replaced by explicit package imports.
The source initializer reads exact bundled source arrays and initializes the
same marginal/Gauss-Hermite nodes. Complete mission execution is packaged with
new IO/CLI adapters; selectors and physics remain native. The new resource
integrity manifest complements, rather than replaces, the original source and
checkpoint identities and numerical regressions.

The [native AST check](verification/native_AST.json) checks87 definitions:
86 mathematical definitions are identical including numerical constants,
defaults and control flow; one expected backend-loader adapter is explicitly
classified. Numerical comparison validates the source/receiver/runner adapters.
Ruff formatting was separately verified to leave the complete Python AST
unchanged. Production source-to-destination hashes and transformations are in
[migration_manifest.json](migration_manifest.json).

The original78 unit-test bodies were migrated with module-location changes;
14 additional scientific/provenance/seed/CLI tests were added. Retained legacy
mechanical helpers support those native fixtures; they are not new comparison
algorithms. Experimental H4/AR/AW/RankSVM and other study packages are omitted.

Hash-bound package resources are explicitly exempt from Git text conversion;
every resource's Git clean-filter output was checked against its actual raw
bytes. Other source/documentation text uses LF. This prevents clone-time CRLF/LF
conversion from invalidating frozen payloads or their receipts. Original payload
hashes remain unchanged; see [git_byte_policy.json](verification/git_byte_policy.json).

## Included data and models

The actual B_pair_H1 UBJ checkpoint, selection/configuration/source metadata,
exact256-state source arrays, original942/96 train/calibration rows,240-mission
development tables and24 representative native trajectories are included.
Four complete mask sequences for the protocol-selected exposed seed529959808
are compressed losslessly. All numeric arrays preserve their original dtype
and values. Paths/logs identifying the original machine and private manuscripts
were excluded. Data transformations and original digests are recorded in
[data_provenance.json](data_provenance.json).

The packaged weather was also regenerated from the original24km generator and
archived fixed thresholds, matching every label in3001 frames at all four
conditions. Large raw Gaussian fields and historical outputs are not needed
for a local demo, ranker fit, representative mission or terminal PE evaluation.
No public artifact host, DOI or download URL was invented.

## Interfaces, packaging and outputs

The editable package and a wheel expose model loading, synthetic simulation,
archived dataset export, bounded full-terminal demo teacher generation, native
ranker training, six-method comparison, terminal PE, serial timing, figure
reproduction and GIF generation. New outputs use exclusive creation.
Numerical dependencies are pinned to the verified reference versions. Default
thread counts match native single-thread numerical defaults. Publication-scope
execution is refused; representative evaluation accepts only included exposed
weather and frozen settings. Unsupported options and conflicting overrides
are rejected.

CI is configured for Python3.12 on Linux and Windows with dependency install,
Ruff lint/format checks, all unit tests, a lightweight simulation, native model
load/inference, dataset export, recorded training recipe and wheel build. Hosted
CI itself has not run because nothing has been pushed. Action versions follow
the official [checkout](https://github.com/actions/checkout) and
[setup-python](https://github.com/actions/setup-python) usage documentation.

## Figure corrections

Ten3.5-inch single-column PDF/PNG figure pairs were rendered from the actual
frozen-V1 comparison, with green LTR-EACEG and the exact six algorithms.
Four GIFs use the original saved EACEG/LTR paths, real current cloud maps,
shared physical clock and each mission's own end. New derivative figures
preserve the original observations, confidence intervals and full vertices.
Initial label-bound failures were corrected and archived outside this release;
final export checks reject canvas overflow. No H4 observation was relabeled.

## Remaining author decisions

Software and numerical verification are separate from scientific/security
certification and redistribution rights. The broader specification/source/PE
limitations are retained. No open-source license or unconfirmed author/DOI
metadata was applied. The candidate requires the final author checklist before
any push or public distribution.
