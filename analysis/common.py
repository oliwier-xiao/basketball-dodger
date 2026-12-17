"""Wspólne narzędzia pomiaru: agenci z protokołów spike'a, runner epizodu, fork przez deepcopy, SEM.

Agenci (Bait i Farmer) są przeniesieni z crowd/tl.py spike'a bez zmian w metodzie. Różnice
techniczne: wydanie ładuje rl.env.load_release (stałe są wbudowane, bez nadpisań tl.configure),
a agent bazowy bez reguły korony to HeuristicAgent(use_crown=False) zamiast zerowania g.crown
na czas wywołania. Wszystkie funkcje biorą wydanie jawnie, bo Python 3.14 używa forkserver
i procesy robocze nie dziedziczą stanu rodzica.
"""
import copy
import importlib
import inspect
import math
import random
import statistics
import sys
from types import SimpleNamespace

from rl.env import load_release, release_name


def modules(release):
    """Moduły wydania: game, config, baselines (game z rl.env.load_release)."""
    name = release_name(release)
    game = load_release(name)
    pkg = f"basketball_dodger_{name}"
    return SimpleNamespace(name=name, game=game, config=sys.modules[f"{pkg}.config"],
                           baselines=importlib.import_module(f"{pkg}.baselines"))


def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def ret_of(g):
    """Zwrot epizodu do tej pory: suma składowych nagrody."""
    return sum(g.reward_parts.values())


def mean_sem(xs):
    """Średnia i błąd standardowy (pstdev / sqrt(n), 0 dla n <= 1), jak w spike'u."""
    xs = list(xs)
    if not xs:
        return float("nan"), float("nan")
    sem = statistics.pstdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else 0.0
    return statistics.mean(xs), sem


def threats(mod, g):
    """Zagrożenia: baselines._threats, a w v0.2 (bez obrońców) sami goniący."""
    fn = getattr(mod.baselines, "_threats", None)
    return fn(g) if fn else list(g.chasers)


def heuristic(mod, plan=False, use_crown=False):
    """HeuristicAgent wydania. Parametry, których wydanie nie zna (plan, use_crown), pomijam."""
    cls = mod.baselines.HeuristicAgent
    params = inspect.signature(cls).parameters
    kw = {k: v for k, v in (("plan", plan), ("use_crown", use_crown)) if k in params}
    return cls(**kw)


# ------------------------------------------------------------------ agenci

