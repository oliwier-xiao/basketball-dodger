"""v0.1: ganiac obecna obrecz vs odpuscic (uciekac, nie rzucac) do nastepnej obreczy. Horyzont 17 s."""
import sys, copy, math, statistics, json
from multiprocessing import Pool
import tl
HZ = 255
def seg_d(px, py, hx, hy, x, y):
    dx, dy = hx - px, hy - py; l2 = dx * dx + dy * dy or 1.0
    t = max(0.0, min(1.0, ((x - px) * dx + (y - py) * dy) / l2))
    return math.hypot(x - (px + dx * t), y - (py + dy * t))
class Skip:
    def __init__(self, hoop): self.h0 = hoop; self.base = tl.Heur(0)
    def act(self, g):
        B = tl.M.B
        if g.hoop is self.h0:
            th = B._threats(g)
            vx, vy = B._flee(g, th, radius=160.0)
            vx += (tl.M.C.W / 2 - g.px) / tl.M.C.W * 1.2; vy += (tl.M.C.H / 2 - g.py) / tl.M.C.H * 1.2
            vx, vy = B._walls(g, vx, vy, m=70.0)
            return B.dir_index(vx, vy), 0
        return self.base.act(g)
def job(a):
    ver, diff, seed, ovr = a
    tl.configure(ver, ovr)
    g = tl.M.G.Game(diff, seed); ag = tl.Heur(seed); out = []; last = None; seen_mid = None; nxt = 4.0
    while True:
        _, r, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        h = g.hoop
        if h is None: continue
        age = h.time_max - h.time
        trig = None
        if h is not last: last = h; trig = 0.0
        elif seen_mid is not h and age >= 2.5 and g.ball is None: seen_mid = h; trig = age
        if trig is None or len(out) >= 16 or g.ticks / 60 < nxt: continue
        nxt = g.ticks / 60 + 6.0
        res = {}
        for mode in ("chase", "skip"):
            gg = copy.deepcopy(g); pol = ag if False else (tl.Heur(seed) if mode == "chase" else Skip(gg.hoop))
            r0 = tl.ret_of(gg); h0 = gg.stats["hearts_lost"]
            for _ in range(HZ):
                _, r, te2, tr2, _ = gg.step(pol.act(gg))
                if te2 or tr2: break
            res[mode] = dict(ret=tl.ret_of(gg) - r0, hl=gg.stats["hearts_lost"] - h0)
        d = g.hoop_dist()
        on = sum(1 for e in g.chasers if seg_d(g.px, g.py, h.x, h.y, e.x, e.y) < 40)
        near = sum(1 for e in g.chasers if seg_d(g.px, g.py, h.x, h.y, e.x, e.y) < 110)
        out.append((g.ticks / 60, on, near, d, h.time, res))
    return out
def dd(L):
    x = [r[5]["chase"]["ret"] - r[5]["skip"]["ret"] for r in L]
    return f"{statistics.mean(x):+.2f}±{statistics.pstdev(x)/math.sqrt(len(x)):.2f}(N={len(x)})"
def sec(rows, title, key, bins):
    s = f"  {title}: "
    for lo, hi, nm in bins:
        L = [r for r in rows if lo <= key(r) < hi]
        if len(L) >= 10: s += f"{nm}: {dd(L)}  "
    print(s)
if __name__ == "__main__":
    ver, diff, nseed = "v0_1", int(sys.argv[1]), int(sys.argv[2])
    with Pool(16) as p:
        R = p.map(job, [(ver, diff, 11000 + s, None) for s in range(nseed)])
    rows = [x for r in R for x in r]
    print(f"== v0_1 D{diff} forks={len(rows)} chase-skip all: {dd(rows)}")
    sec(rows, "faza", lambda r: r[0], [(0, 30, "0-30s"), (30, 60, "30-60s"), (60, 999, "60s+")])
    sec(rows, "mooki na drodze(<40px)", lambda r: r[1], [(0, 1, "0"), (1, 2, "1"), (2, 99, "2+")])
    sec(rows, "mooki <110px od drogi", lambda r: r[2], [(0, 1, "0"), (1, 3, "1-2"), (3, 5, "3-4"), (5, 99, "5+")])
    sec(rows, "dystans do obreczy", lambda r: r[3], [(0, 200, "<200"), (200, 300, "200-300"), (300, 999, "300+")])
    sec(rows, "czas obreczy", lambda r: r[4], [(0, 4.0, "<4s"), (4.0, 99, ">=4s")])
    for lo, hi, nm in ((0, 30, "0-30s"), (30, 60, "30-60s"), (60, 999, "60s+")):
        L = [r for r in rows if lo <= r[0] < hi]
        sec(L, f"  faza {nm} x na drodze", lambda r: r[2], [(0, 3, "<3 w 110px"), (3, 99, ">=3 w 110px")])
    print("  hearts lost chase/skip: %.2f/%.2f" % (statistics.mean(r[5]["chase"]["hl"] for r in rows), statistics.mean(r[5]["skip"]["hl"] for r in rows)))
