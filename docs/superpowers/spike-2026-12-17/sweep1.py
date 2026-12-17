import sys, itertools
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
def row(p, ver, d, spec, ovr):
    R = p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
    return R
if __name__ == "__main__":
    ver = "v0_5"; d = 2
    with Pool(16) as p:
        for se, cap in itertools.product((3.0, 4.0, 5.0), (5, 6, 8)):
            ovr = {"DIFF": {d: dict(spawn_every=se, chasers=cap)}}
            R = row(p, ver, d, ("bait", {}), ovr); H = row(p, ver, d, "heur", ovr); E = row(p, ver, d, "evader", ovr)
            print(f"se={se} cap={cap} | bait med={tl.med(r['sec'] for r in R):.0f} appear={tl.ms(r['appear'] for r in R)} crowns={tl.ms(r['crowns'] for r in R)} outs={tl.ms(r['outs'] for r in R)} ret={tl.ms(r['ret'] for r in R)} | heur med={tl.med(r['sec'] for r in H):.0f} ret={tl.ms(r['ret'] for r in H)} | evader med={tl.med(r['sec'] for r in E):.0f}")
