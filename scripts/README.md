# scripts/

The analysis itself is inline in [`analysis.ipynb`](../analysis.ipynb), which runs top to
bottom on the public data and the cached labels in `data/processed/`. The scripts here are
the **upstream pipeline** that produced those cached inputs: data acquisition, the
multi-model labeling workflow, and the reliability checks.

## Data acquisition

| script | what it does |
|---|---|
| `download_onet.py` | documents the O\*NET pull (task statements, ratings, wage, crosswalks) |
| `pin_requirements.py` | locks exact package versions into `requirements.txt` |

## Labeling and reliability pipeline

The barrier labels are a majority-vote consensus of three frontier models on one fixed
prompt, validated against the author's blind hand coding. See [`labeling/README.md`](../labeling/README.md)
for the full runbook and the prompt.

| script | what it does |
|---|---|
| `classify_barriers.py` | the transparent regex baseline classifier for the physical barrier |
| `make_coding_template.py` | builds the per-batch task files sent to each model |
| `check_batch.py` | validates a model's returned label batch (shape, ids, 0/1 values) |
| `concat_batches.py` | assembles a model's batches into one label set |
| `check_label_files.py` | structural gate over the assembled label files before merging (header, task_ids, 0/1 values, cross-model id agreement) |
| `merge_and_validate_labels.py` | merges the three models and forms the majority-vote consensus |
| `compute_kappa.py` | Cohen's kappa: consensus and each model vs the author's blind coding |
| `test_retest.py` | intra-model test-retest agreement (each model re-run on one batch) |
| `rebuild_consensus_data.py` | writes the cached `health_tasks_consensus_labeled.csv` |

## Triangulation

| script | what it does |
|---|---|
| `decomposition_abc.py` | the mode / channel / measurement triangulation (also inline in the notebook) |
| `make_decomposition_figures.py` | figures 7 to 9 |
| `make_figures.py` | figures 1 to 6 |

## Reproducibility

| script | what it does |
|---|---|
| `smoke_test.py` | one-command check on the committed `data/processed/` files (no raw downloads): loads them and refits the headline H2 logistic regression |

All numbers and figures are reproduced inside the notebook, so these scripts are provided
for provenance and re-use rather than as a required run path.
