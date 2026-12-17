import sys
from multiprocessing import Pool
import tl
SEEDS = list(range(5000, 5060))
if __name__ == "__main__":
    with Pool(16) as p:
        for ver in ("v0_2", "v0_3", "v0_4", "v0_5"):
            for d in (1, 2, 3):
                for tag, v in (("OLD", "old/" + ver), ("NEW", ver)):
                    row = []
                    specs = [("random", "random"), ("evader", "evader"), ("heur", "heur")] + ([("bait", ("bait", {}))] if tag == "NEW" and ver in ("v0_4", "v0_5") else [])
                    for name, spec in specs:
                        R = p.map(tl.job_ep, [(v, d, s, spec, None) for s in SEEDS])
                        row.append(f"{name} {tl.ms(r['ret'] for r in R)} / {tl.med(r['sec'] for r in R):.0f}s / dead {sum(r['died'] for r in R)/60:.0%}")
                    print(f"{ver} D{d} {tag} | " + " | ".join(row), flush=True)
