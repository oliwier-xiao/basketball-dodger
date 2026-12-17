"""Przenosi zmiany R3 (P1, M2, stanie w miejscu) i fale T (v0.4) na archiwalne wydania v0_1..v0_4."""
import sys
def rep(s, old, new, must=True):
    if old not in s:
        assert not must, old[:60]; return s
    return s.replace(old, new, 1)
for v in sys.argv[1:]:
    f = f"{v}/hoopdodger/"
    g = open(f+"game.py").read(); c = open(f+"config.py").read(); b = open(f+"baselines.py").read()
    has_ch = "CHARGE_SLOW" in c; has_cr = "CROWN_FIRST" in c
    g = rep(g, "    def spawn_interval(self):", '''    def ceiling(self):
        c = self.diff["chasers"]
        if C.CEIL_GROW_EVERY:
            c = min(C.CEIL_MAX, c + int(self.ticks * C.DT / C.CEIL_GROW_EVERY))
        return c

    def spawn_interval(self):''')
    g = rep(g, 'if len(self.chasers) >= self.diff["chasers"]:', 'if len(self.chasers) >= self.ceiling():')
    g = rep(g, 'len(self.chasers) / self.diff["chasers"]))', 'len(self.chasers) / (self.diff["chasers"] if not C.CEIL_GROW_EVERY else C.CHASER_NORM)))', must=False)
    c = rep(c, "SPAWN_RAMP_T = 90.0", "CEIL_GROW_EVERY = None\nCEIL_MAX = 25\nCHASER_NORM = 15.0\nSPAWN_RAMP_T = 90.0")
    if has_ch:
        g = rep(g, "    def step(self, action):", "    _lm = 0\n    prev_move = 0\n\n    def step(self, action):")
        g = rep(g, "        self.events.clear()\n", "        self.events.clear()\n        self.prev_move = self._lm\n        self._lm = move\n")
        g = rep(g, "swish = charged and 0.0 <= shot_range - d <= C.W_SWISH", "w_sw = C.W_SWISH_MOVE if (C.W_SWISH_MOVE is not None and self.prev_move != 0) else C.W_SWISH\n        swish = charged and 0.0 <= shot_range - d <= w_sw")
        c = rep(c, "W_SWISH = 25.0", "W_SWISH_MOVE = None\nW_SWISH = 25.0")
        old = "                button = 0 if (ok or (h.time < 1.1 and rn >= d and not blocked)) else 1"
        new = '''                urgent = h.time < 1.1 and rn >= d and not blocked
                if (getattr(C, "W_SWISH_MOVE", None) is not None and getattr(g, "_lm", 0) != 0
                        and not urgent and not blocked and dn > 46 and here and rn >= d - 5):
                    return 0, 1
                button = 0 if (ok or urgent) else 1'''
        b = rep(b, old, new)
    if has_cr:
        g = rep(g, '''            keep = []
            for e in self.chasers:
                if dist(e.x, e.y, self.px, self.py) < C.R_WAVE:''', '''            keep = []
            hit = set(map(id, self.wave_hit()))
            for e in self.chasers:
                if id(e) in hit:''')
        g = rep(g, 'self.events.append(("wave", self.px, self.py, C.R_WAVE))', 'self.events.append(("wave", self.px, self.py, self.wave_r()))')
        g = rep(g, "    def _crown_point(self):", '''    def wave_r(self):
        r = C.R_WAVE
        if C.WAVE_PER:
            r = min(C.WAVE_CAP, r + C.WAVE_PER * max(0, len(self.chasers) - C.WAVE_N0))
        return r

    def wave_hit(self):
        r = self.wave_r()
        return [e for e in self.chasers if dist(e.x, e.y, self.px, self.py) < r]

    def _crown_point(self):''')
        b = rep(b, "cnt = sum(1 for e in g.chasers if dist(e.x, e.y, g.px, g.py) < C.R_WAVE)", "cnt = len(g.wave_hit())")
        c = rep(c, "KING_SPEEDUP = 1.15", "WAVE_PER = 0.0\nWAVE_CAP = 170.0\nWAVE_N0 = 0\nKING_SPEEDUP = 1.15")
    open(f+"game.py", "w").write(g); open(f+"config.py", "w").write(c); open(f+"baselines.py", "w").write(b)
