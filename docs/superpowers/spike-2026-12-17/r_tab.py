import sys
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5100))
RULES = {"R1": {}, "R2": {"BONK_ON_MAKE": True, "SWISH_BONKS": 2}}
if __name__ == "__main__":
    with Pool(16) as p:
        for ver in sys.argv[1:]:
            for d in (1, 2, 3):
                for rn, ovr in RULES.items():
                    row = []
                    for an, spec in (("heur", ("heur", dict(plan=(ver == "v0_5")))), ("evader", "evader")):
                        R = p.map(tl.job_ep, [(ver, d, s, spec, ovr) for s in SEEDS])
                        row.append(f"{an} ret={tl.ms(r['ret'] for r in R)} med={tl.med(r['sec'] for r in R):.0f}s dead={sum(r['died'] for r in R)/100:.0%} mk={tl.ms(r['makes'] for r in R)} bonks={tl.ms(r['bonks'] for r in R)}" if an=="heur" else f"evader {tl.ms(r['ret'] for r in R)} {tl.med(r['sec'] for r in R):.0f}s")
                    print(f"{ver} D{d} {rn} | " + " | ".join(row), flush=True)
