import sys,os; os.environ.update(HD_P='P1',HD_M='M2',HD_W=sys.argv[1]); sys.path.insert(0,'/tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo_D')
import numpy as np
from rl.env import BasketballDodgerEnv
from rl.evaluate import BaselinePolicy
env=BasketballDodgerEnv('v0_5',2); lo=9;hi=-9; ws=[]
for n in ('heur_crown3','heuristic'):
    p=BaselinePolicy('v0_5',n)
    for s in range(5000,5006):
        o,_=env.reset(seed=s);p.start(s)
        while True:
            lo=min(lo,o.min());hi=max(hi,o.max()); ws.append(o[-2]) 
            o,r,t,tr,i=env.step(p.act(env,o))
            if t or tr:break
print(sys.argv[1],'obs min/max (przed clipem moze byc >1 wartosci clipowane):',lo,hi,'wave_chasers max',max(ws), 'size',len(o))
