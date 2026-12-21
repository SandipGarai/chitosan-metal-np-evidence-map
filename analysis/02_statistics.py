# %% [markdown]
# # 02 Statistics on the included studies
# * annual growth (negative-binomial GLM), included studies vs Scopus core corpus
# * metal x pathogen-group association (chi-square, Monte-Carlo p, adjusted residuals, BH)
# * evidence maturity (logistic regression: greenhouse/field vs in vitro)
# * reporting of mechanism, defence, safety, co-benefits (proportions + time trend)
# Every number used in the text goes to results/values.json; every figure's data to results/figdata/.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
from cmnp import config as C
from cmnp import stats as S
from cmnp.dictionaries import METAL_NAMES, PATHOGEN_GROUP_ORDER, SETTING_ORDER, CROPS
from cmnp.values import put, fmt_p, join_list

inc = pd.read_csv(C.INCLUDED, low_memory=False)
corpus = pd.read_csv(C.RECORDS, low_memory=False)
N = len(inc)
yrs = range(C.YEAR_MIN, C.LAST_COMPLETE_YEAR + 1)

# %% 1. temporal growth ------------------------------------------------------
core = corpus.loc[corpus.in_scopus_web & corpus.year.between(C.YEAR_MIN, C.YEAR_MAX)]
c_core = core.year.value_counts().reindex(range(C.YEAR_MIN, C.YEAR_MAX + 1), fill_value=0)
c_inc = inc.year.value_counts().reindex(range(C.YEAR_MIN, C.YEAR_MAX + 1), fill_value=0)
annual = pd.DataFrame({"year": c_core.index, "core": c_core.values, "included": c_inc.values})
annual["complete_year"] = annual.year <= C.LAST_COMPLETE_YEAR

res = {}
for col in ["core", "included"]:
    d = annual.loc[annual.complete_year, ["year", col]].rename(columns={col: "n"})
    out, fit = S.growth_nb(d, base_year=C.YEAR_MIN)
    res[col] = out
    annual[f"{col}_fit"] = np.nan
    annual.loc[annual.complete_year, f"{col}_fit"] = fit["fit"].values
    annual.loc[annual.complete_year, f"{col}_lo"] = fit["lo"].values
    annual.loc[annual.complete_year, f"{col}_hi"] = fit["hi"].values
    put(f"agr_{col}", out["agr"], "{:.1f}"); put(f"agr_{col}_lo", out["agr_lo"], "{:.1f}")
    put(f"agr_{col}_hi", out["agr_hi"], "{:.1f}"); put(f"agr_{col}_p", fmt_p(out["p"]))
    put(f"doubling_{col}", out["doubling"], "{:.1f}"); put(f"nb_alpha_{col}", out["alpha"], "{:.3f}")
    put(f"pois_disp_{col}", out["pois_dispersion"], "{:.2f}")
    put(f"pseudoR2_{col}", out["pseudo_r2"], "{:.2f}")
gd = S.growth_difference(annual.loc[annual.complete_year, ["year", "core"]].rename(columns={"core": "n"}),
                         annual.loc[annual.complete_year, ["year", "included"]].rename(columns={"included": "n"}),
                         base_year=C.YEAR_MIN)
put("growth_ratio", gd["ratio"], "{:.3f}"); put("growth_ratio_lo", gd["lo"], "{:.3f}")
put("growth_ratio_hi", gd["hi"], "{:.3f}"); put("growth_ratio_p", fmt_p(gd["p"]))
put("n_core_2016_2026", int(len(core)))
put("n_inc_2026", int(c_inc.get(2026, 0)))
put("share_since_2021", 100 * (inc.year >= 2021).mean(), "{:.1f}")

# evidence level by year (proportions) for Fig 2b
LEVELS = SETTING_ORDER + (["Not clear"] if (inc.highest_level == "Not clear").any() else [])
lvl = pd.crosstab(inc.year, inc.highest_level).reindex(columns=LEVELS, fill_value=0)
lvl = lvl.reindex(range(C.YEAR_MIN, C.YEAR_MAX + 1), fill_value=0)
annual.to_csv(C.FIGDATA / "fig2a_annual_counts.csv", index=False)
lvl.reset_index().to_csv(C.FIGDATA / "fig2b_level_by_year.csv", index=False)
pd.DataFrame([{"series": k, **v} for k, v in res.items()]).to_csv(C.TABLES / "growth_models.csv", index=False)

