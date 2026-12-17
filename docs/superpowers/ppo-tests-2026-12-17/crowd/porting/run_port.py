import sys, json, statistics as st
from multiprocessing import Pool
import tl
P1 = dict(CEIL_GROW_EVERY=10, SPAWN_RAMP_MIN=0.3, SPAWN_RAMP_T=60)
M2 = dict(CHARGE_SLOW=0.75, W_SWISH_MOVE=15)
T20 = dict(KING_TIME=2, R_WAVE=70, WAVE_PER=20, WAVE_N0=2, WAVE_CAP=350)
def cfg(ver, name):
    if name == "old": return {}
    o = dict(P1)
    if ver != "v0_1": o.update(M2)
    if ver == "v0_4" and name == "final": o.update(T20)
    return o
def ep(a):
    ver, d, seed, ovr, ag = a
    tl.configure(ver, ovr); g = tl.M.G.Game(d, seed)
    if ag in ("only-crowns", "always-catch"): A = tl.make_agent(("farm", dict(kind="crowns" if ag == "only-crowns" else "always")), seed)
    else: A = tl.M.B.AGENTS[ag](seed)
    while True:
        _, r, te, tr, _ = g.step(A.act(g))
        if te or tr: break
    return dict(ret=tl.ret_of(g), sec=g.ticks * tl.M.C.DT, died=bool(te), makes=g.stats.get("makes", 0), outs=g.stats.get("outs", 0), crowns=g.stats.get("crowns", 0))
if __name__ == "__main__":
    n = int(sys.argv[1]); out = {}
    with Pool(4) as p:
        for ver in ("v0_1", "v0_2", "v0_3", "v0_4"):
            ags = ["heuristic", "evader", "random"] + (["heur_crown3", "only-crowns", "always-catch"] if ver == "v0_4" else [])
            for d in (1, 2, 3):
                for cn in (("old", "P1", "final") if ver == "v0_4" else ("old", "P1")):
                    for ag in ags:
                        if d != 2 and ag not in ("heuristic", "heur_crown3"): continue
                        R = p.map(ep, [(ver, d, 5000 + s, cfg(ver, cn if cn != "P1" or ver != "v0_4" else "P1"), ag) for s in range(n)])
                        x = dict(ret=st.mean(r["ret"] for r in R), sem=st.pstdev(r["ret"] for r in R) / len(R) ** .5, med=st.median(r["sec"] for r in R),
                                 died=st.mean(r["died"] for r in R), outs=st.mean(r["outs"] for r in R), crowns=st.mean(r["crowns"] for r in R))
                        out[f"{ver} D{d} {cn} {ag}"] = x
                        print(f"{ver} D{d} {cn:5s} {ag:13s} ret={x['ret']:7.2f}±{x['sem']:.2f} medsec={x['med']:5.1f} died={x['died']:.2f} outs={x['outs']:.1f} crowns={x['crowns']:.1f}", flush=True)
            json.dump(out, open("res_eps.json", "w"))
