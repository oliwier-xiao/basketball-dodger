import sys, itertools
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    ver = "v0_5"; d = 2
    with Pool(16) as p:
        for fs, se, cs in itertools.product((0.0, 0.05, 0.1), (3.5, 4.5), (0.0, 110.0, 150.0)):
            ovr = {"R_WAVE": 120, "KING_TIME": 4.0, "CROWN_LIFE": 9.0, "DIFF": {d: dict(spawn_every=se, chasers=5, fast_share=fs)}}
            f = lambda spec: p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
            R = f(("bait", dict(charge_safe=cs))); H = f("heur")
            print(f"fast={fs} se={se} cs={cs} | bait med={tl.med(r['sec'] for r in R):.0f} app={tl.ms(r['appear'] for r in R)} outs={tl.ms(r['outs'] for r in R)} ret={tl.ms(r['ret'] for r in R)} makes={tl.ms(r['makes'] for r in R)} | heur med={tl.med(r['sec'] for r in H):.0f}")
