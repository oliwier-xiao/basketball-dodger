import sys, glob, os
import pandas as pd, numpy as np
rel = sys.argv[1]
E_='ev/'
dfs=[pd.read_csv(f'ev/base_{rel}.csv')]; cs=[pd.read_csv(f'ev/base_{rel}_crown.csv')]
for f in sorted(glob.glob(f'ev/ppo_{rel}_V*.csv')):
    if f.endswith('_crown.csv'): continue
    dfs.append(pd.read_csv(f)); cs.append(pd.read_csv(f.replace('.csv','_crown.csv')))
d=pd.concat(dfs); c=pd.concat(cs)
d['ppo']=d.agent.str.startswith('V'); d['grp']=d.agent.where(~d.ppo, d.agent.str.replace(r'_s\d','',regex=True))
d['out_total']=d.outs
agents=list(dict.fromkeys(d.grp))
rows=[]
for a in agents:
    x=d[d.grp==a]
    rows.append(dict(agent=a,n=len(x),ret=x.ret.mean(),pts=x.score.mean(),surv_med=x.seconds.median(),surv_mean=x.seconds.mean(),
      hearts=x.hearts_lost.mean(),makes=x.makes.mean(),swish=x.swishes.mean(),rim=x.rim_outs.mean(),crowns=x.crowns.mean(),
      out_wave=x.outs_wave.mean(),out_king=x.outs_king.mean(),streak=x.max_streak.mean(),trunc=x.trunc.mean()))
T=pd.DataFrame(rows).round(2)
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
print(T.to_string(index=False))
T.to_csv(f'ev/table_{rel}.csv',index=False)
# korona
c['grp']=c.agent.where(~c.agent.str.startswith('V'), c.agent.str.replace(r'_s\d','',regex=True))
c['nb']=c.n.clip(upper=5)
print('\nP(idzie po koronę | n mooków)  [N]')
tab={}
for a in agents:
    x=c[c.grp==a]
    tab[a]={int(k):f"{g.go.mean():.2f} [{len(g)}]" for k,g in x.groupby('nb')}
    tab[a]['all']=f"{x.go.mean():.2f} [{len(x)}]"; tab[a]['caught']=f"{x.caught.mean():.2f}"
print(pd.DataFrame(tab).T.reindex(columns=[1,2,3,4,5,'all','caught']).fillna('-').to_string())
# sparowane
print('\nSparowane (PPO uśr. po ziarnach treningu − baseline), po 30 ziarnach ewaluacji: średnia ± SE')
pv=d.pivot_table(index=['grp','seed'],values=['ret','seconds','score'],aggfunc='mean')
for a in [g for g in agents if g.startswith('V')]:
    for b in ('heur_crown3','plan','heuristic'):
        if b not in agents: continue
        out=[]
        for m in ('ret','seconds','score'):
            diff=(pv.loc[a][m]-pv.loc[b][m]); out.append(f"{m} {diff.mean():+.2f}±{diff.std(ddof=1)/np.sqrt(len(diff)):.2f}")
        print(f"{a} vs {b}: "+', '.join(out))
