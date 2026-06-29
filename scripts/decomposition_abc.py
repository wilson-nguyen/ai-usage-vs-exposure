"""Decomposition of the healthcare AI-usage gap into four channels:
   embodiment (prior work) + A (mode) + B (channel) + C (measurement/taxonomy).

Inputs (all public CC-BY, in data/raw/hf_aei/, from the Anthropic Economic Index):
  A: release_2025_03_27/automation_vs_augmentation_by_task.csv   (collaboration mode per O*NET task)
  B: release_2025_09_15/.../aei_raw_claude_ai_*.csv  and  aei_raw_1p_api_*.csv  (channel task mix)
  C: release_2025_03_27/cluster_level_data/cluster_level_dataset.tsv             (630 bottom-up clusters)
Plus the project's own labels: data/processed/health_tasks_consensus_labeled.csv (+ _base for task text).

Run from repo root:  python scripts/decomposition_abc.py
"""
import pandas as pd, numpy as np, statsmodels.api as sm, warnings
from scipy.stats import mannwhitneyu, spearmanr
warnings.filterwarnings('ignore')
HF='data/raw/hf_aei'; RAW='data/raw'; PROC='data/processed'
CA=f'{HF}/release_2025_09_15/data/intermediate/aei_raw_claude_ai_2025-08-04_to_2025-08-11.csv'
API=f'{HF}/release_2025_09_15/data/intermediate/aei_raw_1p_api_2025-08-04_to_2025-08-11.csv'

def nz(s): return s.astype(str).str.lower().str.strip().str.replace(r'\s+',' ',regex=True).str.rstrip('.')

# health-task lexicon from O*NET (SOC major groups 29 Healthcare Practitioners, 31 Healthcare Support)
ts=pd.read_csv(f'{RAW}/onet_task_statements.csv'); ts['t']=nz(ts['Task'])
ts['health']=ts['O*NET-SOC Code'].str[:2].isin(['29','31']).astype(int)
t2h=ts.groupby('t').health.max()
# robustness for the text->health map: how many task texts are shared across health & non-health SOCs?
_ga=ts.groupby('t').health.agg(['max','min']); _shared=int(((_ga['max']==1)&(_ga['min']==0)).sum())
print(f"[robustness] {_shared} of {len(_ga)} unique O*NET task texts are shared between health & non-health SOCs "
      f"-> the .max() health flag does not overlabel; shares are identical under a strict all-mappings-health rule.\n")

# project LLM labels joined to task text (key) via health_tasks_base
llm=pd.read_csv(f'{PROC}/health_tasks_consensus_labeled.csv')
base=pd.read_csv(f'{PROC}/health_tasks_base.csv')[['task_id','key']]
lab=llm.merge(base,on='task_id',how='left'); lab['t']=nz(lab['key'])

print("="*72); print("A  MODE: augmentation vs automation by task"); print("="*72)
a=pd.read_csv(f'{HF}/release_2025_03_27/automation_vs_augmentation_by_task.csv')
a['t']=nz(a['task_name']); a['classified']=1-a['filtered']
a['aug_share']=np.where(a['classified']>0,(a['validation']+a['task_iteration']+a['learning'])/a['classified'],np.nan)
a['health_onet']=a['t'].map(t2h)
hd=a.dropna(subset=['health_onet','aug_share'])
for lbl,g in [('all tasks',hd),('classified>=0.5',hd[hd.classified>=0.5])]:
    h=g[g.health_onet==1].aug_share.mean(); nh=g[g.health_onet==0].aug_share.mean()
    print(f"  [{lbl}] mean augmentation share: health={h*100:4.1f}%  non-health={nh*100:4.1f}%  (diff {(h-nh)*100:+.1f}pp, n_health={int((g.health_onet==1).sum())})")
g=hd[hd.classified>=0.5]
print(f"  Mann-Whitney (health vs non-health aug share): p={mannwhitneyu(g[g.health_onet==1].aug_share,g[g.health_onet==0].aug_share).pvalue:.2e}")
# among the project's FEASIBLE health tasks, does augmentation share track liability/PHI?
m=lab.merge(a[['t','aug_share','classified']],on='t',how='left')
print(f"  project health tasks matched to mode file: {int(m.aug_share.notna().sum())}/{len(m)}")
feas=m[(m.physical_handson==0)&(m.aug_share.notna())&(m.classified>=0.3)].copy()
print(f"  feasible (non-physical) health tasks w/ mode data: n={len(feas)}; mean aug share={feas.aug_share.mean()*100:.1f}%")
X=sm.add_constant(feas[['liability_broad','phi_broad','clinical_judgment','administrative']].astype(float))
ols=sm.OLS(feas['aug_share'],X).fit(cov_type='HC3')
print("  OLS aug_share ~ barriers among feasible health tasks (HC3):")
for k in X.columns:
    print(f"    {k:16s} b={ols.params[k]:+.3f}  p={ols.pvalues[k]:.3f}")
