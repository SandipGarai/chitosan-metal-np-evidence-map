"""Reproduces every number, table and figure of the paper from the distributed data
(data/human + data/derived). CPU only, about one minute. No raw database exports needed.

    python reproduce.py                 # everything
    python reproduce.py --only figures  # just redraw the figures (after editing a figure script)

Outputs: results/values.json, results/tables/, results/figdata/, results/figures/
"""
import argparse
import runpy
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from cmnp.public import restore_values  # noqa: E402

STEPS = [
    ("agreement", ROOT / "analysis" / "01_coding_agreement.py"),
    ("statistics", ROOT / "analysis" / "02_statistics.py"),
    ("bibliometrics", ROOT / "analysis" / "03_bibliometrics.py"),
    ("tables", ROOT / "analysis" / "04_tables.py"),
    ("figures", ROOT / "figures" / "make_all_figures.py"),
]


def run(steps):
    for name, path in steps:
        t0 = time.time()
        print(f"\n=== {name}: {path.relative_to(ROOT)}")
        sys.path.insert(0, str(path.parent))
        runpy.run_path(str(path), run_name="__main__")
        sys.path.pop(0)
        print(f"    done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", choices=[s for s, _ in STEPS])
    a = ap.parse_args()
    if not a.only:
        restore_values()          # numbers from screening (pipeline steps 01-05), frozen in data/derived
    run([(s, p) for s, p in STEPS if not a.only or s in a.only])
    print("\nDone. See results/")
