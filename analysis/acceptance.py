"""Akceptacja rewizji środowiska na niezależnych ziarnach 7000+ (spec §11 i §12).

    OMP_NUM_THREADS=1 python -m analysis.acceptance --workers 12

Liczy medianę przeżycia (100 epizodów na wydanie, poziom i agenta), porządek zwrotów
heurystyka > evader > random, forki korony D2 (v0_4, v0_5, 400 stanów, ziarna od --crown-seed0,
domyślnie 11000, bo spike stroił koronę na 7000+), forki swisha D2 (v0_2 do v0_5, 300 ziaren)
i polityki zdegenerowane kontra crown3. Zapisany json obok ma plik .params.json z parametrami
przebiegu; przy innych parametrach liczy się od nowa. Surowe wyniki trafiają do
results/rewizja_2026-12-17/ jako json, a tabela PASS/FAIL do akceptacja.md. Żaden parametr
gry nie jest tu stroiony: rozbieżność zostaje w tabeli jako FAIL.
"""
import argparse
import json
import math
import statistics
from multiprocessing import Pool
from pathlib import Path

from rl.env import ROOT, release_name

from analysis.common import base_agent, mean_sem, modules, run_episode
from analysis.degen import degen
from analysis.forks import crown_curve, crown_forks, swish_curve, swish_curve_nearest, swish_forks

OUT = ROOT / "results" / "rewizja_2026-12-17"
RELEASES = ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5")
LIMIT = 120.0          # limit czasu epizodu [s]
LIMIT_PASS = 108.0     # "120, limit": przejście przy medianie co najmniej 108 s
TOL = 0.10

# spec §12: mediana przeżycia najlepszej heurystyki [s] (D1, D2, D3) i crown3
HEUR = {"v0_1": (71, 62, 44), "v0_2": (98, 71, 48), "v0_3": (71, 54, 35),
        "v0_4": (75, 57, 37), "v0_5": (103, 63, 38)}
CROWN3 = {"v0_4": (107, 82, 48), "v0_5": (LIMIT, 83, 53)}


def best_name(release):
    return "plan" if release == "v0_5" else "heuristic"


def agents_of(release):
    names = ["random", "evader", "heuristic"]
    if release == "v0_5":
        names.append("plan")
    if release in CROWN3:
        names.append("crown3")
    return names


def episode_job(args):
    release, difficulty, seed, name = args
    mod = modules(release)
    r = run_episode(mod, difficulty, seed, base_agent(mod, name, seed))
    return dict(ret=r["ret"], sec=r["sec"], died=r["died"], score=r["score"])


def run_episodes(episodes, seed0, workers):
    """Słownik 'wydanie/D/agent' -> lista epizodów (ret, sec, died, score)."""
    jobs, keys = [], []
    for rel in RELEASES:
        for d in (1, 2, 3):
            for name in agents_of(rel):
                for i in range(episodes):
                    jobs.append((rel, d, seed0 + i, name))
                keys.append(f"{rel}/D{d}/{name}")
    with Pool(workers) as p:
        res = p.map(episode_job, jobs, chunksize=4)
    return {k: res[i * episodes:(i + 1) * episodes] for i, k in enumerate(keys)}


def strip(rows):
    return [{k: v for k, v in r.items() if k != "res"} for r in rows]


# ------------------------------------------------------------------ kryteria

def verdict(ok):
    return "PASS" if ok else "FAIL"


def median_ok(measured, expected):
    if expected >= LIMIT:
        return measured >= LIMIT_PASS
    return abs(measured - expected) <= TOL * expected


def medians_section(eps):
    rows, ok_all = [], True
    for rel in RELEASES:
        for d in (1, 2, 3):
            cases = [(best_name(rel), HEUR[rel][d - 1])]
            if rel in CROWN3:
                cases.append(("crown3", CROWN3[rel][d - 1]))
            for name, exp in cases:
                med = statistics.median(e["sec"] for e in eps[f"{rel}/D{d}/{name}"])
                ok = median_ok(med, exp)
                ok_all &= ok
                lim = ", limit" if exp >= LIMIT else ""
                rows.append(f"| {rel} | D{d} | {name} | {exp:.0f}{lim} | {med:.1f} | {100 * (med - exp) / exp:+.1f}% | {verdict(ok)} |")
    head = ["| wydanie | poziom | agent | spec [s] | zmierzone [s] | różnica | wynik |", "|---|---|---|---|---|---|---|"]
    return ok_all, head + rows


