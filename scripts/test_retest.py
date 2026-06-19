"""Intra-model TEST-RETEST reliability = how reproducible is a single model run?
Wilson re-runs batch_01 (198 tasks) a SECOND time per model with the same fixed
prompt + setting, saving labeling/{model}_retest.csv. This compares run-2 to
the same task_ids in the main labels file -> intra-model kappa per barrier.
A high kappa shows the non-determinism is small and the labels are stable.
Run:  python scripts/test_retest.py
"""
import os, pandas as pd, numpy as np
BAR = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality', 'liability_broad',
       'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']
MODELS = ['chatgpt', 'gemini', 'claude']

def kappa(a, b):
    a = np.asarray(a, int); b = np.asarray(b, int); po = (a == b).mean()
    pe = sum(((a == v).mean()) * ((b == v).mean()) for v in (0, 1))
    return (po - pe) / (1 - pe) if (1 - pe) != 0 else 1.0

def load(p):
    d = pd.read_csv(p); d.columns = [c.strip() for c in d.columns]
    return d[['task_id'] + BAR].dropna().astype({b: int for b in BAR}).set_index('task_id')

b01 = set(pd.read_csv('labeling/coding_template_batch_01.csv')['task_id'])
data = {}
for m in MODELS:
    f1, f2 = f'labeling/{m}_labels.csv', f'labeling/{m}_retest.csv'
    if os.path.exists(f1) and os.path.exists(f2):
        r1, r2 = load(f1), load(f2)
        ids = sorted((set(r1.index) & set(r2.index)) & b01)
        data[m] = (r1, r2, ids)
    else:
        data[m] = None

print("=== intra-model test-retest kappa (run1 vs run2, batch_01) ===")
print(f"  {'barrier':18s}" + "".join(f"{m:>9s}" for m in MODELS))
acc = {m: [] for m in MODELS}
for b in BAR:
    line = f"  {b:18s}"
    for m in MODELS:
        if data[m]:
            r1, r2, ids = data[m]; k = kappa(r1.loc[ids, b], r2.loc[ids, b]); acc[m].append(k); line += f"{k:9.2f}"
        else:
            line += f"{'--':>9s}"
    print(line)
line = f"  {'MEAN':18s}"
for m in MODELS:
    line += (f"{np.mean(acc[m]):9.2f}" if acc[m] else f"{'--':>9s}")
print(line)
for m in MODELS:
    if data[m]:
        print(f"  ({m}: n={len(data[m][2])} tasks)")
if not any(data.values()):
    print("  (no labeling/*_retest.csv files yet - re-run batch_01 a 2nd time per model and save as {model}_retest.csv)")
