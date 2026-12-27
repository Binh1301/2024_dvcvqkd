"""Resume the already-started first pilot, then execute the ordered extended study."""
from __future__ import annotations
import argparse
from pathlib import Path
from filelock import FileLock
from hap_benchmark.io import ROOT,heartbeat
from hap_benchmark import pipeline


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',type=Path,default=Path('runs/20261226_extended_01'))
    args=ap.parse_args()
    run=pipeline.initialize((ROOT/args.run).resolve() if not args.run.is_absolute() else args.run.resolve())
    if not (run/'protocol.lock.json').exists() and not (run/'artifact_manifest.json').exists():
        with FileLock(str(run/'worker.lock'),timeout=0):
            pipeline.audit_stage(run)
            pipeline.smoke_stage(run)
            pipeline.train_statistics(run)
            # Same config, seed, target and checkpoint as the authorized512-step
            # administrative pilot slice. No fresh initialization or budget edit.
            pipeline.fit_trial(run,'a2c',1e-4,'terminal')
    pipeline.run_all(run)


if __name__=='__main__':main()