def order_section(eps):
    rows, ok_all = [], True
    for rel in RELEASES:
        for d in (1, 2, 3):
            m = {n: mean_sem(e["ret"] for e in eps[f"{rel}/D{d}/{n}"]) for n in ("random", "evader", best_name(rel))}
            h, ev, ra = m[best_name(rel)], m["evader"], m["random"]
            gap = (h[0] - ev[0]) / math.hypot(h[1], ev[1]) if h[1] or ev[1] else math.inf
            ok = gap > 2 and ev[0] > ra[0]
            ok_all &= ok
            rows.append(f"| {rel} | D{d} | {h[0]:.1f}±{h[1]:.1f} | {ev[0]:.1f}±{ev[1]:.1f} | {ra[0]:.1f}±{ra[1]:.1f} | {gap:.1f} | {verdict(ok)} |")
    head = ["| wydanie | poziom | heurystyka | evader | random | (heur-evader)/SEM | wynik |", "|---|---|---|---|---|---|---|"]
    return ok_all, head + rows


def fmt(c):
    m, s, n = c
    return "brak" if math.isnan(m) else f"{m:+.2f}±{s:.2f} (N={n})"


def crown_section(rel, rows):
    """Korona: n = 1-2 nieistotnie dodatnia (średnia <= 1 SEM, bez n = 0 jak w crown_curve), n >= 8 wyżej niż n = 3-4."""
    curve = crown_curve(rows)
    low = [r for r in rows if 1 <= r["n"] <= 2]
    mid = [r["d_ret"] for r in rows if 3 <= r["n"] <= 4]
    high = [r["d_ret"] for r in rows if r["n"] >= 8]
    lm, ls = mean_sem(r["d_ret"] for r in low)
    mm, ms = mean_sem(mid)
    hm, hs = mean_sem(high)
    ok_low = lm <= ls
    gap = (hm - mm) / math.hypot(hs, ms) if hs or ms else math.inf
    ok_high = hm > mm and gap > 2
    cells = " / ".join(f"{k}: {fmt(v)}" for k, v in curve.items())
    lines = [f"- {rel} D2, {len(rows)} forków: {cells}",
             f"  - n = 1-2: {lm:+.2f}±{ls:.2f} (N={len(low)}), kryterium średnia <= 1 SEM: {verdict(ok_low)}",
             f"  - n = 3-4: {mm:+.2f}±{ms:.2f} (N={len(mid)}), n >= 8: {hm:+.2f}±{hs:.2f} (N={len(high)}), "
             f"różnica {gap:.1f} SEM, kryterium wyżej o > 2 SEM: {verdict(ok_high)}"]
    return ok_low, ok_high, lines


def swish_section(rel, rows):
    """Swish: dodatni przy 0 i 1 mooku w 110 px, ujemny przy 3+, |d| > 2 SEM po obu stronach progu;
    kubełek 2 nieistotnie ujemny i wyżej niż 3+."""
    c = swish_curve(rows)
    sig = lambda k: abs(c[k][0]) > 2 * c[k][1]
    ok_pos = all(c[k][0] > 0 and sig(k) for k in ("0", "1"))
    ok_neg = c["3+"][0] < 0 and sig("3+")
    ok_two = c["2"][0] > -2 * c["2"][1] and c["2"][0] > c["3+"][0]
    cells = " / ".join(f"{k}: {fmt(v)}" for k, v in c.items())
    return ok_pos, ok_neg, ok_two, [f"- {rel} D2, {len(rows)} forków: {cells}",
                                    f"  - 0 i 1 dodatnie i istotne: {verdict(ok_pos)}; 3+ ujemne i istotne: {verdict(ok_neg)}; "
                                    f"2 nieistotnie ujemne i wyżej niż 3+: {verdict(ok_two)}"]


def degen_section(res):
    out, ok_all = [], True
    for rel, r in res.items():
        ref = r["crown3"][0]
        for name, (m, s) in r.items():
            if name == "crown3":
                out.append(f"| {rel} | crown3 (odniesienie) | {m:.2f}±{s:.2f} | - |")
                continue
            ok = m <= ref
            ok_all &= ok
            out.append(f"| {rel} | {name} | {m:.2f}±{s:.2f} | {verdict(ok)} |")
    return ok_all, ["| wydanie | polityka | zwrot D2 | nie bije crown3 |", "|---|---|---|---|"] + out