# %% 2. composition: metals, pathogens, crops ---------------------------------------
metal_counts = pd.Series({m: inc.metals.fillna("").str.split("; ").apply(lambda L: m in L).sum() for m in METAL_NAMES})
metal_counts = metal_counts.sort_values(ascending=False)
for m, v in metal_counts.items():
    put(f"n_metal_{m}", int(v)); put(f"pct_metal_{m}", 100 * v / N, "{:.1f}")
absent = [METAL_NAMES[m].lower() for m, v in metal_counts.items() if v == 0]
rare = [f"{METAL_NAMES[m].lower()} (n = {v})" for m, v in metal_counts.items() if 0 < v <= 3]
put("metals_absent", join_list(absent, "or") if absent else "none")
put("metals_rare", join_list(rare) if rare else "none")
mid = [(m, v) for m, v in metal_counts.items() if m not in ("Ag", "Cu", "Zn") and v > 3]
put("metals_mid", join_list(f"{METAL_NAMES[m].lower()} ({v})" for m, v in mid) if mid else "no other metal")
put("n_multi_metal", int((inc.n_metals > 1).sum())); put("pct_multi_metal", 100 * (inc.n_metals > 1).mean(), "{:.1f}")
put("pct_top3_metals", 100 * inc.metal_cat.isin(["Ag", "Cu", "Zn"]).mean(), "{:.1f}")
put("pct_oxide", 100 * inc.oxide_form.mean(), "{:.1f}")

grp = pd.Series({g: inc.pathogen_groups.fillna("").str.contains(g).sum() for g in PATHOGEN_GROUP_ORDER})
for g, v in grp.items():
    put(f"n_grp_{g}", int(v)); put(f"pct_grp_{g}", 100 * v / N, "{:.1f}")
gen = inc.pathogens.fillna("").str.split("; ").explode()
gen = gen[gen != ""].value_counts()
gen = gen[[g[0].isupper() for g in gen.index]]   # true genera only (drops 'nematode', 'root-knot', virus terms)
top_gen = gen.head(15)
for i, (g, v) in enumerate(top_gen.head(5).items(), 1):
    put(f"top_genus_{i}", g); put(f"top_genus_{i}_n", int(v))
crop = inc.crops.fillna("").str.split("; ").explode()
crop = crop[crop != ""].value_counts()
put("n_crop_named", int((inc.crops.fillna("") != "").sum()))
put("pct_crop_named", 100 * (inc.crops.fillna("") != "").mean(), "{:.1f}")
named_crops = crop[~crop.index.str.startswith(("Other", "Cash"))]      # skip catch-all buckets
for i, (c, v) in enumerate(named_crops.head(3).items(), 1):
    put(f"top_crop_{i}", c.lower()); put(f"top_crop_{i}_n", int(v))
cg = inc.crop_groups.fillna("").str.split("; ").explode()
cg = cg[cg != ""].value_counts()
for g, v in cg.items():
    put(f"n_cropgrp_{g}", int(v))
put("cropgrp_ranked", ", ".join(f"{g.lower()} ({v} studies)" if i == 0 else f"{g.lower()} ({v})" for i, (g, v) in enumerate(cg.head(3).items())))

# evidence-gap map: metal x genus (top 15) -> Fig 4a ; metal x crop group -> Fig 4b
rows = []
for m in [k for k in METAL_NAMES if metal_counts.get(k, 0) > 0]:
    has_m = inc.metals.fillna("").str.split("; ").apply(lambda L: m in L)
    for g in top_gen.index:
        rows.append({"metal": m, "genus": g, "n": int((has_m & inc.pathogens.fillna("").str.split("; ").apply(lambda L: g in L)).sum())})
gap = pd.DataFrame(rows).pivot(index="metal", columns="genus", values="n").loc[:, top_gen.index]
gap = gap.loc[gap.sum(1).sort_values(ascending=False).index]
gap.to_csv(C.FIGDATA / "fig4a_gapmap_metal_genus.csv")
rows = []
for m in gap.index:
    has_m = inc.metals.fillna("").str.split("; ").apply(lambda L: m in L)
    for lv in LEVELS:
        rows.append({"metal": m, "level": lv, "n": int((has_m & (inc.highest_level == lv)).sum())})
pd.DataFrame(rows).pivot(index="metal", columns="level", values="n").loc[gap.index, LEVELS].to_csv(
    C.FIGDATA / "fig4b_metal_level.csv")
