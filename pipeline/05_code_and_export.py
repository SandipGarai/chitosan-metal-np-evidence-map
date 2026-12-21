# %% [markdown]
# # 05 Code the included studies and export the distributed data
# * machine codes from controlled vocabularies (src/cmnp/dictionaries.py), applied to title + abstract + keywords
# * replaced by the codes verified from the full texts (FINAL_* columns of data/human/fulltext_assessment.csv)
# * sensitivity set: + studies excluded under full-text decision rule (ii)
# * machine codes of the coding-check records (for the agreement analysis)
# * export of all derived files WITHOUT abstracts to data/derived/, and of the pipeline numbers

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
from cmnp import config as C
from cmnp.coding import code_studies, OVERRIDABLE, BOOL_COLS, to_bool
from cmnp.geo import country_lists
from cmnp.public import public, snapshot_values
from cmnp.values import put

corpus = pd.read_csv(C.INTERIM / "corpus_screened.csv", low_memory=False)
dec = pd.read_csv(C.DECISIONS)
ids = dec.loc[dec.included, "rec_id"]
FT = pd.read_csv(C.HUMAN / "fulltext_assessment.csv").set_index("rec_id")


def apply_overrides(df):
    """Replace machine codes by the verified FINAL_* values; returns (df, number of codes changed)."""
    n = 0
    for c in OVERRIDABLE:
        col = f"FINAL_{c}"
        if col not in FT:
            continue
        v = FT[col].dropna()
        v = v[v.astype(str).str.strip() != ""]
        for rid, val in v.items():
            m = df.rec_id == rid
            if m.any():
                new = to_bool(val) if c in BOOL_COLS else str(val).strip()
                old = df.loc[m, c].iloc[0]
                if (to_bool(old) if c in BOOL_COLS else str(old)) != new:
                    n += 1
                df.loc[m, c] = new
    return df, n


def derive(df):
    """Variables used by the statistics."""
    top_metals = ["Ag", "Cu", "Zn"]
    df["year"] = df["year"].astype(int)
    df["countries"], df["first_country"] = country_lists(df)
    df["metal_cat"] = np.where(df.main_metal.isin(top_metals), df.main_metal,
                               np.where(df.main_metal == "", "Unspecified", "Other"))
    df["n_groups"] = df.pathogen_groups.str.count(";") + (df.pathogen_groups != "").astype(int)
    df["group_cat"] = np.where(df.n_groups > 1, "Multiple", np.where(df.n_groups == 0, "Not stated", df.pathogen_groups))
    df["in_planta"] = df.highest_level.isin(["Greenhouse/pot", "Field"]).astype(int)
    df["field"] = (df.highest_level == "Field").astype(int)
    df["green"] = (df.synthesis == "Green/biogenic").astype(int)
    for c in BOOL_COLS:
        df[c] = df[c].map(to_bool).astype(int)
    return df


inc, n_over = apply_overrides(code_studies(corpus.loc[corpus.rec_id.isin(ids)].copy()))
inc = derive(inc)
put("n_code_overrides", n_over)
put("n_included_coded", len(inc))
sens_ids = list(ids) + [r for r in C.SENSITIVITY_RULE2_IDS if r in set(corpus.rec_id)]
sens, _ = apply_overrides(code_studies(corpus.loc[corpus.rec_id.isin(sens_ids)].copy()))
sens = derive(sens)

# machine codes for the records of the coding check (agreement analysis, step analysis/01)
ca = pd.read_csv(C.HUMAN / "assignment_coding.csv")
mach = code_studies(corpus.loc[corpus.rec_id.isin(ca.rec_id.unique())].copy())
mach_cols = ["rec_id", "metals", "main_metal", "pathogen_groups", "highest_level", "synthesis",
             "mech_direct", "mech_defence", "cobenefit_growth", "biosafety"]

# %% export (no abstracts)
public(corpus).to_csv(C.RECORDS, index=False, encoding="utf-8")
public(inc).to_csv(C.INCLUDED, index=False, encoding="utf-8")
public(sens).to_csv(C.INCLUDED_SENS, index=False, encoding="utf-8")
mach[mach_cols].to_csv(C.CODING_MACHINE, index=False, encoding="utf-8")
snapshot_values()
print("exported:", C.RECORDS.name, len(corpus), "|", C.INCLUDED.name, len(inc), "|", C.INCLUDED_SENS.name, len(sens))
