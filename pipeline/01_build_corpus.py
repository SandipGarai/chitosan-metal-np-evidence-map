# %% [markdown]
# # 01 Build the record corpus
# Merges the de-duplicated multi-database file (Merged_final.xlsx) with the two
# full Scopus web exports (Q1 = plant-pathogen query, Q2 = toxicity and biosafety query; Table S1).
# Needs the raw exports in data/raw (not distributed; see data/raw/README.md).
# Output: data/interim/corpus.csv  (one row per unique record; contains abstracts, not distributed)

# %%
import _bootstrap  # noqa: F401
import pandas as pd
import numpy as np
from cmnp import config as C
from cmnp.textutils import norm_doi, norm_title
from cmnp.values import put

# %% load merged multi-database file
for _f in [C.MERGED_XLSX, *C.SCOPUS_CSV.values()]:
    if not _f.exists():
        raise SystemExit(f"Raw export missing: {_f}\nThe full pipeline needs the original database exports (see data/raw/README.md).\n"
                         "To reproduce the published results from the distributed data, run:  python reproduce.py")
C.INTERIM.mkdir(parents=True, exist_ok=True)
m = pd.read_excel(C.MERGED_XLSX, sheet_name="Merged_final")
prisma_prev = pd.read_excel(C.MERGED_XLSX, sheet_name="PRISMA_counts")
prisma_prev = prisma_prev.assign(box=prisma_prev["PRISMA box"].astype(str).str.strip().str.rstrip(":")).set_index("box")["Count"]

aq_map = {"Snippet only (not found)": "snippet", "Missing": "missing"}
corpus = pd.DataFrame({
    "rec_id": [f"M{int(i):05d}" for i in m["ID"]],
    "title": m["Title"],
    "abstract": m["Abstract"],
    "abstract_quality": m["Abstract_source"].map(aq_map).fillna("full"),
    "year": m["Year"],
    "journal": m["Journal"],
    "doi": m["DOI"].map(norm_doi),
    "doc_type": m["Doc_type_OpenAlex"].fillna(m["Type_export"]).str.lower(),
    "authors": m["Authors_full"],
    "countries_iso2": m["Countries_all"],
    "first_country_iso2": m["First_author_country"],
    "intl_collab": m["International_collab"],
    "citations": m["Citations_ECC"],
    "found_in": m["Found_in"],
    "queries": m["Queries"],
})
corpus.loc[corpus["abstract"].isna(), "abstract_quality"] = "missing"

# %% load Scopus web exports
sc = []
for q, f in C.SCOPUS_CSV.items():
    d = pd.read_csv(f)
    d["scopus_q"] = q
    sc.append(d)
sc_raw = pd.concat(sc, ignore_index=True)
n_sc_identified = len(sc_raw)
n_sc_by_q = sc_raw["scopus_q"].value_counts().to_dict()
qmap = sc_raw.groupby("EID")["scopus_q"].apply(lambda s: "; ".join(sorted(set(s))))
sc = sc_raw.drop_duplicates("EID").copy()
sc["scopus_q"] = sc["EID"].map(qmap)
n_sc_dup_within = n_sc_identified - len(sc)

sc["doi_n"] = sc["DOI"].map(norm_doi)
sc["tkey"] = sc["Title"].map(norm_title)
corpus["tkey"] = corpus["title"].map(norm_title)

doi_to_rec = corpus.loc[corpus.doi != ""].drop_duplicates("doi").set_index("doi")["rec_id"]
t_to_rec = corpus.loc[corpus.tkey.str.len() > 20].drop_duplicates("tkey").set_index("tkey")["rec_id"]
sc["rec_id"] = sc["doi_n"].map(doi_to_rec)
sc.loc[sc.rec_id.isna(), "rec_id"] = sc.loc[sc.rec_id.isna(), "tkey"].map(t_to_rec)
n_sc_overlap = int(sc.rec_id.notna().sum())

# %% enrich matched records with Scopus fields
scopus_cols = {"Author Keywords": "author_keywords", "Index Keywords": "index_keywords",
               "References": "references", "Affiliations": "affiliations", "EID": "eid",
               "scopus_q": "scopus_q", "Cited by": "scopus_cited_by", "Document Type": "scopus_doc_type",
               "Abstract": "scopus_abstract"}
