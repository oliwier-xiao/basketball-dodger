"""Rysunki do raportu w Raport/fig/ (styl jak w rl/plots.py).

    python -m analysis.figures [--out Raport/fig] [--episodes 50]

korona_decyzja.pdf: z lewej wartość korony z forków (zwab minus ignoruj, D2, ziarna 11000+) wg liczby
mooków, v0.4 i v0.5, średnia i SEM; z prawej P(agent idzie po koronę | n) dla PPO CR (trening
z tłumu) i PPO BC+RL z rundy 4, z ocen w tłumie (start w 70 s) i od początku gry, ze wzorem z
docs/.../round5/analyze_gen.py (n obcięte od góry do 10).

swish_decyzja.pdf: swish minus tap wg liczby mooków w 110 px i wg odległości do najbliższego mooka,
v0.2 do v0.5, średnia i SEM z forków uzupełniających (results/rewizja_2026-12-17/forks_swish_1000.json).

presja.pdf: średnia liczba mooków na planszy w czasie, heurystyka na D2, ziarna 7000+, stara gra
(v0_5 z commita 9e69882, wyeksportowany do katalogu tymczasowego) i nowa gra (v0_5 z repo).

ewolucja_ppo.pdf: zwrot i przeżycie PPO w kolejnych rundach, liczby z
docs/superpowers/ewolucja-srodowiska-2026-12-17.md i raportów, które cytuje.
"""
import argparse
import csv
import importlib
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from rl.env import ROOT
from rl.plots import comma as _comma

from analysis.common import modules
from analysis.forks import CROWN_BINS, crown_curve, swish_curve, swish_curve_nearest

RESULTS = ROOT / "results" / "rewizja_2026-12-17"
PPO_DIR = ROOT / "docs" / "superpowers" / "ppo-tests-2026-12-17"
EVE = PPO_DIR / "round5" / "evE"
EVD = PPO_DIR / "round4" / "evD"

# kolory wydań, te same na wszystkich rysunkach (paleta Okabe-Ito jak w rl/plots.py)
RELEASE_COLORS = {"v0_2": "#56B4E9", "v0_3": "#009E73", "v0_4": "#D55E00", "v0_5": "#0072B2"}
RELEASE_MARKERS = {"v0_2": "o", "v0_3": "s", "v0_4": "^", "v0_5": "D"}
OLD_COLOR = "#999999"
HEURISTIC_COLOR = "#E69F00"
FONT = 9
# Rysunki wstawiam na \textwidth = 14 cm = 5,5 in (geometry 3,5 cm marginesy), więc szerokość 5,5 in daje skalę 1:1
# i czcionki 8 do 9 pt zostają 8 do 9 pt na wydruku.
WIDTH = 5.5
ONE_PANEL = (WIDTH, 3.2)

# P(idzie po koronę | n): pliki *_crown.csv. Tłum od 70 s (b_*) i start od zera (a_*, runda 4 dla BC+RL).
CROWD_FILES = [EVE / f"b_{k}_s{s}_crown.csv" for k in ("CR_T20", "bcrl_T20") for s in (0, 1)] \
    + [EVE / "b_base_crown.csv"]
START_FILES = [EVE / f"a_CR_T20_s{s}_crown.csv" for s in (0, 1)] \
    + [EVD / f"bcrl_T20_s{s}_crown.csv" for s in (0, 1)] + [EVD / "base_T20_crown.csv"]
N_CAP = 10          # kubełek 10+ jak w analyze_gen.py
GO_MIN_N = 8        # mniej decyzji w kubełku: bez punktu


def comma(value, pos=None):
    """Przecinek dziesiętny i prawdziwy minus na podziałkach."""
    return _comma(value, pos).replace("-", "\u2212")


def style(ax, grid="y"):
    ax.grid(axis=grid, alpha=0.3)
    ax.tick_params(labelsize=FONT)
    ax.xaxis.label.set_size(FONT)
    ax.yaxis.label.set_size(FONT)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ P(idzie po koronę | n)

def crown_go_table(paths):
    """{agent: {n: (P(go), liczność)}} z plików *_crown.csv; agent bez przyrostka _sN (ziarna treningu
    łączone), n obcięte do N_CAP, jak grp i nb w round5/analyze_gen.py. Klucz "all" to cały agent."""
    cells = defaultdict(lambda: defaultdict(list))
    for path in paths:
        for row in read_csv(path):
            agent = row["agent"]
            if len(agent) > 3 and agent[-3:-1] == "_s" and agent[-1].isdigit():
                agent = agent[:-3]
            go = float(row["go"])
            cells[agent][min(int(row["n"]), N_CAP)].append(go)
            cells[agent]["all"].append(go)
    return {a: {n: (float(np.mean(v)), len(v)) for n, v in by_n.items()} for a, by_n in cells.items()}


