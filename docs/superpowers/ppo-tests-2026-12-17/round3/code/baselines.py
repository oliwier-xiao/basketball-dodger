"""Agenci bazowi (nie RL): punkt odniesienia dla agenta uczącego się.

Każdy agent ma metodę act(game) -> (move, button). Agenci bazowi czytają stan gry
wprost, agent RL powinien widzieć tylko game.observation().
"""
import math
import random

from . import config as C
from .game import DIRS, dist
from .game import clamp


def dir_index(vx, vy):
    """Najbliższy z 8 kierunków dla wektora (vx, vy); 0 gdy wektor jest prawie zerowy."""
    n = math.hypot(vx, vy)
    if n < 0.12:
        return 0
    best, best_cos = 0, -9.0
    for i in range(1, 9):
        dx, dy = DIRS[i]
        c = (vx * dx + vy * dy) / (n * math.hypot(dx, dy))
        if c > best_cos:
            best, best_cos = i, c
    return best


class RandomAgent:
    """Losowa akcja w każdym kroku."""
    name = "random"

    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def act(self, game):
        return self.rng.randrange(9), self.rng.randrange(2)


def _threats(g):
    """Wszystko, co może zabrać serce."""
    out = list(g.chasers)
    out += [o for o in g.orbiters if o.chasing and o.stun <= 0]
    return out


def _flee(g, threats, radius=115.0, weight=3.2):
    vx = vy = 0.0
    for e in threats:
        d = dist(e.x, e.y, g.px, g.py) or 1.0
        if d < radius:
            w = (radius - d) / radius * weight
            vx += (g.px - e.x) / d * w
            vy += (g.py - e.y) / d * w
    return vx, vy


def _walls(g, vx, vy, m=42.0):
    if g.px < m:
        vx += 1
    if g.px > C.W - m:
        vx -= 1
    if g.py < m:
        vy += 1
    if g.py > C.H - m:
        vy -= 1
    return vx, vy


class EvaderAgent:
    """Kontrola: tylko ucieka, nigdy nie rzuca. Agent RL musi być od niego wyraźnie lepszy."""
    name = "evader"

    def act(self, g):
        vx, vy = _flee(g, _threats(g), radius=160.0)
        # lekkie przyciąganie do środka, żeby nie dać się zapędzić w róg
        vx += (C.W / 2 - g.px) / C.W * 1.2
        vy += (C.H / 2 - g.py) / C.H * 1.2
        vx, vy = _walls(g, vx, vy, m=70.0)
        return dir_index(vx, vy), 0