class Bait:
    """Heurystyka + celowanie w okno swisha (z szumem) + reguła korony (idź, stój, czekaj, łap).

    k: min. liczba mooków, żeby iść po koronę; m: min. mooków w R_WAVE, żeby łapać;
    safe: dystans bezpieczny; crown_mode: 'bait' | 'catch' | 'ignore'; aim: czy celować w okno
    swisha; sigma: szum celowania [px]. Bazą jest heurystyka bez własnej reguły korony.
    """

    def __init__(self, mod, seed=0, plan=False, k=3, m=3, safe=60.0, crown_mode="bait", aim=True,
                 sigma=15.0, aim_shift=-5.0, max_wait=99.0, charge_safe=110.0):
        self.mod = mod
        self.b = heuristic(mod, plan=plan, use_crown=False)
        self.rng = random.Random(seed * 31 + 7)
        self.k, self.m, self.safe, self.mode, self.aim, self.sigma = k, m, safe, crown_mode, aim, sigma
        self.shift = aim_shift
        self.charge_safe = charge_safe
        self.max_wait = max_wait
        self.off = None
        self.waited = 0.0
        self.phase = False

    def act(self, g):
        c = getattr(g, "crown", None)
        if c is not None and g.king <= 0 and self.mode != "ignore" and len(g.chasers) >= self.k:
            self.phase = True
            return self._crown(g, c)
        self.phase = False
        self.waited = 0.0
        mv, btn = self.b.act(g)
        if self.aim:
            btn = self._aim(g, btn)
        return mv, btn

    def _crown(self, g, c):
        C, B = self.mod.config, self.mod.baselines
        th = threats(self.mod, g)
        dn = min((dist(e.x, e.y, g.px, g.py) for e in th), default=math.inf)
        dc = dist(c.x, c.y, g.px, g.py) or 1.0
        vx, vy = (c.x - g.px) / dc, (c.y - g.py) / dc
        if self.mode == "bait" and dc <= 40.0:
            cnt = len(g.wave_hit())
            if cnt >= self.m or dn < self.safe or c.time < 1.0 or self.waited > self.max_wait:
                pass  # łap: ruszaj do korony
            else:
                self.waited += C.DT * C.FRAME_SKIP
                return 0, 0
        fx, fy = B._flee(g, th, radius=70.0 if self.mode == "bait" else 115.0)
        vx, vy = vx + fx * 0.5, vy + fy * 0.5
        vx, vy = B._walls(g, vx, vy)
        return B.dir_index(vx, vy), 0

    def _aim(self, g, btn):
        C = self.mod.config
        h = g.hoop
        if h is None:
            return btn
        d = g.hoop_dist()
        near0 = min((dist(e.x, e.y, g.px, g.py) for e in threats(self.mod, g)), default=math.inf)
        if not g.charging:
            if btn and self.charge_safe and near0 < self.charge_safe:
                return 0
            if btn:
                self.off = C.W_SWISH / 2 + self.shift + self.rng.gauss(0, self.sigma)
            return btn
        rn = g.reach()
        near = min((dist(e.x, e.y, g.px, g.py) for e in threats(self.mod, g)), default=math.inf)
        if self.off is None:
            self.off = C.W_SWISH / 2 + self.shift
        ready = rn >= d + self.off
        blocked = g.line_blocked() if hasattr(g, "line_blocked") else False
        urgent = h.time < 1.1 and rn >= d
        if btn == 0:  # heurystyka chce puścić
            if (ready or urgent or blocked or near <= 46 or h.time < 1.3
                    or d + self.off > C.CHARGE_RANGE_MAX or rn >= C.CHARGE_RANGE_MAX - 1):
                return 0
            return 1
        # chce trzymać dalej
        if ready and not blocked and near > 46:
            return 0
        return 1


class Farmer:
    """Polityki zdegenerowane: 'crowns' tylko korony i nigdy nie rzuca, 'shots' tylko kosze
    i ignoruje korony, 'always' łapie koronę od razu (heurystyka z celowaniem)."""

    def __init__(self, mod, seed=0, kind="crowns", plan=False):
        self.mod, self.kind = mod, kind
        if kind == "crowns":
            self.b = Bait(mod, seed, plan=plan, crown_mode="bait", k=0, m=3)
        elif kind == "shots":
            self.b = Bait(mod, seed, plan=plan, crown_mode="ignore")
        else:
            self.b = Bait(mod, seed, plan=plan, crown_mode="catch", k=0)

    def act(self, g):
        mv, btn = self.b.act(g)
        if self.kind == "crowns":
            if getattr(g, "crown", None) is None and getattr(g, "king", 0) <= 0:
                # bez korony: uciekaj (jak Evader), nie rzucaj
                C, B = self.mod.config, self.mod.baselines
                vx, vy = B._flee(g, threats(self.mod, g), radius=160.0)
                vx += (C.W / 2 - g.px) / C.W * 1.2
                vy += (C.H / 2 - g.py) / C.H * 1.2
                vx, vy = B._walls(g, vx, vy, m=70.0)
                return B.dir_index(vx, vy), 0
            return mv, 0
        return mv, btn


def base_agent(mod, name, seed):
    """Agent z baselines.AGENTS wydania po nazwie (random, evader, heuristic, plan, crown3)."""
    return mod.baselines.AGENTS[name](seed)


# ------------------------------------------------------------------ epizod i fork

def run_episode(mod, difficulty, seed, agent):
    """Pełny epizod agenta. Zwraca zwrot, czas [s], czy zginął, statystyki i składowe nagrody."""
    g = mod.game.Game(difficulty, seed)
    while True:
        _, _, terminated, truncated, _ = g.step(agent.act(g))
        if terminated or truncated:
            break
    return dict(ret=ret_of(g), sec=g.ticks * mod.config.DT, died=terminated, score=g.score,
                hearts_lost=g.stats["hearts_lost"], stats=dict(g.stats), parts=dict(g.reward_parts))


def fork_state(g):
    """Niezależna kopia stanu gry do kontrfaktycznej kontynuacji (deepcopy)."""
    return copy.deepcopy(g)
