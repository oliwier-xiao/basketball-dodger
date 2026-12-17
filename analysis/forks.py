"""Forki kontrfaktyczne: z jednego stanu gry (deepcopy) dwie polityki kontynuacji, różnica zwrotów.

    python -m analysis.forks crown v0_5 --difficulty 2 --states 400 --seed0 11000
    python -m analysis.forks swish v0_2 --difficulty 2 --seeds 300 --seed0 7000

Ziarna: spike stroił koronę na 7000+ i swisha na 9000+ (9000+ to też walidacja PPO). Akceptacja rewizji
liczy forki korony na 11000+ (analysis.acceptance --crown-seed0), a swisha na 7000+.
Protokół z spike'a (docs/superpowers/ppo-tests-2026-12-17/crowd/crowd_forks.py i
crowd/porting/swfork.py), metoda bez zmian, stałe wbudowane w wydania zamiast nadpisań.

Korona: bot z celowaniem wyłączonym i regułą korony wyłączoną gra epizod; przy pojawieniu się
korony i ponownie 4 s później (jeśli nadal leży), gdy nie trwa KING i t < 100 s, kopiuję stan
i puszczam trzy kontynuacje po 25 s (375 kroków) (ignoruj, łap od razu, zwab). Wiersz ma n (mooki na
planszy), d_ret (zwab minus ignoruj, zwrot do końca horyzontu) i streak, czyli serię aktywną
w chwili forka (0 bez combo), a d_streak to różnica serii na końcu horyzontu (v0.5).
n_states to liczba epizodów (ziaren), z każdego wychodzi zwykle kilka forków.

Swish: gracz przeniesiony na 50 do 78 px od obręczy, ładunek 0, 0 do 6 mooków w losowych
odległościach. Dwie kontynuacje po 75 kroków (5 s): tap (rzut od razu, 2 pkt) i swish (odejdź
i ładuj). Wiersz ma n110 (mooki w 110 px), nearest (najbliższy mook) i d_ret (swish minus tap).
"""
import argparse
import copy
import math
import random
from multiprocessing import Pool

from rl.env import RELEASES, release_name

from analysis.common import Bait, dist, mean_sem, modules, ret_of

HORIZON = 25 * 15          # kroki kontynuacji korony (25 s: 375 kroków po 1/15 s)
SWISH_HORIZON = 75         # kroki kontynuacji swisha (5 s)
CROWN_BINS = (("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4", 4, 4), ("5", 5, 5), ("6", 6, 6),
              ("7", 7, 7), ("8-9", 8, 9), ("10+", 10, 999))
SWISH_BINS = (("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3+", 3, 999))
NEAREST_BINS = (("0-70", 0, 70), ("70-110", 70, 110), ("110-150", 110, 150), ("150+", 150, math.inf))
CROWN_MIN_N = 10           # mniej forków w kubełku: bez średniej
SWISH_MIN_N = 8


def _plan(release):
    """Plan (podgląd następnej obręczy) ma tylko v0.5."""
    return release_name(release) == "v0_5"


# ------------------------------------------------------------------ korona

def _roll(g, ag):
    """Kontynuacja korony do horyzontu albo końca epizodu; nowe korony wyłączone."""
    st0 = dict(g.stats)
    r0 = ret_of(g)
    h0 = g.stats["hearts_lost"]
    for _ in range(HORIZON):
        if g.crown is None:
            g.crown_timer = 1e9
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr:
            break
    return dict(ow=g.stats["outs_wave"] - st0["outs_wave"], ok=g.stats["outs_king"] - st0["outs_king"],
                cr=g.stats["crowns"] - st0["crowns"], ret=ret_of(g) - r0,
                hl=g.stats["hearts_lost"] - h0, dead=g.terminated,
                streak_end=getattr(g, "streak", 0) if getattr(g, "combo_left", 0) > 0 else 0)


def crown_job(args):
    """Forki korony z jednego epizodu. Wiersze: n, d_ret, d_streak, streak, dcrown, hearts, res."""
    release, difficulty, seed, plan = args
    mod = modules(release)
    base = dict(aim=False, charge_safe=0.0, plan=plan)
    g = mod.game.Game(difficulty, seed)
    ag = Bait(mod, seed, crown_mode="ignore", **base)
    out = []
    t0 = 0
    while True:
        had = g.crown is not None
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr:
            break
        if g.crown is not None and not had:
            t0 = g.ticks
        # fork przy pojawieniu się korony i ponownie po 4 s (jeśli dalej leży): więcej stanów z dużym n
        if g.crown is not None and g.king <= 0 and g.ticks / 60 < 100 and (not had or (g.ticks - t0) == 240):
            res = {}
            for name, spec in (("ign", dict(crown_mode="ignore")), ("catch", dict(crown_mode="catch", k=0)),
                               ("bait", dict(crown_mode="bait", k=0))):
                res[name] = _roll(copy.deepcopy(g), Bait(mod, seed * 13 + len(out), **dict(base, **spec)))
            streak = getattr(g, "streak", 0) if getattr(g, "combo_left", 0) > 0 else 0
            out.append(dict(n=len(g.chasers), d_ret=res["bait"]["ret"] - res["ign"]["ret"],
                            d_streak=res["bait"]["streak_end"] - res["ign"]["streak_end"],
                            streak=streak, dcrown=math.hypot(g.crown.x - g.px, g.crown.y - g.py),
                            hearts=g.hearts, res=res))
    return out


