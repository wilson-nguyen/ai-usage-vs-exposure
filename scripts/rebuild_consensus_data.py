"""Rebuild health_tasks_consensus_labeled.csv with the MINIMAL schema the notebook
expects: task_id, O*NET-SOC Code, used + the 9 consensus barriers.

The first build mistakenly kept base's Task/key/Title/pct columns, which then
collided (Task_x / Task_y) when cells 34/36/39 re-merge with health_tasks_base.csv,
causing `KeyError: 'Task'`. This drops the redundant columns.

Run from the repo root:  python scripts/rebuild_consensus_data.py
Then: Restart & Run All, Save.
"""
import pandas as pd
CB = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality', 'liability_broad',
      'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']
base = pd.read_csv('data/processed/health_tasks_base.csv')[['task_id', 'O*NET-SOC Code', 'used']]
cons = pd.read_csv('labeling/consensus_labels_9barrier.csv')
out = base.merge(cons, on='task_id', how='left')
nmiss = int(out[CB].isna().sum().sum())
assert nmiss == 0, f"{nmiss} missing consensus labels"
out.to_csv('data/processed/health_tasks_consensus_labeled.csv', index=False)
print(f"rebuilt data/processed/health_tasks_consensus_labeled.csv  shape={out.shape}")
print("cols:", list(out.columns))
print("Now: Restart & Run All, Save.")
