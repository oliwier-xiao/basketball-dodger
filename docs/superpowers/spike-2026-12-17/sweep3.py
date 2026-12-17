import sys, itertools
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    ver = "v0_5"; d = 2
    with Pool(16) as p:
        for rw, kt, life in itertools.product((90, 120, 150), (3.0, 4.0), (7.0, 9.0)):
            ovr = {"R_WAVE": rw, "KING_TIME": kt, "CROWN_LIFE": life, "DIFF": {d: dict(spawn_every=3.5, chasers=5, fast_share=0.1)}}
            f = lambda spec: p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
            R = f(("bait", {}))
            print(f"R={rw} K={kt} life={life} | bait med={tl.med(r['sec'] for r in R):.0f} app={tl.ms(r['appear'] for r in R)} crowns={tl.ms(r['crowns'] for r in R)} outs={tl.ms(r['outs'] for r in R)}(wave {tl.ms(r['outs_wave'] for r in R)} king {tl.ms(r['outs_king'] for r in R)} new {tl.ms(r['outs_new'] for r in R)}) ret={tl.ms(r['ret'] for r in R)}")
