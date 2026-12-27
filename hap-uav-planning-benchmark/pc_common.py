"""Shared migration paths and immutable input identities. Standard library only."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
RUN = Path("runs/20261226_extended_01")
CPU = Path("results/cpu_advanced_planning_benchmark")
PILOT = RUN / "training/a2c/pilot/lr0.0001_terminal"
WHEEL = Path("vendor/hap_uav_cvqkd-0.1.0rc1-py3-none-any.whl")
RANKNET = Path("src/hap_benchmark/ranknet.py")
ARCHIVE = "uav_benchmark_training_snapshot.zip"
PINS = {
    WHEEL: "66fc1bacfe7d4b5b6417091e39a7f152bd2081075b9e4dd062e488259baa3a2e",
    RANKNET: "04e31e981d0b95a4be5f3f75fc23c5e35d2df7f2260c365332049eb9454adc95",
    Path("vendor/release/RELEASE_MANIFEST.json"): "30a5926e7049ff60d0b09349dd2a44f7b9ae599781839a635f784f965431f346",
    RUN / "resolved_protocol.json": "fe92d17c1562b6406686cd316b82c7e11aad3dd4f1412a94ef91dcab5fce26e8",
    RUN / "seed_manifest.json": "14eedb360e56961f3e825e89bb71e50175f7d7e9cea2fce1c0674cfbc040410c",
    CPU / "protocol.lock.json": "dd67424621d3ab54f1679ea07732d9a779237bb45f45ad83b26e829b7d644d66",
    CPU / "preflight.json": "424c95b0faeb6bb97b466b16421a9f459827ebaead309bc49398a0e4944220c2",
}


def require(value, message):
    if not value:
        raise ValueError(str(message))


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def data(path):
    return json.loads(read(path))


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checksum(blob):
    return hashlib.sha256(blob).hexdigest()


def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def check_pins(root):
    for rel, expected in PINS.items():
        require(sha(root / rel) == expected, rel)
    # Only the guard's historic locator is private. All model code must match.
    portable = read(ROOT / (str(RANKNET) + ".in")).splitlines()
    legacy = read(root / RANKNET).splitlines()
    diff = [(a, b) for a, b in zip(portable, legacy, strict=True) if a != b]
    require(len(diff) == 1 and all(x.startswith("FROZEN_SOURCE = ") for x in diff[0]),
            "RankNet template differs from frozen implementation")
