# Extended HAP–UAV planning benchmark

The Windows migration entry point is [MIGRATION_TO_PC.md](MIGRATION_TO_PC.md).
See [RUNNING_STATUS.md](RUNNING_STATUS.md) for the two independent studies.
The public branch contains source and tests. Continuation requires the owner's
private snapshot and a trusted checksum. Keep both outside Git.

## What runs

The fixed extended design compares frozen LTR-EACEG V1, EACEG, masked A2C,
masked DQN, masked PPO, n-step Dueling Double DQN, beam-search MPC, UCT-MCTS,
RankNet hybrid, categorical CEM-MPC and Discrete SAC. The design excludes
R-DQN pending verification. See the [literature matrix](docs/literature_matrix.md).
The separate CPU study schedules five fixed planners on its own 400 cells.

The extended design retains 17 million RL interactions and 2,160 prospective
evaluation missions. Paired units are weather roots. The four cloud conditions
share a root. Development uses eight roots and evaluation has twenty distinct
preallocated roots. New evaluation stays behind the full native evidence,
development, final-model, schedule and protocol checks. Original Stage 4 and
historical held-out data remain outside scope. Reported key values are
PE-limited finite-size estimates. Composable security is outside this benchmark.

## Reproduce the migration checks

With 64-bit CPython 3.12.10 installed and PowerShell in this directory, use a
fresh short checkout and the authenticated private archive.

~~~powershell
.\restore_snapshot.ps1 -Snapshot D:\UAV\uav_benchmark_training_snapshot.zip
.\setup_pc.ps1 -Device cpu
.\resume_training.ps1 -Study extended -Device cpu -DryRun
foreach ($suite in 'tests','cpu_tests','design','vendor/release/tests') {
    .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s $suite -v
    if ($LASTEXITCODE) { throw "Failed suite $suite" }
}
~~~

The existing extended controller, CPU scheduler, scientific package and
dependency lock supply the computation. The public RankNet template is checked
against the archived producer on restore. Its legacy path lives only in the
private copy. All training data, weights, logs, native binary resources,
experiment manifests and checkpoints stay local. Pickle input must come from
your own trusted backup. The migration never schedules the separate Stage 2 job.
