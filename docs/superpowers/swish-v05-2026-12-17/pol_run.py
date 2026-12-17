import sys, json, copy, random, math
sys.path.insert(0, "/tmp/claude-1000/s/245051813575/scratchpad/swish05"); sys.path.insert(0, "/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/basketball-dodger")
from multiprocessing import Pool
from analysis.common import modules, ret_of, dist
import policy, os, variants
VAR = os.environ.get('VARIANT', 'base')
H = 120   # krok forka: 8 s
def mk(mod, mode, seed):
    return policy.PreviewPol(mod, seed, mode) if mode in ("swish", "tap") else mod.baselines.AGENTS[mode](seed)
def epi(a):
    mode, diff, seed = a
    mod = modules("v0_5"); variants.apply(mod, VAR); g = mod.game.Game(diff, seed); ag = mk(mod, mode, seed)
    while True:
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
    s = g.stats
    return dict(mode=mode, diff=diff, seed=seed, ret=ret_of(g), sec=g.ticks / 60, died=te, sw=s['swishes'], mk=s['makes'], hl=s['hearts_lost'], parts=dict(g.reward_parts))
def gapfork(a):
    diff, seed = a
    mod = modules("v0_5"); variants.apply(mod, VAR); C = mod.config; g = mod.game.Game(diff, seed); ag = mod.baselines.AGENTS["plan"](seed)
    out = []; nxt = 8.0
    while True:
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        if g.ticks / 60 >= nxt and g.hoop is None and g.gap_left > 0.7 and g.ball is None and g.hearts > 0 and not g.charging and g.king <= 0:
            nxt += 5.0
            nh = g.next_hoop
            row = dict(ntot=len(g.chasers), n110_nh=sum(1 for e in g.chasers if dist(e.x, e.y, nh[0], nh[1]) < 110),
                       n150_nh=sum(1 for e in g.chasers if dist(e.x, e.y, nh[0], nh[1]) < 150),
                       n110_p=sum(1 for e in g.chasers if dist(e.x, e.y, g.px, g.py) < 110), dp_nh=dist(g.px, g.py, nh[0], nh[1]),
                       orb_nh=min(dist(o.x, o.y, nh[0], nh[1]) for o in g.orbiters), t=g.ticks / 60)
            for mode in ("swish", "tap", "plan"):
                f = copy.deepcopy(g); pol = mk(mod, mode, seed); r0 = ret_of(f); s0 = dict(f.stats)
                for _ in range(H):
                    _, _, te2, tr2, _ = f.step(pol.act(f))
                    if te2 or tr2: break
                row[mode] = dict(ret=ret_of(f) - r0, sw=f.stats['swishes'] - s0['swishes'], mk=f.stats['makes'] - s0['makes'], hl=f.stats['hearts_lost'] - s0['hearts_lost'])
            out.append(row)
    return out
if __name__ == "__main__":
    which = sys.argv[1]
    with Pool(12) as p:
        if which == "epi":
            jobs = [(m, d, 7000 + s) for d in (1, 2, 3) for m in ("plan", "swish", "tap") for s in range(100)]
            res = p.map(epi, jobs, chunksize=2)
        else:
            res = [r for rs in p.map(gapfork, [(2, 7000 + s) for s in range(400)], chunksize=2) for r in rs]
    json.dump(res, open(f"/tmp/claude-1000/s/245051813575/scratchpad/swish05/pol_{which}_{VAR}.json", "w")); print(which, len(res))
