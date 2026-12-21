"""Small text helpers (normalisation, regex flags)."""
import re
import unicodedata
import pandas as pd


def norm_title(s):
    """Lower-case alphanumeric fingerprint of a title, for duplicate matching."""
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s.lower())


def norm_doi(s):
    if not isinstance(s, str) or not s.strip():
        return ""
    s = s.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s


def flag(series, pattern):
    """Boolean Series: does the text match the regex?"""
    return series.str.contains(pattern, flags=re.IGNORECASE, regex=True, na=False)


def count_hits(series, pattern):
    return series.str.count(re.compile(pattern, re.IGNORECASE)).fillna(0).astype(int)


def labels_from_dict(series, mapping, sep="; "):
    """For each text return the keys of `mapping` (key -> regex) that match."""
    comp = {k: re.compile(v if isinstance(v, str) else v[1], re.IGNORECASE) for k, v in mapping.items()}
    out = []
    for t in series.fillna(""):
        out.append(sep.join(k for k, c in comp.items() if c.search(t)))
    return pd.Series(out, index=series.index)


def pathogen_regex(term):
    return term if term.startswith("\\b") else r"\b" + re.escape(term).replace(r"\ ", r"[ -]")
