import sys, json
from multiprocessing import Pool
import crowd_forks as F, variants as VV
if __name__ == "__main__":
    nseed = int(sys.argv[1]); names = sys.argv[2:] or list(VV.V)
    with Pool(4) as p:
        for nm in names:
            rows = F.collect(p, "v0_5", 2, nseed, VV.ovr(nm), [6], True)
            json.dump(rows, open(f"res/forks_{nm}.json","w"))
            print(nm, f"[{len(rows)}]", F.curve(rows), flush=True)
