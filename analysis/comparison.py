"""Zestawienie wszystkich agentów v0.5 na tych samych ziarnach i tych samych metrykach.

    python -m analysis.comparison [--out results/porownanie_agentow_v0_5.md]

Agenci bazowi (random, evader, heuristic, plan, crown3) czytają stan gry wprost. Modele widzą tylko
obserwację (42 cechy): klony zachowania trzech agentów bazowych (rl.bc, 300 epizodów demonstracji na D2)
i PPO trenowane od zera przez 2 mln kroków (5 modeli, ziarna 0 do 4). Wszyscy grają ziarna 5000 do 5029
(30 epizodów na poziom trudności), więc epizody są te same. Plik wynikowy to tabela markdown.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from rl.env import ROOT

RESULTS = ROOT / "results"
BASELINES = RESULTS / "baseline_v0_5.csv"
PPO_RUNS = [RESULTS / f"ppo_v0_5_d2_e2_s{s}" / "eval.csv" for s in range(5)]
BC_AGENTS = ("heuristic", "plan", "crown3")
BC_RUNS = {a: RESULTS / f"bc_v0_5_d2_{a}" / "eval.csv" for a in BC_AGENTS}
BASELINE_AGENTS = ("random", "evader", "heuristic", "plan", "crown3")
DIFFICULTIES = (1, 2, 3)
# kolumna w CSV, nagłówek w tabeli szczegółów (D2)
DETAILS = (("ret", "zwrot"), ("score", "punkty"), ("seconds", "przeżycie [s]"), ("makes", "trafienia"),
           ("swishes", "swishe"), ("crowns", "korony"), ("hearts_lost", "utracone serca"))


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def groups():
    """Lista (etykieta, widzi, epizody) w kolejności tabeli."""
    base = read(BASELINES)
    out = [(a, "stan gry", [r for r in base if r["agent"] == a]) for a in BASELINE_AGENTS]
    out += [(f"BC {a}", "obserwacja", read(BC_RUNS[a])) for a in BC_AGENTS]
    out.append(("PPO 2 mln kroków", "obserwacja", [r for p in PPO_RUNS for r in read(p)]))
    return out


def mean(rows, difficulty, column):
    return float(np.mean([float(r[column]) for r in rows if int(r["difficulty"]) == difficulty]))


def count(rows, difficulty):
    return sum(1 for r in rows if int(r["difficulty"]) == difficulty)


def comma(x, digits=1):
    return f"{x:.{digits}f}".replace(".", ",")


def render():
    data = groups()
    lines = ["# Porównanie agentów v0.5, ziarna 5000 do 5029", "",
             "Agenci bazowi czytają stan gry, modele (BC i PPO) widzą tylko obserwację. Wszyscy grają te same ziarna.", "",
             "## Zwrot / przeżycie [s] na poziomach D1, D2, D3", "",
             "| agent | widzi | D1 | D2 | D3 | epizody na poziom |", "|---|---|---|---|---|---|"]
    for name, sees, rows in data:
        cells = [f"{comma(mean(rows, d, 'ret'))} / {mean(rows, d, 'seconds'):.0f}" for d in DIFFICULTIES]
        lines.append(f"| {name} | {sees} | {' | '.join(cells)} | {count(rows, 1)} |")
    lines += ["", "## D2, średnie z epizodu", "", "| agent | " + " | ".join(h for _, h in DETAILS) + " |",
              "|---|" + "---|" * len(DETAILS)]
    for name, _, rows in data:
        cells = [comma(mean(rows, 2, c)) for c, _ in DETAILS]
        lines.append(f"| {name} | {' | '.join(cells)} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zestawienie agentów v0.5 na tych samych ziarnach")
    ap.add_argument("--out", default=str(RESULTS / "porownanie_agentow_v0_5.md"))
    args = ap.parse_args(argv)
    text = render()
    Path(args.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
