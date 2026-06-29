# The Healthcare AI-Usage Gap: Predicted Exposure vs. Revealed Claude Usage

This is a descriptive, task-level study of where Claude is and is not used across U.S. health occupation tasks, using the Anthropic Economic Index (AEI) as the usage signal. It takes the same public ingredients that Massenkoff and McCrory (2026) use to build occupation-level "observed exposure" (O\*NET task statements, AEI usage, and the Eloundou et al. capability score) and asks a task-level question inside healthcare: which task characteristics explain the usage gap, capability limits or adoption frictions?

Barrier labels are the majority vote consensus of three frontier models (ChatGPT 5.5, Gemini 3.1 Pro, and Claude Opus 4.8), validated against the author's blind hand coding at a mean Cohen's kappa of 0.80. All results are associational. The signal is Claude.ai traffic, not AI adoption in general.

The full study is a single self-contained notebook: [`analysis.ipynb`](analysis.ipynb). It contains the narrative, all analysis code inline, the figures, and the results, and it runs top to bottom on the public data described below.

## Two findings

First, usage is bounded by embodiment. Tasks that require physical, in-person work have about a third the odds of any usage (OR 0.34 in the primary model, p < 0.001) and much lower raw usage (7% versus 22%). This is best read as a capability ceiling for the full task, since a text model cannot act on a patient's body, rather than an adoption choice; even so, Claude can still assist with adjacent parts of such tasks, like documentation or planning. A second candidate limit, perceptual demands such as reading an image, lowers raw usage (18%) but is not significant once the other barriers are held constant (OR 0.84, p = 0.40), because users work around it by describing the image in text. So the capability limit is physical action specifically.

Second, among the tasks a text model can feasibly do (neither physical nor perceptual, n = 1,036), the barriers usually blamed for slow health AI uptake do not show lower usage. Liability and clinical judgment are both null (OR 0.92 and 0.91). Tasks that handle patient data show higher usage rather than lower (phi_narrow OR 1.63, p = 0.002), which likely reflects documentation work. Risk severity and administrative work are weak, exploratory signals that would not survive a multiple-testing correction.

![Embodiment is the capability ceiling; among feasible tasks no friction binds](figures/fig5_capability_vs_friction.png)

## Key numbers

- **Embodiment.** Physical, hands-on tasks: OR 0.34 (primary, p < 0.001); OR 0.25 in the five-barrier figure model. Robust across a GEE check, occupation-task pairs, occupation fixed effects, a task-length control, an independent regex label, and a demand control. Raw usage gradient: physical 7%, perceptually blocked 18%, feasible 22%.
- **Frictions (feasible set).** liability_narrow OR 0.92 (p = 0.81), clinical_judgment OR 0.91 (p = 0.62). Non-detections, not demonstrated equivalence (the confidence intervals are wide and the TOST is inconclusive).
- **PHI is positive.** Handling patient data is associated with more usage, not less: phi_narrow OR 1.63 (p = 0.002) overall, 1.43 in the feasible set.
- **H1 (occupation level).** Health uses Claude less than non-health unadjusted (Mann-Whitney p = 0.02), but the exposure-adjusted average marginal effect is about negative 1.8 points with a confidence interval that crosses zero. Suggestive and model sensitive.
- **Labeling reliability.** Consensus versus the author's blind coding: mean kappa 0.80 (95% CI 0.72 to 0.87); physical_handson kappa 0.91. liability_broad was the least reliable barrier (kappa 0.63) and is reported in robustness only.

