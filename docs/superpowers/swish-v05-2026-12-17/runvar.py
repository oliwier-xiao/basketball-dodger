"""Pomiar wariantu: forki swisha (1000 ziaren od 7000, D2), forki korony (200 stanów od 11000), przeżycie plan/crown3 (100 ep. 7000+)."""
import sys, json, time, statistics as st
HERE = "/tmp/claude-1000/s/245051813575/scratchpad/swish05"
sys.path.insert(0, HERE); sys.path.insert(0, "/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/basketball-dodger")
from multiprocessing import Pool
from analysis.common import modules, run_episode, base_agent, mean_sem
from analysis import forks
import probe, variants

def swish_v(a):
    variant, args = a
    variants.apply(modules("v0_5"), variant)
    return probe.job(args)
def crown_v(a):
    variant, args = a
    variants.apply(modules("v0_5"), variant)
    return forks.crown_job(args)
def surv_v(a):
    variant, agent, seed = a
    mod = modules("v0_5"); variants.apply(mod, variant)
    r = run_episode(mod, 2, seed, base_agent(mod, agent, seed))
    return dict(agent=agent, seed=seed, ret=r["ret"], sec=r["sec"], died=r["died"], sw=r["stats"]["swishes"])

if __name__ == "__main__":
    variant = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else "all"
    res = {}
    t0 = time.time()
    with Pool(12) as p:
        if what in ("all", "swish"):
            jobs = [(variant, ("v0_5", 2, 7000 + s, True, 4, {})) for s in range(1000)]
            res["swish"] = [r for rs in p.map(swish_v, jobs, chunksize=4) for r in rs]
        if what in ("all", "crown"):
            jobs = [(variant, ("v0_5", 2, 11000 + s, True)) for s in range(200)]
            res["crown"] = [r for rs in p.map(crown_v, jobs, chunksize=2) for r in rs]
        if what in ("all", "surv"):
            jobs = [(variant, ag, 7000 + s) for ag in ("plan", "crown3") for s in range(100)]
            res["surv"] = p.map(surv_v, jobs, chunksize=2)
    json.dump(res, open(f"{HERE}/var_{variant}.json", "w"))
    print(variant, {k: len(v) for k, v in res.items()}, f"{time.time()-t0:.0f}s")
