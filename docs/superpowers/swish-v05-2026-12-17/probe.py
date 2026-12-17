"""Diagnostyka swisha: forki jak analysis.forks.swish_job + stan serii i rozbicie nagrody na składniki."""
import sys, copy, math, random, json
from multiprocessing import Pool
sys.path.insert(0, "/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/basketball-dodger")
from analysis.common import modules, ret_of
from analysis.forks import Bait, SwishPol, SWISH_HORIZON, _plan
from analysis.common import dist

def job(args):
    release, difficulty, seed, plan, nfork, ovr = args
    mod = modules(release); C = mod.config
    reset = ovr.pop("RESET_WINDOW", False)
    if "PLAN" in ovr:
        plan = ovr.pop("PLAN")
    if ovr.pop("HOOP_RULE_V04", False):
        G = mod.game
        def _spawn_hoop(self, G=G, C=C):
            x, y = self._random_point(self.px, self.py, C.HOOP_MIN_DIST)   # jak v0.4: od gracza
            self.next_hoop = self._random_point(x, y, C.NEXT_MIN_DIST)
            self.hoop = G.Hoop(x, y, self.diff["hoop_time"])
        G.Game._spawn_hoop = _spawn_hoop
    for k, v in ovr.items():
        setattr(C, k, v)
    rng = random.Random(seed)
    g = mod.game.Game(difficulty, seed)
    ag = Bait(mod, seed, crown_mode="ignore", aim=False, charge_safe=0.0, plan=plan)
    out, nxt = [], 8.0
    while len(out) < nfork:
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        if g.ticks / 60 >= nxt and g.hoop is not None and g.ball is None and g.cooldown <= 0 and not g.charging and g.hearts > 0:
            nxt += 5.0
            f = copy.deepcopy(g); h = f.hoop
            d = rng.uniform(50, 78)
            for _ in range(30):
                ang = rng.random() * 2 * math.pi
                x, y = h.x + math.cos(ang) * d, h.y + math.sin(ang) * d
                if 20 < x < C.W - 20 and 20 < y < C.H - 20: break
            else:
                continue
            f.px, f.py = x, y; f.invuln = 0.0; f.hoop.time = max(f.hoop.time, 4.0)
            win0 = getattr(f, "combo_left", 0.0)
            if reset and hasattr(f, "combo_left"):
                f.combo_left = 0.0; f.streak = 0
            k = rng.choice((0, 1, 2, 3, 4, 5, 6)); f.chasers = f.chasers[:0]
            for _ in range(k):
                rr = rng.uniform(35, 170); aa = rng.random() * 2 * math.pi
                f.chasers.append(mod.game.Chaser(min(C.W - 12, max(12, x + math.cos(aa) * rr)), min(C.H - 12, max(12, y + math.sin(aa) * rr)), False, f.ticks))
            ds = sorted(dist(e.x, e.y, x, y) for e in f.chasers)
            row = dict(n110=sum(1 for v in ds if v < 110), nearest=ds[0] if ds else 999.0,
                       streak=getattr(f, "streak", 0), combo=win0, hearts=f.hearts, t=f.ticks/60, hoop_t=g.hoop.time,
                       orb_d=min([dist(o.x, o.y, f.hoop.x, f.hoop.y) for o in getattr(f, "orbiters", [])] or [999.0]),
                       orb_p=min([dist(o.x, o.y, x, y) for o in getattr(f, "orbiters", [])] or [999.0]))
            for mode in ("safe", "swish"):
                gg = copy.deepcopy(f); pol = SwishPol(mod, seed, mode, plan)
                p0 = dict(gg.reward_parts); r0 = ret_of(gg)
                t_make = None; mk0 = gg.stats["makes"]; t2 = None; nh_d = None
                for st in range(SWISH_HORIZON):
                    _, _, te, tr, _ = gg.step(pol.act(gg))
                    if t_make is None and gg.stats["makes"] > mk0:
                        t_make = st
                        nh = getattr(gg, "next_hoop", None)
                        nh_d = dist(gg.px, gg.py, nh[0], nh[1]) if nh is not None else None
                    if t2 is None and gg.stats["makes"] > mk0 + 1: t2 = st
                    if te or tr: break
                parts = {k2: gg.reward_parts.get(k2, 0) - p0.get(k2, 0) for k2 in gg.reward_parts}
                row[mode] = dict(ret=ret_of(gg) - r0, parts=parts, t_make=t_make, t2=t2, nh_d=nh_d,
                                 streak_end=getattr(gg, "streak", 0), hl=gg.stats["hearts_lost"])
            row["d_ret"] = row["swish"]["ret"] - row["safe"]["ret"]
            out.append(row)
    return out

if __name__ == "__main__":
    tag, release, ovr = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    jobs = [(release, 2, 7000 + s, _plan(release), 4, ovr) for s in range(1000)]
    with Pool(12) as p:
        rows = [r for rs in p.map(job, jobs) for r in rs]
    json.dump(rows, open(f"/tmp/claude-1000/s/245051813575/scratchpad/swish05/{tag}.json", "w"))
    print(tag, len(rows))