def crown_forks(release, difficulty=2, n_states=400, seed0=11000, workers=4):
    """Forki korony z n_states epizodów o ziarnach seed0, seed0 + 1, ... Lista wierszy (patrz crown_job)."""
    release = release_name(release)
    jobs = [(release, difficulty, seed0 + s, _plan(release)) for s in range(n_states)]
    with Pool(workers) as p:
        return [row for rows in p.map(crown_job, jobs) for row in rows]


def _curve(rows, bins, min_n, key, value):
    """Kubełek (etykieta, lo, hi) bierze wiersze z lo <= key <= hi (oba końce włącznie). Wspólny koniec
    sąsiednich kubełków liczy się dwa razy tylko przy wartości równej dokładnie granicy."""
    out = {}
    for label, lo, hi in bins:
        xs = [value(r) for r in rows if lo <= key(r) <= hi]
        out[label] = (*mean_sem(xs), len(xs)) if len(xs) >= min_n else (math.nan, math.nan, len(xs))
    return out


def crown_curve(rows):
    """Zwab minus ignoruj wg liczby mooków n: kubełek -> (średnia, SEM, liczność)."""
    return _curve(rows, CROWN_BINS, CROWN_MIN_N, lambda r: r["n"], lambda r: r["d_ret"])


# ------------------------------------------------------------------ swish

class SwishPol:
    """Kontynuacja swisha: 'safe' to tap od razu, 'swish' odchodzi od obręczy i ładuje do okna."""

    def __init__(self, mod, seed, mode, plan):
        self.mod, self.mode = mod, mode
        self.rng = random.Random(seed * 7 + 3)
        self.base = Bait(mod, seed, crown_mode="ignore", aim=True, charge_safe=0.0, plan=plan, sigma=10.0)
        self.phase = 0
        self.off = None
        self.t = 0

    def act(self, g):
        C, B = self.mod.config, self.mod.baselines
        self.t += 1
        h = g.hoop
        if self.phase >= 2 or h is None or self.t > 60 or (g.ball is not None and self.phase < 2):
            self.phase = 3
            return self.base.act(g)
        d = g.hoop_dist()
        if self.mode == "safe":
            if self.phase == 0:
                self.phase = 1
                return 0, 1
            self.phase = 2
            return 0, 0
        dmin = 86.0     # swish tylko poza SHOT_RANGE (80 px): odejdź najpierw na 86 px, jak w spike'u
        if not g.charging and d < dmin:
            return B.dir_index(g.px - h.x, g.py - h.y), 0
        if not g.charging:
            self.off = C.W_SWISH / 2 - 5 + self.rng.gauss(0, 10.0)
        rn = g.reach()
        if g.charging and rn >= d + self.off:
            self.phase = 2
            return 0, 0
        return 0, 1


