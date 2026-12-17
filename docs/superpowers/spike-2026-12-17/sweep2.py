import sys, itertools
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    ver = "v0_5"; d = 2
    with Pool(16) as p:
        for cap, se, fs in itertools.product((3, 4, 5), (3.0, 4.0), (0.0, 0.1, 0.2)):
            ovr = {"DIFF": {d: dict(spawn_every=se, chasers=cap, fast_share=fs)}}
            f = lambda spec: p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
            R = f(("bait", {})); H = f("heur"); E = f("evader")
            print(f"cap={cap} se={se} fast={fs} | bait med={tl.med(r['sec'] for r in R):.0f} app={tl.ms(r['appear'] for r in R)} crowns={tl.ms(r['crowns'] for r in R)} outs={tl.ms(r['outs'] for r in R)} ret={tl.ms(r['ret'] for r in R)} | heur med={tl.med(r['sec'] for r in H):.0f} ret={tl.ms(r['ret'] for r in H)} | ev med={tl.med(r['sec'] for r in E):.0f}")