put("n_gap_cells_empty", int((gap.values == 0).sum())); put("n_gap_cells", int(gap.size))
put("pct_gap_cells_empty", 100 * (gap.values == 0).mean(), "{:.1f}")

# crop x pathogen group bubble data -> Fig 5a
rows = []
for c, (cgrp, _) in CROPS.items():
    has_c = inc.crops.fillna("").str.split("; ").apply(lambda L: c in L)
    for g in PATHOGEN_GROUP_ORDER:
        rows.append({"crop": c, "crop_group": cgrp, "group": g,
                     "n": int((has_c & inc.pathogen_groups.fillna("").str.contains(g)).sum())})
pd.DataFrame(rows).to_csv(C.FIGDATA / "fig5a_crop_pathogen.csv", index=False)

# %% 3. association metal x pathogen group --------------------------------------
sub = inc.loc[inc.metal_cat.isin(["Ag", "Cu", "Zn", "Other"]) &
              inc.group_cat.isin(["Fungi", "Oomycetes", "Bacteria", "Nematodes", "Viruses", "Multiple"])].copy()
sub["grp3"] = sub.group_cat.replace({"Oomycetes": "Oomycetes/other", "Nematodes": "Oomycetes/other",
                                     "Viruses": "Oomycetes/other", "Multiple": "Oomycetes/other"})
tab = pd.crosstab(sub.metal_cat, sub.grp3).reindex(index=["Ag", "Cu", "Zn", "Other"],
                                                    columns=["Fungi", "Bacteria", "Oomycetes/other"], fill_value=0)
cs = S.chisq_mc(tab, reps=5000, seed=C.SEED)
adj, exp = S.adjusted_residuals(tab)
p_cell = 2 * (1 - __import__("scipy").stats.norm.cdf(np.abs(adj.values.ravel())))
q_cell = S.bh(p_cell).reshape(adj.shape)
put("chi2", cs["chi2"], "{:.2f}"); put("chi2_df", cs["dof"], "{}"); put("chi2_p", fmt_p(cs["p_mc"]))
put("cramers_v", cs["cramers_v"], "{:.2f}"); put("chi2_n", cs["n"], "{}")
assoc = pd.DataFrame({"metal": np.repeat(tab.index, tab.shape[1]), "group": np.tile(tab.columns, tab.shape[0]),
                      "observed": tab.values.ravel(), "expected": exp.values.ravel().round(2),
                      "adj_resid": adj.values.ravel().round(2), "q_BH": q_cell.ravel().round(4)})
assoc.to_csv(C.FIGDATA / "fig5b_metal_group_residuals.csv", index=False)
sig = assoc[assoc.q_BH < 0.05]
put("assoc_sig_cells", "; ".join(f"{METAL_NAMES.get(r.metal, r.metal)}-{r.group} (adjusted residual = {r.adj_resid:+.2f}, q = {r.q_BH:.3f})"
                                 for r in sig.itertuples()) if len(sig) else "none")

# %% 4. evidence maturity: logistic regression ------------------------------------
lr_df = inc.loc[inc.highest_level != "Not clear"].copy()
lr_df["year_c"] = lr_df.year - 2021
lr_df["metal"] = pd.Categorical(lr_df.metal_cat.replace({"Unspecified": "Other"}), categories=["Ag", "Cu", "Zn", "Other"])
lr_df["pgroup"] = pd.Categorical(np.where(lr_df.group_cat == "Fungi", "Fungi",
                                          np.where(lr_df.group_cat == "Bacteria", "Bacteria", "Other/not stated")),
                                 categories=["Fungi", "Bacteria", "Other/not stated"])
m, tidy, fit = S.logistic(lr_df, "in_planta ~ year_c + C(metal) + C(pgroup)")
tidy.to_csv(C.TABLES / "table3_logistic_inplanta.csv", index=False)
put("lr_n", fit["n"], "{}"); put("lr_chi2", fit["lr"], "{:.2f}"); put("lr_df", fit["df"], "{}")
put("lr_p", fmt_p(fit["p_lr"])); put("lr_r2", fit["mcfadden"], "{:.3f}")
t = tidy.set_index("term")
for term, key in [("year_c", "year"), ("C(metal)[T.Cu]", "cu"), ("C(metal)[T.Zn]", "zn"), ("C(metal)[T.Other]", "oth"),
                  ("C(pgroup)[T.Bacteria]", "bact"), ("C(pgroup)[T.Other/not stated]", "ogrp")]:
    if term in t.index:
        put(f"or_{key}", t.at[term, "OR"], "{:.2f}"); put(f"or_{key}_lo", t.at[term, "lo"], "{:.2f}")
        put(f"or_{key}_hi", t.at[term, "hi"], "{:.2f}"); put(f"or_{key}_p", fmt_p(t.at[term, "p"]))
