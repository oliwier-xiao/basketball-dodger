"""Polityki zdegenerowane: czy da się wygrać samymi koronami albo samymi koszami.

    python -m analysis.degen v0_5 --difficulty 2 --episodes 60 --seed0 5000

Protokół z spike-2026-12-17/degen.py: ten sam zestaw ziaren dla każdej polityki, zwrot epizodu
(średnia i SEM). Polityki: tylko korony (nigdy nie rzuca), tylko kosze (ignoruje korony),
zawsze łap od razu i crown3 jako punkt odniesienia. Kryterium akceptacji: żadna z trzech
pierwszych nie bije crown3. Dotyczy v0.4 i v0.5 (wcześniej nie ma korony).
"""
import argparse
from multiprocessing import Pool

from rl.env import release_name

from analysis.common import Farmer, base_agent, mean_sem, modules, run_episode

POLICIES = {"tylko korony": "crowns", "tylko kosze": "shots", "zawsze łap od razu": "always"}
CROWN3 = "crown3"


def episode_job(args):
    release, difficulty, seed, policy = args
    mod = modules(release)
    agent = base_agent(mod, "crown3", seed) if policy == CROWN3 else Farmer(mod, seed, kind=POLICIES[policy])
    return run_episode(mod, difficulty, seed, agent)["ret"]


def degen(release, difficulty=2, n=60, seed0=5000, workers=4):
    """Zwrot (średnia, SEM) z n epizodów na ziarnach seed0 + i dla trzech polityk i crown3."""
    release = release_name(release)
    if release not in ("v0_4", "v0_5"):
        raise ValueError("polityki korony mają sens od v0_4")
    out = {}
    with Pool(workers) as p:
        for policy in (*POLICIES, CROWN3):
            rets = p.map(episode_job, [(release, difficulty, seed0 + s, policy) for s in range(n)])
            out[policy] = mean_sem(rets)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("release", choices=("v0_4", "v0_5"))
    ap.add_argument("--difficulty", type=int, default=2)
    ap.add_argument("--episodes", type=int, default=60)
    ap.add_argument("--seed0", type=int, default=5000)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    res = degen(a.release, a.difficulty, a.episodes, a.seed0, a.workers)
    ref = res[CROWN3][0]
    for name, (m, s) in res.items():
        flag = "" if name == CROWN3 else ("  BIJE crown3" if m > ref else "")
        print(f"{a.release} D{a.difficulty} {name:20s} zwrot {m:8.2f}±{s:.2f}{flag}")


if __name__ == "__main__":
    main()