def swish_job(args):
    """Forki swisha z jednego ziarna (nfork stanów co 5 s od 8 s). Wiersze: n110, nearest, d_ret, res."""
    release, difficulty, seed, plan, nfork = args
    mod = modules(release)
    C = mod.config
    rng = random.Random(seed)
    g = mod.game.Game(difficulty, seed)
    ag = Bait(mod, seed, crown_mode="ignore", aim=False, charge_safe=0.0, plan=plan)
    out = []
    nxt = 8.0
    while len(out) < nfork:
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr:
            break
        if g.ticks / 60 >= nxt and g.hoop is not None and g.ball is None and g.cooldown <= 0 \
                and not g.charging and g.hearts > 0:
            nxt += 5.0
            f = copy.deepcopy(g)
            h = f.hoop
            d = rng.uniform(50, 78)
            for _ in range(30):
                ang = rng.random() * 2 * math.pi
                x, y = h.x + math.cos(ang) * d, h.y + math.sin(ang) * d
                if 20 < x < C.W - 20 and 20 < y < C.H - 20:
                    break
            else:
                continue
            f.px, f.py = x, y
            f.invuln = 0.0
            f.hoop.time = max(f.hoop.time, 4.0)
            k = rng.choice((0, 1, 2, 3, 4, 5, 6))
            f.chasers = f.chasers[:0]
            for _ in range(k):
                rr = rng.uniform(35, 170)
                aa = rng.random() * 2 * math.pi
                f.chasers.append(mod.game.Chaser(min(C.W - 12, max(12, x + math.cos(aa) * rr)),
                                                 min(C.H - 12, max(12, y + math.sin(aa) * rr)), False, f.ticks))
            ds = sorted(dist(e.x, e.y, x, y) for e in f.chasers)
            n110 = sum(1 for v in ds if v < 110)
            nd = ds[0] if ds else 999.0
            res = {}
            for mode in ("safe", "swish"):
                gg = copy.deepcopy(f)
                pol = SwishPol(mod, seed, mode, plan)
                r0, s0, h0, m0 = ret_of(gg), gg.stats["swishes"], gg.stats["hearts_lost"], gg.stats["makes"]
                for _ in range(SWISH_HORIZON):
                    _, _, te, tr, _ = gg.step(pol.act(gg))
                    if te or tr:
                        break
                res[mode] = dict(ret=ret_of(gg) - r0, sw=gg.stats["swishes"] - s0,
                                 hl=gg.stats["hearts_lost"] - h0, mk=gg.stats["makes"] - m0)
            out.append(dict(n110=n110, nearest=nd, d_ret=res["swish"]["ret"] - res["safe"]["ret"], res=res))
    return out


def swish_forks(release, difficulty=2, n_seeds=300, seed0=9000, workers=4):
    """Forki swisha z n_seeds ziaren seed0, seed0 + 1, ... (4 forki na ziarno)."""
    release = release_name(release)
    jobs = [(release, difficulty, seed0 + s, _plan(release), 4) for s in range(n_seeds)]
    with Pool(workers) as p:
        return [row for rows in p.map(swish_job, jobs) for row in rows]


def swish_curve(rows):
    """Swish minus tap wg liczby mooków w 110 px: kubełek -> (średnia, SEM, liczność)."""
    return _curve(rows, SWISH_BINS, SWISH_MIN_N, lambda r: r["n110"], lambda r: r["d_ret"])


def swish_curve_nearest(rows):
    """Swish minus tap wg odległości do najbliższego mooka [px]: kubełek lo <= x <= hi -> (średnia, SEM, liczność)."""
    return _curve(rows, NEAREST_BINS, SWISH_MIN_N, lambda r: r["nearest"], lambda r: r["d_ret"])


# ------------------------------------------------------------------ CLI

def format_curve(curve):
    parts = []
    for label, (m, s, n) in curve.items():
        parts.append(f"{label}:--(N={n})" if math.isnan(m) else f"{label}:{m:+.2f}±{s:.2f}(N={n})")
    return "  ".join(parts)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="kind", required=True)
    c = sub.add_parser("crown", help="forki korony (v0_4, v0_5)")
    c.add_argument("release", choices=("v0_4", "v0_5"))
    c.add_argument("--difficulty", type=int, default=2)
    c.add_argument("--states", type=int, default=400, help="liczba epizodów (ziaren)")
    c.add_argument("--seed0", type=int, default=11000)
    c.add_argument("--workers", type=int, default=4)
    s = sub.add_parser("swish", help="forki swisha (v0_2 do v0_5)")
    s.add_argument("release", choices=RELEASES[1:])
    s.add_argument("--difficulty", type=int, default=2)
    s.add_argument("--seeds", type=int, default=300)
    s.add_argument("--seed0", type=int, default=9000)
    s.add_argument("--workers", type=int, default=4)
    a = p.parse_args(argv)
    if a.kind == "crown":
        rows = crown_forks(a.release, a.difficulty, a.states, a.seed0, a.workers)
        print(f"{a.release} D{a.difficulty} korona: {len(rows)} forków, zwab minus ignoruj wg n")
        print(" ", format_curve(crown_curve(rows)))
        if a.release == "v0_5":
            on = [r for r in rows if r["streak"] > 0]
            off = [r for r in rows if r["streak"] == 0]
            for label, L in (("seria aktywna", on), ("bez serii", off)):
                m, se = mean_sem(r["d_ret"] for r in L)
                print(f"  {label}: {m:+.2f}±{se:.2f}(N={len(L)})")
    else:
        rows = swish_forks(a.release, a.difficulty, a.seeds, a.seed0, a.workers)
        m, se = mean_sem(r["d_ret"] for r in rows)
        print(f"{a.release} D{a.difficulty} swish: {len(rows)} forków, swish minus tap {m:+.2f}±{se:.2f}")
        print("  wg mooków w 110 px:", format_curve(swish_curve(rows)))
        print("  wg odległości do najbliższego mooka [px]:", format_curve(swish_curve_nearest(rows)))


if __name__ == "__main__":
    main()