matched = sc.loc[sc.rec_id.notna()].drop_duplicates("rec_id").set_index("rec_id")[list(scopus_cols)].rename(columns=scopus_cols)
corpus = corpus.merge(matched, left_on="rec_id", right_index=True, how="left")

better = (corpus["abstract_quality"] != "full") & corpus["scopus_abstract"].notna() & \
         (~corpus["scopus_abstract"].astype(str).str.contains(r"^\[No abstract", regex=True))
corpus.loc[better, "abstract"] = corpus.loc[better, "scopus_abstract"]
corpus.loc[better, "abstract_quality"] = "full"
n_abstract_upgraded = int(better.sum())

# %% append Scopus-only records
new = sc.loc[sc.rec_id.isna()].copy()
lang_ok = new["Language of Original Document"].fillna("English").str.contains("English")
n_new_nonenglish = int((~lang_ok).sum())
new = new.loc[lang_ok]
new_df = pd.DataFrame({
    "rec_id": [f"S{i:05d}" for i in range(1, len(new) + 1)],
    "title": new["Title"].values, "abstract": new["Abstract"].values, "abstract_quality": "full",
    "year": new["Year"].values, "journal": new["Source title"].values, "doi": new["doi_n"].values,
    "doc_type": new["Document Type"].str.lower().values, "authors": new["Author full names"].values,
    "citations": new["Cited by"].values, "found_in": "Scopus (web export)", "queries": new["scopus_q"].values,
    "author_keywords": new["Author Keywords"].values, "index_keywords": new["Index Keywords"].values,
    "references": new["References"].values, "affiliations": new["Affiliations"].values,
    "eid": new["EID"].values, "scopus_q": new["scopus_q"].values, "scopus_cited_by": new["Cited by"].values,
    "scopus_doc_type": new["Document Type"].values,
})
corpus = pd.concat([corpus, new_df], ignore_index=True).drop(columns=["scopus_abstract", "tkey"])
corpus["in_scopus_web"] = corpus["eid"].notna()
corpus["year"] = pd.to_numeric(corpus["year"], errors="coerce")

# %% save + register numbers
corpus.to_csv(C.INTERIM / "corpus.csv", index=False, encoding="utf-8")

prev_ident = int(prisma_prev["Records identified from databases"])
put("n_ident_previous", prev_ident)
put("n_ident_scopus_web", n_sc_identified)
put("n_ident_scopus_q1", int(n_sc_by_q.get("Q1", 0)))
put("n_ident_scopus_q2", int(n_sc_by_q.get("Q2", 0)))
put("n_ident_total", prev_ident + n_sc_identified)
put("n_blank", int(prisma_prev["blank / no title"]))
put("n_dup_previous", int(prisma_prev["duplicates (title/DOI)"] + prisma_prev["duplicates found after DOI matching"]))
put("n_nonenglish_previous", int(prisma_prev["non-English"]))
put("n_books", int(prisma_prev["books / book chapters"]))
put("n_merged_unique", len(m))
put("n_sc_dup_within", n_sc_dup_within)
put("n_sc_overlap", n_sc_overlap)
put("n_sc_new_nonenglish", n_new_nonenglish)
put("n_sc_new", len(new_df))
put("n_dup_total", int(prisma_prev["duplicates (title/DOI)"] + prisma_prev["duplicates found after DOI matching"]) + n_sc_dup_within + n_sc_overlap)
put("n_nonenglish_total", int(prisma_prev["non-English"]) + n_new_nonenglish)
put("n_corpus", len(corpus))
put("n_abstract_upgraded", n_abstract_upgraded)
put("n_scopus_core", int(corpus["in_scopus_web"].sum()))
put("year_min", int(np.nanmin(corpus.year)), "{}")
put("year_max", int(np.nanmax(corpus.year)), "{}")
put("search_date", C.SEARCH_DATE)

print(corpus.shape, "overlap", n_sc_overlap, "new", len(new_df))
