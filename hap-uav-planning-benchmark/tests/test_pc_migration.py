"""Migration adapters. No benchmark workers or new weather are launched."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch
import pc_cpu
import pc_device
import pc_restore
import pc_resume
from pc_common import ROOT, RUN, CPU, PILOT, data, sha
from hap_benchmark import neural, pipeline, training
from hap_benchmark.io import digest


class TransferTests(unittest.TestCase):
    def test_untrusted_paths(self):
        for key in ("../x", "/etc/x", "private/history/../x", "runs/other/x", "vendor/foo:bar",
                    "vendor/aux.txt", "vendor/./a", "vendor/x. ", "vendor/../README.md",
                    "src/hap_benchmark/training.py", "cpu_benchmark/missions.py"):
            self.assertFalse(pc_restore.allowed(key), key)
        self.assertTrue(pc_restore.allowed((PILOT / "checkpoint.json").as_posix()))

    def test_corruption_or_duplicate_checksum_fails(self):
        with self.assertRaises(ValueError):
            pc_restore.hashes(("a" * 64 + "  vendor/test\n") * 2)
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "file.zip"
            p.write_bytes(b"broken")
            with self.assertRaisesRegex(ValueError, "archive hash mismatch"):
                pc_restore.restore(p, "a" * 64)

    def test_no_implicit_handoff(self):
        with patch("sys.argv", ["pc_resume.py"]), patch.object(pc_resume, "resume_extended") as call:
            with self.assertRaises(SystemExit):
                pc_resume.main()
            call.assert_not_called()

    def test_resolve(self):
        with patch.object(torch.cuda, "is_available", return_value=False):
            self.assertEqual(pc_device.resolve("auto"), "cpu")
            with self.assertRaises(RuntimeError):
                pc_device.resolve("cuda")
        with patch.object(torch.cuda, "is_available", return_value=True):
            self.assertEqual(pc_device.resolve("cpu"), "cpu")
            self.assertEqual(pc_device.resolve("auto"), "cuda")

    def test_transfer_keeps_gradient_and_serialization(self):
        # Exercise the tensor bridge with CPU tensors even on a non-CUDA laptop.
        torch.manual_seed(12)
        original = neural.CandidateNetwork(2)
        wrapped = pc_device.accelerated(neural.CandidateNetwork, "cpu")(2)
        wrapped.load_state_dict(original.state_dict())
        batch = (torch.ones(1, 2), torch.ones(1, 3, 8), torch.ones(1, 3, dtype=torch.bool))
        for net in (original, wrapped):
            scores, values = net(*batch)
            (scores.sum() + values.sum()).backward()
        for a, b in zip(original.parameters(), wrapped.parameters(), strict=True):
            self.assertTrue(torch.equal(a.grad, b.grad))

    def test_cpu_child_entry(self):
        command = ["python", "-B", "-X", "utf8", "-m", "cpu_benchmark.storage", "pilot", "cell", "id"]
        with patch("subprocess.Popen") as launch:
            pc_cpu.WorkerProcess.Popen(command)
            self.assertEqual(launch.call_args.args[0], command[:4] + [str(ROOT / "pc_cpu.py")] + command[6:])

    def test_changed_weather_or_identity_fails(self):
        with TemporaryDirectory() as tmp, patch.object(pc_cpu, "OUT", Path(tmp)):
            folder = Path(tmp) / "missions" / "pilot" / "x"
            folder.mkdir(parents=True)
            ident = dict(tape_path=str(Path(tmp) / "weather/pilot/root/p20.npy"), cell_id="x", protocol_id="a")
            path = folder / "identity.json"
            old = dict(ident, tape_path="old/weather/pilot/root/p20.npy")
            path.write_text(json.dumps(old))
            with patch.object(pc_cpu, "native_identity", return_value=ident):
                self.assertEqual(pc_cpu.identity("pilot", ident, {}), old)
                for changed in (dict(old, protocol_id="b"), dict(old, tape_path="old/weather/pilot/root/p40.npy")):
                    path.write_text(json.dumps(changed))
                    with self.assertRaises(ValueError):
                        pc_cpu.identity("pilot", ident, {})

    def test_ranknet_completed_skip_and_integrity(self):
        from hap_benchmark import ranknet
        with TemporaryDirectory() as tmp, pc_device.training_device("cpu"):
            d = Path(tmp)
            (d / "checkpoint.pt").write_bytes(b"checkpoint")
            (d / "model.pt").write_bytes(b"model")
            receipt = dict(status="ok", seed=1, checkpoint_sha256=sha(d / "checkpoint.pt"),
                           model_sha256=sha(d / "model.pt"))
            (d / "receipt.json").write_text(json.dumps(receipt))
            self.assertEqual(ranknet.train(d, seed=1), receipt)
            (d / "model.pt").write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                ranknet.train(d, seed=1)

    @unittest.skipUnless((ROOT / "training_status.json").is_file(), "needs restored private snapshot")
    def test_completed_native_pilot_never_reinvokes_policy(self):
        # Use a disposable lock and skip a completed pilot via the real worker.
        from cpu_benchmark import missions
        from contextlib import nullcontext
        plan = data(ROOT / CPU / "pilot_design.json")
        row = plan["schedule"][0]
        with patch.object(missions, "identity", pc_cpu.identity), patch.object(missions, "accepted", pc_cpu.accepted), \
                patch.object(missions, "FileLock", return_value=nullcontext()), patch.object(missions, "run_mission") as run:
            missions.worker("pilot", row["cell_id"], digest(plan))
            run.assert_not_called()

    @unittest.skipUnless((ROOT / "training_status.json").is_file(), "needs restored private snapshot")
    def test_original_cli_preconditions(self):
        run = ROOT / RUN
        pointer = sha(ROOT / PILOT / "checkpoint.json")
        with patch.object(pipeline, "build", side_effect=AssertionError("weather generation")):
            self.assertEqual(pipeline.initialize(run), run)
            pipeline.audit_stage(run)
            pipeline.smoke_stage(run)
            self.assertEqual(len(pipeline.train_statistics(run)["rows"]), 16)
        self.assertEqual(pointer, sha(ROOT / PILOT / "checkpoint.json"))
        self.assertEqual(training.producer_identity(), data(ROOT / PILOT / "resolved.json")["producer"])
