"""Polityka 'ustaw się pod podgląd' (tylko v0.5): w przerwie idzie na punkt ~R px od NASTĘPNEJ obręczy,
po stronie z dala od mooków/obrońcy, nastawia ładunek tak, żeby swish był gotowy zaraz po pojawieniu się obręczy.
mode='swish': R~95 (poza 80 px), rzut ładowany w okno swisha; mode='tap': R~62 (w zasięgu 2 pkt), rzut od razu."""
import sys, math, random
sys.path.insert(0, "/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/basketball-dodger")
from analysis.common import dist, heuristic, threats

class PreviewPol:
    def __init__(self, mod, seed=0, mode="swish", R=None, sigma=6.0, preload=True, avoid=True):
        self.mod = mod; self.mode = mode
        self.R = R if R is not None else (95.0 if mode == "swish" else 62.0)
        self.base = heuristic(mod, plan=True, use_crown=False)
        self.rng = random.Random(seed * 17 + 5)
        self.sigma = sigma; self.preload = preload; self.avoid = avoid
        self.S = None; self.S_for = None; self.off = None; self.tap_phase = 0; self.hoop_obj = None; self.t_h = 0

    def _spot(self, g):
        C, B = self.mod.config, self.mod.baselines
        nx, ny = g.next_hoop
        th = threats(self.mod, g) + [o for o in g.orbiters if not o.chasing]
        best, bc = None, 1e9
        for k in range(24):
            a = k * math.pi / 12
            x, y = nx + math.cos(a) * self.R, ny + math.sin(a) * self.R
            if not (28 < x < C.W - 28 and 28 < y < C.H - 28): continue
            tr = dist(x, y, g.px, g.py)
            # kara za mooki/obrońców blisko punktu (w chwili spawnu będą bliżej gracza niż teraz): nie stawaj w tłumie
            dm = min([dist(e.x, e.y, x, y) for e in g.chasers] or [999.0])
            do = min([dist(o.x, o.y, x, y) for o in g.orbiters] or [999.0])
            c = tr + (2.0 * max(0.0, 150 - dm) if self.avoid else 0) + (1.0 * max(0.0, 150 - do) if self.avoid else 0)
            if c < bc: bc, best = c, (x, y)
        return best if best else (min(C.W - 30, max(30, nx)), min(C.H - 30, max(30, ny)))

    def act(self, g):
        C, B = self.mod.config, self.mod.baselines
        h = g.hoop
        if h is not self.hoop_obj:
            self.hoop_obj = h; self.t_h = 0; self.tap_phase = 0
        self.t_h += 1
        age = (h.time_max - h.time) if h is not None else 0.0
        positioning = h is None or (g.ball is not None) or (h is not None and False)
        # nowa obręcz w trakcie lotu piłki starej: g.hoop istnieje, pozycjonuj pod g.next_hoop
        if positioning and not g.charging:
            S = self._spot(g)
            ds = dist(g.px, g.py, S[0], S[1])
            th = threats(self.mod, g)
            vx, vy = ((S[0] - g.px) / ds, (S[1] - g.py) / ds) if ds > 8 else (0.0, 0.0)
            fx, fy = B._flee(g, th)
            vx, vy = B._walls(g, vx + fx, vy + fy)
            mv = B.dir_index(vx, vy) if ds > 8 or fx or fy else 0
            btn = 0
            # nastaw ładunek: zacznij ładować na tyle wcześnie, żeby przy spawnie reach ≈ R + off
            if h is None and self.preload and self.mode == "swish" and ds <= 14 and g.cooldown <= 0 and g.ball is None:
                nx, ny = g.next_hoop
                dd = dist(g.px, g.py, nx, ny)
                need = max(0.0, (dd + 8.0 - C.SHOT_RANGE) / (C.CHARGE_RANGE_MAX - C.SHOT_RANGE)) * C.CHARGE_TIME
                if g.gap_left <= need - 0.07 and min([dist(e.x, e.y, g.px, g.py) for e in th] or [999.0]) > 60:
                    btn = 1; mv = 0
            return mv, btn
        if h is None:   # ładunek trwa w przerwie
            return 0, 1
        # obręcz aktywna
        d = g.hoop_dist(); th = threats(self.mod, g)
        dn = min([dist(e.x, e.y, g.px, g.py) for e in th] or [999.0])
        blocked = g.line_blocked()
        late = age > 3.2 or h.time < 1.6
        if self.mode == "swish":
            ok = 82 < d < 216 and not blocked and dn > 46 and g.cooldown <= 0 and not late
            if g.charging:
                if self.off is None: self.off = 8.0 + self.rng.gauss(0, self.sigma)
                rn = g.reach()
                if ok and rn >= d + self.off: self.off = None; return 0, 0
                if not ok and (blocked or dn <= 46): self.off = None; return 0, 0 if rn >= d - 4 else 1
                if rn >= C.CHARGE_RANGE_MAX - 1: self.off = None; return 0, 0
                return 0, 1
            if ok and g.ball is None:
                self.off = 8.0 + self.rng.gauss(0, self.sigma)
                return 0, 1       # stój i ładuj
            if 70 <= d <= 82 and g.ball is None and not blocked:   # za blisko na swisha: odejdź krok
                vx, vy = (g.px - h.x) / (d or 1), (g.py - h.y) / (d or 1)
                fx, fy = B._flee(g, th); vx, vy = B._walls(g, vx + fx, vy + fy)
                return B.dir_index(vx, vy), 0
            return self.base.act(g)
        # tap
        if g.charging and self.tap_phase == 1:
            self.tap_phase = 0
            return 0, 0
        if d < C.SHOT_RANGE - 4 and g.cooldown <= 0 and g.ball is None and not blocked and dn > 40 and not g.charging:
            self.tap_phase = 1
            return 0, 1
        # podejdź na ~55 px od obręczy (z ucieczką przed mookami), potem tap
        tx, ty = (h.x - g.px) / (d or 1.0), (h.y - g.py) / (d or 1.0)
        fx, fy = B._flee(g, th)
        if blocked and g.orbiters:
            o = g.orbiters[0]; side = (o.x - g.px) * -ty + (o.y - g.py) * tx; sg = -1 if side > 0 else 1
            tx, ty = tx - ty * sg * 0.8, ty + tx * sg * 0.8
        k = 1.0 if d > 60 else 0.0
        vx, vy = B._walls(g, tx * k + fx, ty * k + fy)
        return B.dir_index(vx, vy), 0
