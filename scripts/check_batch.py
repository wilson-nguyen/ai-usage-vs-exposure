"""Validate ONE batch output file as you go (run right after you save each one).
Usage:  python scripts/check_batch.py labeling/gemini_batch_01.csv
Auto-finds the matching coding_template_batch_NN.csv for the expected task_ids.
Flags: rows that aren't 10 fields (dropped column / leaked prose), wrong row count,
missing / extra / duplicate task_ids, and non-0/1 values.
"""
import sys, re, os, csv, collections
BAR = ['phi_broad', 'phi_narrow', 'physical_handson', 'perceptual_modality', 'liability_broad',
       'liability_narrow', 'clinical_judgment', 'risk_severity', 'administrative']
HEADER = ['task_id'] + BAR
f = sys.argv[1]
mm = re.search(r'batch_(\d+)', os.path.basename(f))
exp_ids = None
if mm:
    tf = os.path.join(os.path.dirname(f), f'coding_template_batch_{mm.group(1)}.csv')
    if os.path.exists(tf):
        with open(tf, newline='', encoding='utf-8') as t:
            exp_ids = [int(r['task_id']) for r in csv.DictReader(t)]
with open(f, newline='', encoding='utf-8-sig') as fh:
    raw = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
start = 0
problems = []
if raw and raw[0] and raw[0][0].strip().lower() == 'task_id':
    if [c.strip() for c in raw[0]] != HEADER:
        problems.append(f"header mismatch (got {len(raw[0])} cols)")
    start = 1
data = raw[start:]
badlen = [(i + start + 1, len(r)) for i, r in enumerate(data) if len(r) != 10]
if badlen:
    ex = ', '.join(f"line {ln}={n} fields" for ln, n in badlen[:4])
    problems.append(f"{len(badlen)} row(s) not 10 fields ({ex}) -> dropped column or leaked text")
ids, nonbin = [], 0
for r in data:
    if len(r) != 10:
        continue
    try:
        ids.append(int(r[0]))
    except ValueError:
        problems.append(f"non-numeric task_id: {r[0]!r}")
    nonbin += sum(1 for v in r[1:] if v.strip() not in ('0', '1'))
if nonbin:
    problems.append(f"{nonbin} non-0/1 value(s)")
dups = [x for x, c in collections.Counter(ids).items() if c > 1]
if dups:
    problems.append(f"duplicate task_ids e.g. {dups[:5]}")
if exp_ids is not None:
    miss, extra = set(exp_ids) - set(ids), set(ids) - set(exp_ids)
    if miss:
        problems.append(f"{len(miss)} missing task_ids e.g. {sorted(miss)[:5]}")
    if extra:
        problems.append(f"{len(extra)} unexpected task_ids e.g. {sorted(extra)[:5]}")
    print(f"{os.path.basename(f)}: {len(data)} data rows (template expects {len(exp_ids)})")
else:
    print(f"{os.path.basename(f)}: {len(data)} data rows (no matching template found)")
if problems:
    print("FAIL:")
    for p in problems:
        print("  -", p)
    sys.exit(1)
print("OK - well-formed, task_ids match, all values 0/1")