def supplement_section(sup, n, seed0):
    """Pomiar uzupełniający swisha na większej próbie: dwa rozbicia, bez nowych kryteriów."""
    lines = [f"## Pomiar uzupełniający swisha ({n} ziaren)", "",
             f"Te same forki swisha D2 na {n} ziarnach od {seed0}, wyłącznie jako dodatek. Wiersze FAIL z 300 ziaren "
             "wyżej zostają bez zmian, kryteria też.", "",
             "Swish minus tap wg liczby mooków w 110 px:", "", "| wydanie | 0 | 1 | 2 | 3+ |", "|---|---|---|---|---|"]
    for rel, rows in sup.items():
        c = swish_curve(rows)
        lines.append(f"| {rel} | " + " | ".join(fmt(c[k]) for k in ("0", "1", "2", "3+")) + " |")
    lines += ["", "Swish minus tap wg odległości do najbliższego mooka [px]:", "",
              "| wydanie | 0-70 | 70-110 | 110-150 | 150+ |", "|---|---|---|---|---|"]
    for rel, rows in sup.items():
        c = swish_curve_nearest(rows)
        lines.append(f"| {rel} | " + " | ".join(fmt(c[k]) for k in ("0-70", "70-110", "110-150", "150+")) + " |")
    lines += ["", "Uwaga: własny przebieg spike'a na 300 ziarnach z 9000+ (docs/superpowers/ppo-tests-2026-12-17/crowd/"
              "difficulty/res_final_C3.txt, linie 54 do 61) miał kubełek 3+ w granicach około 1 SEM dla v0_3 (-0,10±0,10) "
              "i v0_5 (-0,13±0,11), a dla v0_2 -0,29±0,10 i v0_4 -0,20±0,10. Kryterium |d| > 2 SEM na 300 ziarnach "
              "było więc ostrzejsze niż to, co pokazał sam spike.", ""]
    return lines


