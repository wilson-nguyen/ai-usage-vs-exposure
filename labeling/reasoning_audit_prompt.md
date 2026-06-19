# Reasoning-audit prompt (small sets only: `audit_tasks_74.csv`, later `disagreements.csv`)

Same nine-barrier rubric as the main labeling prompt, but this variant asks for a short written **rationale** so you can audit the model's judgment on the hard cases. Run it in a **fresh chat**, attach the small task file, and keep the **same model + setting** you used for labeling. This is for transparency on the cases that matter — do **not** run it on the full 1,973.

---

You are an expert annotator coding U.S. healthcare **task statements** (from O\*NET) for a labor-economics study. This is a small **audit** set. For **each task** in the attached file, output a **0 or 1** for each of the nine barriers defined below, plus a brief rationale.

How to work:
- Judge the **task text itself**, not the occupation title. A task may be 1 on several barriers (they are not mutually exclusive).
- Apply your **own expert judgment to each task individually**. Do **not** write code or keyword rules to classify the tasks.
- Work in two internal passes: assign provisional labels, then re-check each against the definitions and correct any misread.
- If a barrier is genuinely borderline, require *clear* presence to code 1; otherwise 0.
- Output **only** a CSV, one row per task, with this header:

`task_id,phi_broad,phi_narrow,physical_handson,perceptual_modality,liability_broad,liability_narrow,clinical_judgment,risk_severity,administrative,rationale`

- In `rationale` (quoted, <= 25 words), explain only the **non-obvious or borderline** calls for that task — e.g. why `perceptual_modality`=1 but `clinical_judgment`=0. Do not restate the task text.

## Barrier definitions

1. **phi_broad** — involves identifiable, patient-specific health information in *any* way, **including generating** such data through examination, measurement, testing, or observation.
2. **phi_narrow** — requires **handling** identifiable health data: documenting, transmitting, interpreting, or maintaining patient records, results, or histories. *Merely generating data via an exam without recording/handling it does not count.*
3. **physical_handson** — requires an **in-person physical action** on a patient's body, a specimen, or equipment (drawing blood, suturing, positioning, operating a device on a patient). Purely verbal, cognitive, documentation, or remote tasks do **not** count.
4. **perceptual_modality** — requires perceiving **non-textual sensory input a text-only model cannot directly access**: interpreting an image/X-ray/scan/slide, listening to heart/lung/speech sounds, visually assessing appearance or a wound, reading a physical gauge. Code by the task's **inherent** input requirement, *regardless of whether a person could work around it by typing a description*. (Distinct from `physical_handson` and from reasoning; can co-occur with `clinical_judgment`.)
5. **liability_broad** — carries malpractice exposure, regulated-standard/compliance obligations, or legally/professionally accountable duties (safety regulations, IRB/research protocols, licensure rules).
6. **liability_narrow** — a **high-stakes licensed clinical decision/intervention**: diagnosing, prescribing, administering medication/anesthesia/radiation, or performing an invasive procedure.
7. **clinical_judgment** — requires expert clinical **reasoning**: assessing a condition, weighing differentials, diagnosing, triaging, or developing/modifying a treatment plan. Code the **reasoning** component only — not merely because the task needs perceptual input or physical performance. *A task may be both: "interpret an X-ray to diagnose" is `perceptual_modality`=1 and `clinical_judgment`=1.*
8. **risk_severity** — doing the task **incorrectly could cause direct, serious harm** to a patient (plausible significant injury, irreversible harm, or death), *independent of legal exposure*. A chemo dose is high; drafting patient-education text is low; a billing code is low even if regulated.
9. **administrative** — primarily clerical/managerial/operational: scheduling, billing, documentation/reports, ordering supplies, inventory, staffing, workflow management.

Return the CSV now.
