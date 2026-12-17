import json, statistics as st
from multiprocessing import Pool
import diff_lib as D, cand, crowd_forks as F, swfork as S
import sys
LV = cand.C[sys.argv[1]]
def rowfmt(ver, d, nm, R):
    return dict(med=st.median(r[1] for r in R), ret=st.mean(r[0] for r in R), sem=st.pstdev([r[0] for r in R]) / len(R) ** .5, died=st.mean(r[2] for r in R))
if __name__ == "__main__":
    out = {}
    with Pool(4) as p:
        for ver in D.VERS:
            for d in (1, 2, 3):
                for nm in D.names(ver) + ["evader", "random"]:
                    R = p.map(D.ep, [(ver, d, 5000 + s, LV[d], nm) for s in range(100)])
                    x = rowfmt(ver, d, nm, R); out[f"{ver} D{d} {nm}"] = x
                    print(f"{ver} D{d} {nm:9s} med={x['med']:6.1f} ret={x['ret']:7.2f}±{x['sem']:.2f} died={x['died']:.2f}", flush=True)
        json.dump(out, open(f"res_final_eps_{sys.argv[1]}.json", "w"))
        for ver in ("v0_4", "v0_5"):
            rows = F.collect(p, ver, 2, 400, D.ovr_for(ver, 2, LV[2]), [6], ver == "v0_5")
            json.dump(rows, open(f"forks_final_{sys.argv[1]}_{ver}.json", "w"))
            print("CROWN", ver, f"[{len(rows)}]", F.curve(rows), flush=True)
        for ver in ("v0_2", "v0_3", "v0_4", "v0_5"):
            res = p.map(S.job, [(ver, 9000 + s, D.ovr_for(ver, 2, LV[2]), ver == "v0_5", 4) for s in range(300)])
            S.report(f"SWISH {ver}", [x for r in res for x in r])
