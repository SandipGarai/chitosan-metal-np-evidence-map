"""Central configuration: every path and analysis parameter lives here."""
import os
from pathlib import Path

# ---------------------------------------------------------------- paths
REPO = Path(__file__).resolve().parents[2]

# Raw database exports (NOT distributed, see data/raw/README.md). Only the full pipeline needs them.
# Override the location with the environment variable CMNP_RAW.
RAW = Path(os.environ.get("CMNP_RAW", REPO / "data" / "raw"))
MERGED_XLSX = RAW / "Merged_final.xlsx"
SCOPUS_CSV = {"Q1": RAW / "Q1SCOPUSWEB.csv", "Q2": RAW / "Q2SCOPUSWEB.csv"}

DATA = REPO / "data"
HUMAN = DATA / "human"            # screening, coding and full-text decisions made by people (distributed)
DERIVED = DATA / "derived"        # derived, abstract-free data used by every analysis (distributed)
INTERIM = DATA / "interim"        # full-pipeline working files incl. abstracts (NOT distributed, git-ignored)
RESULTS = REPO / "results"
FIGDATA = RESULTS / "figdata"     # the exact numbers behind every figure
TABLES = RESULTS / "tables"       # the exact numbers behind every table
FIGOUT = RESULTS / "figures"      # PNG (600 dpi) + PDF
VALUES_JSON = RESULTS / "values.json"   # every number reported in the paper

# derived files (inputs of the analysis)
RECORDS = DERIVED / "records.csv"
DECISIONS = DERIVED / "screening_decisions.csv"
INCLUDED = DERIVED / "included_studies_coded.csv"
INCLUDED_SENS = DERIVED / "included_studies_coded_sensitivity.csv"
CODING_MACHINE = DERIVED / "coding_check_machine_codes.csv"
ML_CURVE = DERIVED / "ml_recall_curve.csv"
VALUES_PIPELINE = DERIVED / "values_pipeline.json"

for _p in (DERIVED, FIGDATA, TABLES, FIGOUT):
    _p.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------- parameters
SEED = 2026
YEAR_MIN, YEAR_MAX = 2016, 2026
LAST_COMPLETE_YEAR = 2025          # searches run Nov 2026 -> 2026 is incomplete
SEARCH_DATE = "November 2026"
PERIOD_SPLIT = 2021                # thematic comparison: 2016-2020 vs 2021-2026

# reviewer sampling (used once to draw data/human/assignment_*.csv)
OVERLAP_FRACTION = 0.30
AUDIT_LOW_N = 120
AUDIT_EXCL_N = 80
CODING_CHECK_N = 40
CODING_OVERLAP_N = 20

# machine learning (fast, CPU only)
ML_FOLDS = 5
ML_TARGET_RECALL = 0.95
ML_TOP_K_CHECK = 150
BOOT_REPS = 2000

# sensitivity analysis: studies excluded at full text because chitosan acted only as a
# dispersion medium, carrier or thickener (full-text decision rule ii, docs/decision_rules.md)
SENSITIVITY_RULE2_IDS = ["M00117", "M00193", "M01152", "S00238"]

# bibliometrics
TOP_KEYWORDS_NETWORK = 60
MIN_KEYWORD_FREQ = 8

# columns never written to the distributed files (publisher-copyrighted text or raw database fields)
PRIVATE_COLUMNS = ["abstract", "references", "affiliations", "index_keywords", "scopus_abstract"]
