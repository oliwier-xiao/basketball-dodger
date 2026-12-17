"""Ocena agentów bazowych: N epizodów na każdy poziom trudności, stałe ziarna.

    python evaluate.py --episodes 30
    python evaluate.py --agents heuristic --difficulties 3 --csv results.csv
"""
import argparse
import csv
import statistics
import time

from basketball_dodger import config as C
from basketball_dodger.baselines import AGENTS
from basketball_dodger.game import Game


def run_episode(agent_name, difficulty, seed):
    game = Game(difficulty)
    game.reset(seed)
    agent = AGENTS[agent_name](seed)
    total = 0.0
    while True:
        _, reward, terminated, truncated, info = game.step(agent.act(game))
        total += reward
        if terminated or truncated:
            return dict(ret=total, score=game.score, seconds=game.ticks * C.DT, steps=game.steps, **info["stats"])


def mean_sd(xs):
    return statistics.mean(xs), (statistics.pstdev(xs) if len(xs) > 1 else 0.0)


def main():
    ap = argparse.ArgumentParser(description=f"Baseline Basketball Dodger {C.RELEASE}")
    ap.add_argument("--episodes", type=int, default=30)
    ap.add_argument("--agents", default=",".join(AGENTS))
    ap.add_argument("--difficulties", default="1,2,3")
    ap.add_argument("--seed0", type=int, default=5000, help="ziarna: seed0, seed0+1, ...")
    ap.add_argument("--csv", default=None, help="zapisz każdy epizod do pliku CSV")
    args = ap.parse_args()

    rows, t0, steps = [], time.time(), 0
    print(f"Basketball Dodger {C.RELEASE}, {args.episodes} epizodów, ziarna {args.seed0}..{args.seed0 + args.episodes - 1}\n")
    print("| agent | trudność | zwrot | punkty | przeżycie [s] | trafienia | swishe | rim outy | korony | OUT fala | OUT KING | maks. seria | utracone serca |")
    print("|---" * 13 + "|")
    for name in args.agents.split(","):
        for d in [int(x) for x in args.difficulties.split(",")]:
            eps = [run_episode(name, d, args.seed0 + i) for i in range(args.episodes)]
            for i, e in enumerate(eps):
                rows.append(dict(agent=name, difficulty=d, seed=args.seed0 + i, **e))
            steps += sum(e["steps"] for e in eps)
            r, s, v = (mean_sd([e[k] for e in eps]) for k in ("ret", "score", "seconds"))
            mk = statistics.mean(e["makes"] for e in eps)
            sw, ro, cr, ow, ok, ms = (statistics.mean(e[k] for e in eps)
                                      for k in ("swishes", "rim_outs", "crowns", "outs_wave", "outs_king", "max_streak"))
            hl = statistics.mean(e["hearts_lost"] for e in eps)
            print(f"| {name} | D{d} | {r[0]:.1f} ± {r[1]:.1f} | {s[0]:.0f} ± {s[1]:.0f} | {v[0]:.0f} ± {v[1]:.0f} "
                  f"| {mk:.1f} | {sw:.1f} | {ro:.1f} | {cr:.1f} | {ow:.1f} | {ok:.1f} | {ms:.1f} | {hl:.1f} |")
    dt = time.time() - t0
    print(f"\n{steps} kroków agenta w {dt:.1f} s ({steps / dt:.0f} kroków/s)")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"zapisano {len(rows)} epizodów do {args.csv}")


if __name__ == "__main__":
    main()
