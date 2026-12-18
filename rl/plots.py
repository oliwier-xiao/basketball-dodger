"""Wykresy do raportu w Raport/fig/.

    python -m rl.plots

stara_gra_krzywa_uczenia.pdf: zwrot PPO na v0_5 D2 w funkcji liczby kroków, średnia z trzech ziaren,
pasmo od najgorszego do najlepszego ziarna. Linie odniesienia to heurystyka i plan na tych
samych ziarnach co walidacja (9000..9019, results/stara_gra/baseline_v0_5_val.csv).

stara_gra_porownanie_agentow.pdf: PPO i agenci bazowi na D1, D2 i D3, ziarna 5000..5029. Słupek to średni
zwrot, wąsy to odchylenie standardowe po epizodach, kropki to średnie trzech modeli PPO.

krzywa_uczenia.pdf: to samo co stara_gra_krzywa_uczenia.pdf, ale dla obecnej gry (po rewizji 2026-12-17):
pięć treningów results/ppo_v0_5_d2_e2_s{0..4} i linie odniesienia heurystyki, planu i crown3 z
results/baseline_v0_5_val.csv.
"""
import argparse
import csv
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.figure import Figure

from rl.env import ROOT

# wyniki starej gry (przed rewizją 2026-12-17): treningi PPO powstały na niej
OLD = ROOT / "results" / "stara_gra"
RUNS = [OLD / f"ppo_v0_5_d2_s{s}" for s in range(3)]
BASELINES = OLD / "baseline_v0_5.csv"
BASELINES_VAL = OLD / "baseline_v0_5_val.csv"
DIFFICULTIES = (1, 2, 3)
TRAIN_DIFFICULTY = 2

# paleta Okabe-Ito, czytelna przy zaburzeniach widzenia barw
AGENTS = {"random": ("losowy", "#999999"), "evader": ("unikający", "#CC79A7"),
          "heuristic": ("heurystyka", "#E69F00"), "plan": ("plan", "#009E73")}
# obecna gra: pięć treningów po 2 mln kroków (python -m rl.train --steps 2000000 --seed S --name ppo_v0_5_d2_e2_sS)
NEW = ROOT / "results"
NEW_RUNS = [NEW / f"ppo_v0_5_d2_e2_s{s}" for s in range(5)]
NEW_BASELINES_VAL = NEW / "baseline_v0_5_val.csv"
CROWN3 = ("crown3", "#D55E00")
PPO_COLOR = "#0072B2"
TRAIN_COLOR = "#56B4E9"
Y_LABEL = "zwrot z epizodu [suma nagród]"


def comma(value, pos=None):
    """Liczba z przecinkiem dziesiętnym, do podziałek i legendy."""
    return f"{value:g}".replace(".", ",")


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def curves(filename, runs=RUNS):
    """Kroki wspólne dla wszystkich ziaren i tablica zwrotów [ziarno, punkt]."""
    per_run = [{int(r["steps"]): float(r["ep_return"]) for r in read_csv(run / filename) if r["ep_return"]}
               for run in runs]
    steps = sorted(set.intersection(*(set(p) for p in per_run)))
    return np.array(steps), np.array([[p[s] for s in steps] for p in per_run])


def returns(rows, difficulty, agent=None):
    return [float(r["ret"]) for r in rows
            if int(r["difficulty"]) == difficulty and agent in (None, r["agent"])]


def learning_curve(runs=RUNS, baselines_val=BASELINES_VAL, lines=(("heuristic", "--"), ("plan", ":"))):
    fig = Figure(figsize=(6.3, 3.8), layout="constrained")
    ax = fig.subplots()
    for filename, label, color, marker in (
            ("curve.csv", "PPO w treningu (akcje losowane)", TRAIN_COLOR, None),
            ("validation.csv", "PPO na walidacji (akcje deterministyczne)", PPO_COLOR, "o")):
        steps, ret = curves(filename, runs)
        x = steps / 1e6
        ax.fill_between(x, ret.min(axis=0), ret.max(axis=0), color=color, alpha=0.2, linewidth=0)
        ax.plot(x, ret.mean(axis=0), color=color, marker=marker, markersize=3.5, linewidth=1.4, label=label)

    val = read_csv(baselines_val)
    for agent, style in lines:
        name, color = AGENTS.get(agent, CROWN3)
        level = np.mean(returns(val, TRAIN_DIFFICULTY, agent))
        ax.axhline(level, color=color, linestyle=style, linewidth=1.6, label=f"{name} na walidacji ({comma(round(level, 1))})")

    ax.set_xlabel("kroki agenta [mln]")
    ax.set_ylabel(Y_LABEL)
    ax.set_xlim(left=0)
    ax.xaxis.set_major_formatter(comma)
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right", fontsize=8, title=f"v0.5, D2; średnia i zakres (min, max) z {len(runs)} ziaren", title_fontsize=8)
    return fig


def comparison():
    base = read_csv(BASELINES)
    ppo_runs = [read_csv(run / "eval.csv") for run in RUNS]
    fig = Figure(figsize=(6.3, 3.8), layout="constrained")
    ax = fig.subplots()
    x = np.arange(len(DIFFICULTIES))
    names = [*AGENTS, "ppo"]
    width = 0.8 / len(names)
    for i, agent in enumerate(names):
        pos = x + (i - (len(names) - 1) / 2) * width
        if agent == "ppo":
            label, color = "PPO (trening na D2)", PPO_COLOR
            episodes = [[ret for run in ppo_runs for ret in returns(run, d)] for d in DIFFICULTIES]
        else:
            label, color = AGENTS[agent]
            episodes = [returns(base, d, agent) for d in DIFFICULTIES]
        ax.bar(pos, [np.mean(e) for e in episodes], width, yerr=[np.std(e) for e in episodes],
               color=color, label=label, error_kw=dict(linewidth=0.8, capsize=2))
    # ostatnia pętla zostawiła w pos pozycje słupków PPO
    for run in ppo_runs:
        ax.plot(pos, [np.mean(returns(run, d)) for d in DIFFICULTIES], "o", color="white",
                markeredgecolor="black", markersize=3, markeredgewidth=0.7)

    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x, [f"D{d}" for d in DIFFICULTIES])
    ax.set_xlabel("poziom trudności")
    ax.set_ylabel(Y_LABEL)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8, title="v0.5, 30 epizodów; wąsy: odch. std.\nkropki: średnie 3 modeli PPO", title_fontsize=8)
    return fig


def new_learning_curve():
    return learning_curve(NEW_RUNS, NEW_BASELINES_VAL, (("heuristic", "--"), ("plan", ":"), ("crown3", "-.")))


FIGURES = {"stara_gra_krzywa_uczenia.pdf": learning_curve, "stara_gra_porownanie_agentow.pdf": comparison,
           "krzywa_uczenia.pdf": new_learning_curve}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Wykresy PDF do raportu z plików w results/")
    ap.add_argument("--out", default=str(ROOT / "Raport" / "fig"))
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    matplotlib.rcParams["pdf.fonttype"] = 42  # czcionki TrueType, tekst w PDF da się zaznaczać
    for filename, draw in FIGURES.items():
        # bez daty utworzenia te same dane dają ten sam plik
        draw().savefig(out / filename, metadata={"CreationDate": None})
        print(out / filename)


if __name__ == "__main__":
    main()
