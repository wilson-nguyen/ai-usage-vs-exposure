import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd, os, warnings
import statsmodels.api as sm
from matplotlib.lines import Line2D
warnings.filterwarnings('ignore')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'figure.dpi':140,'savefig.bbox':'tight'})
os.makedirs('figures', exist_ok=True)
HEALTH='#C44E52'; OTHER='#C2C8D0'; BLUE='#4C72B0'

# ===== load data + FIT the models the figures display (nothing below is hard-coded) =====
d    = pd.read_parquet('data/processed/analytic_table.parquet')
_llm = pd.read_csv('data/processed/health_tasks_llm_labeled.csv').rename(columns={'O*NET-SOC Code':'soc'})
_llm['used'] = _llm['used'].astype(int)
_regex = pd.read_csv('data/processed/health_tasks_labeled.csv')
_exp   = pd.read_csv('data/processed/expert_labels_74.csv')

def _logit_or(data, cols, by='soc'):
    X = sm.add_constant(data[cols].astype(float))
    m = sm.Logit(data['used'], X).fit(cov_type='cluster', cov_kwds={'groups': data[by]}, disp=0)
    ci = np.exp(m.conf_int())
    return {c: (np.exp(m.params[c]), ci.loc[c,0], ci.loc[c,1], m.pvalues[c]) for c in cols}

def _kappa(a, b):
    a = a.astype(int); b = b.astype(int); po = (a==b).mean()
    pe = a.mean()*b.mean() + (1-a.mean())*(1-b.mean())
    return (po-pe)/(1-pe) if (1-pe)!=0 else 1.0

_FIVE = ['phi_broad','physical_handson','liability_broad','clinical_judgment','administrative']
_prim = _logit_or(_llm, _FIVE)                                                   # fig 2 (primary H2)
_phib = _logit_or(_llm, _FIVE)['phi_broad']                                      # fig 4 (PHI broad)
_phin = _logit_or(_llm, ['phi_narrow','physical_handson','liability_broad','clinical_judgment','administrative'])['phi_narrow']  # fig 4 (PHI narrow)
# per-barrier Cohen's kappa vs the expert, regex baseline vs LLM (fig 3)
_BAR = ['phi_sensitive','physical_handson','liability_regulatory','clinical_judgment','administrative']
_MAP = {'phi_sensitive':'phi_broad','physical_handson':'physical_handson','liability_regulatory':'liability_broad','clinical_judgment':'clinical_judgment','administrative':'administrative'}
_ex  = _exp.rename(columns={c:'ex_'+c for c in _BAR})
_rxv = _regex[['task_id']+_BAR].rename(columns={c:'rx_'+c for c in _BAR})
_mk  = _ex.merge(_rxv, on='task_id').merge(_llm[['task_id']+list(_MAP.values())], on='task_id')
reg_k = [_kappa(_mk['ex_'+w], _mk['rx_'+w]) for w in _BAR]
llm_k = [_kappa(_mk['ex_'+w], _mk[_MAP[w]]) for w in _BAR]

# ---------- FIG 1: H1 predicted vs revealed ----------
non=d[~d.is_health]; hea=d[d.is_health]
fig,ax=plt.subplots(figsize=(7,5))
ax.scatter(non.aioe_lm,non.revealed,s=14,c=OTHER,alpha=.7,edgecolor='none',label=f'Other occupations (n={len(non)})')
ax.scatter(hea.aioe_lm,hea.revealed,s=30,c=HEALTH,alpha=.85,edgecolor='white',linewidth=.4,label=f'Health occupations (n={len(hea)})')
xs=np.linspace(d.aioe_lm.min(),d.aioe_lm.max(),50)
for grp,col in [(non,'#6B7280'),(hea,HEALTH)]:
    b=np.polyfit(grp.aioe_lm,grp.revealed,1); ax.plot(xs,np.polyval(b,xs),color=col,lw=2.2)