def binom_sem(p, n):
    return math.sqrt(p * (1 - p) / n) if n > 1 else 0.0


# ------------------------------------------------------------------ korona

def _curve_points(curve):
    x, m, s = [], [], []
    for i, (label, (mean, sem, n)) in enumerate(curve.items()):
        if not math.isnan(mean):
            x.append(i), m.append(mean), s.append(sem)
    return np.array(x), np.array(m), np.array(s)


def crown_decision():
    fig = Figure(figsize=(WIDTH, 3.7), layout="constrained")
    left, right = fig.subplots(1, 2)

    labels = [b[0].replace("-", "–") for b in CROWN_BINS]
    for release, dx in (("v0_4", -0.08), ("v0_5", 0.08)):
        rows = json.loads((RESULTS / f"forks_crown_{release}.json").read_text(encoding="utf-8"))
        x, m, s = _curve_points(crown_curve(rows))
        left.errorbar(x + dx, m, yerr=s, color=RELEASE_COLORS[release], marker=RELEASE_MARKERS[release],
                      markersize=4, linewidth=1.3, capsize=2, label=f"forki {release_label(release)}, {len(rows)} stanów")
    left.axhline(0, color="black", linewidth=0.8)
    left.set_xticks(range(len(labels)), labels)
    left.set_xlabel("liczba mooków na planszy $n$")
    left.set_ylabel("zwab minus ignoruj [zwrot, 25 s]")
    left.set_title("Wartość korony (D2)\n ", fontsize=FONT)
    left.yaxis.set_major_formatter(comma)
    style(left)

    crowd = crown_go_table(CROWD_FILES)
    start = crown_go_table(START_FILES)
    series = (("CR_T20", "PPO CR (trening z tłumem)", RELEASE_COLORS["v0_5"], "o", "-"),
              ("bcrl_T20", "PPO BC+RL (runda 4)", OLD_COLOR, "s", "-"),
              ("heur_crown3", "heurystyka crown3", "black", None, ":"))
    for agent, label, color, marker, ls in series:
        pooled = defaultdict(lambda: [0.0, 0])          # pozycja kubełka -> [suma trafień, liczność]
        for table in (crowd, start):
            for n, (p, cnt) in table.get(agent, {}).items():
                if n != "all":
                    pooled[go_position(n)][0] += p * cnt
                    pooled[go_position(n)][1] += cnt
        pos = np.array([k for k in sorted(pooled) if pooled[k][1] >= GO_MIN_N])
        ps = np.array([pooled[k][0] / pooled[k][1] for k in pos])
        se = np.array([binom_sem(p, pooled[k][1]) for p, k in zip(ps, pos)])
        right.errorbar(pos, ps, yerr=se, color=color, marker=marker, linestyle=ls, markersize=4,
                       linewidth=1.3, capsize=2, label=label)
    right.set_ylim(0, 1.05)
    right.set_xticks(range(len(labels)), labels)
    right.set_xlabel("liczba mooków na planszy $n$")
    right.set_ylabel("P(agent idzie po koronę)")
    right.yaxis.set_major_formatter(comma)
    right.set_title("Zachowanie agentów\noceny z tłumu i od startu, połączone", fontsize=FONT)
    style(right)
    for ax in (left, right):          # przy szerokości 5,5 in podziałki 8–9 i 10+ zlewają się w 9 pt
        ax.tick_params(axis="x", labelsize=8)
    handles = [*left.get_legend_handles_labels()[0], *right.get_legend_handles_labels()[0]]
    names = [*left.get_legend_handles_labels()[1], *right.get_legend_handles_labels()[1]]
    fig.legend(handles, names, loc="outside lower center", ncol=3, fontsize=8, frameon=False)
    return fig


def release_label(release):
    return "v" + release[1:].replace("_", ".")


def go_position(n):
    """Pozycja kubełka n (1 do 10, 10 oznacza 10+) na osi wspólnej z lewym panelem; 8 i 9 wpadają do kubełka 8–9."""
    return {8: 7, 9: 7, 10: 8}.get(n, n - 1)


# ------------------------------------------------------------------ swish

