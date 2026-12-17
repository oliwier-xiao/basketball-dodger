"""Agenci bazowi (nie RL): punkt odniesienia dla agenta uczącego się.

Każdy agent ma metodę act(game) -> (move, button). Agenci bazowi czytają stan gry
wprost, agent RL powinien widzieć tylko game.observation().
"""
import math
import random

from . import config as C
from .game import DIRS, clamp, dist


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
    """Wszystko, co może zabrać serce: mooki i obrońcy w przerwie bez obręczy."""
    return list(g.chasers) + [o for o in g.orbiters if o.chasing and o.stun <= 0]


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
    """Ręcznie napisana strategia: podejdź na dobry dystans, ładuj rzut, uciekaj przed mookami.

    Obchodzi obrońcę, który stoi na linii rzutu, i nie puszcza rzutu przez blok. Puszcza rzut,
    gdy zapas zasięgu (reach - d) wynosi co najmniej 10 px. Jeśli w poprzednim kroku szedł,
    a rzut jest blisko gotowy, staje w miejscu i dalej ładuje: swish ma wtedy pełne okno 25 px.
    W trybie KING poluje na najbliższego mooka, a po koronę idzie, gdy jest blisko, starcza czasu
    i nie trwa seria (use_crown=False wyłącza tę regułę).
    Z plan=True stawia się po drodze do następnej obręczy (podgląd NEXT) i ładuje rzut w przerwie.
    """
    name = "heuristic"

    WANT = 165.0   # px: dystans, na który podchodzi do obręczy przed rzutem

    def __init__(self, plan=False, use_crown=True):
        self.plan = plan
        self.use_crown = use_crown
        if plan:
            self.name = "heuristic+plan"

    def _spot(self, g):
        """Punkt, w którym plan chce stanąć: po drodze do następnej obręczy albo w jej zasięgu."""
        h = g.hoop
        if h is not None:
            # rzucaj z punktu leżącego po drodze do następnej obręczy
            nx, ny = g.next_hoop[0] - h.x, g.next_hoop[1] - h.y
            nd = math.hypot(nx, ny) or 1.0
            return clamp(h.x + nx / nd * 185, 30, C.W - 30), clamp(h.y + ny / nd * 185, 30, C.H - 30)
        # przerwa: ustaw się w zasięgu obręczy, która zaraz się pojawi
        ux, uy = g.next_hoop
        vx0, vy0 = g.px - ux, g.py - uy
        vd = math.hypot(vx0, vy0) or 1.0
        return clamp(ux + vx0 / vd * self.WANT, 30, C.W - 30), clamp(uy + vy0 / vd * self.WANT, 30, C.H - 30)

    def act(self, g):
        h = g.hoop
        threats = _threats(g)
        near = min(threats, key=lambda e: dist(e.x, e.y, g.px, g.py), default=None)
        dn = dist(near.x, near.y, g.px, g.py) if near else math.inf
        d = g.hoop_dist()
        blocked = g.line_blocked()
        in_combo = g.combo_left > 0
        hunt = go_crown = False
        spot = self._spot(g) if self.plan else None
        sd = dist(g.px, g.py, spot[0], spot[1]) if spot else 0.0
        vx = vy = 0.0
        chasers = g.nearest_chasers(1)
        if g.king > 0 and chasers and dist(chasers[0].x, chasers[0].y, g.px, g.py) < 320:
            # tryb KING: poluj na najbliższego goniącego
            hunt = True
            c0 = chasers[0]
            dc = dist(c0.x, c0.y, g.px, g.py) or 1.0
            vx, vy = (c0.x - g.px) / dc, (c0.y - g.py) / dc
        if not hunt:
            cr = g.crown if self.use_crown else None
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
                elif spot is None:
                    tx, ty = (h.x - g.px) / (d or 1.0), (h.y - g.py) / (d or 1.0)
                    if d > self.WANT:
                        vx, vy = tx, ty
                    elif d < self.WANT - 60:
                        vx, vy = -tx * 0.6, -ty * 0.6
                if blocked and g.orbiters:
                    # obejdź obrońcę bokiem
                    tx, ty = (h.x - g.px) / (d or 1.0), (h.y - g.py) / (d or 1.0)
                    o = g.orbiters[0]
                    side = (o.x - g.px) * -ty + (o.y - g.py) * tx
                    sg = -1 if side > 0 else 1
                    vx += -ty * sg * 1.1
                    vy += tx * sg * 1.1
            if g.king <= 0:
                fx, fy = _flee(g, threats)
                vx, vy = vx + fx, vy + fy
        vx, vy = _walls(g, vx, vy)

        button = 0
        here = spot is None or sd < 55 or dn < 90 or (h is not None and h.time < 2.2)
        here = here or (in_combo and g.combo_left < 0.3)
        if h is None and self.plan and g.cooldown <= 0 and g.ball is None and dn > 130:
            button = 1  # ładuj rzut w przerwie, zanim obręcz się pojawi
        if h is not None and g.cooldown <= 0 and g.ball is None and d <= C.CHARGE_RANGE_MAX - 6:
            reach = g.reach()
            if g.charging:
                urgent = h.time < 1.1 and reach >= d and not blocked
                if g.last_move != 0 and not urgent and not blocked and dn > 46 and here and reach >= d - 5:
                    return 0, 1      # stań przed swishem: okno swisha po ruchu jest węższe
                button = 0 if ((reach >= d + 10 and not blocked and dn > 46 and here) or urgent) else 1
            elif not go_crown and not (hunt and h.time > 2.5) and (spot is None or sd < 110 or h.time < 2.4 or in_combo):
                button = 1
        return dir_index(vx, vy), button


