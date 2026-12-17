import sys, json, statistics as st
from multiprocessing import Pool
import crowd_forks as F, variants as VV
if __name__=="__main__":
    with Pool(4) as p:
        for nm in sys.argv[1:]:
            rows=F.collect(p,"v0_5",2,150,VV.ovr(nm),[6],True)
            print(nm)
            for lo,hi in ((1,2),(3,4),(5,7),(8,9),(10,12),(13,99)):
                L=[r for r in rows if lo<=r[0]<=hi]
                if not L: continue
                for a in ("catch","bait"):
                    f=lambda k: st.mean(r[5][a][k] for r in L)
                    print(f" n{lo}-{hi} N={len(L)} {a}: crowned {f('cr'):.2f} outs_wave {f('ow'):.2f} outs_king {f('ok'):.2f}")
