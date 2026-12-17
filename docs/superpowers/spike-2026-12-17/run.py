import sys, time, statistics
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
def table(ver, diffs, specs, ovr=None, seeds=SEEDS, pool=None, cols=None):
    out = {}
    for d in diffs:
        for name, spec in specs.items():
            R = pool.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in seeds])
            out[(d, name)] = R
    return out
def show(ver, out, cols):
    for (d, name), R in out.items():
        print(f"{ver} D{d} {name:10s} " + " ".join(f"{c}={tl.ms([r.get(c,0) for r in R])}" for c in cols) + f" medsec={tl.med([r['sec'] for r in R]):.0f} dead={sum(r['died'] for r in R)/len(R):.0%}")
if __name__ == "__main__":
    ver = sys.argv[1]
    t=time.time()
    old = ver.startswith("old/")
    specs = {"random":"random","evader":"evader","heur":"heur"}
    if not old: specs["bait"] = ("bait",{})
    with Pool(16) as p:
        out = table(ver, [1,2,3], specs, pool=p)
    show(ver, out, ["ret","score","makes","swishes","charged","hearts_lost","outs","crowns","appear"])
    print(time.time()-t)
