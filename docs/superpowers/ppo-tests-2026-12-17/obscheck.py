import sys; sys.path.insert(0,'.')
import numpy as np
from rl.env import BasketballDodgerEnv
from rl.evaluate import BaselinePolicy, run_episode
for rel in ('v0_4','v0_5'):
  env=BasketballDodgerEnv(rel,2); mn=np.full(env.observation_space.shape,9.);mx=-mn
  for name in ('heuristic','plan','heur_crown3','bait'):
    try: p=BaselinePolicy(rel,name)
    except Exception as e: print(rel,name,e); continue
    for s in range(5000,5006):
      obs,_=env.reset(seed=s); p.start(s)
      while True:
        mn=np.minimum(mn,obs);mx=np.maximum(mx,obs)
        obs,r,t,tr,i=env.step(p.act(env,obs))
        if t or tr: break
      # random too
  for s in range(3):
    obs,_=env.reset(seed=s)
    for _ in range(600):
      obs,r,t,tr,i=env.step(env.action_space.sample()); mn=np.minimum(mn,obs);mx=np.maximum(mx,obs)
      if t or tr:break
  bad=[(env.obs_names[k],mn[k],mx[k]) for k in range(len(mn)) if mn[k]<-1 or mx[k]>1]
  print(rel,'size',len(mn),'out of range:',bad)
