import sys, os, statistics
sys.path.insert(0, os.environ['REPO'])
from rl.env import BasketballDodgerEnv
from rl.evaluate import BaselinePolicy, run_episode
env = BasketballDodgerEnv('v0_5', 2)
out = []
for name in ('heuristic', 'plan', 'heur_crown3'):
    p = BaselinePolicy('v0_5', name); secs = []; n60 = []; ret = []
    for s in range(5000, 5020):
        obs, _ = env.reset(seed=s); p.start(s); g = env.game; tot = 0
        while True:
            obs, r, te, tr, i = env.step(p.act(env, obs)); tot += r
            if g.steps == 60 * 15: n60.append(len(g.chasers))
            if te or tr: break
        secs.append(g.ticks / 60); ret.append(tot)
    out.append(f"{name}: med {statistics.median(secs):.0f}s mean {statistics.mean(secs):.0f} ret {statistics.mean(ret):.1f} n@60 {statistics.mean(n60) if n60 else 0:.1f}")
print(os.environ.get('HD_M'), os.environ.get('HD_P_GROW'), os.environ.get('HD_P_RAMP'), ' | '.join(out), flush=True)
