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
    ("Scopus (main search)", "Q1 master",
     'TITLE-ABS-KEY( chitosan* AND (nanoparticle* OR nanocomposite* OR nanohybrid* OR nanoconjugate* OR nanomaterial* OR "core-shell" OR AgNP* OR CuNP* OR ZnONP* OR CuONP*) AND (silver OR copper OR CuO OR Cu2O OR zinc OR ZnO OR iron OR Fe3O4 OR Fe2O3 OR magnetite OR "zero-valent iron" OR titanium OR TiO2 OR gold OR platinum OR palladium OR nickel OR NiO OR magnesium OR MgO OR manganese OR MnO2 OR Mn3O4 OR aluminium OR aluminum OR Al2O3 OR cerium OR CeO2 OR zirconium OR ZrO2 OR "metal oxide*" OR bimetallic) AND ("plant pathogen*" OR phytopathogen* OR "plant disease*" OR "crop protection" OR postharvest OR blight OR wilt OR anthracnose OR "leaf spot" OR mildew OR canker OR "root rot" OR "fruit rot" OR blast OR rust OR smut OR Fusarium OR Botrytis OR Alternaria OR Rhizoctonia OR Colletotrichum OR Sclerotinia OR Sclerotium OR Macrophomina OR Pyricularia OR Magnaporthe OR Curvularia OR Bipolaris OR Cercospora OR Verticillium OR Puccinia OR Ustilaginoidea OR Penicillium OR Aspergillus OR Phytophthora OR Pythium OR Xanthomonas OR Ralstonia OR "Pseudomonas syringae" OR Pectobacterium OR Erwinia OR Dickeya OR Clavibacter OR Agrobacterium OR "mosaic virus" OR nematode*) )'),
    ("Scopus (main search)", "Q2 general wording",
     'chitosan AND ("metal nanoparticle*" OR "metal oxide nanoparticle*" OR nanocomposite*) AND ("plant pathogen*" OR phytopathogen* OR "plant disease*")'),
    ("Scopus (web export; core corpus)", "web-Q1 plant pathogens",
     'TITLE-ABS-KEY ( chitosan* ) AND TITLE-ABS-KEY ( nano* OR "core-shell" OR agnp* OR cunp* OR znonp* OR cuonp* OR aunp* OR nps ) AND TITLE-ABS-KEY ( silver OR ag OR copper OR cu OR cuo OR cu2o OR zinc OR zn OR zno OR iron OR fe OR fe3o4 OR fe2o3 OR magnetite OR "zero-valent iron" OR titanium OR tio2 OR gold OR au OR platinum OR pt OR palladium OR pd OR nickel OR ni OR nio OR magnesium OR mgo OR manganese OR mno2 OR mn3o4 OR aluminium OR aluminum OR al2o3 OR cerium OR ceo2 OR zirconium OR zro2 OR "metal oxide*" OR "metal nanoparticle*" OR "metallic nanoparticle*" OR bimetallic ) AND TITLE-ABS-KEY ( "plant pathogen*" OR "plant-pathogen*" OR phytopathogen* OR "plant disease*" OR "crop disease*" OR "crop protection" OR "disease control" OR "disease management" OR "fungal pathogen*" OR "bacterial pathogen*" OR "plant virus*" OR fungicid* OR bactericid* OR postharvest OR "post-harvest" OR blight OR wilt OR anthracnose OR "leaf spot" OR mildew OR canker OR rot OR "grey mould" OR "gray mold" OR "gray mould" OR blast OR rust OR smut OR scab OR "damping-off" OR fusarium OR botrytis OR alternaria OR rhizoctonia OR colletotrichum OR sclerotinia OR sclerotium OR macrophomina OR pyricularia OR magnaporthe OR curvularia OR bipolaris OR cercospora OR verticillium OR puccinia OR ustilaginoidea OR ustilago OR penicillium OR aspergillus OR rhizopus OR monilinia OR lasiodiplodia OR geotrichum OR diaporthe OR phomopsis OR stemphylium OR mycosphaerella OR neofusicoccum OR ceratocystis OR erysiphe OR podosphaera OR blumeria OR plasmopara OR peronospora OR cladosporium OR septoria OR zymoseptoria OR ascochyta OR didymella OR pyrenophora OR exserohilum OR helminthosporium OR corynespora OR pestalotiopsis OR thielaviopsis OR gaeumannomyces OR phytophthora OR pythium OR xanthomonas OR ralstonia OR "pseudomonas syringae" OR pectobacterium OR erwinia OR dickeya OR clavibacter OR agrobacterium OR acidovorax OR burkholderia OR xylella OR streptomyces OR pantoea OR liberibacter OR "mosaic virus" OR tmv OR nematode* OR meloidogyne OR ( ( antifung* OR antibacter* OR antimicrob* OR antiviral ) AND ( plant* OR crop* OR fruit* OR vegetable* OR seed* OR leaf OR leaves ) ) ) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND DOCTYPE ( ar OR re ) AND LANGUAGE ( english )'),
    ("Scopus (web export; core corpus)", "web-Q2 toxicity and biosafety",
     'TITLE-ABS-KEY ( chitosan* ) AND TITLE-ABS-KEY ( nano* OR "core-shell" OR agnp* OR cunp* OR znonp* OR cuonp* OR aunp* OR nps ) AND TITLE-ABS-KEY ( silver OR ag OR copper OR cu OR cuo OR cu2o OR zinc OR zn OR zno OR iron OR fe OR fe3o4 OR fe2o3 OR magnetite OR "zero-valent iron" OR titanium OR tio2 OR gold OR au OR platinum OR pt OR palladium OR pd OR nickel OR ni OR nio OR magnesium OR mgo OR manganese OR mno2 OR mn3o4 OR aluminium OR aluminum OR al2o3 OR cerium OR ceo2 OR zirconium OR zro2 OR "metal oxide*" OR "metal nanoparticle*" OR "metallic nanoparticle*" OR bimetallic ) AND TITLE-ABS-KEY ( toxic* OR phytotoxic* OR ecotoxic* OR genotoxic* OR cytotoxic* OR "oxidative stress" OR "seed germination" OR "root elongation" OR "soil microb*" OR "soil enzyme*" OR "soil health" OR biosafety OR "risk assessment" OR "environmental fate" OR bioaccumulation OR uptake OR translocation OR residue* OR "non-target" OR earthworm* OR pollinator* OR bee OR bees OR "beneficial microb*" OR rhizobi* OR mycorrhiz* ) AND TITLE-ABS-KEY ( plant* OR crop* OR seedling* OR soil OR agricultur* ) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND DOCTYPE ( ar OR re ) AND LANGUAGE ( english )'),
    ("Scopus (Publish or Perish)", "Q1a-Q12", "Sub-strings for disease names, fungi, oomycetes/bacteria/viruses/nematodes, additional genera, metal x pathogen combinations, proximity (W/3) and biosafety terms"),
    ("PubMed", "Q1-Q4", '("Chitosan"[Mesh] OR chitosan*[tiab]) AND ("Metal Nanoparticles"[Mesh] OR "Nanocomposites"[Mesh] OR nanoparticle*[tiab] OR nanocomposite*[tiab] OR nanohybrid*[tiab] OR AgNP*[tiab] OR CuNP*[tiab] OR ZnONP*[tiab]) AND (silver[tiab] OR copper[tiab] OR CuO[tiab] OR zinc[tiab] OR ZnO[tiab] OR iron[tiab] OR Fe3O4[tiab] OR TiO2[tiab] OR gold[tiab] OR platinum[tiab] OR palladium[tiab] OR nickel[tiab] OR NiO[tiab] OR MgO[tiab] OR manganese[tiab] OR Al2O3[tiab] OR cerium[tiab] OR ZrO2[tiab] OR "metal oxide"[tiab]) AND ("Plant Diseases"[Mesh] OR "plant pathogen*"[tiab] OR phytopathogen*[tiab] OR postharvest[tiab] OR blight[tiab] OR wilt[tiab] OR anthracnose[tiab] OR "leaf spot"[tiab] OR mildew[tiab] OR "root rot"[tiab] OR Fusarium[tiab] OR Botrytis[tiab] OR Alternaria[tiab] OR Colletotrichum[tiab] OR Rhizoctonia[tiab] OR Sclerotinia[tiab] OR Pyricularia[tiab] OR Magnaporthe[tiab] OR Penicillium[tiab] OR Phytophthora[tiab] OR Xanthomonas[tiab] OR Ralstonia[tiab] OR Pectobacterium[tiab] OR Erwinia[tiab] OR "Pseudomonas syringae"[tiab]) (Q1); plus fungal (Q2), bacterial (Q3) and proximity (Q4) variants'),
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
