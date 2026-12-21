"""Writing the distributed (abstract-free) data files."""
import json
import shutil
from . import config as C


def public(df):
    """Drop columns that hold publisher-copyrighted text or raw database fields."""
    return df.drop(columns=[c for c in C.PRIVATE_COLUMNS if c in df.columns])


def snapshot_values():
    """Freeze the numbers produced by the full pipeline (steps 01-05) into data/derived."""
    shutil.copy2(C.VALUES_JSON, C.VALUES_PIPELINE)


def restore_values():
    """Start results/values.json from the frozen pipeline numbers (used by reproduce.py)."""
    C.VALUES_JSON.write_text(C.VALUES_PIPELINE.read_text(encoding="utf-8"), encoding="utf-8")
    return json.loads(C.VALUES_JSON.read_text(encoding="utf-8"))
