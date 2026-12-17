"""Pomiar na naturalnych epizodach: dynamika obrońcy, przygotowanie gracza do nowej obręczy, swishe przy świeżej obręczy."""
import sys, math, json
from multiprocessing import Pool
sys.path.insert(0, "/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/basketball-dodger")
from analysis.common import modules, dist, base_agent, ret_of
RING_NEAR = 72.0   # obrońca "w pierścieniu": < 72 px od obręczy (pierścień 58 + zapas)

def ep(args):
    release, agname, diff, seed, mk = args
    mod = modules(release); C = mod.config
    g = mod.game.Game(diff, seed)
    ag = mk(mod, seed) if mk else base_agent(mod, agname, seed)
    rows = []; cur = None; prev_h = None
    prev_stats = None
    while True:
        _, _, te, tr, _ = g.step(ag.act(g))
        h = g.hoop
        if h is not prev_h:
            if cur is not None:   # koniec poprzedniej obręczy
                s = g.stats
                for k in ("makes", "swishes", "threes", "expired", "blocked", "rim_outs", "shots", "hearts_lost", "charged"):
                    cur[k] = s[k] - cur["s0"][k]
                cur.pop("s0"); rows.append(cur); cur = None
            if h is not None:
                ths = list(g.chasers)
                ds = sorted(dist(e.x, e.y, g.px, g.py) for e in ths)
                od = [dist(o.x, o.y, h.x, h.y) for o in g.orbiters]
                dp = g.hoop_dist()
                cur = dict(rel=release, ag=agname, diff=diff, seed=seed, t0=g.ticks / 60, dp0=dp, orb0=min(od), orb0s=sorted(od),
                           n110_0=sum(1 for v in ds if v < 110), ntot=len(ths), combo0=getattr(g, "combo_left", 0) > 0, streak0=g.streak if hasattr(g, "streak") else 0,
                           t_ring=None, t_ring_all=None, t_zone=0.0 if 80 < dp <= 215 else None, zone0=bool(80 < dp <= 215), shot=None,
                           s0=dict(g.stats), fresh_gap=None)
        prev_h = h
        if cur is not None and h is not None:
            age = g.ticks / 60 - cur["t0"]
            od = [dist(o.x, o.y, h.x, h.y) for o in g.orbiters]
            if cur["t_ring"] is None and min(od) < RING_NEAR: cur["t_ring"] = age
            if cur["t_ring_all"] is None and max(od) < RING_NEAR: cur["t_ring_all"] = age
            d = g.hoop_dist()
            if cur["t_zone"] is None and 80 < d <= 215: cur["t_zone"] = age
            if cur["shot"] is None and g.stats["shots"] > cur["s0"]["shots"]:
                ths = list(g.chasers); ds = [dist(e.x, e.y, g.px, g.py) for e in ths]
                cur["shot"] = dict(age=age, d=d, n110=sum(1 for v in ds if v < 110), orb=min(od), charged=g.stats["charged"] > cur["s0"]["charged"])
        if te or tr:
            break
    return dict(rows=rows, ret=ret_of(g), sec=g.ticks / 60, died=te, swishes=g.stats["swishes"], makes=g.stats["makes"], threes=g.stats["threes"],
                hl=g.stats["hearts_lost"], parts=dict(g.reward_parts), release=release, ag=agname, diff=diff, seed=seed)

if __name__ == "__main__":
    N = int(sys.argv[1])
    jobs = []
    for diff in (1, 2, 3):
        for rel, agn in (("v0_4", "heuristic"), ("v0_5", "plan"), ("v0_5", "heuristic")):
            jobs += [(rel, agn, diff, 7000 + s, None) for s in range(N)]
    with Pool(12) as p:
        res = p.map(ep, jobs, chunksize=2)
    json.dump(res, open("/tmp/claude-1000/s/245051813575/scratchpad/swish05/nat.json", "w"))
    print("ok", len(res))
