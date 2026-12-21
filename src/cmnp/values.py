"""Registry of every number that appears in the manuscript.

Scripts call `put("key", value)`; the manuscript template uses {{key}}.
Re-running the pipeline after human review therefore updates the text.
"""
import json
from .config import VALUES_JSON


def _load():
    if VALUES_JSON.exists():
        return json.loads(VALUES_JSON.read_text(encoding="utf-8"))
    return {}


def put(key, value, fmt=None):
    """Store a value. fmt e.g. '{:.1f}' or '{:,}' controls how it prints."""
    d = _load()
    if fmt is not None and value is not None:
        try:
            value = fmt.format(value)
        except (ValueError, TypeError):
            pass
    elif isinstance(value, float):
        value = f"{value:.2f}"
    elif isinstance(value, int) and abs(value) >= 1000:
        value = f"{value:,}"
    d[key] = value if isinstance(value, (str, int, float, bool)) or value is None else str(value)
    VALUES_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


def put_many(mapping, fmt=None):
    for k, v in mapping.items():
        put(k, v, fmt)


def get_all():
    return _load()


def join_list(items, last="and"):
    """['a','b','c'] -> 'a, b and c'."""
    items = [str(i) for i in items]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {last} " + items[-1]


def fmt_p(p):
    """APA-style p value text."""
    if p is None:
        return "NA"
    if p < 0.001:
        return "< 0.001"
    return f"= {p:.3f}"
