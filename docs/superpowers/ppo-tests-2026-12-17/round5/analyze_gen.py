"""usage: analyze_gen.py PREFIX=csv [PREFIX=csv ...]   (obok csv musi byc *_crown.csv)
Agent -> grupa 'PREFIX:agent' (przyrostek _sN zdjety, czyli ziarna treningu sa laczone). PPO = agent z przyrostkiem _sN.
Sparowanie wzgledem heur_crown3 i plan z tym samym PREFIX-em baseline (PREFIXb) jesli podano jako 'PREFIX' w pliku bazowym."""
import sys, re
import pandas as pd, numpy as np
D=[];C=[]
for a in sys.argv[1:]:
    p,f=a.split('=')
    d=pd.read_csv(f); c=pd.read_csv(f.replace('.csv','_crown.csv'))
    for x in (d,c):
        x['ppo']=x.agent.str.contains(r'_s\d$')
        x['grp']=p+':'+x.agent.str.replace(r'_s\d$','',regex=True)
    D.append(d);C.append(c)
d=pd.concat(D);c=pd.concat(C)
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
rows=[]
for g,x in d.groupby('grp',sort=False):
    rows.append(dict(grp=g,n=len(x),ret=x.ret.mean(),pts=x.score.mean(),surv_med=x.seconds.median(),surv_mean=x.seconds.mean(),hearts=x.hearts_lost.mean(),
      makes=x.makes.mean(),swish=x.swishes.mean(),rim=x.rim_outs.mean(),crowns=x.crowns.mean(),out_wave=x.outs_wave.mean(),out_king=x.outs_king.mean(),streak=x.max_streak.mean(),trunc=x.trunc.mean()))
T=pd.DataFrame(rows).round(2); print(T.to_string(index=False))
c["nb"]=c.n.clip(upper=10)
tab={}
for g,x in c.groupby('grp',sort=False):
    tab[g]={int(k):f"{y.go.mean():.2f}[{len(y)}]" for k,y in x.groupby('nb')}; tab[g]['all']=f"{x.go.mean():.2f}"; tab[g]['caught']=f"{x.caught.mean():.2f}"
print('\nP(idzie po koronie|n)'); print(pd.DataFrame(tab).T.reindex(columns=[1,2,3,4,5,6,7,8,9,10,'all','caught']).fillna('-').to_string())
pv=d.pivot_table(index=['grp','seed'],values=['ret','seconds','score'],aggfunc='mean')
print('\nSparowane: PPO(uśr. ziaren treningu) - baseline; po ziarnach ewaluacji; sr±SE')
grps=list(dict.fromkeys(d.grp))
for g in grps:
    if not d[d.grp==g].ppo.iloc[0]: continue
    for pr in dict.fromkeys(x.split(':')[0] for x in grps):
        for b in ('heur_crown3','plan','bcrl_T20'):
            bg=f'{pr}:{b}'
            if bg not in grps: continue
            out=[]
            for m in ('ret','seconds','score'):
                df=pv.loc[g][m]-pv.loc[bg][m]; out.append(f"{m} {df.mean():+.2f}±{df.std(ddof=1)/np.sqrt(len(df)):.2f}")
            print(f"{g} vs {bg}: "+', '.join(out))
