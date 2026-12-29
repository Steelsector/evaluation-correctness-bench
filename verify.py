"""Replay both suites without writing into historical result directories."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(directory, *args):
    subprocess.run([sys.executable, *args], cwd=directory, check=True)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def require(ok, label):
    if not ok:
        raise SystemExit(f"Mismatch in {label}")


def verify(tmp):
    run(ROOT, "-m", "unittest", "-q")
    original = read(ROOT / "results/report.json")
    original.pop("python")
    for split, count in [("dev", 14), ("held", 15), ("all", 29)]:
        dest = tmp / split
        run(ROOT, "bench.py", "--split", split, "--out", str(dest))
        actual = read(dest / "report.json")
        actual.pop("python")
        rows = [r for r in original["rows"] if split == "all" or r["split"] == split]
        require(len(rows) == count and actual["rows"] == rows, split)
        if split == "all":
            require(actual == original, "report.json")
            for name in ("cases.csv", "summary.csv"):
                require(
                    (dest / name).read_bytes()
                    == (ROOT / "results" / name).read_bytes(),
                    name,
                )

    src = ROOT / "signed_currency"
    for name in ("evaluate.py", "test_currency.py", "cases.json"):
        shutil.copyfile(src / name, tmp / name)
    run(tmp, "-m", "unittest", "-q")
    run(tmp, "evaluate.py")
    for name in ("report.json", "results.csv"):
        require((src / name).read_bytes() == (tmp / name).read_bytes(), name)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        verify(Path(directory))
    print("Both snapshots match.")