![Consensus labels track the author's blind hand coding](figures/fig3_methods_kappa.png)

## Triangulation: mode, channel, measurement

Three further public AEI releases triangulate the residual gap (all descriptive, from different releases and model eras, so they triangulate rather than additively decompose):

- **Mode.** Where Claude is used, health tasks run at about 75% augmentation versus about 63% for non-health (Mann-Whitney p < 1e-12), so health use is more human-supervised. Within feasible health tasks the friction labels mostly do not predict the augmentation share (PHI p = 0.97, clinical p = 0.22, liability marginal at p = 0.06, administrative more automated at p < 0.001). A broad domain pattern, not a clean label-specific effect. These mode checks use the broad definitions and are exploratory.
- **Channel.** Health's share of task usage is higher on consumer claude.ai (2.79%) than via the first-party API (1.80%), so the gap is not explained by health work shifting to Anthropic's API. Caveat: "API" here is Anthropic's first-party API, not the enterprise or EHR tooling that motivates the channel concern, which is largely non-Anthropic and invisible to the AEI. So this narrows, but does not close, the channel question.
- **Measurement.** Top-down O\*NET health mapping tags 3.05% of records; a bottom-up pass over the 630-cluster taxonomy surfaces health-adjacent clusters it misses, adding about 1.2 points (to about 4.3%). A modest measurement artifact.

## Method in brief

Each task is coded on nine barriers (PHI and liability each in a broad and a narrow definition; physical, perceptual, clinical judgment, risk severity, administrative). Labels are a three-model consensus on one fixed prompt, plus a transparent regex baseline for the physical barrier. Reliability is reported three ways: agreement between models, test-retest within each model, and agreement with the author's blind hand coding (consensus mean kappa 0.80). The primary model is the seven reliability-screened barriers; liability_broad (kappa 0.63) is reported only in robustness.

H2 regresses any usage on the barriers with cluster-robust standard errors by occupation (max VIF 1.79, link-test p = 0.44). Robustness includes a feasible-set re-estimation, a broad-versus-narrow sensitivity, a GEE check, occupation and occupation-task fixed effects, an outcome-measurement check, a demand control (O\*NET frequency and importance), and a modified-Poisson prevalence-ratio re-estimation (usage is common, so odds ratios overstate prevalence ratios; the prevalence ratios agree).

## Reproduce

The notebook ships with outputs, figures, and cached labels, so it reads as is. To re-execute:

1. Place the public source files in `data/raw/` (see [Data sources](#data-sources)).
2. `pip install -r requirements.txt`
3. Open `analysis.ipynb` and Run All.

To verify the environment and the headline result *without* downloading the raw data, run `python scripts/smoke_test.py` (it uses only the committed `data/processed/` files).

The cached label files in `data/processed/` (the consensus labels, the regex labels, and the author's validation set) are committed, so the regressions and figures reproduce without re-running the labeling pipeline.

## Repository structure

| path | what |
|---|---|
| `analysis.ipynb` | the full study: narrative, all code inline, figures, results, limitations, rubric |
| `figures/` | nine figures (fig1 to fig6 main; fig7 to fig9 triangulation) |
| `data/processed/` | cached labels: the three-model consensus, the regex baseline, and the author's blind validation set |
| `data/raw/` | public source files, downloaded not committed (see `data/README.md`) |
| `labeling/` | the labeling pipeline: the fixed prompt, per-model batch outputs, the consensus, and the blind validation set (`labeling/README.md`) |
| `scripts/` | the upstream data-acquisition and labeling/reliability pipeline that produced the cached inputs |
| `requirements.txt` | pinned environment |

## Data sources

All public, downloaded into `data/raw/` (not committed):

- Anthropic Economic Index (CC-BY 4.0): occupation usage and the per-task usage mappings, plus three further releases used for triangulation (2025-03-27 per-task mode and the 630-cluster taxonomy; 2025-09-15 claude.ai and first-party API task mix).
- O\*NET task statements and task ratings, U.S. Department of Labor.
- Felten, Raj, and Seamans, AI Occupational Exposure (AIOE).
- Eloundou et al., *GPTs are GPTs* (arXiv:2303.10130).
- BLS Occupational Employment and Wage Statistics.

See `data/README.md` for exact files and download pointers.

## Limitations

The usage signal is Claude.ai traffic, which is one product with self-selected users, not AI adoption in general. The outcome is a string match to the AEI task list (about a 15 to 22% match rate) with non-random measurement error. The barrier labels are model-generated and validated against a single rater (the author, an epidemiologist and biostatistician, not an independent clinician). The design is observational and descriptive with no identification, and real adoption decisions are made at the organization level, not the task level. The feasible-set nulls are non-detections, not equivalence. Full detail is in the notebook's Limitations section.

## Citation

See [`CITATION.cff`](CITATION.cff), or:

> Nguyen, W. (2026). *The Healthcare AI-Usage Gap: Predicted Exposure vs. Revealed Claude Usage.*

## License

Code is released under the MIT License (see [`LICENSE`](LICENSE)). The text, figures, and labels are released under CC-BY-4.0. Public source data in `data/raw/` remains under its original licenses (see `data/README.md`).

## Author

Wilson Nguyen, epidemiologist and biostatistician.