ax.set_xlabel('Predicted AI exposure  (Language-Modeling AIOE)')
ax.set_ylabel('Revealed Claude usage  (AEI observed exposure)')
ax.set_title('H1 (suggestive) - health usage sits below non-health at similar predicted exposure',weight='bold',fontsize=10)
ax.legend(frameon=False,loc='upper left',fontsize=9)
ax.annotate('Health line sits below the others\nat the same predicted exposure',
            xy=(0.7,np.polyval(np.polyfit(hea.aioe_lm,hea.revealed,1),0.7)),
            xytext=(-0.2,d.revealed.max()*.8),fontsize=8.5,color=HEALTH,
            arrowprops=dict(arrowstyle='->',color=HEALTH,lw=1.2))
plt.savefig('figures/fig1_h1_predicted_vs_revealed.png'); plt.close()

# ---------- FIG 2: H2 forest plot (primary spec; values from the fitted model) ----------
bars=[('Physical / hands-on',)+_prim['physical_handson'][:3],
      ('Administrative',)+_prim['administrative'][:3],
      ('Liability / regulatory',)+_prim['liability_broad'][:3],
      ('Clinical judgment',)+_prim['clinical_judgment'][:3],
      ('PHI-sensitive (broad)',)+_prim['phi_broad'][:3]]
fig,ax=plt.subplots(figsize=(7,4.2))
for i,(lab,o,lo,hi) in enumerate(bars):
    sig=(lo>1) or (hi<1)
    col=HEALTH if (o<1 and sig) else (BLUE if sig else '#9AA1AB')
    ax.plot([lo,hi],[i,i],color=col,lw=2.4,solid_capstyle='round')
    ax.scatter([o],[i],color=col,s=55,zorder=3,edgecolor='white',linewidth=.6)
    ax.text(hi*1.05,i,f'{o:.2f}',va='center',fontsize=8.5,color=col)
ax.axvline(1,color='#777',ls='--',lw=1)
ax.set_xscale('log'); ax.set_xlim(0.12,2.7); ax.set_ylim(-0.7,4.6)
ax.set_xticks([0.2,0.5,1,2]); ax.set_xticklabels(['0.2','0.5','1','2']); ax.minorticks_off()
ax.set_yticks(range(len(bars))); ax.set_yticklabels([b[0] for b in bars])
ax.set_xlabel('Odds ratio for ANY Claude usage among health tasks  (log scale, 95% CI)')
ax.set_title('H2 - Only the physical barrier robustly lowers AI usage',weight='bold',fontsize=11.5)
plt.savefig('figures/fig2_h2_barrier_forest.png'); plt.close()

# ---------- FIG 3: methods comparison (kappa vs expert; computed) ----------
names=['PHI','Physical','Liability','Clinical','Admin']
x=np.arange(len(names)); w=0.38
fig,ax=plt.subplots(figsize=(7.5,4.6))
ax.bar(x-w/2,reg_k,w,color='#C2C8D0',label=f'Regex baseline  (mean kappa = {np.mean(reg_k):.2f})')
ax.bar(x+w/2,llm_k,w,color=BLUE,label=f'LLM classifier  (mean kappa = {np.mean(llm_k):.2f})')
ax.axhline(0.6,ls=':',color='#888',lw=1); ax.text(4.45,0.615,'"substantial"',fontsize=7.5,color='#888',ha='right')
for xi,v in zip(x-w/2,reg_k): ax.text(xi,v+.02,f'{v:.2f}',ha='center',fontsize=7.5,color='#777')
for xi,v in zip(x+w/2,llm_k): ax.text(xi,v+.02,f'{v:.2f}',ha='center',fontsize=7.5,color=BLUE,weight='bold')
ax.set_xticks(x); ax.set_xticklabels(names); ax.set_ylim(0,1.0)
ax.set_ylabel("Cohen's kappa vs. expert (clinician) coding")
ax.set_title('Methods - LLM labels reach substantial agreement with the clinician (regex baseline for reference)',weight='bold',fontsize=10.5)
ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(0.5,-0.12),ncol=2,fontsize=9)
plt.savefig('figures/fig3_methods_kappa.png'); plt.close()

