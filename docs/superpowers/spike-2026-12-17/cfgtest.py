import sys, json
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    ver = sys.argv[1]; cfgs = json.loads(sys.argv[2])
    with Pool(16) as p:
        for ovr in cfgs:
            if "DIFF" in ovr: ovr["DIFF"] = {int(k): v for k, v in ovr["DIFF"].items()}
            print(json.dumps(ovr))
            for d in (1, 2, 3):
                R = p.map(tl.job_ep, [(ver, d, s, ("bait", {}), ovr) for s in SEEDS]); H = p.map(tl.job_ep, [(ver, d, s, "heur", ovr) for s in SEEDS])
                print(f"  D{d} bait med={tl.med(r['sec'] for r in R):.0f} app={tl.ms(r['appear'] for r in R)} crowns={tl.ms(r['crowns'] for r in R)} outs={tl.ms(r['outs'] for r in R)} ret={tl.ms(r['ret'] for r in R)} | heur med={tl.med(r['sec'] for r in H):.0f} ret={tl.ms(r['ret'] for r in H)}")
