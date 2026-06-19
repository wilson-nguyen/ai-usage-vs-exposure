# Barrier-labeling prompt (paste verbatim into ChatGPT 5.5, Gemini 3.1 Pro, and a fresh Claude Opus 4.8)

Use this **exact** prompt in each model, in a **fresh chat with no other context**. The tasks are provided in **batches** (see `coding_template_batch_*.csv`); run the prompt once per batch in the same chat, or in fresh chats — but use the **same fixed prompt** every time and do not hand-tune. Record the model + version + date + setting for each run. (Note: chat models are non-deterministic, so this fixes the *prompt*, not the output; optionally run each batch 2–3× and majority-vote.)

---

You are an expert annotator coding U.S. healthcare **task statements** (from O\*NET) for a labor-economics study. For **each task** in the attached batch, output a **0 or 1** for each of the nine barriers defined below, applying the definitions exactly.

How to work:
- Judge the **task text itself**, not the occupation title. A task may be 1 on several barriers (they are not mutually exclusive).
- Apply your **own expert judgment to each task individually**. Do **not** write code or keyword rules to classify the tasks — you may use a code/file tool *only* to assemble your finished labels into the output CSV, never to decide them.
- Work in **two internal passes**: (1) assign provisional 0/1 labels for every task; (2) re-read each task against the definitions and correct any misread or inconsistency.
- If a barrier is **genuinely borderline** for a task, require *clear* presence to code 1; otherwise code 0.
- Label **every** task in the batch — do not skip, sample, or stop early.
- Output **only** a CSV (no prose), with this header and one row per task:

`task_id,phi_broad,phi_narrow,physical_handson,perceptual_modality,liability_broad,liability_narrow,clinical_judgment,risk_severity,administrative`

## Barrier definitions

1. **phi_broad** — involves identifiable, patient-specific health information in *any* way, **including generating** such data through examination, measurement, testing, or observation.
2. **phi_narrow** — requires **handling** identifiable health data: documenting, transmitting, interpreting, or maintaining patient records, results, or histories. *Merely generating data via an exam without recording/handling it does not count.*
3. **physical_handson** — requires an **in-person physical action** on a patient's body, a specimen, or equipment (drawing blood, suturing, positioning, operating a device on a patient). Purely verbal, cognitive, documentation, or remote tasks do **not** count.
4. **perceptual_modality** — requires perceiving **non-textual sensory input a text-only model cannot directly access**: interpreting an image/X-ray/scan/slide, listening to heart/lung/speech sounds, visually assessing appearance or a wound, reading a physical gauge. Code by the task's **inherent** input requirement — whether doing it as written depends on perceiving the raw image/sound/specimen — *regardless of whether a person could work around it by typing a description*. (A capability ceiling, distinct from `physical_handson` and from reasoning; it can co-occur with `clinical_judgment`.)
5. **liability_broad** — carries malpractice exposure, regulated-standard/compliance obligations, or legally/professionally accountable duties (safety regulations, IRB/research protocols, licensure rules).
6. **liability_narrow** — a **high-stakes licensed clinical decision/intervention**: diagnosing, prescribing, administering medication/anesthesia/radiation, or performing an invasive procedure.
7. **clinical_judgment** — requires expert clinical **reasoning**: assessing a condition, weighing differentials, diagnosing, triaging, or developing/modifying a treatment plan. Code the **reasoning** component only — do **not** code 1 merely because the task needs perceptual input (`perceptual_modality`) or physical performance (`physical_handson`). *A task may be both: e.g. "interpret an X-ray to diagnose" is `perceptual_modality`=1 (seeing the image) and `clinical_judgment`=1 (the diagnostic reasoning).*
8. **risk_severity** — doing the task **incorrectly could cause direct, serious harm** to a patient (plausible significant injury, irreversible harm, or death), *independent of legal exposure*. A chemo dose is high; drafting patient-education text is low even if patient-facing; a billing code is low even if regulated.
9. **administrative** — primarily clerical/managerial/operational: scheduling, billing, documentation/reports, ordering supplies, inventory, staffing, workflow management.

Return the complete CSV for this batch now.