class HeuristicAgent:
    """Ręcznie napisana strategia: podejdź na dobry dystans, rzucaj, uciekaj przed zagrożeniem."""
    name = "heuristic"

    def __init__(self, plan=False):
        self.plan = plan
        if plan:
            self.name = "heuristic+plan"

    def act(self, g):
        h = g.hoop
        threats = _threats(g)
        near = min(threats, key=lambda e: dist(e.x, e.y, g.px, g.py), default=None)
        dn = dist(near.x, near.y, g.px, g.py) if near else math.inf
        d = g.hoop_dist()
        max_range, want = C.SHOT_RANGE, 58.0
        max_range, want = C.CHARGE_RANGE_MAX, 165.0
        blocked = king = go_crown = hunt = False
        in_combo = False
        blocked = g.line_blocked()
        king = g.king > 0
        in_combo = g.combo_left > 0
        spot = None
        if self.plan:
            if h is not None:
                # rzucaj z punktu leżącego po drodze do następnej obręczy
                nx, ny = g.next_hoop[0] - h.x, g.next_hoop[1] - h.y
                nd = math.hypot(nx, ny) or 1.0
                spot = (clamp(h.x + nx / nd * 185, 30, C.W - 30), clamp(h.y + ny / nd * 185, 30, C.H - 30))
            else:
                # przerwa: ustaw się w zasięgu obręczy, która zaraz się pojawi
                ux, uy = g.next_hoop
                vx0, vy0 = g.px - ux, g.py - uy
                vd = math.hypot(vx0, vy0) or 1.0
                spot = (clamp(ux + vx0 / vd * 165, 30, C.W - 30), clamp(uy + vy0 / vd * 165, 30, C.H - 30))
        sd = dist(g.px, g.py, spot[0], spot[1]) if spot else 0.0
        vx = vy = 0.0
        chasers = g.nearest_chasers(1)
        if king and chasers and dist(chasers[0].x, chasers[0].y, g.px, g.py) < 320:
            # tryb KING: poluj na najbliższego goniącego
            hunt = True
            c0 = chasers[0]
            dc = dist(c0.x, c0.y, g.px, g.py) or 1.0
            vx, vy = (c0.x - g.px) / dc, (c0.y - g.py) / dc
        if not hunt:
            cr = g.crown
            if cr is not None:
                dc = dist(cr.x, cr.y, g.px, g.py) or 1.0
                hoop_time = h.time if h is not None else math.inf
                if dc < 260 and cr.time > dc / C.SPEED + 0.35 and hoop_time > dc / C.SPEED + 1.2 and not in_combo:
                    go_crown = True
                    vx, vy = (cr.x - g.px) / dc, (cr.y - g.py) / dc
            if not go_crown:
                if spot is not None and sd > 16:
                    vx, vy = (spot[0] - g.px) / sd, (spot[1] - g.py) / sd
                elif h is None:
                    # przerwa bez obręczy: odejdź w stronę środka, z dala od rogów
                    vx, vy = (C.W / 2 - g.px) / C.W * 1.5, (C.H / 2 - g.py) / C.H * 1.5
                elif spot is None and h is not None:
                    tx, ty = (h.x - g.px) / (d or 1.0), (h.y - g.py) / (d or 1.0)
                    if d > want:
                        vx, vy = tx, ty
                    elif d < want - 60:
                        vx, vy = -tx * 0.6, -ty * 0.6
                if blocked and g.orbiters:
                    # obejdź obrońcę bokiem
                    tx, ty = (h.x - g.px) / (d or 1.0), (h.y - g.py) / (d or 1.0)
                    o = g.orbiters[0]
                    side = (o.x - g.px) * -ty + (o.y - g.py) * tx
                    sg = -1 if side > 0 else 1
                    vx += -ty * sg * 1.1
                    vy += tx * sg * 1.1
            if not king:
                fx, fy = _flee(g, threats)
                vx, vy = vx + fx, vy + fy
        vx, vy = _walls(g, vx, vy)

        button = 0
        here = spot is None or sd < 55 or dn < 90 or (h is not None and h.time < 2.2)
        here = here or (in_combo and g.combo_left < 0.3)
        if h is None and self.plan and g.cooldown <= 0 and g.ball is None and dn > 130:
            button = 1  # ładuj rzut w przerwie, zanim obręcz się pojawi
        if h is not None and g.cooldown <= 0 and g.ball is None and d <= max_range - 6:
            rn = g.reach()
            ok = rn >= d + 10 and not blocked and dn > 46 and here
            if g.charging:
                urgent = h.time < 1.1 and rn >= d and not blocked
                if (getattr(C, "W_SWISH_MOVE", None) is not None and getattr(g, "_lm", 0) != 0
                        and not urgent and not blocked and dn > 46 and here and rn >= d - 5):
                    return 0, 1   # M1/M2: stan w miejscu krok przed puszczeniem (okno w biegu jest wezsze)
                button = 0 if (ok or urgent) else 1
            elif not go_crown and not (hunt and h.time > 2.5) and (spot is None or sd < 110 or h.time < 2.4 or in_combo):
                button = 1
        return dir_index(vx, vy), button


