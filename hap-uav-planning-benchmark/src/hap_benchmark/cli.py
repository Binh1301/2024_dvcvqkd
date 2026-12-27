"""Command line for the independent extended planning study."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

from .io import ROOT, read, atomic_json, heartbeat


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "audit", "smoke", "train-statistics", "pilot", "train", "develop", "lock", "eval", "profile", "analyze", "plot", "resume", "status"))
    parser.add_argument("--run", type=Path, default=Path("runs/20261226_extended_01"))
    parser.add_argument("--method", choices=("a2c", "dqn", "ppo", "d3qn", "sac"), default="a2c")
    parser.add_argument("--lr", type=float, choices=(1e-4, 3e-4), default=1e-4)
    parser.add_argument("--reward", choices=("terminal", "potential"), default="terminal")
    parser.add_argument("--max-new-steps", type=int)
    parser.add_argument("--max-seconds", type=float)
    args = parser.parse_args(argv)
    run = (ROOT / args.run).resolve() if not args.run.is_absolute() else args.run.resolve()
    protected = [(ROOT / "vendor").resolve(), (ROOT.parent / "paper_uav_hap_cvqkd").resolve(), (ROOT.parent / "hap-uav-cvqkd").resolve()]
    if any(run == p or run.is_relative_to(p) for p in protected):
        parser.error("Benchmark output must be outside both original and frozen source repositories")
    if args.operation == "status":
        report = {"run": str(run), "progress": read(run/"progress.json") if (run/"progress.json").exists() else {"stage":"not_started"}}
        report["training"] = [{"path": str(p.relative_to(run)), **{k:v for k,v in read(p).items() if k in ("method","steps","target_steps","status","completed_episodes","updates","elapsed_s")}}
                              for p in sorted(run.glob("training/**/progress.json"))]
        report["evaluation_locked"] = (run/"protocol.lock.json").exists()
        report["new_evaluation_missions"] = len(list(run.glob("missions/evaluation/*/receipt.json")))
        report["original_stage4"] = "NOT_RUN"
        print(json.dumps(report, indent=2))
        return 0
    from . import pipeline
    run = pipeline.initialize(run)
    if args.operation == "prepare":
        result = {"run":str(run),"profile":"extended","planned_evaluation_missions":2160,"planned_rl_interactions":17000000}
    elif args.operation == "audit":
        result = pipeline.audit_stage(run)
    elif args.operation == "smoke":
        pipeline.audit_stage(run)
        result = pipeline.smoke_stage(run)
    elif args.operation == "train-statistics":
        pipeline.audit_stage(run)
        pipeline.smoke_stage(run)
        result = pipeline.train_statistics(run)
    elif args.operation == "pilot":
        pipeline.audit_stage(run)
        pipeline.smoke_stage(run)
        folder,result = pipeline.fit_trial(run,args.method,args.lr,args.reward,max_new_steps=args.max_new_steps,max_seconds=args.max_seconds)
        result = {"path":str(folder),**result}
    elif args.operation in ("train","develop"):
        pipeline.audit_stage(run)
        pipeline.smoke_stage(run)
        stats = pipeline.train_statistics(run)
        pipeline.native_development(run,stats)
        result = pipeline.rl_family(run,args.method,stats)
    elif args.operation == "lock":
        from .lifecycle import freeze_protocol
        result = freeze_protocol(run)
    elif args.operation == "eval":
        result = pipeline.evaluate_stage(run)
    elif args.operation == "profile":
        from .runtime import profile_selected
        result = profile_selected(run)
    elif args.operation == "analyze":
        from .analysis import analyze
        result = analyze(run,profile="extended")
    elif args.operation == "plot":
        from .plots import plots
        result = plots(run)
    elif args.operation == "resume":
        result = pipeline.run_all(run)
    print(json.dumps(result if result is not None else {"status":"operation_complete"},indent=2,default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
