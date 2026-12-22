# Chitosan–metal nanocomposites for plant disease management: systematic evidence map and bibliometric analysis (2016–2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25481589.svg)](https://doi.org/10.5281/zenodo.25481589)

Code and data for the article *"Chitosan–metal nanocomposites for plant disease management: a systematic
evidence map and bibliometric analysis (2016–2026)"*.

**Authors:** Oddem Govardhan† ([ORCID](https://orcid.org/0009-0001-3653-0930)), Sandip Garai†\* ([ORCID](https://orcid.org/0000-0002-8721-3361)), Namratha H. N., Khela Ram Soren\*, Sneh Gautam, Suryakant Manik, Abhay Dhanik  
† equal contribution · \* corresponding authors  
**Archive:** Zenodo, https://doi.org/10.5281/zenodo.25481589 (code and data, one DOI) · **Licences:** code MIT, data CC BY 4.0

## What is here

* **All human decisions** – title/abstract screening by two reviewers (with a blinded audit of rule-excluded
  records), consensus decisions, the check of classifier-ranked records, full-text eligibility and the
  codes verified from the full texts (`data/human/`).
* **Derived data** – abstract-free metadata of the 11,248 screened records, the final screening decisions and
  the coded dataset of the 176 included studies (`data/derived/`).
* **Code** that reproduces every number, table and figure of the article from these files (`analysis/`,
  `figures/`), and the complete pipeline from the raw database exports (`pipeline/`).

## Reproduce the results (about one minute, CPU only)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python reproduce.py
```

Outputs go to `results/`: `values.json` (every number reported in the article), `tables/`, `figdata/` (the data
behind each figure) and `figures/` (PNG at 600 dpi and PDF). The files committed in `results/` are the ones
reported in the article; re-running reproduces them exactly (fixed random seed 2026).

Each script is split into `# %%` cells and can also be run cell by cell in VS Code, Spyder or Jupyter.

## Where each result comes from

| Article item | Script | Data written |
|---|---|---|
| Fig. 1 flow diagram | `figures/fig1_flow.py` | `results/values.json` |
| Fig. 2 publication trends, test level by year | `analysis/02_statistics.py`, `figures/fig2_temporal.py` | `figdata/fig2a_*.csv`, `fig2b_*.csv` |
| Fig. 3 countries, journals | `analysis/02_statistics.py`, `figures/fig3_geography.py` | `figdata/fig3a_*.csv`, `fig3b_*.csv` |
| Fig. 4 evidence-gap map | `analysis/02_statistics.py`, `figures/fig4_gapmap.py` | `figdata/fig4a_*.csv`, `fig4b_*.csv` |
| Fig. 5 crops; metal × pathogen association | `analysis/02_statistics.py`, `figures/fig5_crops_association.py` | `figdata/fig5a_*.csv`, `fig5b_*.csv` |
| Fig. 6 reporting of mechanisms, co-benefits, safety | `analysis/02_statistics.py`, `figures/fig6_reporting.py` | `figdata/fig6_reporting.csv` |
| Fig. 7 keyword network | `analysis/03_bibliometrics.py`, `figures/fig7_network.py` | `figdata/fig7_network_*.csv` |
| Fig. 8 thematic shift | `analysis/03_bibliometrics.py`, `figures/fig8_thematic_shift.py` | `figdata/fig8_thematic_shift.csv` |
| Fig. S1 classifier recall | `pipeline/04_screening_decisions.py`, `figures/figS1_ml_recall.py` | `data/derived/ml_recall_curve.csv` |
| Table 1 coding agreement | `analysis/01_coding_agreement.py` | `tables/table1_coding_agreement.csv` |
| Table 2 characteristics by metal | `analysis/02_statistics.py` | `tables/table2_characteristics.csv` |
| Table 3 logistic regression | `analysis/02_statistics.py`, `analysis/04_tables.py` | `tables/table3_formatted.csv` |
| Tables S2–S4 | `analysis/04_tables.py` | `tables/tableS*.csv` |
| Sensitivity analysis (decision rule ii) | `analysis/02_statistics.py` | `tables/sensitivity_rule2.csv` |
| Growth models | `analysis/02_statistics.py` | `tables/growth_models.csv` |

To change a figure, edit its script (shared fonts and colours are in `src/cmnp/plotting.py`) and run
`python reproduce.py --only figures` – the statistics are not recomputed.

## Methods in brief

Rule-based tiering with controlled vocabularies → dual human screening of 30% of the human tier (Cohen's
kappa) with consensus, single screening of the rest and a blinded random audit of rule-excluded records
(Clopper–Pearson CI) → TF-IDF + logistic-regression classifier trained on the human decisions to rank
unscreened records (cross-validated AUC, WSS@95) → full-text eligibility and verification of machine-assisted
codes → negative-binomial growth models, chi-square with Monte-Carlo p and adjusted residuals,
logistic regression, Benjamini–Hochberg correction, keyword co-occurrence network (Louvain) and weighted
log-odds with an informative Dirichlet prior. Details: `docs/decision_rules.md`, `docs/search_strategy.md`.

## Repository structure

```
├── reproduce.py              results from the distributed data (default)
├── run_full_pipeline.py      everything from the raw exports (needs data/raw, not distributed)
├── src/cmnp/                 package: config, vocabularies, screening, coding, statistics, bibliometrics, plotting
├── pipeline/                 01 corpus → 02 rule screening → 03 reviewer assignment → 04 decisions → 05 coding + export
├── analysis/                 01 coding agreement → 02 statistics → 03 bibliometrics → 04 tables
├── figures/                  one script per figure
├── data/human/               decisions made by people (CSV)
├── data/derived/             derived, abstract-free data (CSV/JSON)
├── data/raw/                 place for the raw exports (README only)
├── results/                  values.json, tables, figdata, figures
└── docs/                     search strategy, decision rules, data dictionary
```

## Full pipeline from the raw exports

The raw search exports contain publishers' abstracts and cannot be redistributed (`data/raw/README.md`).
With the three export files in `data/raw/` (or `CMNP_RAW` set to their folder):

```bash
python run_full_pipeline.py
```

This rebuilds `data/derived/` from the raw exports and the human decisions, then runs `reproduce.py`.
Parameters (paths, seed, sample sizes, the sensitivity set) are in `src/cmnp/config.py`; the controlled
vocabularies in `src/cmnp/dictionaries.py`. The data dictionary is in `docs/data_dictionary.md`.

## Software

Python ≥ 3.10 with the exact package versions in `requirements.txt` (pandas, NumPy, SciPy, statsmodels,
scikit-learn, Matplotlib, NetworkX, openpyxl). No GPU required.

## Citation

Please cite the article and this archive (`CITATION.cff`; Zenodo DOI 10.5281/zenodo.25481589).

## Contact

Corresponding authors: Sandip Garai (sandipnicksandy@gmail.com) · Khela Ram Soren (sorenars@gmail.com)
ICAR–Indian Institute of Agricultural Biotechnology, Ranchi 834003, Jharkhand, India
