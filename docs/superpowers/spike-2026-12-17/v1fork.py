"""v0.1: rzuc teraz vs najpierw uciekaj. Gracz teleportowany na d in [45,74] od obreczy, dokladamy k mookow."""
import sys, copy, math, random, statistics, json
from multiprocessing import Pool
import tl
HZ = 90
class Pol:
    def __init__(self, mode, flee_max=24):
        self.mode = mode; self.t = 0; self.base = tl.Heur(0); self.fm = flee_max; self.fleeing = mode == "flee"
    def act(self, g):
        B = tl.M.B; C = tl.M.C
        self.t += 1
        if self.mode == "now" and self.t == 1: return 0, 1
        if self.fleeing:
            th = B._threats(g)
            dn = min((tl.dist(e.x, e.y, g.px, g.py) for e in th), default=999)
            if self.t > self.fm or dn > 110 or g.hoop is None or g.hoop.time < 1.0: self.fleeing = False
            else:
                vx, vy = B._flee(g, th, radius=200.0, weight=3.2); vx, vy = B._walls(g, vx, vy)
                return B.dir_index(vx, vy), 0
        return self.base.act(g)
def job(a):
    ver, seed, ovr, nfork = a
    tl.configure(ver, ovr); rng = random.Random(seed); C = tl.M.C
    g = tl.M.G.Game(2, seed); ag = tl.Heur(seed); out = []; nxt = 8.0
    while len(out) < nfork:
        _, r, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        if g.ticks / 60 >= nxt and g.hoop is not None and g.ball is None and g.cooldown <= 0:
            nxt += 5.0
            f = copy.deepcopy(g); h = f.hoop; d = rng.uniform(45, 74)
            for _ in range(30):
                ang = rng.random() * 2 * math.pi; x, y = h.x + math.cos(ang) * d, h.y + math.sin(ang) * d
                if 20 < x < C.W - 20 and 20 < y < C.H - 20: break
            else: continue
            f.px, f.py = x, y; f.invuln = 0.0; f.hoop.time = max(f.hoop.time, 4.0); f.chasers = []
            for _ in range(rng.choice((0, 1, 2, 3, 4, 5, 6))):
                rr = rng.uniform(30, 170); aa = rng.random() * 2 * math.pi
                f.chasers.append(tl.M.G.Chaser(min(C.W - 12, max(12, x + math.cos(aa) * rr)), min(C.H - 12, max(12, y + math.sin(aa) * rr)), False, f.ticks))
            ds = sorted(tl.dist(e.x, e.y, x, y) for e in f.chasers)
            n110 = sum(v < 110 for v in ds); nd = ds[0] if ds else 999.0
            res = {}
            for mode in ("now", "flee"):
                gg = copy.deepcopy(f); pol = Pol(mode); r0 = tl.ret_of(gg); h0 = gg.stats["hearts_lost"]
                for _ in range(HZ):
                    _, r, te, tr, _ = gg.step(pol.act(gg))
                    if te or tr: break
                res[mode] = dict(ret=tl.ret_of(gg) - r0, hl=gg.stats["hearts_lost"] - h0)
            out.append((n110, nd, res))
    return out
def dd(L):
    x = [r[2]["now"]["ret"] - r[2]["flee"]["ret"] for r in L]
    return statistics.mean(x), statistics.pstdev(x) / math.sqrt(len(x))
def report(label, rows):
    m = dd(rows); hl = statistics.mean(r[2]["now"]["hl"] - r[2]["flee"]["hl"] for r in rows)
    print(f"[{label}] forks={len(rows)} now-flee dRet={m[0]:+.2f}±{m[1]:.2f} dHearts={hl:+.2f}")
    s = "   n110: "
    for lo, hi in ((0, 0), (1, 1), (2, 2), (3, 99)):
        L = [r for r in rows if lo <= r[0] <= hi]
        if len(L) >= 8: v = dd(L); s += f"{lo}{'+' if hi>50 else ''}: {v[0]:+.2f}±{v[1]:.2f}(N={len(L)})  "
    s += "| nearest: "
    for lo, hi in ((0, 50), (50, 70), (70, 100), (100, 140), (140, 1e9)):
        L = [r for r in rows if lo <= r[1] < hi]
        if len(L) >= 8: v = dd(L); s += f"{lo}-{'inf' if hi>1e8 else int(hi)}: {v[0]:+.2f}±{v[1]:.2f}(N={len(L)})  "
    print(s, flush=True)
if __name__ == "__main__":
    nseed = int(sys.argv[1]); ovr = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    with Pool(16) as p:
        R = p.map(job, [("v0_1", 9000 + s, ovr, 4) for s in range(nseed)])
        report("v0_1", [x for r in R for x in r])
