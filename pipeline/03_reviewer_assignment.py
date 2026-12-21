# %% [markdown]
# # 03 Reviewer assignment (random, seeded, frozen)
# Draws which records each reviewer screened and coded. The assignment used in the study is
# distributed in data/human/assignment_*.csv and is never redrawn if those files exist.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
from cmnp import config as C
from cmnp.values import put

rng = np.random.default_rng(C.SEED)
corpus = pd.read_csv(C.INTERIM / "corpus_screened.csv", low_memory=False)

fa = C.HUMAN / "assignment_screening.csv"
if not fa.exists():
    H = corpus.loc[corpus.tier == "H", "rec_id"].to_numpy()
    rng.shuffle(H)
    n_ov = int(round(C.OVERLAP_FRACTION * len(H)))
    ov, rest = H[:n_ov], H[n_ov:]
    half = len(rest) // 2
    L = corpus.loc[(corpus.tier == "L") & (corpus.abstract_quality == "full"), "rec_id"].to_numpy()
    X = corpus.loc[(corpus.tier == "X") & (corpus.abstract_quality == "full") &
                   corpus.rule_reason.isin(["No chitosan term", "No metal/metal-oxide term",
                                            "Review/overview (title)"]), "rec_id"].to_numpy()
    aL = rng.choice(L, C.AUDIT_LOW_N, replace=False)
    aX = rng.choice(X, C.AUDIT_EXCL_N, replace=False)
    rows = [(r, 1, "overlap") for r in ov] + [(r, 2, "overlap") for r in ov]
    rows += [(r, 1, "single") for r in rest[:half]] + [(r, 2, "single") for r in rest[half:]]
    rows += [(r, 1 + (i % 2), "audit_L") for i, r in enumerate(aL)]
    rows += [(r, 1 + (i % 2), "audit_X") for i, r in enumerate(aX)]
    assign = pd.DataFrame(rows, columns=["rec_id", "reviewer", "role"])
    assign["order"] = rng.permutation(len(assign))
    assign = assign.sort_values(["reviewer", "order"])
    assign["item_no"] = assign.groupby("reviewer").cumcount() + 1
    assign.to_csv(fa, index=False)
assign = pd.read_csv(fa)

fc = C.HUMAN / "assignment_coding.csv"
if not fc.exists():
    pool = corpus.loc[(corpus.tier == "H") & (corpus.priority >= 6) & (corpus.abstract_quality == "full"), "rec_id"].to_numpy()
    n_unique = C.CODING_CHECK_N - C.CODING_OVERLAP_N
    pick = rng.choice(pool, C.CODING_OVERLAP_N + 2 * n_unique, replace=False)
    ov, u1, u2 = pick[:C.CODING_OVERLAP_N], pick[C.CODING_OVERLAP_N:C.CODING_OVERLAP_N + n_unique], pick[C.CODING_OVERLAP_N + n_unique:]
    rows = [(r, 1, "overlap") for r in ov] + [(r, 2, "overlap") for r in ov] + \
           [(r, 1, "single") for r in u1] + [(r, 2, "single") for r in u2]
    c = pd.DataFrame(rows, columns=["rec_id", "reviewer", "role"])
    c["order"] = rng.permutation(len(c))
    c = c.sort_values(["reviewer", "order"])
    c["item_no"] = c.groupby("reviewer").cumcount() + 1
    c.to_csv(fc, index=False)
cassign = pd.read_csv(fc)

put("n_screen_overlap", int(assign.loc[assign.role == "overlap", "rec_id"].nunique()))
put("n_screen_per_reviewer", int(assign.groupby("reviewer").size().mean()), "{:,}")
put("n_audit_L", int((assign.role == "audit_L").sum()))
put("n_audit_X", int((assign.role == "audit_X").sum()))
put("n_coding_check_total", int(cassign.rec_id.nunique()))
put("n_coding_overlap", int(cassign.loc[cassign.role == "overlap", "rec_id"].nunique()))
print(assign.groupby(["reviewer", "role"]).size())
