# Raw database exports (not distributed)

The full pipeline (`python run_full_pipeline.py`) starts from the original search exports.
They are **not included** because the Scopus, Google Scholar (Publish or Perish), Semantic Scholar
and Crossref/OpenAlex records contain publishers' abstracts, which the databases' terms of use do not
allow to be redistributed. Everything needed to reproduce the published results is distributed in
`data/human/` and `data/derived/` (run `python reproduce.py`).

To re-run the full pipeline, place these three files here (or point the environment variable
`CMNP_RAW` to the folder that holds them):

| File | Content |
|---|---|
| `Merged_final.xlsx` | De-duplicated records from Scopus, PubMed, Google Scholar and Semantic Scholar (sheets `Merged_final`, `PRISMA_counts`), with DOIs matched via Crossref and abstracts completed from OpenAlex/Crossref/Semantic Scholar |
| `Q1SCOPUSWEB.csv` | Scopus web export of the master query (Q1), CSV, all fields + cited references |
| `Q2SCOPUSWEB.csv` | Scopus web export of the general-wording query (Q2), same format |

The search strings are in `docs/search_strategy.md`; searches were run in November 2026 for 2016–2026.
A re-run with a fresh export will return a somewhat different record set.
