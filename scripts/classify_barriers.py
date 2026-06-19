import re, pandas as pd, numpy as np

df = pd.read_csv('data/processed/health_tasks_base.csv')

IMG = r'(x-?ray|radiograph|imaging|mammograph|ultrasound|ct scan|\bmri\b|pet scan|fluoroscop|sonograph|\bscan\b|tomograph|angiograph)'

def classify(task: str):
    t = ' ' + str(task).lower() + ' '

    # 1) PHI-sensitive: identifiable patient records / histories / charts
    phi = bool(
        re.search(r'\b(medical|health|patient|case)\b[^.]{0,30}\bhistor', t) or
        re.search(r'\bhistor[^.]{0,30}\b(patient|medical|health|case)', t) or
        re.search(r'\b(medical|health|patient|case)\b[^.]{0,20}\brecord', t) or
        re.search(r'\brecord[^.]{0,20}\b(patient|medical|health|case|chart)', t) or
        re.search(r'\bchart\b', t) or re.search(r'progress note', t) or
        re.search(r'patient (information|data|profile)', t) or
        re.search(r'medical data', t) or re.search(r'health information', t) or
        re.search(r'\bdocument[^.]{0,20}patient', t) or
        re.search(r"patients'? (medical|health|histor|record|data)", t)
    )

    # 2) Physical / hands-on: in-person manipulation of body, instruments, specimens
    physical = bool(
        re.search(r'\bexamin', t) or re.search(r'\bexam\b', t) or
        re.search(r'\bsurg', t) or re.search(r'\bopera(te|ting|tion)', t) or
        re.search(r'\binject', t) or re.search(r'\bsutur', t) or
        re.search(r'\bbiops', t) or re.search(r'\bpalpat', t) or
        re.search(r'\bspecimen', t) or re.search(r'\bvenipunctur', t) or
        re.search(r'draw (blood|specimen)', t) or
        re.search(r'\badjust', t) or re.search(r'\bmanipulat', t) or
        re.search(r'\bfit(ting)?\b', t) or re.search(r'\bimpression', t) or
        re.search(r'\bappl(y|ies|ied|ication)', t) or
        re.search(r'\bdispens', t) or re.search(r'\bcompound', t) or
        re.search(r'\binstrument', t) or re.search(r'\bcatheter', t) or
        re.search(r'\bintubat', t) or re.search(r'\bbandage', t) or
        re.search(r'\bdressing', t) or re.search(r'\bcast\b', t) or
        re.search(r'\bvaccinat', t) or re.search(r'\bimmuniz', t) or
        re.search(r'\banesth', t) or re.search(r'position (the )?patient', t) or
        re.search(r'\bmanual', t) or re.search(r'\bmassage', t) or
        re.search(r'\btraction', t) or re.search(r'\bpolish', t) or
        re.search(r'\bcollect[^.]{0,20}(specimen|sample|blood)', t) or
        re.search(r'\bperform[^.]{0,30}(procedure|surg|test|examin|biops)', t) or
        re.search(r'\bremove[^.]{0,30}(tissue|tumor|teeth|tooth|growth|foreign)', t) or
        re.search(r'\badminister[^.]{0,30}(anesth|medicat|inject|radiat|drug|dose|treatment|therap|vaccin|fluid|blood)', t) or
        # imaging counts as physical ONLY when the verb is performing/acquiring it
        re.search(r'\b(perform|take|takes|taking|conduct|administer|obtain|operat)[^.]{0,30}'+IMG, t)
    )

    # 3) Liability / regulatory: diagnosis, prescribing, procedures, regulated agents
    liability = bool(
        re.search(r'\bdiagnos', t) or
        re.search(r'\bprescrib|\bprescription', t) or
        re.search(r'\bsurg|\bopera(te|ting|tion)', t) or re.search(r'\banesth', t) or
        re.search(r'\bradiat|\bradioisotope|\bradionuclide|\bradiopaque|\bradioactive', t) or
        re.search(r'controlled substance|\bnarcotic', t) or
        re.search(r'deliver[^.]{0,15}bab|cesarean', t) or
        re.search(r'\bsedat', t) or re.search(r'\bdosage|\bdose\b', t) or
        re.search(r'rule out', t) or
        re.search(r'\border[^.]{0,30}(test|lab|x-?ray|radiograph|diagnostic|imaging|procedure)', t) or
        re.search(r'\b(administer|prescrib)[^.]{0,30}(medicat|drug|treatment|therap|vaccin|immuniz)', t) or
        re.search(r'\btreat[^.]{0,30}(disease|disorder|condition|infection|injur|patient|illness|cancer|pain|tumor)', t) or
        re.search(r'radiation (protection|safety)|protection standard', t)
    )

    # 4) Clinical judgment: expert reasoning, interpretation, treatment planning
    clinical = bool(
        re.search(r'\bdiagnos', t) or re.search(r'\binterpret', t) or
        re.search(r'\bassess', t) or re.search(r'\bevaluat', t) or
        re.search(r'\bdetermin', t) or re.search(r'\bformulat', t) or
        re.search(r'\banaly[sz]e', t) or
        re.search(r'(treatment|care|rehabilitation|rehab|dietary|nutritional) plan', t) or
        re.search(r'\bdifferential', t) or re.search(r'\bprognos', t) or
        re.search(r'\bdevelop[^.]{0,20}(treatment|plan)', t) or
        re.search(r'decisions? about (management|treatment|care)', t) or
        re.search(r'rule out|locate the source', t) or
        # interpreting imaging / tests is clinical judgment
        re.search(r'\b(analy[sz]e|interpret|read|review|study)[^.]{0,30}('+IMG+r'|result|finding|test|lab)', t)
    )

    # 5) Administrative: clerical, scheduling, billing, supplies, staff/ops management
    administrative = bool(
        re.search(r'\bschedul|\bappointment', t) or
        re.search(r'\bbill(ing|ed|s)?\b|\binsurance|\bclaim|\breimburs|\binvoice', t) or
        re.search(r'\bbudget|\bpayroll|cost estimate|\bfinancial', t) or
        re.search(r'\binventor|\bsupplies|\bsupply\b|\bstock\b|\bprocure|\brequisition', t) or
        re.search(r'\b(order|purchas)[^.]{0,25}(supply|supplies|equipment|merchandise|food|material)', t) or
        re.search(r'maintain[^.]{0,25}(record|file|registr|inventor)', t) or
        re.search(r'\bpaperwork|\bclerical|administrative (dut|task|work)', t) or
        re.search(r'\bmanage[^.]{0,30}(operation|department|business|service|staff|practice|program|budget|office)', t) or
        re.search(r'\bhir(e|ing)|\bsupervis|\bstaffing', t) or
        re.search(r'\bcoordinat[^.]{0,30}(service|activit|care|schedul|program)', t) or
        re.search(r'(prepare|submit|complete)[^.]{0,30}(report|form|paperwork|claim|summar)', t) or
        re.search(r'government[^.]{0,20}report|organizational report|statistic', t) or
        re.search(r'\bfil(e|es|ing)\b', t)
    )

    return pd.Series({'phi_sensitive':int(phi),'physical_handson':int(physical),
                      'liability_regulatory':int(liability),'clinical_judgment':int(clinical),
                      'administrative':int(administrative)})

flags = df['Task'].apply(classify)
out = pd.concat([df, flags], axis=1)
out.to_csv('data/processed/health_tasks_labeled.csv', index=False)
cols = ['phi_sensitive','physical_handson','liability_regulatory','clinical_judgment','administrative']
print("=== prevalence ===")
for c in cols: print(f"  {c:24s} {out[c].mean()*100:5.1f}%  (n={int(out[c].sum())})")
print("  zero-flag tasks: %d (%.1f%%)" % ((out[cols].sum(1)==0).sum(),(out[cols].sum(1)==0).mean()*100))
print("\n=== usage rate: flagged vs not ===")
for c in cols:
    u1=out.loc[out[c]==1,'used'].mean()*100; u0=out.loc[out[c]==0,'used'].mean()*100
    print(f"  {c:24s} flagged={u1:5.1f}%  not={u0:5.1f}%  diff={u1-u0:+5.1f}")
print("\n=== task 7 + radiology spot-check (phi,phys,liab,clin,admin) ===")
for tid in [7,267,280,282,373,385,393,395]:
    r=out[out['task_id']==tid].iloc[0]; bits=''.join(str(r[c]) for c in cols)
    print(f"  {tid:>4} [{bits}] {r['Task'][:72]}")
