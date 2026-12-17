"""Forki decyzji swish: 'bezpieczny rzut od razu (tap, 2 pkt)' vs 'odejdz/laduj na swisha'.
Stan: gracz teleportowany na d in [50,80] od obreczy, ladunek 0; dokladamy k mookow w losowych dystansach wokol gracza."""
import sys, copy, math, random, statistics, json
from multiprocessing import Pool
import tl
HZ = 75
class SwishPol:
    def __init__(self, seed, mode, plan):
        self.mode = mode; self.rng = random.Random(seed * 7 + 3)
        self.base = tl.Bait(seed, crown_mode="ignore", aim=True, charge_safe=0.0, plan=plan, sigma=10.0)
        self.phase = 0; self.off = None; self.t = 0; self.stopped = False
    def act(self, g):
        C, B = tl.M.C, tl.M.B
        self.t += 1
        h = g.hoop
        if self.phase >= 2 or h is None or self.t > 60 or (g.ball is not None and self.phase < 2):
            self.phase = 3
            return self.base.act(g)
        d = g.hoop_dist()
        if self.mode == "safe":
            if self.phase == 0:
                self.phase = 1; return 0, 1
            self.phase = 2; return 0, 0
        dmin = 86.0 if getattr(C, "SWISH_3PT_ONLY", False) else 74.0
        if self.mode == "run":
            # laduj od razu, idz w ruchu; stan przed puszczeniem (prev_move=0): jeden krok postoju
            if d < dmin and not self.stopped:
                if not g.charging: self.off = C.W_SWISH / 2 - 5 + self.rng.gauss(0, 10.0)
                return B.dir_index(g.px - h.x, g.py - h.y), 1
            if not self.stopped:
                self.stopped = True
                if not g.charging: self.off = C.W_SWISH / 2 - 5 + self.rng.gauss(0, 10.0)
                return 0, 1
            if g.charging and g.reach() >= d + self.off:
                self.phase = 2; return 0, 0
            return 0, 1
        if not g.charging and d < dmin:
            return B.dir_index(g.px - h.x, g.py - h.y), 0
        if not g.charging:
            self.off = C.W_SWISH / 2 - 5 + self.rng.gauss(0, 10.0)
        rn = g.reach()
        if g.charging and rn >= d + self.off:
            self.phase = 2; return 0, 0
        return 0, 1
def job(a):
    ver, seed, ovr, plan, nfork = a
    tl.configure(ver, ovr)
    rng = random.Random(seed)
    g = tl.M.G.Game(2, seed); ag = tl.make_agent(("bait", dict(crown_mode="ignore", aim=False, charge_safe=0.0, plan=plan)), seed)
    C = tl.M.C; out = []; nxt = 8.0
    while len(out) < nfork:
        _, r, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        if g.ticks / 60 >= nxt and g.hoop is not None and g.ball is None and g.cooldown <= 0 and not g.charging and g.hearts > 0:
            nxt += 5.0
            f = copy.deepcopy(g); h = f.hoop
            d = rng.uniform(50, 78)
            for _ in range(30):
                ang = rng.random() * 2 * math.pi
                x, y = h.x + math.cos(ang) * d, h.y + math.sin(ang) * d
                if 20 < x < C.W - 20 and 20 < y < C.H - 20: break
            else: continue
            f.px, f.py = x, y; f.invuln = 0.0; f.hoop.time = max(f.hoop.time, 4.0)
            k = rng.choice((0, 1, 2, 3, 4, 5, 6)); f.chasers = f.chasers[:0]
            for _ in range(k):
                rr = rng.uniform(35, 170); aa = rng.random() * 2 * math.pi
                f.chasers.append(tl.M.G.Chaser(min(C.W - 12, max(12, x + math.cos(aa) * rr)), min(C.H - 12, max(12, y + math.sin(aa) * rr)), False, f.ticks))
            ds = sorted(tl.dist(e.x, e.y, x, y) for e in f.chasers)
            n110 = sum(1 for v in ds if v < 110); nd = ds[0] if ds else 999.0
            res = {}
            for mode in ("safe", "swish", "run"):
                gg = copy.deepcopy(f); pol = SwishPol(seed, mode, plan)
                r0 = tl.ret_of(gg); s0 = gg.stats["swishes"]; h0 = gg.stats["hearts_lost"]; m0 = gg.stats["makes"]
                for _ in range(HZ):
                    _, r, te, tr, _ = gg.step(pol.act(gg))
                    if te or tr: break
                res[mode] = dict(ret=tl.ret_of(gg) - r0, sw=gg.stats["swishes"] - s0, hl=gg.stats["hearts_lost"] - h0, mk=gg.stats["makes"] - m0, rim=gg.stats.get("rim_outs", 0))
            out.append((n110, nd, res))
    return out
def d_(L, m="swish"):
    x = [r[2][m]["ret"] - r[2]["safe"]["ret"] for r in L]
    return statistics.mean(x), statistics.pstdev(x) / math.sqrt(len(x))
def report(label, rows):
    for m in ("swish", "run"): report1(label + " " + m, rows, m)
def report1(label, rows, m):
    sw = statistics.mean(r[2][m]["sw"] for r in rows); hl = statistics.mean(r[2][m]["hl"] - r[2]["safe"]["hl"] for r in rows)
    mm = d_(rows, m)
    print(f"[{label}] forks={len(rows)} swish-safe dRet={mm[0]:+.2f}±{mm[1]:.2f} swishes/fork={sw:.2f} dHearts={hl:+.2f}")
    s = "   n110: "
    for lo, hi in ((0, 0), (1, 1), (2, 2), (3, 99)):
        L = [r for r in rows if lo <= r[0] <= hi]
        if len(L) >= 8: v = d_(L, m); s += f"{lo}{'+' if hi>50 else ''}: {v[0]:+.2f}±{v[1]:.2f}(N={len(L)})  "
    s += "| nearest: "
    for lo, hi in ((0, 70), (70, 110), (110, 150), (150, 1e9)):
        L = [r for r in rows if lo <= r[1] < hi]
        if len(L) >= 8: v = d_(L, m); s += f"{lo:.0f}-{'inf' if hi>1e8 else int(hi)}: {v[0]:+.2f}±{v[1]:.2f}(N={len(L)})  "
    print(s, flush=True)
VARIANTS = {"M0": {}, "M1": {"CHARGE_SLOW": 1.0, "W_SWISH_MOVE": 10.0}, "M2": {"CHARGE_SLOW": 0.75, "W_SWISH_MOVE": 15.0}}
if __name__ == "__main__":
    ver = sys.argv[1]; nseed = int(sys.argv[2]); plan = (ver == "v0_5")
    base = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    with Pool(int(__import__('os').environ.get('NPROC','8'))) as p:
        for name, v in VARIANTS.items():
            if len(sys.argv) > 4 and name != sys.argv[4]: continue
            ovr = dict(base, **v)
            R = p.map(job, [(ver, 9000 + s, ovr, plan, 4) for s in range(nseed)])
            report(f"{ver} {name}", [x for r in R for x in r])
