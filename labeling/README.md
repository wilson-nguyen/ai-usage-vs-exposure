# Healthcare-task barrier labeling — full runbook

Everything needed to (re)label the **1,973** U.S. healthcare tasks on the **9-barrier**
rubric with three frontier models, validate against your own blind hand-coding, and
produce a consensus label set for the analysis. This replaces the earlier informal
single-model labels with a reproducible, multi-model, human-validated set on a sharper
taxonomy (adds `perceptual_modality` and `risk_severity`).

The 9 barriers: `phi_broad`, `phi_narrow`, `physical_handson`, `perceptual_modality`,
`liability_broad`, `liability_narrow`, `clinical_judgment`, `risk_severity`, `administrative`.

---

## Files

**Prompts** (paste into the models):
- `labeling_prompt.md` — the fixed labeling prompt (9-barrier rubric). One run per batch.
- `reasoning_audit_prompt.md` — same rubric + a short rationale column; for the audit only.

**Task files** (attach to the models / fill in yourself):
- `coding_template_batch_01.csv` … `_10.csv` — the 1,973 tasks split into 10 batches (~198 each).
- `coding_template_blank.csv` — all 1,973 tasks in one file (reference / regeneration).
- `audit_tasks_74.csv` — the 74 validation tasks, for the reasoning audit.
- `validation_blank_9barrier.csv` — the 74 tasks with 9 blank barrier columns, for **your** blind hand-coding.

**Scripts** (run from the **repo root**, not from inside `labeling/`):
- `scripts/make_coding_template.py` — regenerates the templates + batches (already run).
- `scripts/concat_batches.py` — stitches each model's 10 batch files into one labels file.
- `scripts/check_label_files.py` — structural validation gate (run before merging).
- `scripts/merge_and_validate_labels.py` — inter-model κ, per-model κ vs your 74, consensus, disagreements.
- `scripts/test_retest.py` — intra-model test–retest reliability.

**Requirements:** Python with `pandas` + `numpy` (`pip install -r requirements.txt`).
Run every script from the repo root so the `labeling/...` paths resolve.

---

## Run log (fill in as you go — needed for the methods section)

| step | model | version | setting | date |
|------|-------|---------|---------|------|
| labeling + retest | ChatGPT | 5.5 | Intelligence: High | |
| labeling + retest | Gemini | 3.1 Pro | Extended thinking | |
| labeling + retest | Claude | Opus 4.8 | Thinking, Max effort (fresh chat) | |

---

## Phase 1 — labeling (you; ~36 runs)

**1. Main labeling — 10 batches × 3 models = 30 runs.**
For each model, in a **fresh chat**: paste `labeling_prompt.md`, attach one
`coding_template_batch_NN.csv`, run. Save the CSV output as
`labeling/{model}_batch_NN.csv`, where `{model}` is `chatgpt`, `gemini`, or `claude`
(e.g. `labeling/chatgpt_batch_01.csv`). Claude must be a **fresh, cold chat** — not this
project conversation.

**2. Test–retest — 3 runs.**
Re-run `labeling_prompt.md` on `coding_template_batch_01.csv` a **second time** per model
(same prompt + setting). Save as `labeling/{model}_retest.csv`.

**3. Reasoning audit — 3 runs.**
Run `reasoning_audit_prompt.md` with `audit_tasks_74.csv` attached, once per model.
Save as `labeling/{model}_audit74.csv`. These are for you to read — they show each
model's reasoning on the validation cases.

**4. Blind hand-coding — you, no peeking.**
Fill the 9 barrier columns in `validation_blank_9barrier.csv` from your own judgment,
**without looking at any model output**. Save as `labeling/validation_filled_9barrier.csv`.
This is the human gold standard.

---

## Phase 2 — stitch + score (you, or send me the Phase-1 files)

From the repo root, in order:

**5.** `python scripts/concat_batches.py`
→ builds `labeling/{model}_labels.csv` for each model; warns if a model isn't 1,973 rows.

**6.** `python scripts/check_label_files.py`
→ PASS/FAIL gate. If a file FAILs (missing / invented / duplicate `task_id`s, non-0/1),
re-run only the affected batch and re-stitch. **Do not proceed until ALL PASS.**

**7.** `python scripts/merge_and_validate_labels.py`
→ prints inter-model κ and per-model κ vs your 74; writes `consensus_labels_9barrier.csv`
(majority vote) and `disagreements.csv`.

**8.** `python scripts/test_retest.py`
→ intra-model test–retest κ (the reproducibility measure).

**9. Reasoning audit, phase 2** — run `reasoning_audit_prompt.md` on `disagreements.csv`
per model; read the rationales on the split cases.

---

## Phase 3 — send to Claude for integration

Send back: the three `{model}_labels.csv`, `consensus_labels_9barrier.csv`,
`validation_filled_9barrier.csv`, the console output from steps 7–8, and the audit CSVs.
Claude re-estimates H2 / feasible-set / decomposition on the consensus 9-barrier labels +
the demand control, builds the multi-model validation section (with the measured test–retest
reliability), rewrites the labeling provenance + reproducibility framing, and re-verifies.

---

## Tips

- Do one model's 10 batches end-to-end first to find a rhythm, then the other two.
- Keep the prompt **byte-identical** across all runs — don't hand-tune per model.
- If a model returns prose or a truncated CSV, just re-run that one batch.
- Every model must return exactly this header:
  `task_id,phi_broad,phi_narrow,physical_handson,perceptual_modality,liability_broad,liability_narrow,clinical_judgment,risk_severity,administrative`
