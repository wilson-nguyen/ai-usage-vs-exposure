"""Generate the labeling templates:
  labeling/coding_template_blank.csv      - all 1,973 tasks (task_id, Task) to UPLOAD to each model
  labeling/validation_blank_9barrier.csv  - the 74-task validation set with 9 blank barrier
                                            columns, for YOUR blind hand-coding (the new gold standard)
Run from the repo root:  python scripts/make_coding_template.py
"""
import os, pandas as pd
os.makedirs('labeling', exist_ok=True)
BAR = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality',
       'liability_broad', 'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']

base = pd.read_csv('data/processed/health_tasks_base.csv')[['task_id', 'O*NET-SOC Code', 'Title', 'Task']]
base[['task_id', 'Task']].to_csv('labeling/coding_template_blank.csv', index=False)
print("wrote labeling/coding_template_blank.csv  (%d tasks -> upload to each model)" % len(base))

# split into batches for reliable per-call labeling (avoids truncation / row-skipping on long outputs)
import math
tmpl = base[['task_id', 'Task']].reset_index(drop=True)
BATCH = 198
nb = math.ceil(len(tmpl) / BATCH)
for i in range(nb):
    tmpl.iloc[i * BATCH:(i + 1) * BATCH].to_csv('labeling/coding_template_batch_%02d.csv' % (i + 1), index=False)
print("wrote %d coding_template_batch_*.csv  (<= %d tasks each -> run the prompt once per batch)" % (nb, BATCH))

val_ids = pd.read_csv('data/processed/expert_labels_74.csv')['task_id']
v = base[base['task_id'].isin(val_ids)][['task_id', 'Title', 'Task']].copy()
for b in BAR:
    v[b] = ''
v.to_csv('labeling/validation_blank_9barrier.csv', index=False)
print("wrote labeling/validation_blank_9barrier.csv  (%d tasks x 9 barriers, blank -> you hand-code blind)" % len(v))
print("\nBarriers:", ", ".join(BAR))
