# %% [markdown]
# # 01 Validation of the coding framework (Table 1)
# Agreement between each reviewer's independent coding of abstracts and the machine codes,
# and between the two reviewers on the records both coded.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
from cmnp import config as C
from cmnp.coding import BOOL_COLS, to_bool
from cmnp.dictionaries import METAL_NAMES
from cmnp.stats import kappa_ci
from cmnp.values import put

mach = pd.read_csv(C.CODING_MACHINE, keep_default_na=False).set_index("rec_id")
mach["group_cat"] = np.where(mach.pathogen_groups.str.contains(";"), "More than one group",
                             np.where(mach.pathogen_groups == "", "Not stated", mach.pathogen_groups))
NAME2SYM = {v: k for k, v in METAL_NAMES.items()}
LEVEL = {"In vitro only": "In vitro", "Postharvest/detached": "Postharvest/detached",
         "Greenhouse/pot": "Greenhouse/pot", "Field": "Field", "Not clear": "Not clear"}
SYN = {"Green/biological": "Green/biogenic", "Chemical": "Chemical", "Not stated": "Not stated"}
YN = {"Yes": 1, "No": 0}

rv = {}
for r in (1, 2):
    d = pd.read_csv(C.HUMAN / f"coding_check_reviewer{r}.csv").set_index("rec_id")
    rv[r] = d[d["Q1 Relevant?"].astype(str).str.strip() == "Yes"]

fields = [
    ("Main metal", "Q2 Main metal", lambda s: s.map(NAME2SYM).fillna(s), "metals", "member"),
    ("Pathogen group", "Q4 Pathogen group", lambda s: s, "group_cat", "kappa"),
    ("Highest test level", "Q7 Highest test level", lambda s: s.map(LEVEL), "highest_level", "kappa"),
    ("Synthesis route", "Q8 How was it made?", lambda s: s.map(SYN), "synthesis", "kappa"),
    ("Direct antimicrobial mechanism", "Q9 Direct action on pathogen described?", lambda s: s.map(YN), "mech_direct", "kappa"),
    ("Host defence induction", "Q10 Plant defence response described?", lambda s: s.map(YN), "mech_defence", "kappa"),
    ("Growth or yield benefit", "Q11 Growth or yield benefit?", lambda s: s.map(YN), "cobenefit_growth", "kappa"),
    ("Safety/toxicity assessed", "Q12 Safety/toxicity tested?", lambda s: s.map(YN), "biosafety", "kappa"),
]
rows = []
for name, q, f_map, mcol, kind in fields:
    hum, mac = [], []
    for r in (1, 2):
        h = f_map(rv[r][q].dropna().astype(str).str.strip())
        mm = mach.loc[h.index, mcol]
        if mcol in BOOL_COLS:
            mm = mm.map(to_bool).astype(int)
        hum += list(h.values); mac += list(mm.values)
    hum, mac = np.array(hum, dtype=object), np.array(mac, dtype=object)
    if kind == "member":
        agree = np.mean([str(h) in str(m).split("; ") for h, m in zip(hum, mac)])
        k = {"kappa": np.nan}
    else:
        k = kappa_ci(hum.astype(str), mac.astype(str), reps=C.BOOT_REPS, seed=C.SEED)
        agree = k["agree"]
    both = rv[1].index.intersection(rv[2].index)
    a = f_map(rv[1].loc[both, q].astype(str).str.strip()).astype(str).values
    b = f_map(rv[2].loc[both, q].astype(str).str.strip()).astype(str).values
    kr = kappa_ci(a, b, reps=C.BOOT_REPS, seed=C.SEED) if len(both) > 1 else {"kappa": np.nan}
    fmt = lambda x: "-" if np.isnan(x["kappa"]) else f"{x['kappa']:.2f} ({x['lo']:.2f} to {x['hi']:.2f})"
    rows.append({"Variable": name, "n (reviewer codings)": len(hum),
                 "Agreement reviewer vs machine (%)": round(100 * agree, 1),
                 "Kappa reviewer vs machine (95% CI)": fmt(k), "Kappa reviewer vs reviewer (95% CI)": fmt(kr)})
tab = pd.DataFrame(rows)
tab.to_csv(C.TABLES / "table1_coding_agreement.csv", index=False)
put("coding_agree_min", tab["Agreement reviewer vs machine (%)"].min(), "{:.1f}")
put("coding_agree_max", tab["Agreement reviewer vs machine (%)"].max(), "{:.1f}")
print(tab.to_string(index=False))
