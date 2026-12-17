import sys, json
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    ver = sys.argv[1]; ovr = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    if "DIFF" in ovr: ovr["DIFF"] = {int(k): v for k, v in ovr["DIFF"].items()}
    with Pool(16) as p:
        for d in (1, 2, 3):
            row = []
            for name, spec in (("random","random"),("evader","evader"),("heur","heur")):
                R = p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
                row.append(f"{name} ret={tl.ms(r['ret'] for r in R)} sec={tl.ms(r['sec'] for r in R)} med={tl.med(r['sec'] for r in R):.0f} dead={sum(r['died'] for r in R)/60:.0%}")
            print(f"{ver} D{d} | " + " | ".join(row), flush=True)
