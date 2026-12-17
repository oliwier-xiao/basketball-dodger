"""Ewaluacja PPO i agentów bazowych na nowej grze + śledzenie zachowania wobec korony.
usage: python eval_all.py REL OUT.csv [model.zip=label ...] [--base a,b,c]"""
import sys, csv, math, os
sys.path.insert(0, os.environ.get('REPO', '/tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo'))
from rl.env import BasketballDodgerEnv
from rl.evaluate import BaselinePolicy, ModelPolicy, load_model

def run(env, pol, seed):
    T0 = float(os.environ.get('CROWD_T0', '0'))
    obs, _ = env.reset(seed=seed, options=({'crowd_t0': T0} if T0 else None)); pol.start(seed)
    g = env.game; total = 0.0
    cur = None; crowns = []   # dict(n,d0,dmin,t,caught,go)
    while True:
        prev_c = g.stats['crowns']
        obs, r, term, trunc, info = env.step(pol.act(env, obs))
        total += r
        # nowa korona?
        if any(e[0] == 'crown' for e in g.events):
            cur = dict(n=len(g.chasers), d0=math.hypot(g.crown.x-g.px, g.crown.y-g.py) if g.crown else 0,
                       dmin=1e9, t=0, caught=0, go=0, hearts=g.hearts)
            crowns.append(cur)
        if cur is not None:
            if g.stats['crowns'] > prev_c:
                cur['caught'] = 1; cur['go'] = 1; cur = None
            else:
                cur['t'] += 1
                if g.crown is not None:
                    d = math.hypot(g.crown.x-g.px, g.crown.y-g.py)
                    cur['dmin'] = min(cur['dmin'], d)
                    if cur['t'] <= 45 and cur['d0'] - d >= 100: cur['go'] = 1
                else: cur = None
        if term or trunc:
            st = dict(info['stats'])
            if T0:   # metryki liczone od chwili przekazania sterowania
                for k, v in env.start_stats.items():
                    if k != 'max_streak': st[k] = st[k] - v
            return dict(ret=total, seconds=(g.ticks - env.start_ticks)/60, score=g.score - env.start_score, trunc=int(trunc), **st), crowns

def main():
    rel = sys.argv[1]; out = sys.argv[2]; args = sys.argv[3:]
    pols = []
    base = []
    for a in args:
        if a.startswith('--base='): base = a[7:].split(',')
        else:
            path, label = a.split('=')
            pols.append(ModelPolicy(load_model(path, "ppo"), label, True, stack=int(os.environ.get("STACK","1"))))
    pols += [BaselinePolicy(rel, b) for b in base]
    env = BasketballDodgerEnv(rel, 2)
    rows, crows = [], []
    for p in pols:
        for s in range(5000, 5030):
            e, cr = run(env, p, s)
            rows.append(dict(agent=p.name, seed=s, **e))
            for c in cr: crows.append(dict(agent=p.name, seed=s, **c))
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(out.replace('.csv', '_crown.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(crows[0])); w.writeheader(); w.writerows(crows)
main()
