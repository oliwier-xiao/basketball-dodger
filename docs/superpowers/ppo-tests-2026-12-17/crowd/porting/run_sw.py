import sys, json
from multiprocessing import Pool
import swfork as S, run_port as R
if __name__ == "__main__":
    n = int(sys.argv[1])
    with Pool(4) as p:
        for ver in ("v0_2", "v0_3", "v0_4"):
            for nm in ("old", "final" if ver == "v0_4" else "P1"):
                ovr = R.cfg(ver, nm)
                res = p.map(S.job, [(ver, 9000 + s, ovr, False, 4) for s in range(n)])
                S.report(f"{ver} {nm}", [x for r in res for x in r])