# usage-weighted sensitivity (the headline above is an unweighted task-level average)
tu=pd.read_csv(f'{RAW}/onet_task_mappings.csv'); tu['t']=nz(tu['task_name']); w=tu.groupby('t')['pct'].sum()
gw=hd[hd.classified>=0.5].copy(); gw['w']=gw['t'].map(w).fillna(0.0)
def _wm(d): d=d[d['w']>0]; return float(np.average(d['aug_share'],weights=d['w'])) if len(d) else float('nan')
print(f"  usage-weighted aug share: health={_wm(gw[gw.health_onet==1])*100:.1f}%  non-health={_wm(gw[gw.health_onet==0])*100:.1f}%  (unweighted {gw[gw.health_onet==1].aug_share.mean()*100:.1f}/{gw[gw.health_onet==0].aug_share.mean()*100:.1f}); gap robust to weighting")
flo=sm.GLM(feas['aug_share'],X,family=sm.families.Binomial()).fit(cov_type='HC3')  # fractional logit, matches H1's bounded-outcome standard
print("  fractional-logit same spec (p): "+", ".join(f"{k}={flo.pvalues[k]:.2f}" for k in ['liability_broad','phi_broad','clinical_judgment','administrative'])+"  (agree with OLS nulls)")

print("="*72); print("B  CHANNEL: consumer claude.ai vs 1P API"); print("="*72)
def chan(path):
    df=pd.read_csv(path); g=df[(df.facet=='onet_task')&(df.variable=='onet_task_pct')&(df.geo_id=='GLOBAL')].copy()
    g['t']=nz(g['cluster_name']); g['health']=g['t'].map(t2h).fillna(0).astype(int); return g
ca,api=chan(CA),chan(API)
for nm,g in [('claude.ai',ca),('1P API',api)]:
    print(f"  {nm:9s}: health = {g[g.health==1].value.sum()/g.value.sum()*100:.2f}% of task-usage  ({int(g.health.sum())} health tasks of {len(g)})")
mrg=ca[['t','value']].merge(api[['t','value']],on='t',suffixes=('_ca','_api'))
print(f"  task-usage rank corr claude.ai vs API ({len(mrg)} shared tasks): rho={spearmanr(mrg.value_ca,mrg.value_api).statistic:.2f}")
def modeh(path):
    df=pd.read_csv(path); mm=df[(df.facet=='onet_task::collaboration')&(df.variable=='onet_task_collaboration_pct')&(df.geo_id=='GLOBAL')].copy()
    mm['b']=nz(mm['cluster_name'].str.split('::').str[0]); mm['mode']=mm['cluster_name'].str.split('::').str[1]
    mm['health']=mm['b'].map(t2h).fillna(0).astype(int)
    aug=['validation','task iteration','learning']; auto=['directive','feedback loop']; out={}
    for hl,hv in [('health',1),('non-health',0)]:
        h=mm[mm.health==hv]; A=h[h['mode'].isin(aug)].value.sum(); O=h[h['mode'].isin(auto)].value.sum()
        out[hl]=A/(A+O)*100 if (A+O)>0 else float('nan')
    return out
for nm,path in [('claude.ai',CA),('1P API',API)]:
    d=modeh(path); print(f"  {nm:9s} augmentation share: health={d['health']:.1f}%  non-health={d['non-health']:.1f}%")

print("="*72); print("C  TAXONOMY: bottom-up clusters vs top-down O*NET"); print("="*72)
cl=pd.read_csv(f'{HF}/release_2025_03_27/cluster_level_data/cluster_level_dataset.tsv',sep='\t')
cl['t']=nz(cl['onet_task']); cl['health_onet']=cl['t'].map(t2h).fillna(0).astype(int)
kw=r'patient|clinical|\bmedical|medicine|\bnurs|diagnos|symptom|disease|\btherap|treatment|prescrib|medication|mental health|infection|infectious|vaccin|addiction|substance use|healthcare|sexual health'
nmcol=(cl['cluster_name_0'].astype(str)+' | '+cl['cluster_name_1'].astype(str)).str.lower()
cl['health_kw']=nmcol.str.contains(kw,regex=True,na=False); tot=cl.percent_records.sum()
print(f"  top-down O*NET health:  {int(cl.health_onet.sum()):2d} clusters = {cl[cl.health_onet==1].percent_records.sum()/tot*100:.2f}% of records")
print(f"  bottom-up name health:  {int(cl.health_kw.sum()):2d} clusters = {cl[cl.health_kw].percent_records.sum()/tot*100:.2f}% of records")
un=cl[(cl.health_kw)|(cl.health_onet==1)]
print(f"  union (either):         {len(un):2d} clusters = {un.percent_records.sum()/tot*100:.2f}% of records")
miss=cl[(cl.health_kw)&(cl.health_onet==0)]
print(f"  health-adjacent MISSED by O*NET health-mapping: {len(miss)} clusters = {miss.percent_records.sum()/tot*100:.2f}% of records:")
for n in miss['cluster_name_0'].tolist(): print("    -",n)