class CrownAgent:
    """Heuristic z regułą korony: zwabia mooki pod koronę i łapie ją, gdy fala jest warta rzutu.

    Gdy korona leży, a mooków jest co najmniej K, idzie do korony (uciekając przed mookami w
    promieniu 70 px). Stoi przy niej (do 40 px) i czeka, aż fala trafi co najmniej M mooków,
    najbliższe zagrożenie będzie bliżej niż SAFE px albo korona będzie żyć krócej niż 1 s. Wtedy łapie.
    Poza tą regułą gra jak HeuristicAgent z plan=True, który nie goni korony sam z siebie.
    """
    name = "crown3"

    K = 3        # od tylu mooków na planszy warto iść po koronę
    M = 3        # tylu mooków w fali, żeby złapać
    SAFE = 60.0  # px: bliżej niż to nie czekamy

    def __init__(self):
        self.base = HeuristicAgent(plan=True, use_crown=False)

    def act(self, g):
        c = g.crown
        if c is not None and g.king <= 0 and len(g.chasers) >= self.K:
            return self._crown(g, c)
        return self.base.act(g)

    def _crown(self, g, c):
        threats = _threats(g)
        dn = min((dist(e.x, e.y, g.px, g.py) for e in threats), default=math.inf)
        dc = dist(c.x, c.y, g.px, g.py) or 1.0
        vx, vy = (c.x - g.px) / dc, (c.y - g.py) / dc
        if dc <= 40.0 and len(g.wave_hit()) < self.M and dn >= self.SAFE and c.time >= 1.0:
            return 0, 0     # czekaj na mooki w fali
        fx, fy = _flee(g, threats, radius=70.0)
        vx, vy = _walls(g, vx + fx * 0.5, vy + fy * 0.5)
        return dir_index(vx, vy), 0


AGENTS = {
    "random": lambda seed=None: RandomAgent(seed),
    "evader": lambda seed=None: EvaderAgent(),
    "heuristic": lambda seed=None: HeuristicAgent(),
    "plan": lambda seed=None: HeuristicAgent(plan=True),
    "crown3": lambda seed=None: CrownAgent(),
}
