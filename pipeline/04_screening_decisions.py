# %% [markdown]
# # 04 Screening decisions
# Combines the rule-based tiers with the human decisions in data/human/:
#   screening_reviewer1.csv, screening_reviewer2.csv   title/abstract screening (incl. blinded audit records)
#   conflicts_resolution.csv                            consensus decisions on reviewer disagreements
#   ml_ranked_check.csv                                 decisions on the top classifier-ranked unscreened records
#   fulltext_assessment.csv                             full-text eligibility (+ verified codes, used in step 05)
# Also estimates reviewer agreement (Cohen's kappa), the audit miss rate and the classifier performance.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score, average_precision_score
from cmnp import config as C
from cmnp.screening import build_model, wss_at_recall, screening_text
from cmnp.stats import kappa_ci, landis_koch, clopper_pearson
from cmnp.values import put

corpus = pd.read_csv(C.INTERIM / "corpus_screened.csv", low_memory=False)
assign = pd.read_csv(C.HUMAN / "assignment_screening.csv")
put("provisional", False)


def norm(s):
    return s.astype(str).str.strip().str.capitalize().replace({"Nan": np.nan, "": np.nan})


# %% title/abstract screening by the two reviewers
r = {}
for rv in (1, 2):
    d = pd.read_csv(C.HUMAN / f"screening_reviewer{rv}.csv")
    r[rv] = d.set_index("rec_id")["decision"].pipe(norm)
hv = assign.copy()
hv["dec"] = [r[rv].get(rid, np.nan) for rid, rv in zip(hv.rec_id, hv.reviewer)]
wide = hv.pivot_table(index="rec_id", columns="reviewer", values="dec", aggfunc="first")
wide.columns = [f"d{c}" for c in wide.columns]
wide["role"] = assign.groupby("rec_id")["role"].first().reindex(wide.index)

bin_ = lambda s: np.where(pd.Series(s).isin(["Include", "Unsure"]), "Include", "Exclude")
ov = wide[wide.role == "overlap"].dropna(subset=["d1", "d2"])
k = kappa_ci(bin_(ov.d1), bin_(ov.d2), reps=C.BOOT_REPS, seed=C.SEED)
k3 = kappa_ci(ov.d1.values, ov.d2.values, reps=C.BOOT_REPS, seed=C.SEED)
put("kappa_screen", k["kappa"], "{:.2f}"); put("kappa_screen_lo", k["lo"], "{:.2f}")
put("kappa_screen_hi", k["hi"], "{:.2f}"); put("agree_screen", 100 * k["agree"], "{:.1f}")
put("kappa_screen3", k3["kappa"], "{:.2f}"); put("kappa_screen_label", landis_koch(k["kappa"]))
put("n_overlap_screened", k["n"])

conf = ov[bin_(ov.d1) != bin_(ov.d2)]
put("n_conflicts", len(conf))
ac = pd.read_csv(C.HUMAN / "conflicts_resolution.csv").set_index("rec_id")["final_decision"].pipe(norm)


def final(row):
    if row.role == "overlap":
        a, b = bin_([row.d1])[0], bin_([row.d2])[0]
        if a == b:
            return a
        v = ac.get(row.name, np.nan)
        return v if isinstance(v, str) else "Include"      # unresolved -> carried to full text
    v = row.d1 if pd.notna(row.d1) else row.d2
    return "Exclude" if v == "Exclude" else "Include"      # Include and Unsure go to full text


wide["final"] = wide.apply(final, axis=1)
dec = corpus[["rec_id", "tier", "rule_reason", "priority", "abstract_quality"]].copy()
dec["ta_decision"] = np.where(dec.tier == "H", "pending", "Exclude")
dec["ta_source"] = np.where(dec.tier == "H", "pending", "rule")
m = dec.rec_id.isin(wide.index)
dec.loc[m, "ta_decision"] = dec.loc[m, "rec_id"].map(wide["final"])
dec.loc[m, "ta_source"] = dec.loc[m, "rec_id"].map(wide["role"]).map(
    {"overlap": "dual human", "single": "single human", "audit_L": "audit (human)", "audit_X": "audit (human)"})