def swish_decision():
    data = json.loads((RESULTS / "forks_swish_1000.json").read_text(encoding="utf-8"))
    fig = Figure(figsize=(WIDTH, 3.6), layout="constrained")
    left, right = fig.subplots(1, 2, sharey=True)
    for ax, fn, xlabel, title in (
            (left, swish_curve, "liczba mooków w promieniu 110 px", "Wg liczby mooków w 110 px"),
            (right, swish_curve_nearest, "odległość do najbliższego mooka [px]", "Wg odległości do najbliższego mooka")):
        for i, release in enumerate(data):
            curve = fn(data[release])
            x, m, s = _curve_points(curve)
            ax.errorbar(x + (i - 1.5) * 0.07, m, yerr=s, color=RELEASE_COLORS[release],
                        marker=RELEASE_MARKERS[release], markersize=4, linewidth=1.2, capsize=2,
                        label=f"{release_label(release)}, {len(data[release])} stanów")
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(range(len(curve)), [k.replace("-", "–") for k in curve])
        ax.set_xlabel(xlabel)
        ax.set_title(title, fontsize=FONT)
        ax.yaxis.set_major_formatter(comma)
        style(ax)
    left.set_ylabel("swish minus tap [zwrot, 5 s]")
    handles, names = left.get_legend_handles_labels()
    fig.legend(handles, names, loc="outside lower center", ncol=2, fontsize=8, frameon=False)
    return fig


# ------------------------------------------------------------------ presja

OLD_RELEASE_REF = "9e69882"      # stan przed rewizją; main może się przesunąć


def load_old_release(directory):
    """Stara gra: pakiet basketball_dodger z katalogu v0_5 wyeksportowanego z commita 9e69882, czyli stanu przed rewizją (po ścieżce,
    pod nazwą basketball_dodger_stara, jak rl.env.load_release). Zwraca (game, config, baselines)."""
    pkg_dir = Path(directory) / "v0_5" / "basketball_dodger"
    name = "basketball_dodger_stara"
    spec = importlib.util.spec_from_file_location(name, pkg_dir / "__init__.py",
                                                  submodule_search_locations=[str(pkg_dir)])
    pkg = importlib.util.module_from_spec(spec)
    sys.modules[name] = pkg
    spec.loader.exec_module(pkg)
    return tuple(importlib.import_module(f"{name}.{m}") for m in ("game", "config", "baselines"))


def export_old_release(directory):
    """git archive 9e69882 v0_5 | tar -x -C directory (OLD_RELEASE_REF)"""
    archive = subprocess.run(["git", "archive", OLD_RELEASE_REF, "v0_5"], cwd=ROOT, check=True,
                             capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(directory)], input=archive, check=True)


