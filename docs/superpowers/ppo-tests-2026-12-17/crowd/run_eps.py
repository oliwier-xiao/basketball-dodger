"""Epizodowo: heuristic, heur_crown3, degeneraty (only-crowns, always-catch) w P1/M2/D2."""
import sys, json, statistics as st
from multiprocessing import Pool
import tl, variants as VV
SEEDS = list(range(5000, 5000 + int(sys.argv[1]) if len(sys.argv) > 1 else 5040))
def ep(a):
    ver, seed, ovr, spec = a
    tl.configure(ver, ovr); g = tl.M.G.Game(2, seed)
    if spec[0] == "B": ag = tl.M.B.AGENTS[spec[1]](seed)
    else: ag = tl.make_agent(spec[1], seed)
    while True:
        _, r, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
    return dict(ret=tl.ret_of(g), sec=g.ticks * tl.M.C.DT, died=bool(te), crowns=g.stats["crowns"], outs=g.stats["outs"], makes=g.stats.get("makes", 0))
AG = [("heuristic", ("B", "heuristic")), ("heur_crown3", ("B", "heur_crown3")),
      ("only-crowns", ("A", ("farm", dict(kind="crowns")))), ("always-catch", ("A", ("farm", dict(kind="always"))))]
if __name__ == "__main__":
    names = sys.argv[2:] or list(VV.V)
    out = {}
    with Pool(4) as p:
        for nm in names:
            o = VV.ovr(nm); out[nm] = {}
            for an, spec in AG:
                R = p.map(ep, [("v0_5", s, o, spec) for s in SEEDS])
                out[nm][an] = dict(ret=st.mean(r["ret"] for r in R), sem=st.pstdev(r["ret"] for r in R) / len(R) ** .5,
                    med_sec=st.median(r["sec"] for r in R), crowns=st.mean(r["crowns"] for r in R), outs=st.mean(r["outs"] for r in R))
                x = out[nm][an]
                print(f"{nm:8s} {an:13s} ret={x['ret']:7.2f}±{x['sem']:.2f} medsec={x['med_sec']:5.1f} crowns={x['crowns']:.2f} outs={x['outs']:.2f}", flush=True)
            json.dump(out, open("res/eps.json", "w"))