class BaitAgent:
    """Heurystyka + celowanie w okno swisha (z szumem) + reguła korony: gdy korona jest i mooków >= k,
    idź do korony, stań tuż przy niej i czekaj, aż w R_WAVE będzie >= m mooków albo najbliższy zagrożeniem
    < safe albo korona < 1 s życia; wtedy łap. crown_mode: 'bait' | 'catch' | 'ignore'."""
    name = "bait"
    def __init__(self, seed=0, plan=False, k=3, m=3, safe=60.0, crown_mode="bait", aim=True, sigma=15.0,
                 aim_shift=-5.0, max_wait=99.0, charge_safe=110.0):
        self.b = HeuristicAgent(plan=plan)
        self.rng = random.Random(seed * 31 + 7)
        self.k, self.m, self.safe, self.mode, self.aim, self.sigma = k, m, safe, crown_mode, aim, sigma
        self.shift = aim_shift
        self.charge_safe = charge_safe
        self.off = None
        self.waited = 0.0
        self.phase = False

    def act(self, g):
        c = getattr(g, 'crown', None)
        if c is not None and g.king <= 0 and self.mode != "ignore" and len(g.chasers) >= self.k:
            self.phase = True
            return self._crown(g, c)
        self.phase = False
        self.waited = 0.0
        if hasattr(g, 'crown'): g.crown = None
        try:
            mv, btn = self.b.act(g)
        finally:
            if hasattr(g, 'crown'): g.crown = c
        if self.aim:
            btn = self._aim(g, btn)
        return mv, btn

    def _crown(self, g, c):
        th = _threats(g)
        dn = min((dist(e.x, e.y, g.px, g.py) for e in th), default=math.inf)
        dc = dist(c.x, c.y, g.px, g.py) or 1.0
        vx, vy = (c.x - g.px) / dc, (c.y - g.py) / dc
        if self.mode == "bait" and dc <= 40.0:
            cnt = sum(1 for e in g.chasers if dist(e.x, e.y, g.px, g.py) < C.R_WAVE)
            if cnt >= self.m or dn < self.safe or c.time < 1.0 or self.waited > self.max_wait():
                pass  # lap: ruszaj do korony
            else:
                self.waited += C.DT * C.FRAME_SKIP
                return 0, 0
        fx, fy = _flee(g, th, radius=70.0 if self.mode == "bait" else 115.0)
        vx, vy = vx + fx * 0.5, vy + fy * 0.5
        vx, vy = _walls(g, vx, vy)
        return dir_index(vx, vy), 0

    def max_wait(self): return 99.0

    def _aim(self, g, btn):
        h = g.hoop
        if h is None:
            return btn
        d = g.hoop_dist()
        near0 = min((dist(e.x, e.y, g.px, g.py) for e in _threats(g)), default=math.inf)
        if not g.charging:
            if btn and self.charge_safe and near0 < self.charge_safe:
                return 0
            if btn:
                self.off = C.W_SWISH / 2 + self.shift + self.rng.gauss(0, self.sigma)
            return btn
        rn = g.reach()
        near = min((dist(e.x, e.y, g.px, g.py) for e in _threats(g)), default=math.inf)
        if self.off is None:
            self.off = C.W_SWISH / 2 + self.shift
        ready = rn >= d + self.off
        blocked = g.line_blocked() if hasattr(g, "line_blocked") else False
        urgent = h.time < 1.1 and rn >= d
        if btn == 0:  # heurystyka chce puscic
            if ready or urgent or blocked or near <= 46 or h.time < 1.3 or d + self.off > C.CHARGE_RANGE_MAX or rn >= C.CHARGE_RANGE_MAX - 1:
                return 0
            return 1
        # chce trzymac dalej
        if ready and not blocked and near > 46:
            return 0
        return 1


AGENTS = {
    "random": lambda seed=None: RandomAgent(seed),
    "evader": lambda seed=None: EvaderAgent(),
    "heuristic": lambda seed=None: HeuristicAgent(),
    "plan": lambda seed=None: HeuristicAgent(plan=True),
    "bait": lambda seed=None: BaitAgent(seed or 0),
    "heur_crown3": lambda seed=None: BaitAgent(seed or 0, plan=True, aim=False, charge_safe=0.0, k=3),
}