def mooks_over_time(game, config, baselines, difficulty, seeds, horizon_s):
    """Macierz [epizod, sekunda]: liczba mooków na planszy w końcu każdej sekundy, NaN po końcu epizodu."""
    per_s = round(1 / (config.DT * config.FRAME_SKIP))
    out = np.full((len(seeds), horizon_s), np.nan)
    for i, seed in enumerate(seeds):
        g = game.Game(difficulty, seed)
        agent = baselines.AGENTS["heuristic"](seed)
        steps = 0
        while True:
            _, _, te, tr, _ = g.step(agent.act(g))
            steps += 1
            if steps % per_s == 0 and steps // per_s <= horizon_s:
                out[i, steps // per_s - 1] = len(g.chasers)
            if te or tr or steps // per_s >= horizon_s:
                break
    return out


def pressure(episodes=50, seed0=7000, difficulty=2, horizon_s=120, min_alive=10):
    seeds = list(range(seed0, seed0 + episodes))
    with tempfile.TemporaryDirectory() as tmp:
        export_old_release(tmp)
        old_game, old_config, old_baselines = load_old_release(tmp)
        old = mooks_over_time(old_game, old_config, old_baselines, difficulty, seeds, horizon_s)
        # sufit starej gry to diff["chasers"]: stała liczba mooków przez cały epizod
        old_ceiling = old_config.DIFFICULTIES[difficulty]["chasers"]
    mod = modules("v0_5")
    new = mooks_over_time(mod.game, mod.config, mod.baselines, difficulty, seeds, horizon_s)
    fig = Figure(figsize=ONE_PANEL, layout="constrained")
    ax = fig.subplots()
    t_max = 0
    for label, data, color in (("stara gra", old, OLD_COLOR), ("nowa gra (v0.5)", new, RELEASE_COLORS["v0_5"])):
        alive = (~np.isnan(data)).sum(axis=0)
        # tylko sekundy, w których trwa jeszcze co najmniej min_alive epizodów
        upto = int(np.max(np.nonzero(alive >= min(min_alive, len(seeds)))[0], initial=0)) + 1
        t = np.arange(1, upto + 1)
        mean = np.nanmean(data[:, :upto], axis=0)
        sem = np.nanstd(data[:, :upto], axis=0) / np.sqrt(alive[:upto])
        ax.fill_between(t, mean - sem, mean + sem, color=color, alpha=0.2, linewidth=0)
        ax.plot(t, mean, color=color, linewidth=1.6, label=label)
        t_max = max(t_max, upto)
    ax.axhline(old_ceiling, color=OLD_COLOR, linestyle="--", linewidth=1.2,
               label=f"sufit starej gry ({old_ceiling} mooki)")
    ax.set_xlabel("czas od początku epizodu [s]")
    ax.set_ylabel("liczba mooków na planszy")
    ax.set_xlim(0, t_max + 1)
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(comma)
    ax.legend(fontsize=8, loc="upper left", frameon=False, title=f"heurystyka, D2, {episodes} epizodów;\nśrednia i pasmo niepewności średniej", title_fontsize=8, alignment="left")
    style(ax)
    return fig


# ------------------------------------------------------------------ ewolucja PPO

# (wiersz, agent, zwrot, przeżycie [s], rodzaj); liczby z docs/superpowers/ewolucja-srodowiska-2026-12-17.md,
# sekcje 0 do 7. Brak punktu = brak liczby w raportach (runda 3 nie miała pełnej oceny PPO).
EVOLUTION = [
    ("stara gra, 2 mln", [("PPO", 24.1, 22, "ppo"), ("heurystyka", 22.7, 46, "ref")]),
    ("runda 1, 2 mln", [("PPO V0", 33.9, 26, "ppo"), ("crown3", 37.3, 83, "ref")]),
    ("runda 2, 10 mln", [("PPO L0", 46.8, 35, "ppo"), ("PPO L2", 49.7, 45, "ppo")]),
    ("runda 4, 10 mln", [("od zera", 42.3, 33, "ppo"), ("BC+RL", 75.8, 59, "ppo"), ("crown3", 29.3, 73, "ref")]),
    ("runda 5, od początku", [("FT", 74.4, 64, "ppo"), ("CR", 50.1, 45, "ppo"), ("crown3", 29.3, 73, "ref")]),
    ("runda 5, start z tłumu", [("BC+RL", 6.7, 19, "ppo"), ("FT", 18.4, 34, "ppo"), ("CR", 18.3, 43, "ppo"),
                                ("crown3", 8.0, 37, "ref")]),
]
EVO_STYLE = {"ppo": (RELEASE_COLORS["v0_5"], "o"), "ref": (HEURISTIC_COLOR, "X")}


STEP = 0.2               # odstęp pionowy podwierszy w jednostkach osi y (ok. 10 pt)


def ppo_evolution():
    fig = Figure(figsize=(WIDTH, 5.2), layout="constrained")
    ax_r, ax_s = fig.subplots(1, 2, sharey=True)
    ys = np.arange(len(EVOLUTION))[::-1]
    for ax, idx in ((ax_r, 1), (ax_s, 2)):
        for y, (_, points) in zip(ys, EVOLUTION):
            # każdy agent w osobnym podwierszu pod poprzednim, w kolejności rosnącej wartości;
            # etykieta po prawej od punktu, więc markery i napisy się nie pokrywają
            ordered = sorted(points, key=lambda p: p[idx])
            n = len(ordered)
            for k, (name, *vals, kind) in enumerate(ordered):
                val = vals[idx - 1]
                color, marker = EVO_STYLE[kind]
                yy = y + ((n - 1) / 2 - k) * STEP
                ax.plot(val, yy, marker=marker, color=color, markersize=5.5, linestyle="none")
                ax.annotate(name, (val, yy), textcoords="offset points", xytext=(5, 0),
                            ha="left", va="center", fontsize=8)
    ax_r.set_yticks(ys, [r for r, _ in EVOLUTION], fontsize=FONT)
    ax_r.set_xlabel("zwrot z epizodu [suma nagród]")
    ax_s.set_xlabel("przeżycie [s]")
    ax_r.set_xlim(-5, 100)
    ax_s.set_xlim(0, 110)            # zapas na etykietę crown3 przy 83 s
    ax_r.set_ylim(-0.7, len(EVOLUTION) - 0.3)
    for ax, title in ((ax_r, "Zwrot"), (ax_s, "Przeżycie")):
        style(ax, grid="x")
        ax.grid(axis="y", alpha=0.15)
        ax.set_title(title, fontsize=FONT)
        # cienka kreska oddziela dwa warunki oceny w rundzie 5 (od początku gry i start z tłumu)
        ax.axhline(0.5, color="black", linewidth=0.6, alpha=0.5)
    handles = [Line2D([], [], marker="o", color=EVO_STYLE["ppo"][0], linestyle="none", label="agent PPO"),
               Line2D([], [], marker="X", color=HEURISTIC_COLOR, linestyle="none", label="heurystyka odniesienia"),
               Line2D([], [], linestyle="none", label="runda 3: brak pełnej oceny PPO (przerwane runy)")]
    fig.legend(handles=handles, loc="outside lower center", ncol=2, fontsize=8, frameon=False)
    return fig


# ------------------------------------------------------------------ zrzuty z opisami

HUD_TOP = 600    # od tego wiersza (z 664) zaczyna się pasek HUD zrzutu, w rysunku go nie pokazuję

# plik, tytuł panelu, opisy (tekst, punkt na zrzucie, pozycja tekstu); współrzędne w pikselach zrzutu 960 x 664
SCREEN_NOTES = [
    ("scr_v0_2_swish.png", "(a) v0.2, D2: rzut ładowany i swish", [
        ("swish: trafienie za 3 pkt", (812, 150), (560, 40)),
        ("BONK: swish zbił mooka", (835, 500), (590, 565)),
        ("zasięg rzutu z bliska 80 px (2 pkt)", (362, 190), (30, 300)),
    ]),
    ("scr_v0_3_obroncy.png", "(b) v0.3, D3: obrońcy kryją kosz", [
        ("obrońca kryje kosz", (452, 182), (560, 50)),
        ("obrońca kryje kosz", (562, 335), (620, 440)),
        ("obręcz", (528, 250), (690, 250)),
    ]),
    ("scr_v0_5_podglad.png", "(c) v0.5, D2: seria trafień i podgląd", [
        ("seria: mnożnik ×1,25", (262, 60), (290, 60)),
        ("NEXT: podgląd\nnastępnej obręczy", (755, 165), (420, 150)),
        ("korona", (868, 140), (850, 200)),
        ("gracz ładuje rzut", (400, 440), (470, 520)),
        ("obecna obręcz", (110, 490), (40, 555)),
    ]),
    ("scr_v0_5_fala.png", "(d) v0.5, D2: fala po złapaniu korony", [
        ("gracz z koroną\n(tryb KING, 2 s)", (727, 285), (330, 205)),
        ("fala korony:\npromień 70 + 20(n \u2212 2) px", (545, 88), (40, 70)),
        ("OUT!: mooki wyrzucone", (492, 392), (60, 440)),
        ("mooki uciekają", (440, 415), (140, 540)),
    ]),
]


def annotated_screens():
    """Cztery zrzuty z gry z opisanymi elementami (strzałki), do podrozdziału o zmianach mechaniki."""
    import matplotlib.image as mpimg

    fig = Figure(figsize=(6.3, 4.5), layout="constrained")
    axes = fig.subplots(2, 2)
    for ax, (name, title, notes) in zip(axes.flat, SCREEN_NOTES):
        ax.imshow(mpimg.imread(ROOT / "Raport" / "fig" / name)[:HUD_TOP])
        ax.set_axis_off()
        ax.set_title(title, fontsize=7.5, loc="left")
        for text, xy, xytext in notes:
            ax.annotate(text, xy=xy, xytext=xytext, fontsize=6.5, ha="left", va="center", color="#111111",
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#333333", lw=0.5, alpha=0.93),
                        arrowprops=dict(arrowstyle="->", color="#111111", lw=0.9, shrinkA=0, shrinkB=2))
    return fig


# ------------------------------------------------------------------ CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description="Rysunki PDF do raportu")
    ap.add_argument("--out", default=str(ROOT / "Raport" / "fig"))
    ap.add_argument("--episodes", type=int, default=50, help="liczba epizodów w rysunku presji")
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    matplotlib.rcParams["pdf.fonttype"] = 42
    figures = {"korona_decyzja.pdf": crown_decision, "swish_decyzja.pdf": swish_decision,
               "presja.pdf": lambda: pressure(args.episodes), "ewolucja_ppo.pdf": ppo_evolution,
               "mechaniki_zrzuty.pdf": annotated_screens}
    for filename, draw in figures.items():
        draw().savefig(out / filename, metadata={"CreationDate": None})
        print(out / filename)


if __name__ == "__main__":
    main()
