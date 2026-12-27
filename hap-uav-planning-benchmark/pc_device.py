"""Optional accelerator for network math, with CPU-facing model interfaces."""
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
import torch

from pc_common import require, data, sha


def resolve(request):
    available = torch.cuda.is_available()
    if request == "cuda" and not available:
        raise RuntimeError("CUDA unavailable. Check driver and PyTorch build or choose cpu.")
    return "cuda" if request != "cpu" and available else "cpu"


def accelerated(base, device):
    # CPU initialization preserves the original seed stream. Transfer before
    # Adam is constructed, including for the SAC critics and deep-copied targets.
    class DeviceNetwork(base):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.to(device)

        def forward(self, *inputs):
            output = super().forward(*(x.to(device) for x in inputs))
            if isinstance(output, tuple):
                return tuple(x.cpu() for x in output)
            return output.cpu()
    return DeviceNetwork


def ranknet_done(folder, seed):
    receipt = folder / "receipt.json"
    if not receipt.exists():
        return None
    old = data(receipt)
    if old["status"] != "ok":
        return None
    require(old["seed"] == seed and old["checkpoint_sha256"] == sha(folder / "checkpoint.pt")
            and old["model_sha256"] == sha(folder / "model.pt"), "RankNet completed artifacts changed")
    return old


@contextmanager
def training_device(device):
    """Single-controller scope only. Evaluation and timings retain CPU inference."""
    from hap_benchmark import training, neural, ranknet, audit
    original_learner, original_train = training.Learner, ranknet.train
    original_source = ranknet.FROZEN_SOURCE
    ranknet.FROZEN_SOURCE = audit.DEFAULT_RELEASE

    class DeviceLearner(original_learner):
        def __init__(self, *args, **kwargs):
            original = neural.CandidateNetwork
            try:
                neural.CandidateNetwork = accelerated(original, device)
                super().__init__(*args, **kwargs)
            finally:
                neural.CandidateNetwork = original

    @wraps(original_train)
    def train(output, seed, **kwargs):
        folder = Path(output)
        done = ranknet_done(folder, seed)
        if done:
            return done
        original = ranknet.RankNet
        try:
            if device == "cuda":
                ranknet.RankNet = accelerated(original, device)
            return original_train(output, seed=seed, **kwargs)
        finally:
            ranknet.RankNet = original

    try:
        if device == "cuda":
            training.Learner = DeviceLearner
        ranknet.train = train
        yield
    finally:
        training.Learner, ranknet.train = original_learner, original_train
        ranknet.FROZEN_SOURCE = original_source
