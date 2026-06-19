"""Stitch the per-batch model outputs into one file per model, so you don't
hand-concatenate 30 files. Save each batch's output as:
    labeling/{model}_batch_01.csv ... _10.csv     (model in chatgpt/gemini/claude)
Then run:  python scripts/concat_batches.py
-> writes labeling/{model}_labels.csv (header once, de-duped, sorted by task_id),
   and warns if the row count != the template (a dropped batch / rows).
Matches only {model}_batch_NN.csv (exactly two digits) so backups, retest, and
audit files are never picked up.
"""
import glob, pandas as pd
BAR = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality', 'liability_broad',
       'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']
EXP = len(pd.read_csv('labeling/coding_template_blank.csv'))
for m in ['chatgpt', 'gemini', 'claude']:
    fs = sorted(glob.glob(f'labeling/{m}_batch_[0-9][0-9].csv'))
    if not fs:
        print(f"(no labeling/{m}_batch_NN.csv yet)"); continue
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    d.columns = [c.strip() for c in d.columns]
    n_raw = len(d)
    d['task_id'] = pd.to_numeric(d['task_id'], errors='coerce')
    nbad = int(d['task_id'].isna().sum())
    if nbad:
        print(f"  WARNING {m}: dropped {nbad} row(s) with non-numeric task_id (stray text / code fence?)")
        d = d.dropna(subset=['task_id'])
    d['task_id'] = d['task_id'].astype(int)
    d = d.drop_duplicates('task_id').sort_values('task_id')
    d.to_csv(f'labeling/{m}_labels.csv', index=False)
    flag = "" if len(d) == EXP else f"  <-- WARNING: expected {EXP} (dropped rows or a missing batch?)"
    removed = f"  ({n_raw - len(d)} dup/extra rows removed)" if n_raw != len(d) else ""
    print(f"{m}: {len(fs)} batches -> {len(d)} rows -> labeling/{m}_labels.csv{removed}{flag}")
print("\nNext: python scripts/check_label_files.py")
