# Data dictionary

All files are UTF-8 CSV. `rec_id` links every file: `M#####` = record from the merged multi-database file,
`S#####` = record found only in the Scopus web exports. Multi-valued cells are separated by `; `.
No file contains abstracts.

## data/human/ — decisions made by people

| File | Rows | Columns |
|---|---|---|
| `assignment_screening.csv` | 1,141 | `rec_id`, `reviewer` (1/2), `role` (`overlap` = screened by both, `single`, `audit_L` = blinded low-likelihood audit, `audit_X` = blinded rule-excluded audit), `order`, `item_no` |
| `screening_reviewer1.csv`, `screening_reviewer2.csv` | 570 / 571 | `item_no`, `rec_id`, `decision` (Include/Exclude/Unsure), `exclusion_reason` |
| `conflicts_resolution.csv` | 65 | `rec_id`, `reviewer_1`, `reviewer_2`, `final_decision` (consensus) |
| `ml_ranked_check.csv` | 150 | `rank`, `rec_id`, `probability` (classifier score), `decision` (screened down to 50 consecutive excludes) |
| `fulltext_assessment.csv` | 354 | `rec_id`, `full_text_retrieved`, `eligible`, `exclusion_reason`, `FINAL_*` = codes verified from the full text (blank = machine code confirmed) |
| `assignment_coding.csv` | 80 | coding-check sample: `rec_id`, `reviewer`, `role`, `order`, `item_no` |
| `coding_check_reviewer1.csv`, `coding_check_reviewer2.csv` | 40 each | `rec_id`, answers to Q1–Q12 (independent abstract coding) |

## data/derived/ — produced by pipeline steps 01–05, input of every analysis

| File | Rows | Content |
|---|---|---|
| `records.csv` | 11,248 | All screened records: bibliographic fields (`title`, `authors`, `year`, `journal`, `doi`, `doc_type`, `found_in`, `queries`, `citations`), Scopus fields (`eid`, `scopus_q`, `scopus_doc_type`, `author_keywords`, `in_scopus_web`), countries (`countries_iso2`, `first_country_iso2`), `abstract_quality` (full/snippet/missing) and the rule-based screening (`tier` H/L/X, `rule_reason`, `priority`, flags `has_*`, `plant_hits`, `offtarget_hits`, …) |
| `screening_decisions.csv` | 11,248 | `ta_decision` (title/abstract), `ta_source` (rule / single human / dual human / audit (human) / ranked check (human)), `included` (final, after full text) |
| `included_studies_coded.csv` | 176 | Included studies: all `records.csv` fields + codes `metals`, `main_metal`, `n_metals`, `oxide_form`, `pathogens`, `pathogen_groups`, `crops`, `crop_groups`, `settings`, `highest_level`, `synthesis`, `mechanisms`, `mech_direct`, `mech_defence`, `mech_omics`, `cobenefit_growth`, `cobenefit_nutrition`, `cobenefit_seed`, `biosafety` (0/1) and analysis variables `countries`, `first_country`, `metal_cat`, `group_cat`, `in_planta`, `field`, `green` |
| `included_studies_coded_sensitivity.csv` | 180 | As above + the four studies excluded under decision rule (ii) |
| `coding_check_machine_codes.csv` | 60 | Machine codes for the coding-check records |
| `ml_recall_curve.csv` | 924 | Cross-validated recall vs fraction screened (Fig. S1) |
| `values_pipeline.json` | – | Numbers produced by the screening pipeline (counts, kappa, audit, classifier) |

## results/ — produced by `reproduce.py`

`values.json` (every number reported in the paper), `tables/` (one CSV per table), `figdata/` (one CSV per
figure panel), `figures/` (PNG 600 dpi + PDF).
