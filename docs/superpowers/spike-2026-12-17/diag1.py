import sys, collections
from multiprocessing import Pool
import tl
def job(a):
    ver, d, seed, spec, ovr = a
    tl.configure(ver, ovr)
    g = tl.M.G.Game(d, seed); ag = tl.make_agent(spec, seed)
    ev = []
    while True:
        h0 = g.hearts
        _, r, te, tr, _ = g.step(ag.act(g))
        if g.hearts < h0:
            # kto ranil: najblizszy zagrozeniu
            C = tl.M.C
            cand = [("chaser" + ("F" if e.fast else ""), tl.dist(e.x, e.y, g.px, g.py)) for e in g.chasers]
            cand += [("orb" + ("C" if o.chasing else "D"), tl.dist(o.x, o.y, g.px, g.py)) for o in g.orbiters]
            who = min(cand, key=lambda x: x[1])[0]
            ev.append((who, len(g.chasers), g.crown is not None, g.charging, g.hoop is None, g.king > 0 if hasattr(g,'king') else False, g.ticks/60))
        if te or tr: break
    return ev
if __name__ == "__main__":
    ver, d = sys.argv[1], int(sys.argv[2]); spec = ("bait", {}) if sys.argv[3] == "bait" else sys.argv[3]
    with Pool(16) as p:
        R = p.map(job, [(ver, d, s, spec, None) for s in range(5000, 5060)])
    ev = [e for r in R for e in r]
    print("who", collections.Counter(e[0] for e in ev))
    print("crown present", sum(e[2] for e in ev), "charging", sum(e[3] for e in ev), "nohoop", sum(e[4] for e in ev), "king", sum(e[5] for e in ev), "of", len(ev))
    print("n chasers at hit", collections.Counter(e[1] for e in ev))