put("n_level_clear", len(lr_df))
for lv in SETTING_ORDER + ["Not clear"]:
    v = int((inc.highest_level == lv).sum())
    put("n_lvl_" + lv.split("/")[0].replace(" ", "").lower(), v)
    put("pct_lvl_" + lv.split("/")[0].replace(" ", "").lower(), 100 * v / N, "{:.1f}")
put("pct_inplanta", 100 * inc.in_planta.mean(), "{:.1f}")
n_nc = int((inc.highest_level == "Not clear").sum())
put("phrase_notclear", f"; the test level could not be determined for {n_nc} studies ({100 * n_nc / N:.1f}%)" if n_nc else "")
put("pct_field", 100 * inc.field.mean(), "{:.1f}")

# %% 5. reporting of mechanisms, safety and co-benefits (+ trend) ---------------------
attrs = {"mech_direct": "Direct antimicrobial mechanism", "mech_defence": "Host defence induction",
         "mech_omics": "Gene expression/omics", "cobenefit_growth": "Growth or yield benefit",
         "cobenefit_nutrition": "Nutritional benefit", "cobenefit_seed": "Seed priming/treatment",
         "green": "Green/biogenic synthesis", "biosafety": "Safety/toxicity assessment"}
rows = []
for col, lab in attrs.items():
    x = int(inc[col].sum())
    pr, lo, hi = S.clopper_pearson(x, N)
    _, td, _ = S.logistic(inc.assign(year_c=inc.year - 2021), f"{col} ~ year_c")
    tr = td.set_index("term").loc["year_c"]
    rows.append({"attribute": lab, "key": col, "n": x, "pct": 100 * pr, "lo": 100 * lo, "hi": 100 * hi,
                 "OR_year": tr.OR, "OR_lo": tr.lo, "OR_hi": tr.hi, "p": tr.p})
rep = pd.DataFrame(rows)
rep["q_BH"] = S.bh(rep.p.values)
rep.to_csv(C.FIGDATA / "fig6_reporting.csv", index=False)
for r in rep.itertuples():
    put(f"pct_{r.key}", r.pct, "{:.1f}"); put(f"n_{r.key}", r.n)
    put(f"or_trend_{r.key}", r.OR_year, "{:.2f}"); put(f"q_trend_{r.key}", fmt_p(r.q_BH))
both = int(((inc.mech_direct == 1) & (inc.mech_defence == 1)).sum())
put("n_mech_both", both); put("pct_mech_both", 100 * both / N, "{:.1f}")
put("n_field_biosafety", int(((inc.field == 1) & (inc.biosafety == 1)).sum()))

# %% 6. countries of included studies ---------------------------------------------
import ast
cl = inc.countries.apply(lambda s: ast.literal_eval(s) if isinstance(s, str) and s.startswith("[") else [])
first = inc.first_country.fillna("")
cnt = pd.Series([c for L in cl for c in set(L)]).value_counts()
mcp = cl.apply(lambda L: len(set(L)) > 1)
ctry = pd.DataFrame({"country": cnt.index, "papers": cnt.values})
ctry["scp"] = [int(((first == c) & ~mcp).sum()) for c in ctry.country]
ctry["mcp"] = [int(((first == c) & mcp).sum()) for c in ctry.country]
ctry.to_csv(C.FIGDATA / "fig3a_countries.csv", index=False)
from cmnp.geo import ISO2
put("n_countries", len(cnt)); put("n_known_country", int((cl.str.len() > 0).sum()))
for i, (c, v) in enumerate(cnt.head(3).items(), 1):
    put(f"top_country_{i}", ISO2.get(c, c)); put(f"top_country_{i}_n", int(v))
    put(f"top_country_{i}_pct", 100 * v / max(1, (cl.str.len() > 0).sum()), "{:.1f}")
put("pct_mcp", 100 * mcp[cl.str.len() > 0].mean(), "{:.1f}")

