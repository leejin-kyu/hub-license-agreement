# hub-license-agreement

Analysis code and derived data for the study "Variation in licence declarations across Hugging Face dataset repositories and agreement with creator-stated terms" (single author: Jinkyu Lee, Dongguk University).

## Contents
- `plan/analysis_plan_v1.md` - analysis plan, committed (c357984) before any outcome was computed. Analyses not in this plan are marked post hoc (†) in the paper.
- `data/upstream_datasets.json`, `data/upstream_datasets.md` - registry of creator-stated terms for 34 datasets (category, short quotation, source URL, access date 24 December 2026).
- `data/base_info.json` - base models used for the model contrast.
- `data/raw/` - Hugging Face Hub API responses used as analysis input (dataset search results, model listings per base, card metadata, provenance-field re-query, matching-audit excerpts), collected on 24 December 2026, plus copies of the registry files read by the scripts.
- `code/` - collection, coding and analysis scripts:
  - `licmap.py` - licence identifier to family mapping and Wilson intervals
  - `analysis_datasets.py`, `analysis_models.py`, `analysis_models_rq23.py` - main analyses (RQ1-RQ3)
  - `analysis_r1.py`, `analysis_r1_source.py`, `collect_source_tags_r1.py`, `analysis_r2.py`, `analysis_r3.py` - post hoc robustness analyses
  - `make_figures.py` - Figures 1 and 2 from `results/r2_robustness.json`
- `results/` - coded repositories and all reported numbers (JSON), plus short notes on the post hoc analyses.
- `figures/` - Figures 1 and 2 (PDF, PNG).

## Data source and scope
All data are public metadata returned by the Hugging Face Hub API (repository IDs, licence tags, download counts, creation dates) collected on 24 December 2026. No dataset or model files were downloaded. Repository IDs are public identifiers; no other personal data are included.

## Coding
The upstream registry, the matching audit and the targeted audit were each coded in one AI-assisted pass under the author's responsibility, without an independent human coder. The registry records the quotation and source URL for each upstream (`data/`), and the audit files record a reason for each decision (`results/`), so that every code can be checked.

## Reproduce
Python 3.11 with pandas, numpy, statsmodels and matplotlib. From the repository root run, in this order:
`python code/analysis_datasets.py`, `python code/analysis_models.py`, `python code/analysis_models_rq23.py`, `python code/analysis_r1.py`, `python code/analysis_r1_source.py`, `python code/analysis_r2.py`, `python code/analysis_r3.py`, `python code/make_figures.py figures enhanced`.
Running these scripts on `data/raw/` regenerates the files in `results/` (checked on 24 December 2026: no differences). The audit judgements themselves (`results/audit_precision.json`, `results/r2_understated_audit.json`) were produced in AI-assisted coding sessions and are inputs, not outputs, of the scripts; the model instructions of those sessions were not preserved.

## Licence
Code: MIT. Derived data and registry quotations: CC BY 4.0 for this compilation; quoted terms remain the property of their authors.

## Redaction
Three repository identifiers in `results/` are partly replaced by placeholders (`redacted-user-1/...`, `redacted-user-2/redacted-model-1`, `redacted-user-2/redacted-model-2`) under the author's data-handling rules. Their codes and counts are unchanged; all reported numbers are reproduced from these files.
