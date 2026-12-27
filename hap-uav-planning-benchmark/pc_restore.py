"""Install verified private artifacts once into an unused checkout."""
import argparse
from pathlib import PurePosixPath
import re
import tempfile
import zipfile
from pc_common import (ARCHIVE, ROOT, CPU, RUN, RANKNET, Path, sha, checksum, require,
                       check_pins, read, PINS)

METADATA = {"checkpoint_manifest.json", "training_status.json", "experiment_manifest.json"}


def hashes(text):
    result = {}
    for line in text.splitlines():
        h, name = line.split("  ", 1)
        require(re.fullmatch("[0-9a-f]{64}", h) and name not in result, "invalid checksum list")
        result[name] = h
    return result


def allowed(key):
    p = PurePosixPath(key)
    return (p.as_posix() == key and not p.is_absolute() and "\\" not in key and ":" not in key
            and all(not Path(x).is_reserved() and x not in (".", "..") and x.rstrip(". ") == x for x in p.parts)
            and (key in METADATA or key == RANKNET.as_posix() or key == "docs/verification/weather_calibration.json"
                 or key.startswith(("private/history/", "vendor/", CPU.as_posix() + "/", RUN.as_posix() + "/"))))


def verify_files(root, table):
    for key, h in table.items():
        require(allowed(key) and (root / key).resolve().is_relative_to(root) and sha(root / key) == h, key)
    check_pins(root)


def restore(archive, expected):
    if expected is None:
        expected = hashes(read(archive.with_name("SHA256SUMS.txt")))[ARCHIVE]
    require(sha(archive) == expected.lower(), "archive hash mismatch")
    targets = [RUN, CPU, RANKNET, Path("vendor"), Path("docs/verification"), Path("private"),
               *(Path(k) for k in sorted(METADATA)), Path("SHA256SUMS.txt")]
    for rel in targets:
        path = ROOT / rel
        require(path.resolve().is_relative_to(ROOT) and not path.exists() and not path.is_symlink(),
                f"Refusing overwrite of {rel}. Use resume or a fresh clone.")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".pc") as d, zipfile.ZipFile(archive) as z:
        temp = Path(d).resolve()
        raw = z.read("SHA256SUMS.txt")
        table = hashes(raw.decode("utf-8"))
        names = z.namelist()
        require(set(names) == set(table) | {"SHA256SUMS.txt"} and len(set(k.casefold() for k in names)) == len(names),
                "unexpected archive members")
        require(all(table[r.as_posix()] == h for r, h in PINS.items()), "wrong run")
        for key, h in table.items():
            path = temp / key
            require(allowed(key) and path.resolve().is_relative_to(temp), "unsafe archive member")
            blob = z.read(key)
            require(checksum(blob) == h, key)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(blob)
        (temp / "SHA256SUMS.txt").write_bytes(raw)
        check_pins(temp)
        require(all((temp / rel).exists() for rel in targets), "incomplete snapshot")
        for rel in targets:
            (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
            (temp / rel).rename(ROOT / rel)
    verify_files(ROOT, table)
    print("Snapshot restored and verified", expected, len(table), "artifacts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    restore(args.archive.resolve(), args.sha256)
