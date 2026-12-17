import sys, json, copy, math, statistics, time
from multiprocessing import Pool
import tl, forks2
def compact(rows):
    out = []
    for n in range(0, 9):
        L = [r for r in rows if (r[0] == n if n < 8 else r[0] >= 8)]
        if len(L) < 15: out.append(f"n{n}:  -- (N={len(L)})"); continue
        x = [r[4]["catch"]["ret"] - r[4]["ign"]["ret"] for r in L]; y = [r[4]["bait"]["ret"] - r[4]["catch"]["ret"] for r in L]
        out.append(f"n{n}:{statistics.mean(x):+.1f}/{statistics.mean(y):+.1f}(N={len(L)})")
    return " ".join(out)
def collect(p, ver, diff, nseed, ovr, caps, bkw):
    rows = []
    driver = ("bait", dict(crown_mode="ignore", charge_safe=110.0))
    for cap in caps:
        o = copy.deepcopy(ovr); o.setdefault("DIFF", {}).setdefault(diff, {})["chasers"] = cap
        R = p.map(forks2.job, [(ver, diff, 7000 + s, o, driver, bkw) for s in range(nseed)])
        rows += [x for r in R for x in r]
    return rows
if __name__ == "__main__":
    ver = sys.argv[1]; diff = int(sys.argv[2]); nseed = int(sys.argv[3]); caps = [int(c) for c in sys.argv[4].split(",")]
    cfgs = json.loads(sys.argv[5])
    with Pool(16) as p:
        for ovr in cfgs:
            rows = collect(p, ver, diff, nseed, ovr, caps, {})
            print(json.dumps(ovr), "\n   ", compact(rows), flush=True)
