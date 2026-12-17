import sys
from multiprocessing import Pool
import tl
from swfork import VARIANTS
SEEDS = list(range(5000, 5100))
if __name__ == "__main__":
    ds = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [2]
    with Pool(16) as p:
        for ver in ("v0_2", "v0_3", "v0_4", "v0_5"):
            for d in ds:
                for name, v in VARIANTS.items():
                    row = []
                    for an, spec in (("heur", ("heur", dict(plan=(ver == "v0_5")))), ("bait-aim", ("bait", dict(crown_mode="ignore", aim=True, charge_safe=0.0, plan=(ver == "v0_5"), sigma=15.0))), ("evader", "evader")):
                        R = p.map(tl.job_ep, [(ver, d, s, spec, v) for s in SEEDS])
                        ch = sum(r["charged"] for r in R) or 1
                        row.append(f"{an}: ret={tl.ms(r['ret'] for r in R)} med={tl.med(r['sec'] for r in R):.0f}s sw/ch={sum(r['swishes'] for r in R)/ch:.0%} rim/ep={sum(r.get('rim_outs',0) for r in R)/len(R):.1f} mk={tl.ms(r['makes'] for r in R)}" if an != "evader" else f"evader ret={tl.ms(r['ret'] for r in R)} med={tl.med(r['sec'] for r in R):.0f}s")
                    print(f"{ver} D{d} {name:7s} | " + " | ".join(row), flush=True)
