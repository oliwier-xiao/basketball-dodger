import sys
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    with Pool(16) as p:
        for ver in ("v0_4", "v0_5"):
            for d in (1, 2, 3):
                for name, spec in (("heur", "heur"), ("bait", ("bait", {}))):
                    R = p.map(tl.job_ep, [(ver, d, s, spec, None) for s in SEEDS])
                    o = sum(r["outs"] for r in R); on = sum(r["outs_new"] for r in R)
                    print(f"{ver} D{d} {name:5s} sec med={tl.med(r['sec'] for r in R):3.0f} (q25={sorted(r['sec'] for r in R)[15]:.0f}) appear={tl.ms(r['appear'] for r in R)} appear>=3: {sum(r['appear']>=3 for r in R)/60:.0%} crowns={tl.ms(r['crowns'] for r in R)} outs={tl.ms(r['outs'] for r in R)} outs_new={on/max(o,1):.1%} time n>=3: {tl.ms(r['f3'] for r in R)} n>=5: {tl.ms(r['f5'] for r in R)} hearts={tl.ms(r['hearts_lost'] for r in R)}", flush=True)
