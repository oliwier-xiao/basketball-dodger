import os,sys; os.environ.update(HD_P='P1',HD_M='M2',HD_W='T20'); sys.path.insert(0,'/tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo_E')
from rl.env import BasketballDodgerEnv
import numpy as np, time
e=BasketballDodgerEnv('v0_5',2,crowd_p=1.0)
t=time.time()
for s in range(5):
    o,_=e.reset(seed=s); g=e.game
    print(s,'t0',round(e.crowd_t0,1),'ticks',g.ticks/60,'n',len(g.chasers),'hearts',g.hearts,'obs min/max',o.min(),o.max())
print('czas',time.time()-t)
e2=BasketballDodgerEnv('v0_5',2); o,_=e2.reset(seed=1,options={'crowd_t0':70}); print('eval t0=70 ticks',e2.game.ticks/60,len(e2.game.chasers))
e3=BasketballDodgerEnv('v0_5',2); e3.reset(seed=1); print('zwykly start ticks',e3.game.ticks)
