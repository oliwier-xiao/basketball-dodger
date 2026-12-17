"""Forki ze zmiennym sufitem mookow (zeby pokryc n=0..8) i zebrane razem."""
import sys, json, copy
from multiprocessing import Pool
import tl, forks2

def main(ver, diff, nseed, ovr, caps, bkw, label=""):
    rows = []
    driver = ("bait", dict(crown_mode="ignore", charge_safe=110.0))
    with Pool(16) as p:
        for cap in caps:
            o = copy.deepcopy(ovr); o.setdefault("DIFF", {}).setdefault(diff, {})["chasers"] = cap
            R = p.map(forks2.job, [(ver, diff, 7000 + s, o, driver, bkw) for s in range(nseed)])
            rows += [x for r in R for x in r]
    forks2.report(f"{ver} D{diff} {label}", rows)
    return rows

if __name__ == "__main__":
    ver = sys.argv[1]; diff = int(sys.argv[2]); nseed = int(sys.argv[3])
    ovr = json.loads(sys.argv[4]); ovr["DIFF"] = {int(k): v for k, v in ovr.get("DIFF", {}).items()}
    caps = [int(c) for c in sys.argv[5].split(",")]
    bkw = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
    main(ver, diff, nseed, ovr, caps, bkw, label=sys.argv[4][:100])
