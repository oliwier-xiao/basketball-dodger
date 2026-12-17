"""Warianty v0.5 jako monkeypatche w procesie roboczym (repo nietknięte). apply(mod, name) jest idempotentne w procesie."""
import math
_applied = {}
def dist(ax, ay, bx, by): return math.hypot(ax - bx, ay - by)

VARIANTS = {
    # nazwa: (opis, typ)  typ: 'v0.5-własny' albo 'zmienia starszą mechanikę'
    "base":   ("v0.5 bez zmian", "-"),
    "A1":     ("podgląd prawdziwy: przy trafieniu/wygaśnięciu next_hoop losowany ponownie, jeśli < 220 px od gracza (i >= 240 od obecnej obręczy)", "v0.5-własny"),
    "A2":     ("jak A1, ale próg 330 px od gracza (po przejściu przerwy ~220 px)", "v0.5-własny"),
    "B1":     ("mnożnik serii nie liczy się do swisha (swish płaci make_3 x1)", "v0.5-własny"),
    "B2":     ("swish nie przedłuża serii (streak i okno bez zmian, płaci obecny mnożnik)", "v0.5-własny"),
    "C12":    ("okno serii COMBO_WINDOW 1.2 s (było 1.8)", "v0.5-własny"),
    "C06":    ("okno serii COMBO_WINDOW 0.6 s", "v0.5-własny"),
    "D":      ("obrońca pojawia się już w pierścieniu nowej obręczy (od strony gracza)", "zmienia starszą mechanikę"),
    "E1":     ("A2 + C12 (podgląd prawdziwy + krótkie okno)", "v0.5-własny"),
    "E2":     ("A2 + B1 + C12", "v0.5-własny"),
    "F1":     ("A2 + C06 (podgląd prawdziwy 330 + okno 0,6 s)", "v0.5-własny"),
    "F2":     ("A1 + C06 (podgląd prawdziwy 220 + okno 0,6 s)", "v0.5-własny"),
}

def _redraw_next(self, G, C, P):
    """Nowy next_hoop: >= NEXT_MIN_DIST od (b)yłej obręczy i >= P od gracza; gdy się nie da, najlepszy kandydat."""
    h = self._prev_hoop_xy
    best, bs = None, -1.0
    for _ in range(80):
        x = C.HOOP_MARGIN + self.rng.random() * (C.W - 2 * C.HOOP_MARGIN)
        y = C.HOOP_MARGIN + self.rng.random() * (C.H - 2 * C.HOOP_MARGIN)
        s = min(dist(x, y, h[0], h[1]) / C.NEXT_MIN_DIST, dist(x, y, self.px, self.py) / P)
        if s >= 1.0:
            return x, y
        if s > bs: best, bs = (x, y), s
    return best

def apply(mod, name):
    if _applied.get(mod.name) is not None:
        assert _applied[mod.name] == name, "proces roboczy ma już inny wariant"
        return
    _applied[mod.name] = name
    if name == "base": return
    G, C = mod.game, mod.config
    parts = {"E1": ("A2", "C12"), "E2": ("A2", "B1", "C12"), "F1": ("A2", "C06"), "F2": ("A1", "C06")}.get(name, (name,))
    for p in parts:
        if p in ("A1", "A2"):
            P = 220.0 if p == "A1" else 330.0
            orig = G.Game._hoop_done
            def _hoop_done(self, orig=orig, P=P):
                h = self.hoop
                if h is not None and self.next_hoop is not None and dist(self.next_hoop[0], self.next_hoop[1], self.px, self.py) < P:
                    self._prev_hoop_xy = (h.x, h.y)
                    self.next_hoop = _redraw_next(self, G, C, P)
                orig(self)
            G.Game._hoop_done = _hoop_done
        elif p == "C12": C.COMBO_WINDOW = 1.2
        elif p == "C06": C.COMBO_WINDOW = 0.6
        elif p in ("B1", "B2"):
            orig_score = G.Game._score
            def _score(self, points, swish, p=p, orig=orig_score):
                if not swish:
                    return orig(self, points, swish)
                if p == "B1":
                    # mnożnik nie dotyczy swisha: tymczasowo płać x1 (seria rośnie normalnie)
                    self.multiplier = lambda: 1.0
                    try: return orig(self, points, swish)
                    finally: self.__dict__.pop('multiplier', None)
                # B2: swish nie przedłuża serii: streak/okno z przed trafienia przywrócone po policzeniu nagrody
                st0, cl0 = self.streak, self.combo_left
                # płać obecny mnożnik (streak bez przyrostu): ustaw streak-1, bo _score doda 1 gdy okno trwa
                if cl0 > 0:
                    self.streak = max(0, st0 - 1)
                    orig(self, points, swish)
                    self.streak, self.combo_left = st0, cl0
                else:
                    orig(self, points, swish)
                    self.streak, self.combo_left = 0, 0.0
            G.Game._score = _score
        elif p == "D":
            orig = G.Game._spawn_hoop
            def _spawn_hoop(self, orig=orig):
                orig(self)
                h = self.hoop
                for i, o in enumerate(self.orbiters):
                    base = math.atan2(self.py - h.y, self.px - h.x)
                    a = base + (0.0 if i == 0 else math.pi * 0.7)
                    o.x, o.y = h.x + math.cos(a) * C.ORB_RING, h.y + math.sin(a) * C.ORB_RING
            G.Game._spawn_hoop = _spawn_hoop
