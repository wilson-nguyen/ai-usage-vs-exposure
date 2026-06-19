import pandas as pd, numpy as np
B=["phi_sensitive","physical_handson","liability_regulatory","clinical_judgment","administrative"]
def kappa(a,b):
    a=a.astype(int); b=b.astype(int); po=(a==b).mean()
    pe=a.mean()*b.mean()+(1-a.mean())*(1-b.mean())
    return (po-pe)/(1-pe) if (1-pe)!=0 else 1.0
h=pd.read_excel("validation_to_code.xlsx", sheet_name="Code here")
if h[B].isna().any().any():
    print("Blank cells remain - finish all 74 rows in validation_to_code.xlsx, then re-run."); raise SystemExit
out=h[["task_id"]].copy()
for c in B: out["H_"+c]=h[c].astype(int)
out.to_csv("data/processed/validation_sample_FILLED.csv", index=False)   # so notebook 5b also works
k=pd.read_csv("data/processed/validation_classifier_labels.csv")
m=k.merge(out, on="task_id"); ks=[]
print("n =",len(m))
for c in B:
    kp=kappa(m[c], m["H_"+c]); ks.append(kp)
    print(f"{c:22s} agreement={(m[c].astype(int)==m['H_'+c].astype(int)).mean()*100:5.1f}%  kappa={kp:.2f}")
print(f"\nMEAN kappa: {np.mean(ks):.2f}")
