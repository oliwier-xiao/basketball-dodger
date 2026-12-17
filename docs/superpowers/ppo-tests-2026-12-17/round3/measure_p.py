import sys, os, csv, statistics
sys.path.insert(0, os.environ['REPO'])
from rl.env import BasketballDodgerEnv
from rl.evaluate import BaselinePolicy
tag = os.environ['TAG']
env = BasketballDodgerEnv('v0_5', 2)
rows = []; hoops = []
for name in ('heuristic', 'plan', 'heur_crown3'):
    p = BaselinePolicy('v0_5', name)
    for s in range(5000, 5030):
        obs, _ = env.reset(seed=s); p.start(s); g = env.game
        while True:
            obs, r, te, tr, _ = env.step(p.act(env, obs))
            if g.steps % 150 == 0: rows.append((name, s, g.steps // 15, len(g.chasers)))   # co 10 s
            for e in g.events:
                if e[0] in ('make', 'expired'): hoops.append((name, s, e[0], len(g.chasers), g.ticks / 60))
            if te or tr: break
        rows.append((name, s, int(g.ticks / 60) + 1000, len(g.chasers)))  # n przy smierci (t=1000+...)
with open(f'evC/measure_{tag}.txt', 'w') as f:
    for name in ('heuristic', 'plan', 'heur_crown3'):
        f.write(f"{tag} {name}: mooki (srednia, tylko zywe epizody) w czasie [s]: ")
        for t in range(10, 121, 10):
            v = [n for (a, s, tt, n) in rows if a == name and tt == t]
            f.write(f"{t}s:{statistics.mean(v):.1f}(N={len(v)}) " if v else f"{t}s:- ")
        h = [x for x in hoops if x[0] == name]
        for lo, hi, lab in ((0, 5, 'n<=5'), (6, 99, 'n>=6')):
            L = [x for x in h if lo <= x[3] <= hi]
            ex = sum(1 for x in L if x[2] == 'expired')
            f.write(f"| obreczy {lab}: {len(L)}, wygaslo {ex/max(1,len(L)):.2f} ")
        f.write("\n")
