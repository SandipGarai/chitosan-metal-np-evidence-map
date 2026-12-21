"""Re-runs the complete study from the raw database exports, then reproduce.py.

The raw exports are not distributed (database terms of use); place them in data/raw/
(or set the environment variable CMNP_RAW to their folder) as described in data/raw/README.md.
Steps 01-05 rebuild data/derived/ from the raw exports and the human decisions in data/human/.
"""
import runpy
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIPELINE = [ROOT / "pipeline" / f for f in ("01_build_corpus.py", "02_rule_screening.py", "03_reviewer_assignment.py",
                                           "04_screening_decisions.py", "05_code_and_export.py")]

if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    from cmnp import config as C
    missing = [f for f in [C.MERGED_XLSX, *C.SCOPUS_CSV.values()] if not f.exists()]
    if missing:
        sys.exit("Raw exports missing: " + ", ".join(str(m) for m in missing) +
                 "\nSee data/raw/README.md. To reproduce the published results run:  python reproduce.py")
    C.INTERIM.mkdir(parents=True, exist_ok=True)
    if C.VALUES_JSON.exists():
        C.VALUES_JSON.unlink()
    for p in PIPELINE:
        t0 = time.time()
        print(f"\n=== {p.relative_to(ROOT)}")
        sys.path.insert(0, str(p.parent))
        runpy.run_path(str(p), run_name="__main__")
        sys.path.pop(0)
        print(f"    done in {time.time() - t0:.1f}s")
    runpy.run_path(str(ROOT / "reproduce.py"), run_name="__main__")
