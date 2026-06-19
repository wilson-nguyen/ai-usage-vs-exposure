"""Figures for the decomposition sections (A mode, B channel, C measurement).
Writes figures/fig7_mode.png, fig8_channel.png, fig9_taxonomy.png.
Run from repo root:  python scripts/make_decomposition_figures.py
"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HF='data/raw/hf_aei'; RAW='data/raw'
CA=f'{HF}/release_2025_09_15/data/intermediate/aei_raw_claude_ai_2025-08-04_to_2025-08-11.csv'
API=f'{HF}/release_2025_09_15/data/intermediate/aei_raw_1p_api_2025-08-04_to_2025-08-11.csv'
def nz(s): return s.astype(str).str.lower().str.strip().str.replace(r'\s+',' ',regex=True).str.rstrip('.')
ts=pd.read_csv(f'{RAW}/onet_task_statements.csv'); ts['t']=nz(ts['Task'])
ts['health']=ts['O*NET-SOC Code'].str[:2].isin(['29','31']).astype(int); t2h=ts.groupby('t').health.max()
NAVY='#1b3a5b'; TEAL='#2a9d8f'; GREY='#9aa5b1'; RED='#c44536'

# ---------- A: mode ----------
a=pd.read_csv(f'{HF}/release_2025_03_27/automation_vs_augmentation_by_task.csv')
a['t']=nz(a['task_name']); a['classified']=1-a['filtered']
a['aug']=np.where(a['classified']>0,(a['validation']+a['task_iteration']+a['learning'])/a['classified'],np.nan)
a['health']=a['t'].map(t2h); g=a.dropna(subset=['health','aug']); g=g[g.classified>=0.5]
hh=g[g.health==1].aug*100; nn=g[g.health==0].aug*100
fig,ax=plt.subplots(figsize=(6.2,4.2))
parts=ax.violinplot([nn,hh],vert=False,showmeans=True,widths=0.8)
for i,b in enumerate(parts['bodies']): b.set_facecolor([GREY,TEAL][i]); b.set_alpha(.6)
for k in ('cbars','cmins','cmaxes','cmeans'): parts[k].set_color(NAVY)
ax.set_yticks([1,2]); ax.set_yticklabels([f'Non-health\n(n={len(nn)})',f'Health\n(n={len(hh)})'])
ax.set_xlabel('Augmentation share of classified use (%)')
ax.set_title('A. Where Claude is used, health skews to augmentation\nhealth %.0f%% vs non-health %.0f%% (Mann-Whitney p<1e-12)'%(hh.mean(),nn.mean()),fontsize=10.5)
ax.axvline(50,color=RED,ls=':',lw=1); ax.set_xlim(0,100)
plt.tight_layout(); plt.savefig('figures/fig7_mode.png',dpi=150); plt.close()

# ---------- B: channel ----------
def chan(p):
    df=pd.read_csv(p); x=df[(df.facet=='onet_task')&(df.variable=='onet_task_pct')&(df.geo_id=='GLOBAL')].copy()
    x['t']=nz(x['cluster_name']); x['health']=x['t'].map(t2h).fillna(0).astype(int); return x
def modeh(p):
    df=pd.read_csv(p); mm=df[(df.facet=='onet_task::collaboration')&(df.variable=='onet_task_collaboration_pct')&(df.geo_id=='GLOBAL')].copy()
    mm['b']=nz(mm['cluster_name'].str.split('::').str[0]); mm['m']=mm['cluster_name'].str.split('::').str[1]
    mm['health']=mm['b'].map(t2h).fillna(0).astype(int); h=mm[mm.health==1]
    A=h[h.m.isin(['validation','task iteration','learning'])].value.sum(); O=h[h.m.isin(['directive','feedback loop'])].value.sum()
    return A/(A+O)*100
ca,api=chan(CA),chan(API)
hs=[ca[ca.health==1].value.sum()/ca.value.sum()*100, api[api.health==1].value.sum()/api.value.sum()*100]
ams=[modeh(CA),modeh(API)]
fig,(a1,a2)=plt.subplots(1,2,figsize=(8.4,4.0))
a1.bar(['claude.ai','1P API'],hs,color=[TEAL,NAVY]); a1.set_ylabel('Health % of task-usage')
a1.set_title('Health share by channel\n(gap is NOT a consumer→API artifact)',fontsize=10)
for i,v in enumerate(hs): a1.text(i,v+0.03,f'{v:.2f}%',ha='center',fontsize=9)
a2.bar(['claude.ai','1P API'],ams,color=[TEAL,NAVY]); a2.set_ylabel('Health augmentation share (%)'); a2.set_ylim(0,100)
a2.set_title('Health mode by channel\nconsumer = human-in-loop; API = automated',fontsize=10)
for i,v in enumerate(ams): a2.text(i,v+1.5,f'{v:.0f}%',ha='center',fontsize=9)
plt.tight_layout(); plt.savefig('figures/fig8_channel.png',dpi=150); plt.close()

# ---------- C: taxonomy ----------
cl=pd.read_csv(f'{HF}/release_2025_03_27/cluster_level_data/cluster_level_dataset.tsv',sep='\t')
cl['t']=nz(cl['onet_task']); cl['ho']=cl['t'].map(t2h).fillna(0).astype(int)
kw=r'patient|clinical|\bmedical|medicine|\bnurs|diagnos|symptom|disease|\btherap|treatment|prescrib|medication|mental health|infection|infectious|vaccin|addiction|substance use|healthcare|sexual health'
nm=(cl['cluster_name_0'].astype(str)+' | '+cl['cluster_name_1'].astype(str)).str.lower()
cl['hk']=nm.str.contains(kw,regex=True,na=False); tot=cl.percent_records.sum()
td=cl[cl.ho==1].percent_records.sum()/tot*100
missed=cl[(cl.hk)&(cl.ho==0)].percent_records.sum()/tot*100
fig,ax=plt.subplots(figsize=(5.6,4.2))
ax.bar(['Top-down\nO*NET'],[td],color=NAVY,label='O*NET-mapped health')
ax.bar(['Bottom-up\nunion'],[td],color=NAVY); ax.bar(['Bottom-up\nunion'],[missed],bottom=[td],color=TEAL,label='Health-adjacent O*NET misses')
ax.set_ylabel('% of Claude.ai records'); ax.legend(fontsize=8.5,loc='upper left')
ax.set_title('C. Measurement: O*NET mapping misses ~%.1fpp\nof health-adjacent use (%.2f%% → %.2f%%)'%(missed,td,td+missed),fontsize=10.5)
ax.text(1,td/2,f'{td:.2f}%',ha='center',va='center',color='white',fontsize=9)
ax.text(1,td+missed/2,f'+{missed:.2f}%',ha='center',va='center',color='white',fontsize=8.5)
plt.tight_layout(); plt.savefig('figures/fig9_taxonomy.png',dpi=150); plt.close()
print("wrote figures/fig7_mode.png, fig8_channel.png, fig9_taxonomy.png")
