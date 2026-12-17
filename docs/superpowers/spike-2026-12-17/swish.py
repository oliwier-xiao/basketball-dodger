import sys, itertools
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
BASE = {}
if __name__ == "__main__":
    ver = sys.argv[1]; d = int(sys.argv[2])
    with Pool(16) as p:
        for spec_name, spec, W in [("heur(orig)", "heur", 25.0)] + [(f"bait s={s}", ("bait", dict(sigma=s, charge_safe=110.0)), W) for s in (8.0, 15.0, 22.0) for W in (15.0, 20.0, 25.0, 30.0, 40.0)]:
            ovr = dict(BASE, W_SWISH=W)
            R = p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
            sw = sum(r["swishes"] for r in R); ch = sum(r["charged"] for r in R); mk = sum(r["makes"] for r in R); sh = sum(r["shots"] for r in R)
            print(f"{spec_name:14s} W={W:4.0f} swish/charged={sw/ch:.0%} (sw={sw} ch={ch}) makes/charged={mk/ch:.0%} med={tl.med(r['sec'] for r in R):.0f} ret={tl.ms(r['ret'] for r in R)}")
