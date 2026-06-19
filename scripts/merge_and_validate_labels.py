"""After the three models return labels, validate + build consensus.
Put these in labeling/ (task_id + the 9 barrier columns each):
  chatgpt_labels.csv, gemini_labels.csv, claude_labels.csv
  validation_filled_9barrier.csv   (your blind hand-coding of the 74)
Run:  python scripts/merge_and_validate_labels.py
Writes labeling/consensus_labels_9barrier.csv; prints inter-model agreement + per-model kappa vs you.
"""
import os, pandas as pd, numpy as np
BAR = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality', 'liability_broad',
       'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']

def kappa(a, b):
    a = np.asarray(a, int); b = np.asarray(b, int); po = (a == b).mean()
    pe = sum(((a == v).mean()) * ((b == v).mean()) for v in (0, 1))
    return (po - pe) / (1 - pe) if (1 - pe) != 0 else 1.0

def load(p):
    d = pd.read_csv(p); d.columns = [c.strip() for c in d.columns]
    miss = [c for c in ['task_id'] + BAR if c not in d.columns]
    if miss: raise SystemExit(f"{p} missing columns: {miss}")
    return d[['task_id'] + BAR].dropna().astype({b: int for b in BAR}).set_index('task_id')

models = {}
for nm in ['chatgpt', 'gemini', 'claude']:
    fp = f'labeling/{nm}_labels.csv'
    if os.path.exists(fp):
        models[nm] = load(fp); print(f"loaded {nm}: {len(models[nm])} tasks")
    else:
        print(f"(missing {fp} - skipping)")
if len(models) < 2:
    raise SystemExit("need at least 2 model files in labeling/")
names = list(models)
ids = sorted(set.intersection(*[set(m.index) for m in models.values()]))
print(f"common tasks across {len(names)} models: {len(ids)}")

print("\n=== inter-model agreement (pairwise mean kappa) ===")
ksum = []
for b in BAR:
    pk = [kappa(models[a].loc[ids, b], models[c].loc[ids, b])
          for i, a in enumerate(names) for c in names[i + 1:]]
    ksum.append(np.mean(pk)); print(f"  {b:18s} {np.mean(pk):.2f}")
print(f"  {'MEAN':18s} {np.mean(ksum):.2f}")

cons = pd.DataFrame(index=ids)
for b in BAR:
    cons[b] = (sum(models[m].loc[ids, b] for m in names) >= (len(names) + 1) // 2 + (len(names) % 2 == 0)).astype(int) \
        if False else (sum(models[m].loc[ids, b] for m in names) >= (len(names) // 2 + 1)).astype(int)
cons.index.name = 'task_id'
cons.reset_index().to_csv('labeling/consensus_labels_9barrier.csv', index=False)
print(f"\nwrote labeling/consensus_labels_9barrier.csv ({len(cons)} tasks, majority vote of {len(names)})")

# emit inter-model disagreements (any barrier where the models split) for the reasoning audit
try:
    tasks = pd.read_csv('labeling/coding_template_blank.csv').set_index('task_id')['Task']
except Exception:
    tasks = None
dis = []
for tid in ids:
    flags = [b for b in BAR if len({int(models[m].loc[tid, b]) for m in names}) > 1]
    if flags:
        row = {'task_id': tid, 'disagreed_barriers': ';'.join(flags)}
        if tasks is not None and tid in tasks.index:
            row['Task'] = tasks.loc[tid]
        for m in names:
            for b in flags:
                row[f'{m}:{b}'] = int(models[m].loc[tid, b])
        dis.append(row)
if dis:
    pd.DataFrame(dis).to_csv('labeling/disagreements.csv', index=False)
    print(f"wrote labeling/disagreements.csv ({len(dis)} tasks with >=1 split barrier -> run the reasoning audit on these)")
else:
    print("no inter-model disagreements (models unanimous on all barriers)")

vp = 'labeling/validation_filled_9barrier.csv'
if os.path.exists(vp):
    h = load(vp); vids = [i for i in h.index if i in ids]
    print(f"\n=== per-model kappa vs your blind hand-coding (n={len(vids)}) ===")
    print(f"  {'barrier':18s}" + "".join(f"{m:>9s}" for m in names) + f"{'consensus':>11s}")
    mk = {m: [] for m in names}; ck = []
    for b in BAR:
        row = {m: kappa(models[m].loc[vids, b], h.loc[vids, b]) for m in names}
        c = kappa(cons.loc[vids, b], h.loc[vids, b]); ck.append(c)
        for m in names: mk[m].append(row[m])
        print(f"  {b:18s}" + "".join(f"{row[m]:9.2f}" for m in names) + f"{c:11.2f}")
    print(f"  {'MEAN':18s}" + "".join(f"{np.mean(mk[m]):9.2f}" for m in names) + f"{np.mean(ck):11.2f}")
else:
    print(f"\n(add {vp} - your blind hand-coding - to get per-model kappa vs the human gold standard)")