def build_report(data, seed0, crown_seed0=None):
    crown_seed0 = seed0 if crown_seed0 is None else crown_seed0
    eps, forks_c, forks_s, deg = data["eps"], data["crown"], data["swish"], data["degen"]
    summary, body = [], []

    ok, tab = medians_section(eps)
    summary.append(("mediany przeżycia w granicach 10% (spec §12)", ok))
    body += ["## Mediany przeżycia", "", f"100 epizodów na (wydanie, poziom, agent), ziarna {seed0}+. Najlepsza heurystyka to "
             "`heuristic` (v0_5: `plan`). Wartość 120 s z limitem uznaję za przejście od 108 s.", ""] + tab + [""]

    ok, tab = order_section(eps)
    summary.append(("heurystyka ≫ evader > random (średni zwrot)", ok))
    body += ["## Porządek agentów", "", "Średni zwrot epizodu ze SEM. Warunek: heurystyka nad evaderem o więcej niż 2 SEM "
             "różnicy i evader nad random.", ""] + tab + [""]

    body += ["## Forki korony D2", "",
             f"Forki na ziarnach {crown_seed0}+, niezależnych od 7000+ (reszta akceptacji) i od 9000+, na których spike "
             "stroił koronę (7000+) i swisha (9000+).", ""]
    for rel in ("v0_4", "v0_5"):
        ok_low, ok_high, lines = crown_section(rel, forks_c[rel])
        summary.append((f"korona {rel}: ujemna lub ~0 przy n = 1-2", ok_low))
        summary.append((f"korona {rel}: n >= 8 wyraźnie wyżej niż n = 3-4", ok_high))
        body += lines
    body += [""]

    body += ["## Forki swisha D2", "",
             "Odczytanie kryterium: bez ścisłej definicji strony progu przyjąłem wariant ostrzejszy, czyli kubełki 0 i 1 "
             "dodatnie o więcej niż 2 SEM, 3+ ujemny o więcej niż 2 SEM, a kubełek 2 nieistotnie ujemny i wyżej niż 3+. "
             "Liczby na kubełek są niżej, więc łagodniejsze odczytanie da się sprawdzić bez ponownego liczenia.", ""]
    for rel in ("v0_2", "v0_3", "v0_4", "v0_5"):
        a, b, c, lines = swish_section(rel, forks_s[rel])
        summary.append((f"swish {rel}: znaki i |d| > 2 SEM po obu stronach progu", a and b and c))
        body += lines
    body += [""]

    ok, tab = degen_section(deg)
    summary.append(("żaden degenerat nie bije crown3", ok))
    body += ["## Degeneraty kontra crown3", "", "100 epizodów na D2, zwrot średni ze SEM.", ""] + tab + [""]

    if data.get("sup"):
        body += supplement_section(data["sup"], data["sup_n"], data.get("sup_seed0", seed0))

    head = [f"# Akceptacja rewizji środowiska (ziarna {seed0}+, forki korony {crown_seed0}+)", "",
            f"Ziarna {seed0}+ (forki korony {crown_seed0}+), niezależne od 5000+ (strojenie) i 9000+ (walidacja PPO). Kryteria ze specu §11, "
            "wartości z §12. Parametrów nie stroiłem: rozbieżność zostaje jako FAIL.", "",
            "Zmiana fallbacku korony (commity 7799721 i c639e94): gdy żaden z 60 kandydatów nie spełnia obu warunków "
            "odległości, v0_4 i v0_5 biorą kandydata z największym min(d_gracz / 330, d_obręcz / 300), a nie ostatnie "
            "losowanie. Wszystkie wyniki zależne od korony (v0_4, v0_5) są przeliczone. Forki korony leżą na ziarnach "
            f"{crown_seed0}+, bo ziarna 7000+ były ziarnami strojenia korony w spike'u; v0_1 do v0_3 nie mają korony "
            "i ich epizody wyszły identyczne jak przed zmianą.", "",
            "Reguła obręczy (tylko v0_5): podgląd następnej obręczy bliższy niż 330 px od gracza jest losowany od nowa w chwili "
            "trafienia lub wygaśnięcia obręczy (CHANGELOG, plan 2026-12-17-obrecz-z-dala-od-gracza). Wyniki v0_5 są przeliczone; "
            "v0_1 do v0_4 policzone ponownie wyszły identyczne co do liczby.", "",
            "## Podsumowanie", "", "| kryterium | wynik |", "|---|---|"]
    head += [f"| {name} | {verdict(ok)} |" for name, ok in summary]
    head += ["", f"Razem: {sum(ok for _, ok in summary)} z {len(summary)} kryteriów PASS.", ""]
    return "\n".join(head + body)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed0", type=int, default=7000)
    ap.add_argument("--episodes", type=int, default=100)
    ap.add_argument("--crown-states", type=int, default=400)
    ap.add_argument("--crown-seed0", type=int, default=11000, help="pierwsze ziarno forków korony (spike stroił na 7000+)")
    ap.add_argument("--swish-seeds", type=int, default=300)
    ap.add_argument("--supplement", type=int, default=0, help="dodatkowy pomiar swisha na tylu ziarnach (np. 1000)")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--report-only", action="store_true", help="złóż akceptacja.md z zapisanych json")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    def cached(name, compute, params):
        """Wynik z pliku, gdy jego .params.json zgadza się z params; inaczej liczy od nowa.

        Z --report-only niezgodne parametry kończą program błędem, bo raport miałby opisywać
        inne ziarna niż podane."""
        path = out / name
        sidecar = path.with_suffix(".params.json")
        same = path.exists() and sidecar.exists() and json.loads(sidecar.read_text()) == params
        if same:
            return json.loads(path.read_text())
        if a.report_only:
            raise SystemExit(f"{path}: brak pliku albo parametry inne niż {params}, nie składam raportu")
        data = compute()
        path.write_text(json.dumps(data))
        sidecar.write_text(json.dumps(params))
        print("zapisano", path, flush=True)
        return data

    eps = cached("eps.json", lambda: run_episodes(a.episodes, a.seed0, a.workers),
                 dict(episodes=a.episodes, seed0=a.seed0))
    crown = {rel: cached(f"forks_crown_{rel}.json",
                         lambda rel=rel: strip(crown_forks(rel, 2, a.crown_states, a.crown_seed0, a.workers)),
                         dict(states=a.crown_states, seed0=a.crown_seed0, difficulty=2))
             for rel in ("v0_4", "v0_5")}
    swish = cached("forks_swish.json", lambda: {rel: strip(swish_forks(rel, 2, a.swish_seeds, a.seed0, a.workers))
                                                for rel in ("v0_2", "v0_3", "v0_4", "v0_5")},
                  dict(seeds=a.swish_seeds, seed0=a.seed0, difficulty=2))
    deg = cached("degen.json", lambda: {rel: degen(rel, 2, a.episodes, a.seed0, a.workers) for rel in ("v0_4", "v0_5")},
                 dict(episodes=a.episodes, seed0=a.seed0, difficulty=2))
    lines = []
    for rel, r in deg.items():
        for name, (m, s) in r.items():
            lines.append(f"{rel} D2 {name:20s} zwrot {m:8.2f}±{s:.2f}")
    (out / "degen.txt").write_text("\n".join(lines) + "\n")
    sup = None
    if a.supplement or (out / "forks_swish_1000.json").exists():
        sup = cached("forks_swish_1000.json", lambda: {rel: strip(swish_forks(rel, 2, a.supplement or 1000, a.seed0, a.workers))
                                                       for rel in ("v0_2", "v0_3", "v0_4", "v0_5")},
                     dict(seeds=a.supplement or 1000, seed0=a.seed0, difficulty=2))
    report = build_report(dict(eps=eps, crown=crown, swish=swish, degen=deg, sup=sup, sup_n=a.supplement or 1000,
                               sup_seed0=a.seed0), a.seed0, a.crown_seed0)
    (out / "akceptacja.md").write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