# ---------- FIG 4: PHI definition sensitivity (computed) ----------
items=[('PHI broad\n(any patient data)', _phib[0],_phib[1],_phib[2], (_phib[1]>1 or _phib[2]<1)),
       ('PHI narrow\n(data handling only)', _phin[0],_phin[1],_phin[2], (_phin[1]>1 or _phin[2]<1))]
fig,ax=plt.subplots(figsize=(6.6,3.2))
for i,(lab,o,lo,hi,sig) in enumerate(items):
    col=BLUE if sig else '#9AA1AB'
    ax.plot([lo,hi],[i,i],color=col,lw=2.6,solid_capstyle='round')
    ax.scatter([o],[i],color=col,s=60,zorder=3,edgecolor='white',linewidth=.6)
    ax.text(hi*1.02,i,f'OR {o:.2f}'+('  (p<0.05)' if sig else '  (n.s.)'),va='center',fontsize=8.5,color=col)
ax.axvline(1,color='#777',ls='--',lw=1)
ax.set_xscale('log'); ax.set_xlim(0.7,2.7); ax.set_xticks([0.8,1,1.5,2]); ax.set_xticklabels(['0.8','1','1.5','2']); ax.minorticks_off()
ax.set_yticks([0,1]); ax.set_yticklabels([it[0] for it in items]); ax.set_ylim(-0.6,1.6)
ax.set_xlabel('Odds ratio for any Claude usage  (log scale)')
ax.set_title('Sensitivity - the PHI result depends on how PHI is defined',weight='bold',fontsize=11)
plt.savefig('figures/fig4_phi_sensitivity.png'); plt.close()

# ---------- FIG 5: capability ceiling vs adoption friction (the core result) ----------
_sub = _llm[_llm.physical_handson == 0]
_feas = _logit_or(_sub, ['phi_broad', 'liability_broad', 'clinical_judgment', 'administrative'])
_phys_u, _nonphys_u = _llm[_llm.physical_handson == 1].used.mean(), _sub.used.mean()
fig, (axL, axR) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={'width_ratios': [1, 1.6]})
axL.bar(['Physical /\nhands-on', 'Non-physical\n(AI-feasible)'], [_phys_u * 100, _nonphys_u * 100],
        color=[HEALTH, BLUE], width=0.62)
for i, v in enumerate([_phys_u * 100, _nonphys_u * 100]):
    axL.text(i, v + 0.6, f'{v:.0f}%', ha='center', fontsize=12, weight='bold')
axL.set_ylim(0, _nonphys_u * 100 * 1.25); axL.set_ylabel('Share of tasks with any Claude usage')
axL.set_title('A. Embodiment is the ceiling', weight='bold', fontsize=10.5)
_lab = {'phi_broad': 'PHI-sensitive (broad)', 'liability_broad': 'Liability / regulatory',
        'clinical_judgment': 'Clinical judgment', 'administrative': 'Administrative'}
_order = ['administrative', 'clinical_judgment', 'liability_broad', 'phi_broad']
for i, c in enumerate(_order):
    o, lo, hi, p = _feas[c]; sig = (lo > 1) or (hi < 1)
    col = BLUE if sig else '#9AA1AB'
    axR.plot([lo, hi], [i, i], color=col, lw=2.4, solid_capstyle='round')
    axR.scatter([o], [i], color=col, s=55, zorder=3, edgecolor='white', linewidth=.6)
    axR.text(hi * 1.05, i, f'{o:.2f}', va='center', fontsize=8.5, color=col)
axR.axvline(1, color='#777', ls='--', lw=1)
axR.set_xscale('log'); axR.set_xlim(0.3, 2.9); axR.set_xticks([0.5, 1, 2]); axR.set_xticklabels(['0.5', '1', '2']); axR.minorticks_off()
axR.set_yticks(range(len(_order))); axR.set_yticklabels([_lab[c] for c in _order]); axR.set_ylim(-0.7, 4.1)
axR.set_xlabel('Odds ratio for any usage among AI-feasible tasks  (log scale, 95% CI)')
axR.set_title('B. Among feasible tasks, no friction binds', weight='bold', fontsize=10.5)
axR.text(0.31, 3.75, 'PHI (↑) and admin (↓) are nominal only —\nneither survives a multiple-testing correction',
         fontsize=7.2, color='#777', va='top')
