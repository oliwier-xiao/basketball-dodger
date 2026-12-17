import sys, json
from multiprocessing import Pool
import diff_lib as D, crowd_forks as F
V = {"orig":dict(c=6,sp=5.5,fs=0,g=10,rmin=.3,rt=60), "B":dict(c=6,sp=6.5,fs=.05,g=12,rmin=.4,rt=75),
     "fs05":dict(c=6,sp=5.5,fs=.05,g=12,rmin=.4,rt=75), "sp65":dict(c=6,sp=6.5,fs=0,g=12,rmin=.4,rt=75),
     "sp6":dict(c=6,sp=6.0,fs=0,g=12,rmin=.3,rt=75), "ramp":dict(c=6,sp=5.5,fs=0,g=12,rmin=.4,rt=75),
     "c5":dict(c=5,sp=5.5,fs=0,g=10,rmin=.3,rt=60), "g":dict(c=6,sp=5.5,fs=0,g=15,rmin=.3,rt=60)}
if __name__ == "__main__":
    ver = sys.argv[1]; n = int(sys.argv[2]); names = sys.argv[3:]
    with Pool(4) as p:
        for nm in names:
            rows = F.collect(p, ver, 2, n, D.ovr_for(ver, 2, V[nm]), [V[nm]["c"]], ver == "v0_5")
            print(ver, nm, f"[{len(rows)}]", F.curve(rows), flush=True)
