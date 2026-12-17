"""Forki kontrfaktyczne w chwili pojawienia sie korony: ignoruj / lap od razu / zwab i lap (25 s)."""
import sys, copy, math, statistics, json
from multiprocessing import Pool
import tl
H = 25 * 15

def roll(g, ag):
    r0 = tl.ret_of(g); h0 = g.stats["hearts_lost"]; o0 = g.stats["outs"]; m0 = g.stats["makes"]; hp = 0
    for _ in range(H):
        if g.crown is None: g.crown_timer = 1e9     # tylko ta jedna korona
        a = ag.act(g); ph = getattr(ag, "phase", False); hb = g.stats["hearts_lost"]
        _, r, te, tr, _ = g.step(a)
        if ph: hp += g.stats["hearts_lost"] - hb
        if te or tr: break
    return dict(ret=tl.ret_of(g) - r0, hl=g.stats["hearts_lost"] - h0, hp=hp, outs=g.stats["outs"] - o0,
                makes=g.stats["makes"] - m0, dead=g.terminated)

def job(a):
    ver, diff, seed, ovr, driver, bkw = a
    tl.configure(ver, ovr)
    g = tl.M.G.Game(diff, seed); ag = tl.make_agent(driver, seed)
    out = []
    while True:
        had = g.crown is not None
        _, r, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        if g.crown is not None and not had and g.king <= 0 and g.ticks / 60 < 100:
            n = len(g.chasers)
            nw = sum(1 for e in g.chasers if tl.dist(e.x, e.y, g.px, g.py) < tl.M.C.R_WAVE)
            res = {}
            for name, spec in (("ign", ("bait", dict(crown_mode="ignore"))),
                               ("catch", ("bait", dict(crown_mode="catch", k=0))),
                               ("bait", ("bait", dict(crown_mode="bait", k=0, **bkw)))):
                gi = copy.deepcopy(g); res[name] = roll(gi, tl.make_agent(spec, seed * 13 + len(out)))
            out.append((n, nw, math.hypot(g.crown.x - g.px, g.crown.y - g.py), g.hearts, res))
    return out

def report(label, rows):
    print(f"== {label}: forks={len(rows)}")
    bins = [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 7), (8, 99)]
    print("   n   N | catch-ign dRet±sem (dHeartsLost) | bait-catch dRet±sem (dHeartsLost) | hearts lost bait/catch/ign | death% ign/catch/bait")
    for lo, hi in bins:
        L = [r for r in rows if lo <= r[0] <= hi]
        if len(L) < 6: continue
        def d(a, b, k="ret"):
            x = [r[4][a][k] - r[4][b][k] for r in L]
            return statistics.mean(x), (statistics.pstdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0)
        c1 = d("catch", "ign"); c2 = d("bait", "catch"); h1 = d("catch", "ign", "hl")[0]; h2 = d("bait", "catch", "hl")[0]
        hl = [statistics.mean(r[4][p]["hl"] for r in L) for p in ("bait", "catch", "ign")]
        dd = [statistics.mean(r[4][p]["dead"] for r in L) for p in ("ign", "catch", "bait")]
        hpv = [statistics.mean(r[4][p]["hp"] for r in L) for p in ("bait", "catch")]
        print(f"  {lo}-{hi if hi<99 else '+':>2} {len(L):4d} | {c1[0]:+.2f}±{c1[1]:.2f} ({h1:+.2f}) | {c2[0]:+.2f}±{c2[1]:.2f} ({h2:+.2f}) | {hl[0]:.2f}/{hl[1]:.2f}/{hl[2]:.2f} | {dd[0]:.0%}/{dd[1]:.0%}/{dd[2]:.0%} | hearts in crown phase bait/catch {hpv[0]:.2f}/{hpv[1]:.2f}")
    print(f"  mean n={statistics.mean(r[0] for r in rows):.1f}, mean n in wave={statistics.mean(r[1] for r in rows):.1f}")

if __name__ == "__main__":
    ver = sys.argv[1]; diff = int(sys.argv[2]); nseed = int(sys.argv[3]); ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    if "DIFF" in ovr: ovr["DIFF"] = {int(k): v for k, v in ovr["DIFF"].items()}
    bkw = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    driver = ("bait", dict(crown_mode="ignore", charge_safe=110.0))
    with Pool(16) as p:
        R = p.map(job, [(ver, diff, 7000 + s, ovr, driver, bkw) for s in range(nseed)])
    report(f"{ver} D{diff} {ovr} {bkw}", [x for r in R for x in r])