fig.suptitle('Embodiment, not regulation, bounds Claude usage in health', weight='bold', fontsize=12.5)
plt.tight_layout(rect=[0, 0, 1, 0.95]); plt.savefig('figures/fig5_capability_vs_friction.png'); plt.close()

# ---------- FIG 6: odds ratios overstate prevalence ratios (common outcome) ----------
def _or_and_pr(data, cols):
    X = sm.add_constant(data[cols].astype(float))
    lo = sm.Logit(data['used'], X).fit(cov_type='cluster', cov_kwds={'groups': data['soc']}, disp=0)
    po = sm.GLM(data['used'], X, family=sm.families.Poisson()).fit(cov_type='cluster', cov_kwds={'groups': data['soc']})
    oci, pci = np.exp(lo.conf_int()), np.exp(po.conf_int())
    return {c: dict(OR=np.exp(lo.params[c]), ORlo=oci.loc[c,0], ORhi=oci.loc[c,1],
                    PR=np.exp(po.params[c]), PRlo=pci.loc[c,0], PRhi=pci.loc[c,1]) for c in cols}
_allm = _or_and_pr(_llm, _FIVE)
_lab6 = {'physical_handson': 'Physical / hands-on', 'administrative': 'Administrative',
         'liability_broad': 'Liability / regulatory', 'clinical_judgment': 'Clinical judgment', 'phi_broad': 'PHI (broad)'}
_order6 = ['physical_handson', 'administrative', 'liability_broad', 'clinical_judgment', 'phi_broad']
fig, ax = plt.subplots(figsize=(7.6, 4.6))
for i, c in enumerate(_order6):
    r = _allm[c]
    ax.plot([r['ORlo'], r['ORhi']], [i + .16, i + .16], color=HEALTH, lw=2.1, solid_capstyle='round')
    ax.scatter([r['OR']], [i + .16], color=HEALTH, s=44, marker='o', zorder=3, edgecolor='white', linewidth=.5)
    ax.plot([r['PRlo'], r['PRhi']], [i - .16, i - .16], color=BLUE, lw=2.1, solid_capstyle='round')
    ax.scatter([r['PR']], [i - .16], color=BLUE, s=44, marker='s', zorder=3, edgecolor='white', linewidth=.5)
ax.axvline(1, color='#777', ls='--', lw=1)
ax.set_xscale('log'); ax.set_xlim(0.13, 2.9); ax.set_xticks([0.2, 0.5, 1, 2]); ax.set_xticklabels(['0.2', '0.5', '1', '2']); ax.minorticks_off()
ax.set_yticks(range(len(_order6))); ax.set_yticklabels([_lab6[c] for c in _order6]); ax.set_ylim(-0.7, len(_order6) - 0.15)
ax.set_xlabel('Effect on any Claude usage  (log scale, 95% CI)')
ax.set_title('Odds ratios overstate prevalence ratios when the outcome is common (usage ≈ 15%)', weight='bold', fontsize=10.5)
ax.legend(handles=[Line2D([0],[0],marker='o',color=HEALTH,lw=2,label='Odds ratio (logistic)'),
                   Line2D([0],[0],marker='s',color=BLUE,lw=2,label='Prevalence ratio (modified Poisson)')],
          frameon=False, loc='lower right', fontsize=8.5)
_pp = _allm['physical_handson']
ax.annotate(f"physical: OR {_pp['OR']:.2f} vs PR {_pp['PR']:.2f}", xy=(_pp['OR'], 0.16), xytext=(0.34, 0.95),
            fontsize=8, color='#555', arrowprops=dict(arrowstyle='->', color='#999', lw=1))
plt.savefig('figures/fig6_or_vs_pr.png'); plt.close()

print('wrote figures:', sorted(os.listdir('figures')))
