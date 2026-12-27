"""Start the existing ordered controller only after explicit study handoff."""
import argparse
from datetime import datetime
import os
import platform
import sys

from filelock import FileLock
from pc_common import ROOT, RUN, CPU, data, sha, require
from check_environment import environment, verify_extended
from pc_device import training_device


def resume_extended(device):
    import continue_extended
    original = sys.argv
    try:
        sys.argv = ["continue_extended.py", "--run", str(ROOT / RUN)]
        with training_device(device):
            continue_extended.main()
    finally:
        sys.argv = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", choices=("extended", "cpu-panel", "all"), default="extended")
    parser.add_argument("--device", choices=("cpu", "cuda", "auto"), default="cpu")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--confirm-handoff", action="store_true")
    args = parser.parse_args()
    if not args.dry_run and not args.confirm_handoff:
        parser.error("First retire the selected laptop writer and its automatic restarts. Then confirm handoff.")
    os.chdir(ROOT)
    with FileLock(str(ROOT / ".pc-controller.lock"), timeout=0):
        from hap_benchmark.io import atomic_json
        from pc_cpu import verify_panel, run
        device = environment("cpu" if args.study == "cpu-panel" else args.device)
        if args.study in ("extended", "all"):
            verify_extended()
        if args.study in ("cpu-panel", "all"):
            verify_panel()
        if args.dry_run:
            print("Dry run complete. No training, mission or stage transition.")
            return
        import torch
        stamp = datetime.now().astimezone()
        event = dict(at=stamp.isoformat(), study=args.study, requested=args.device, resolved=device,
                     os=platform.system(), torch=str(torch.__version__), cuda=torch.version.cuda,
                     gpu=torch.cuda.get_device_name(0) if device == "cuda" else None,
                     device_adapter_sha256=sha(ROOT / "pc_device.py"), cpu_adapter_sha256=sha(ROOT / "pc_cpu.py"),
                     snapshot=data(ROOT / "training_status.json")["captured"], handoff_confirmed=True)
        atomic_json(ROOT / "private" / "launches" / (stamp.strftime("%Y%m%dT%H%M%S%f") + ".json"),
                    event, immutable=True)
        if args.study in ("cpu-panel", "all"):
            run()
            require(data(ROOT / CPU / "complete.json")["status"] == "COMPLETE_CPU_PLANNING",
                    "CPU study has not finished")
        if args.study in ("extended", "all"):
            resume_extended(device)


if __name__ == "__main__":
    main()
