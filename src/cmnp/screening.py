"""Rule-based pre-screening and machine-learning prioritisation."""
import re
import numpy as np
import pandas as pd
from . import dictionaries as D
from .textutils import flag, count_hits, pathogen_regex

PLANT_CONTEXT = D.DISEASE_TERMS + "|" + "|".join(pathogen_regex(k) for k in D.PATHOGENS)


def screening_text(df):
    kw = (df.get("author_keywords", pd.Series("", index=df.index)).fillna("") + " ; " +
          df.get("index_keywords", pd.Series("", index=df.index)).fillna(""))
    return (df["title"].fillna("") + " . " + df["abstract"].fillna("") + " . " + kw)


def rule_flags(df):
    t = screening_text(df)
    title = df["title"].fillna("")
    out = pd.DataFrame(index=df.index)
    out["has_chitosan"] = flag(t, D.CHITOSAN)
    metal_any = pd.Series(False, index=df.index)
    for k, pat in D.METALS.items():
        metal_any |= flag(t, pat)
    out["has_metal"] = metal_any | flag(t, D.METAL_GENERIC)
    out["has_nano"] = flag(t, D.NANO)
    out["plant_hits"] = count_hits(t, PLANT_CONTEXT)
    out["plant_in_title"] = flag(title, PLANT_CONTEXT)
    out["offtarget_hits"] = count_hits(t, D.OFF_TARGET)
    dt = df["doc_type"].fillna("").str.lower()
    out["non_primary_type"] = dt.isin(D.NON_PRIMARY_TYPES)
    out["review_title"] = flag(title, D.REVIEW_TITLE)
    out["out_of_window"] = ~df["year"].between(2016, 2026)
    return out


def assign_tier(fl):
    """Tier H = send to human screening; L = low likelihood (audited + ML ranked);
    X = excluded by explicit rule (audited)."""
    reason = pd.Series("", index=fl.index)
    reason[fl.out_of_window] = "Outside 2016-2026"
    m = reason.eq("")
    reason[m & fl.non_primary_type] = "Not primary research (document type)"
    m = reason.eq("")
    reason[m & fl.review_title] = "Review/overview (title)"
    m = reason.eq("")
    reason[m & ~fl.has_chitosan] = "No chitosan term"
    m = reason.eq("")
    reason[m & ~fl.has_metal] = "No metal/metal-oxide term"
    tier = pd.Series("X", index=fl.index)
    ok = reason.eq("")
    high = ok & fl.has_nano & (fl.plant_hits > 0)
    tier[high] = "H"
    tier[ok & ~high] = "L"
    reason[ok & ~high] = "No plant-pathogen context"
    reason[high] = ""
    # priority score used to order human screening & to choose coding-check records
    score = (fl.plant_hits.clip(upper=8) + 3 * fl.plant_in_title.astype(int) - fl.offtarget_hits.clip(upper=5))
    return tier, reason, score


# ---------------------------------------------------------------- ML
def build_model(seed=2026):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.9, sublinear_tf=True, stop_words="english"),
        LogisticRegression(C=4.0, class_weight="balanced", max_iter=2000, random_state=seed),
    )


def wss_at_recall(y_true, scores, recall=0.95):
    """Work saved over sampling (Cohen et al. 2006) at the given recall."""
    order = np.argsort(-scores)
    y = np.asarray(y_true)[order]
    n, npos = len(y), y.sum()
    if npos == 0:
        return np.nan, np.nan
    k = int(np.searchsorted(np.cumsum(y), np.ceil(recall * npos)) + 1)
    return (n - k) / n - (1 - recall), k
