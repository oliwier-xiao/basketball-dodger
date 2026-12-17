import sys, json
from multiprocessing import Pool
import tl
def run(p, ver, d, ks, seeds, ovr=None, plan=None, bkw=None):
    plan = (ver == "v0_5") if plan is None else plan
    out = {}
    for k in ks:
        spec = ("bait", dict(aim=False, charge_safe=0.0, plan=plan, k=k, **(bkw or {})))
        out[k] = p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in seeds])
    return out
def show(label, out):
    for k, R in out.items():
        print(f"{label} k={'inf' if k>=99 else k:>3} ret={tl.ms(r['ret'] for r in R):>12} sec={tl.ms(r['sec'] for r in R):>11} med={tl.med(r['sec'] for r in R):3.0f} crowns={tl.ms(r['crowns'] for r in R):>10} outs={tl.ms(r['outs'] for r in R):>11} makes={tl.ms(r['makes'] for r in R):>11} dead={sum(r['died'] for r in R)/len(R):.0%}", flush=True)
if __name__ == "__main__":
    ver = sys.argv[1]; ds = [int(x) for x in sys.argv[2].split(",")]; ns = int(sys.argv[3]); ovr = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
    if ovr and "DIFF" in ovr: ovr["DIFF"] = {int(k): v for k, v in ovr["DIFF"].items()}
    with Pool(16) as p:
        for d in ds:
            show(f"{ver} D{d}", run(p, ver, d, [1, 2, 3, 4, 5, 99], list(range(5000, 5000 + ns)), ovr))
