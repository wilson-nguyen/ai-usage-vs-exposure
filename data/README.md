# Data

The analysis depends only on public data plus the cached label files committed in
`data/processed/`. Raw sources in `data/raw/` are public but not committed (they are
large and carry their own redistribution terms), so download them before re-executing
the notebook from scratch.

The notebook ships with outputs and cached labels, so it reads as is without any
download. A download is only needed to re-run it top to bottom.

## `data/processed/` (committed)

| file | what it is |
|---|---|
| `health_tasks_base.csv` | the 1,973 unique U.S. health (SOC 29- / 31-) task statements, with `pct` and the `used` outcome |
| `health_tasks_consensus_labeled.csv` | the three-model consensus barrier labels (nine 0/1 fields per task); the H2 predictors |
| `health_tasks_labeled.csv` | the transparent regex baseline labels (also reproduced inline by the notebook) |
| `expert_labels_74.csv` | the author's blind hand codes for the stratified 74-task validation sample (the gold standard for kappa) |
| `analytic_table.parquet` | the occupation-level merged table for H1 (rebuilt inline by the notebook) |

## `data/raw/` (public, not committed)

| source | files | where to get it |
|---|---|---|
| Anthropic Economic Index | `job_exposure.csv`, `onet_task_mappings.csv`, `task_penetration.csv`, and the release folders under `hf_aei/` | Hugging Face: `Anthropic/EconomicIndex` (CC-BY 4.0). See `data/raw/hf_aei/README.md` for the exact release files used in triangulation. |
| O\*NET (U.S. Dept. of Labor) | `onet_task_statements.csv`, `Task Ratings.xlsx`, `wage_data.csv`, `SOC_Structure.csv`, `nem-onet-to-soc-crosswalk.xlsx` | onetcenter.org/database.html (O\*NET 30.x). `scripts/download_onet.py` documents the pull. |
| AIOE (Felten, Raj, Seamans) | `Language_Modeling_AIOE.xlsx`, `AIOE_DataAppendix.xlsx` | Felten et al. (2021) public data appendix. |
| Eloundou et al., *GPTs are GPTs* | `occ_level.csv` | arXiv:2303.10130 supplementary data. |
| BLS OEWS | `bls_employment_may_2023.csv` | bls.gov/oes (May 2023 OEWS). |

Licenses differ by source; the Anthropic Economic Index files are CC-BY 4.0. Confirm each
source's terms before redistributing.