# %% blinded audit of rule-based exclusions
aud = wide[wide.role.isin(["audit_L", "audit_X"])]
x, n = int((aud.final == "Include").sum()), len(aud)
pr, lo, hi = clopper_pearson(x, n)
put("n_audit_missed", x); put("n_audit_total", n)
put("audit_miss_pct", 100 * pr, "{:.1f}"); put("audit_miss_hi", 100 * hi, "{:.1f}")

# %% classifier: cross-validated performance and ranking of records nobody screened
txt = screening_text(corpus).set_axis(corpus.rec_id)
lab = dec.set_index("rec_id")
labelled = lab.index[lab.ta_source.str.contains("human|audit")]
y = (lab.loc[labelled, "ta_decision"] == "Include").astype(int).values
model = build_model(C.SEED)
skf = StratifiedKFold(n_splits=C.ML_FOLDS, shuffle=True, random_state=C.SEED)
p_cv = cross_val_predict(model, txt.loc[labelled].values, y, cv=skf, method="predict_proba")[:, 1]
wss, _ = wss_at_recall(y, p_cv, C.ML_TARGET_RECALL)
put("ml_n_train", len(y)); put("ml_n_pos", int(y.sum()))
put("ml_auc", roc_auc_score(y, p_cv), "{:.3f}"); put("ml_ap", average_precision_score(y, p_cv), "{:.3f}")
put("ml_wss95", 100 * wss, "{:.1f}")
order = np.argsort(-p_cv)
pd.DataFrame({"screened_frac": np.arange(1, len(y) + 1) / len(y),
              "recall": np.cumsum(y[order]) / y.sum()}).to_csv(C.ML_CURVE, index=False)
model.fit(txt.loc[labelled].values, y)
unseen = lab.index[(lab.ta_source == "rule") & (lab.abstract_quality == "full")]
p_un = pd.Series(model.predict_proba(txt.loc[unseen].values)[:, 1], index=unseen)
thr = np.quantile(p_cv[y == 1], 1 - C.ML_TARGET_RECALL)
put("ml_n_unseen", len(unseen)); put("ml_n_flagged", int((p_un >= thr).sum()))
put("ml_topk", min(C.ML_TOP_K_CHECK, len(p_un)))

mc = pd.read_csv(C.HUMAN / "ml_ranked_check.csv")
mc["decision"] = norm(mc["decision"])
add = mc.loc[mc.decision == "Include", "rec_id"]
dec.loc[dec.rec_id.isin(add), ["ta_decision", "ta_source"]] = ["Include", "ranked check (human)"]
put("n_ml_added", len(add)); put("n_ml_checked", int(mc.decision.notna().sum()))
put("phrase_ml_added", "added no further studies" if len(add) == 0 else f"added {len(add)} studies")

# %% full-text eligibility
ta_inc = dec.loc[dec.ta_decision == "Include", "rec_id"]
put("n_ta_included", len(ta_inc)); put("n_ta_excluded", int(len(dec) - len(ta_inc)))
put("n_human_screened", int(dec.ta_source.str.contains("human").sum()))
ft = pd.read_csv(C.HUMAN / "fulltext_assessment.csv").set_index("rec_id")
ft = ft.loc[ft.index.isin(ta_inc)]
elig = ft["eligible"].astype(str).str.strip().str.lower()
retr = ft["full_text_retrieved"].astype(str).str.strip().str.lower()
missing = set(ta_inc) - set(ft.index[elig.isin(["yes", "no"])])
if missing:
    raise SystemExit(f"{len(missing)} title/abstract includes have no full-text decision, e.g. {sorted(missing)[:5]}")
included = ft.index[elig == "yes"]
put("fulltext_done", True)
put("n_ft_assessed", len(ft)); put("n_ft_not_retrieved", int((retr == "no").sum()))
put("n_ft_abstract_only", int(((retr == "no") & (elig == "yes")).sum()))
put("n_ft_excluded", int((elig == "no").sum()))
put("n_ft_excl_unavailable", int(((elig == "no") & (ft.exclusion_reason == "Full text not available")).sum()))
put("n_included", len(included))

dec["included"] = dec.rec_id.isin(included)
dec.to_csv(C.DECISIONS, index=False)
print("title/abstract includes:", len(ta_inc), "| included after full text:", len(included))