# journals of included studies
jr = inc.journal.dropna().value_counts()
put("n_journal_missing", int(inc.journal.isna().sum()))
jr.head(12).rename_axis("journal").reset_index(name="papers").to_csv(C.FIGDATA / "fig3b_journals.csv", index=False)
put("n_journals_inc", int(jr.size)); put("top_journal", jr.index[0]); put("top_journal_n", int(jr.iloc[0]))

# %% 7. Table 1: characteristics by metal family -------------------------------------
def pct(x):
    return f"{x.sum()} ({100 * x.mean():.0f})"
rows = []
for mc in ["Ag", "Cu", "Zn", "Other", "All"]:
    d = inc if mc == "All" else inc.loc[inc.metal_cat.replace({"Unspecified": "Other"}) == mc]
    if not len(d):
        continue
    g = d.pathogens.fillna("").str.split("; ").explode()
    g = g[g != ""].value_counts()
    c = d.crops.fillna("").str.split("; ").explode()
    c = c[c != ""].value_counts()
    rows.append({"Metal family": "All studies" if mc == "All" else ("Other metals" if mc == "Other" else METAL_NAMES[mc]),
                 "Studies, n": len(d), "Years (median)": int(d.year.median()),
                 "Most frequent pathogens": ", ".join(g.head(3).index) or "-",
                 "Most frequent crops": ", ".join(c.head(3).index) or "-",
                 "Greenhouse/pot or field, n (%)": pct(d.in_planta),
                 "Defence induction, n (%)": pct(d.mech_defence),
                 "Safety assessed, n (%)": pct(d.biosafety)})
pd.DataFrame(rows).to_csv(C.TABLES / "table2_characteristics.csv", index=False)
print(pd.DataFrame(rows).to_string())
print(res, gd, cs, sep="\n")

# %% 7b. sensitivity: add the studies excluded under full-text rule 2 ----------------
sens = pd.read_csv(C.INCLUDED_SENS, low_memory=False)
def key_pcts(d):
    return {"top-3 metals": 100 * d.metal_cat.isin(["Ag", "Cu", "Zn"]).mean(),
            "fungi": 100 * d.pathogen_groups.fillna("").str.contains("Fungi").mean(),
            "in planta": 100 * d.in_planta.mean(), "field": 100 * d.field.mean(),
            "defence": 100 * d.mech_defence.mean(), "safety": 100 * d.biosafety.mean()}
a, b = key_pcts(inc), key_pcts(sens)
diff = {k: b[k] - a[k] for k in a}
pd.DataFrame({"main analysis (%)": a, "with rule-2 studies (%)": b, "difference (points)": diff}).round(1).to_csv(
    C.TABLES / "sensitivity_rule2.csv")
put("n_sens", len(sens)); put("n_sens_added", len(sens) - N)
put("sens_maxdiff", max(abs(x) for x in diff.values()), "{:.1f}")

# %% 8. ready-made phrases (so the text never contradicts the numbers) --------------
def sig(p_text):
    return "statistically significant" if p_text.startswith("<") or float(p_text.split("=")[-1]) < 0.05 else "not statistically significant"
put("phrase_assoc", sig(fmt_p(cs["p_mc"])))
put("phrase_assoc_short", "differed" if cs["p_mc"] < 0.05 else "did not differ significantly")
put("phrase_growth_diff", ("grew more slowly than" if gd["ratio"] < 1 else "grew faster than") if gd["p"] < 0.05
    else "grew at a rate statistically indistinguishable from")
t_year = t.loc["year_c"] if "year_c" in t.index else None
put("phrase_year_inplanta", "increased" if t_year.p < 0.05 and t_year.OR > 1 else
    ("decreased" if t_year.p < 0.05 else "did not change significantly"))
sigtr = rep[rep.q_BH < 0.05]
put("phrase_trends", ("the reporting of " + join_list(sigtr.attribute.str.lower()) + " changed significantly over time (Benjamini–Hochberg-adjusted q < 0.05)")
    if len(sigtr) else "none changed significantly over time after Benjamini–Hochberg adjustment")
low = rep.sort_values("pct").head(3)
put("phrase_least_reported", ", ".join(f"{a.lower()} ({p:.1f}%)" for a, p in zip(low.attribute, low.pct)))
put("pct_ag_cu_zn_inplanta", join_list(f"{100 * inc.loc[inc.metal_cat == m, 'in_planta'].mean():.0f}%" for m in ["Ag", "Cu", "Zn"]))
