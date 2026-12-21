"""Makes `import cmnp` work even if the package was not pip-installed
(e.g. when running cells interactively in VS Code)."""
import sys
from pathlib import Path

try:
    _here = Path(__file__).resolve().parent
except NameError:                      # VS Code interactive window
    _here = Path.cwd()
    if _here.name != "scripts" and (_here / "scripts").exists():
        _here = _here / "scripts"
_src = _here.parent / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))
