import sys
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    ver = sys.argv[1]
    with Pool(16) as p:
        for he in (-0.5, -0.25, -0.1, 0.0):
            for d in (1, 2, 3):
                ovr = {"REWARDS": {"hoop_expired": he}}
                row = []
                for name, spec in (("random", "random"), ("evader", "evader"), ("heur", "heur"), ("bait", ("bait", {}))):
                    R = p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS]); row.append(f"{name} {tl.ms(r['ret'] for r in R)} ({tl.med(r['sec'] for r in R):.0f}s)")
                print(f"hoop_expired={he:5} D{d} | " + " | ".join(row))
