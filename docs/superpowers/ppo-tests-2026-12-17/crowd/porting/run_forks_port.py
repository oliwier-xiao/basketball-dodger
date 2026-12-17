import sys, json
from multiprocessing import Pool
import crowd_forks as F, run_port as R
if __name__ == "__main__":
    n = int(sys.argv[1])
    with Pool(4) as p:
        for nm in ("final", "P1"):
            o = R.cfg("v0_4", nm)
            rows = F.collect(p, "v0_4", 2, n, o, [6], False)
            json.dump(rows, open(f"forks_v04_{nm}.json", "w"))
            print("v0_4", nm, f"[{len(rows)}]", F.curve(rows), flush=True)
