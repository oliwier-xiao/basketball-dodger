import sys, json
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5100))
if __name__ == "__main__":
    ver = sys.argv[1]; both = len(sys.argv) > 2 and sys.argv[2] == "old"; ovr = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
    if ovr and "DIFF" in ovr: ovr["DIFF"] = {int(k): v for k, v in ovr["DIFF"].items()}
    with Pool(16) as p:
        for d in (1, 2, 3):
            for tag, v in ((("OLD", "old/" + ver),) if both else ()) + (("NEW", ver),):
                row = []
                for name, spec in (("random", "random"), ("evader", "evader"), ("heur", "heur")):
                    R = p.map(tl.job_ep, [(v, d, s, spec, ovr if tag == "NEW" else None) for s in SEEDS])
                    row.append(f"{name} {tl.ms(r['ret'] for r in R)} / med {tl.med(r['sec'] for r in R):.0f}s / dead {sum(r['died'] for r in R)/len(R):.0%} / mk {tl.ms(r['makes'] for r in R)}")
                print(f"{ver} D{d} {tag} | " + " | ".join(row), flush=True)
