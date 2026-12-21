"""Run every figure script (each one is independent and can be run/edited alone)."""
import runpy
from pathlib import Path

here = Path(__file__).resolve().parent
for f in sorted(here.glob("fig*.py")):
    print("->", f.name)
    runpy.run_path(str(f), run_name="__main__")
