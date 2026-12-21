# %% [markdown]
# # 04 Publication tables (CSV, one file per table) from the distributed data and the analysis results.

# %%
import _bootstrap  # noqa: F401
import numpy as np
import pandas as pd
from cmnp import config as C

T = C.TABLES

# %% Table 3: logistic regression (odds ratios)
t3 = pd.read_csv(T / "table3_logistic_inplanta.csv")
lab = {"Intercept": "Intercept (Ag, fungi, year 2021)", "year_c": "Publication year (per year)",
       "C(metal)[T.Cu]": "Metal: Cu vs Ag", "C(metal)[T.Zn]": "Metal: Zn vs Ag", "C(metal)[T.Other]": "Metal: other vs Ag",
       "C(pgroup)[T.Bacteria]": "Pathogen: bacteria vs fungi",
       "C(pgroup)[T.Other/not stated]": "Pathogen: other/not stated vs fungi"}
out = pd.DataFrame({"Term": t3.term.map(lab).fillna(t3.term),
                    "Odds ratio (95% CI)": [f"{o:.2f} ({l:.2f} to {h:.2f})" for o, l, h in zip(t3.OR, t3.lo, t3.hi)],
                    "p": [("< 0.001" if p < 0.001 else f"{p:.3f}") for p in t3.p]})
out.to_csv(T / "table3_formatted.csv", index=False)

# %% Table S1: search strings (from the search-strategy documents)
s1 = pd.DataFrame([
    ("Scopus (web, advanced search)", "Q1 master",
     'TITLE-ABS-KEY( chitosan* AND (nanoparticle* OR nanocomposite* OR nanohybrid* OR nanoconjugate* OR nanomaterial* OR "core-shell" OR AgNP* OR CuNP* OR ZnONP* OR CuONP*) AND (silver OR copper OR CuO OR Cu2O OR zinc OR ZnO OR iron OR Fe3O4 OR Fe2O3 OR magnetite OR "zero-valent iron" OR titanium OR TiO2 OR gold OR platinum OR palladium OR nickel OR NiO OR magnesium OR MgO OR manganese OR MnO2 OR Mn3O4 OR aluminium OR aluminum OR Al2O3 OR cerium OR CeO2 OR zirconium OR ZrO2 OR "metal oxide*" OR bimetallic) AND ("plant pathogen*" OR phytopathogen* OR "plant disease*" OR "crop protection" OR postharvest OR blight OR wilt OR anthracnose OR "leaf spot" OR mildew OR canker OR "root rot" OR "fruit rot" OR blast OR rust OR smut OR [36 pathogen genera; see search log]) )'),
    ("Scopus (web, advanced search)", "Q2 general wording",
     'chitosan AND ("metal nanoparticle*" OR "metal oxide nanoparticle*" OR nanocomposite*) AND ("plant pathogen*" OR phytopathogen* OR "plant disease*")'),
    ("Scopus (Publish or Perish)", "Q1a-Q12", "Sub-strings for disease names, fungi, oomycetes/bacteria/viruses/nematodes, additional genera, metal x pathogen combinations, proximity (W/3) and biosafety terms"),
    ("PubMed", "Q1-Q4", '("Chitosan"[Mesh] OR chitosan*[tiab]) AND ("Metal Nanoparticles"[Mesh] OR nanoparticle*[tiab] OR nanocomposite*[tiab] ...) AND (metal terms[tiab]) AND ("Plant Diseases"[Mesh] OR plant-pathogen and genus terms[tiab]); plus fungal, bacterial and proximity variants'),
    ("Google Scholar (Publish or Perish)", "Q1-Q29", '"chitosan" AND ("metal nanoparticles" OR "metal oxide nanoparticles" OR "nanocomposite") AND ("plant pathogens" OR "phytopathogens" OR "plant disease"); metal-, pathogen-, disease- and abbreviation-specific variants; 16 title-only metal strings'),
    ("Semantic Scholar (Publish or Perish)", "Q1-Q25", "Plain-word combinations of chitosan x metal/metal oxide x nanoparticle x plant pathogen/pathogen group"),
], columns=["Database", "Query", "Search string"])
s1.to_csv(T / "tableS1_search_strings.csv", index=False)

# %% Table S2: records per database after de-duplication
rec = pd.read_csv(C.RECORDS, low_memory=False)
fi = rec["found_in"].fillna("")
pd.DataFrame([{"Database": db, "Records (after de-duplication)": int(fi.str.contains(db).sum()),
               "Unique to this database": int((fi.str.contains(db) & (fi.str.count(";") == 0)).sum())}
              for db in ["Scopus", "Google Scholar", "Semantic Scholar", "PubMed"]]).to_csv(
    T / "tableS2_database_contribution.csv", index=False)

# %% Table S3: exclusions (rule-based + full text)
rr = rec.loc[rec.tier != "H", "rule_reason"].value_counts().rename_axis("Reason").reset_index(name="n")
rr.insert(0, "Stage", "Title/abstract (rule-based)")
ft = pd.read_csv(C.HUMAN / "fulltext_assessment.csv")
dec = pd.read_csv(C.DECISIONS)
ft = ft[ft.rec_id.isin(dec.loc[dec.ta_decision == "Include", "rec_id"])]
fx = ft.loc[ft.eligible.astype(str).str.strip().str.lower() == "no", "exclusion_reason"].value_counts()
fx = fx.rename_axis("Reason").reset_index(name="n")
fx.insert(0, "Stage", "Full text")
pd.concat([rr, fx]).to_csv(T / "tableS3_exclusions.csv", index=False)

# %% Table S4: list of included studies
inc = pd.read_csv(C.INCLUDED, low_memory=False)
s4 = pd.DataFrame({
    "ID": inc.rec_id, "First author": inc.authors.fillna("").str.split(";").str[0].str.strip(),
    "Year": inc.year, "Title": inc.title, "Journal": inc.journal.fillna(""),
    "DOI": inc.doi.fillna(""), "Metal(s)": inc.metals, "Pathogen(s)": inc.pathogens,
    "Crop(s)": inc.crops, "Highest test level": inc.highest_level}).sort_values(["Year", "First author"])
s4.to_csv(T / "tableS4_included_studies.csv", index=False)
print("tables written:", sorted(p.name for p in T.glob("table*.csv")))
