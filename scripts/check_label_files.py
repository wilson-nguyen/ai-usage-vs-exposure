"""Structural validation GATE for the model label files. Run BEFORE merging.
Catches the real failure mode of a batch labeling job: dropped / duplicated /
invented task_ids, missing columns, or non-0/1 values.

Checks each labeling/{chatgpt,gemini,claude}_labels.csv (concatenation of the 10
batch outputs) against labeling/coding_template_blank.csv:
  - columns are exactly task_id + the 9 barriers (nothing missing or extra)
  - one row per template task_id: none missing, none invented, no duplicates
  - every barrier value is 0 or 1 (no blanks / NaN / strings)
Run:  python scripts/check_label_files.py    (exits nonzero if any file fails)
"""
import sys, pandas as pd
BAR = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality', 'liability_broad',
       'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']
EXP = set(pd.read_csv('labeling/coding_template_blank.csv')['task_id'])
ok_all = True
for nm in ['chatgpt', 'gemini', 'claude']:
    fp = f'labeling/{nm}_labels.csv'
    try:
        d = pd.read_csv(fp)
    except FileNotFoundError:
        print(f"[--]   {fp}: MISSING (skip)"); continue
    d.columns = [c.strip() for c in d.columns]
    problems = []
    missing_cols = [c for c in ['task_id'] + BAR if c not in d.columns]
    extra_cols = [c for c in d.columns if c not in ['task_id'] + BAR]
    if extra_cols: problems.append(f"unexpected columns {extra_cols}")
    if missing_cols:
        print(f"[FAIL] {fp}: missing columns {missing_cols}"); ok_all = False; continue
    ids = d['task_id']
    dups = sorted(ids[ids.duplicated()].unique().tolist())
    got = set(ids); missing_ids = EXP - got; invented = got - EXP
    if dups: problems.append(f"{len(dups)} duplicate task_ids e.g. {dups[:5]}")
    if missing_ids: problems.append(f"{len(missing_ids)} MISSING task_ids e.g. {sorted(missing_ids)[:5]}")
    if invented: problems.append(f"{len(invented)} INVENTED task_ids e.g. {sorted(invented)[:5]}")
    nonbin = {b: int((~d[b].isin([0, 1])).sum()) for b in BAR if (~d[b].isin([0, 1])).any()}
    if nonbin: problems.append(f"non-0/1 or blank values: {nonbin}")
    if problems:
        print(f"[FAIL] {fp} ({len(d)} rows): " + "; ".join(problems)); ok_all = False
    else:
        print(f"[OK]   {fp}: {len(d)} rows, all {len(EXP)} task_ids present once, values clean")
print("\nALL PASS - safe to run merge_and_validate_labels.py" if ok_all
      else "\nFIX the files above (re-run the affected batch) before merging.")
sys.exit(0 if ok_all else 1)
