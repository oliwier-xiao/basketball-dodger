import statistics as st, random, json
import tl
VERS = ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5")
M2 = dict(CHARGE_SLOW=0.75, W_SWISH_MOVE=15)
T20 = dict(KING_TIME=2, R_WAVE=70, WAVE_PER=20, WAVE_N0=2, WAVE_CAP=350)
def ovr_for(ver, d, L):
    """L: dict(c, sp, fs, g, rmin, rt) = parametry poziomu d."""
    o = dict(CEIL_GROW_EVERY=L["g"], SPAWN_RAMP_MIN=L["rmin"], SPAWN_RAMP_T=L["rt"],
             DIFF={d: dict(chasers=L["c"], spawn_every=L["sp"], fast_share=L["fs"])})
    if ver != "v0_1": o.update(M2)
    if ver in ("v0_4", "v0_5"): o.update(T20)
    return o
def agent(ver, name, seed):
    B = tl.M.B
    if name == "heuristic": return B.AGENTS["plan" if ver == "v0_5" else "heuristic"](seed)
    if name == "crown": return B.AGENTS["heur_crown3"](seed)
    return B.AGENTS[name](seed)
def ep(a):
    ver, d, seed, L, name = a
    tl.configure(ver, ovr_for(ver, d, L)); g = tl.M.G.Game(d, seed); A = agent(ver, name, seed)
    while True:
        _, r, te, tr, _ = g.step(A.act(g))
        if te or tr: break
    return (tl.ret_of(g), g.ticks * tl.M.C.DT, bool(te))
def names(ver): return ["heuristic"] + (["crown"] if ver in ("v0_4", "v0_5") else [])
def evaluate(p, d, L, n, seed0=5000, extra=False):
    out = {}
    for ver in VERS:
        for nm in names(ver) + (["evader", "random"] if extra else []):
            R = p.map(ep, [(ver, d, seed0 + s, L, nm) for s in range(n)])
            out[(ver, nm)] = (st.median(r[1] for r in R), st.mean(r[0] for r in R))
    return out
TGT = {1: (70, 100), 2: (50, 70), 3: (35, 50)}
def best_med(out, ver): return max(out[(ver, nm)][0] for nm in names(ver))
def loss(out, d):
    lo, hi = TGT[d]; s = 0.0
    for ver in VERS:
        m = best_med(out, ver); s += max(0, lo - m) / lo + 0.3 * max(0, m - hi) / hi
    return s
