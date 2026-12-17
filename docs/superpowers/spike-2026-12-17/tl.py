"""Biblioteka strojeniowa: ladowanie wydania, agenci (bait, polityki zdegenerowane), runner epizodow.
Parametry zawsze jawnie (ver, ovr, ...) bo Python 3.14 uzywa forkserver."""
import sys, os, math, copy, random, statistics, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
M = type("M", (), {})()   # M.C, M.G (modul game), M.B (baselines), M.ver
_defaults = {}


def load(ver):
    if getattr(M, "ver", None) == ver:
        return
    for k in [k for k in sys.modules if k.startswith("hoopdodger")]:
        del sys.modules[k]
    sys.path[:] = [p for p in sys.path if not (p.startswith(HERE + "/v0_") or p.startswith(HERE + "/old/"))]
    sys.path.insert(0, f"{HERE}/{ver}")  # ver: "v0_5" albo "old/v0_5"
    M.C = importlib.import_module("hoopdodger.config")
    M.G = importlib.import_module("hoopdodger.game")
    M.B = importlib.import_module("hoopdodger.baselines")
    M.ver = ver
    C = M.C
    _defaults.clear()
    _defaults.update({k: copy.deepcopy(getattr(C, k)) for k in dir(C) if k.isupper()})


def configure(ver, ovr=None):
    """Przywroc domyslne i naloz ovr: {'R_WAVE': 80, 'REWARDS': {'out': .3}, 'DIFF': {3: {'chasers': 9}}}."""
    load(ver)
    C = M.C
    for k, v in _defaults.items():
        setattr(C, k, copy.deepcopy(v))
    for k, v in (ovr or {}).items():
        if k == "REWARDS":
            C.REWARDS.update(v)
        elif k == "DIFF":
            for d, kv in v.items():
                C.DIFFICULTIES[d].update(kv)
        else:
            setattr(C, k, v)


def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


# ------------------------------------------------------------------ agenci

class Rnd:
    def __init__(self, seed): self.r = random.Random(seed)
    def act(self, g): return self.r.randrange(9), self.r.randrange(2)


class Evader:
    def __init__(self, seed=0): self.b = M.B.EvaderAgent()
    def act(self, g): return self.b.act(g)


class Heur:
    """Oryginalna heurystyka (bez zmian)."""
    def __init__(self, seed=0, plan=False): self.b = M.B.HeuristicAgent(plan=plan)
    def act(self, g): return self.b.act(g)


class Bait:
    """Heurystyka + celowanie w okno swisha (z szumem) + regula korony (idz, stoj, czekaj, lap).
    k: min. liczba mookow zeby isc po korone; m: min. mookow w R_WAVE zeby lapac; safe: dystans bezpieczny;
    crown_mode: 'bait' | 'catch' | 'ignore'; aim: czy celowac w okno swisha; sigma: szum celowania [px]."""
    def __init__(self, seed=0, plan=False, k=3, m=3, safe=60.0, crown_mode="bait", aim=True, sigma=15.0,
                 aim_shift=-5.0, max_wait=99.0, charge_safe=110.0):
        self.b = M.B.HeuristicAgent(plan=plan)
        self.rng = random.Random(seed * 31 + 7)
        self.k, self.m, self.safe, self.mode, self.aim, self.sigma = k, m, safe, crown_mode, aim, sigma
        self.shift = aim_shift
        self.charge_safe = charge_safe
        self.off = None
        self.waited = 0.0
        self.phase = False

    def act(self, g):
        C, B = M.C, M.B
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
        C, B = M.C, M.B
        th = B._threats(g)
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
        fx, fy = B._flee(g, th, radius=70.0 if self.mode == "bait" else 115.0)
        vx, vy = vx + fx * 0.5, vy + fy * 0.5
        vx, vy = B._walls(g, vx, vy)
        return B.dir_index(vx, vy), 0

    def max_wait(self): return 99.0

    def _aim(self, g, btn):
        C = M.C
        h = g.hoop
        if h is None:
            return btn
        d = g.hoop_dist()
        near0 = min((dist(e.x, e.y, g.px, g.py) for e in M.B._threats(g)), default=math.inf)
        if not g.charging:
            if btn and self.charge_safe and near0 < self.charge_safe:
                return 0
            if btn:
                self.off = C.W_SWISH / 2 + self.shift + self.rng.gauss(0, self.sigma)
            return btn
        rn = g.reach()
        near = min((dist(e.x, e.y, g.px, g.py) for e in M.B._threats(g)), default=math.inf)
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


class Farmer:
    """Zdegenerowane: 'crowns' = tylko korony, nigdy nie rzuca; 'shots' = tylko kosze, ignoruje korony;
    'always' = zawsze lapie od razu (heurystyka+celowanie)."""
    def __init__(self, seed=0, kind="crowns"):
        self.kind = kind
        if kind == "crowns":
            self.b = Bait(seed, crown_mode="bait", k=0, m=3)
        elif kind == "shots":
            self.b = Bait(seed, crown_mode="ignore")
        else:
            self.b = Bait(seed, crown_mode="catch", k=0)
    def act(self, g):
        mv, btn = self.b.act(g)
        if self.kind == "crowns":
            if getattr(g, 'crown', None) is None and getattr(g, 'king', 0) <= 0:
                # bez korony: uciekaj (jak Evader), nie rzucaj
                th = M.B._threats(g)
                vx, vy = M.B._flee(g, th, radius=160.0)
                vx += (M.C.W / 2 - g.px) / M.C.W * 1.2; vy += (M.C.H / 2 - g.py) / M.C.H * 1.2
                vx, vy = M.B._walls(g, vx, vy, m=70.0)
                return M.B.dir_index(vx, vy), 0
            return mv, 0
        return mv, btn


def make_agent(spec, seed):
    kind, kw = spec if isinstance(spec, tuple) else (spec, {})
    if kind == "random": return Rnd(seed)
    if kind == "evader": return Evader(seed)
    if kind == "heur": return Heur(seed, **kw)
    if kind == "bait": return Bait(seed, **kw)
    if kind == "farm": return Farmer(seed, **kw)
    raise KeyError(kind)


# ------------------------------------------------------------------ runner

def ret_of(g): return sum(g.reward_parts.values())


def episode(ver, diff, seed, spec, ovr=None):
    configure(ver, ovr)
    g = M.G.Game(diff, seed)
    ag = make_agent(spec, seed)
    crowns_seen = 0; steps = n3 = n5 = 0
    while True:
        _, r, te, tr, _ = g.step(ag.act(g))
        steps += 1; n3 += len(g.chasers) >= 3; n5 += len(g.chasers) >= 5
        for ev in g.events:
            if ev[0] == "crown": crowns_seen += 1
        if te or tr: break
    st = dict(g.stats)
    return dict(ret=ret_of(g), sec=g.ticks * M.C.DT, died=te, score=g.score, appear=crowns_seen, f3=n3 / steps, f5=n5 / steps,
                parts=dict(g.reward_parts), **st)


def job_ep(a):
    return episode(*a)


def ms(xs):
    xs = list(xs)
    if not xs: return "n/a"
    return f"{statistics.mean(xs):.2f}±{statistics.pstdev(xs) if len(xs) > 1 else 0:.2f}"


def med(xs): return statistics.median(list(xs))
