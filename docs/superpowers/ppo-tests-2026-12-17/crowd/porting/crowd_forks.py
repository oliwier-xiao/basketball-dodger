"""Forki: ignoruj / lap od razu / zwab; baza = oryginalna heurystyka (v0.4) lub plan (v0.5) bez celowania.
Wiersz: (n, nw, dcrown, hearts, streak, res)."""
import sys, copy, math, statistics, json
from multiprocessing import Pool
import tl
H = 25 * 15
def roll(g, ag):
    st0 = dict(g.stats); r0 = tl.ret_of(g); p0 = dict(g.reward_parts); h0 = g.stats["hearts_lost"]; hp = 0
    for _ in range(H):
        if g.crown is None: g.crown_timer = 1e9
        a = ag.act(g); ph = getattr(ag, "phase", False); hb = g.stats["hearts_lost"]
        _, r, te, tr, _ = g.step(a)
        if ph: hp += g.stats["hearts_lost"] - hb
        if te or tr: break
    return dict(ow=g.stats['outs_wave']-st0['outs_wave'], ok=g.stats['outs_king']-st0['outs_king'], cr=g.stats['crowns']-st0['crowns'], ret=tl.ret_of(g) - r0, hl=g.stats["hearts_lost"] - h0, hp=hp, dead=g.terminated,
                parts={k: g.reward_parts[k] - p0[k] for k in p0})
def job(a):
    ver, diff, seed, ovr, plan, bkw = a
    tl.configure(ver, ovr)
    base = dict(aim=False, charge_safe=0.0, plan=plan)
    g = tl.M.G.Game(diff, seed); ag = tl.make_agent(("bait", dict(base, crown_mode="ignore")), seed)
    out = []; t0 = 0
    while True:
        had = g.crown is not None
        _, r, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
        if g.crown is not None and not had: t0 = g.ticks
        # fork przy pojawieniu sie korony i ponownie po 4 s (jesli dalej lezy): wiecej stanow z duzym n
        if g.crown is not None and g.king <= 0 and g.ticks / 60 < 100 and (not had or (g.ticks - t0) == 240):
            n = len(g.chasers); res = {}
            for name, spec in (("ign", dict(crown_mode="ignore")), ("catch", dict(crown_mode="catch", k=0)),
                               ("bait", dict(crown_mode="bait", k=0, **bkw))):
                res[name] = roll(copy.deepcopy(g), tl.make_agent(("bait", dict(base, **spec)), seed * 13 + len(out)))
            st = getattr(g, "streak", 0) if getattr(g, "combo_left", 0) > 0 else 0
            out.append((n, 0, math.hypot(g.crown.x - g.px, g.crown.y - g.py), g.hearts, st, res))
    return out
def collect(p, ver, diff, nseed, ovr, caps, plan, bkw=None, s0=0):
    rows = []
    for cap in caps:
        o = copy.deepcopy(ovr); o.setdefault("DIFF", {}).setdefault(diff, {})["chasers"] = cap
        R = p.map(job, [(ver, diff, 7000 + s0 + s, o, plan, bkw or {}) for s in range(nseed)])
        rows += [x for r in R for x in r]
    return rows
def d(L, a, b, k="ret"):
    x = [r[5][a][k] - r[5][b][k] for r in L]
    return statistics.mean(x), (statistics.pstdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0)
def table(rows, pairs=(("bait", "ign"),), bins=((1,1),(2,2),(3,3),(4,4),(5,5),(6,6),(7,7),(8,9),(10,99)), key=lambda r: r[0]):
    out = []
    for lo, hi in bins:
        L = [r for r in rows if lo <= key(r) <= hi]
        if len(L) < 10: out.append(f"{lo}-{hi}:--"); continue
        out.append(f"{lo}{'-'+str(hi) if hi!=lo else ''}:" + "/".join(f"{d(L,a,b)[0]:+.2f}±{d(L,a,b)[1]:.2f}" for a, b in pairs) + f"(N={len(L)})")
    return "  ".join(out)
def curve(rows):
    return table(rows, pairs=(("bait","ign"),))
if __name__ == "__main__":
    ver = sys.argv[1]; diff = int(sys.argv[2]); nseed = int(sys.argv[3]); caps = [int(c) for c in sys.argv[4].split(",")]
    cfgs = json.loads(sys.argv[5]); plan = (ver == "v0_5") if len(sys.argv) < 7 else bool(int(sys.argv[6]))
    with Pool(int(__import__('os').environ.get('NPROC','8'))) as p:
        for ovr in cfgs:
            if "DIFF" in ovr: ovr["DIFF"] = {int(k): v for k, v in ovr["DIFF"].items()}
            rows = collect(p, ver, diff, nseed, ovr, caps, plan)
            print(json.dumps(ovr), f"[{len(rows)} forks]\n  bait-ign:", curve(rows), flush=True)
