"""Nakłada zmiany strojeniowe na kopie wydań (v0_2..v0_5). Uruchom: python3 port.py"""
import re, sys
def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:60], s.count(old))
    return s.replace(old, new)

def patch_game(s, ver):
    s = rep(s, '''class Chaser:
    def __init__(self, x, y, fast):
        self.x, self.y, self.fast = x, y, fast''', '''class Chaser:
    def __init__(self, x, y, fast, born=0):
        self.x, self.y, self.fast = x, y, fast
        self.born = born   # tick spawnu (pomiar farmienia: mooki zespawnowane po koronie)''')
    s = rep(s, '''    def __init__(self, x0, y0, x1, y1, hoop, points):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1''', '''    def __init__(self, x0, y0, x1, y1, hoop, points, swish=False):
        self.swish = swish
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1''')
    s = rep(s, "hearts_lost=0, bonks=0, crowns=0, outs=0, max_streak=0)",
            "hearts_lost=0, bonks=0, crowns=0, outs=0, max_streak=0,\n                          swishes=0, charged=0, outs_wave=0, outs_king=0, outs_new=0)")
    # --- _shot
    s = rep(s, '''        elif self.charging:
            shoot, shot_range = True, self.reach()
            self.charging = False
            self.charge = 0.0''', '''        elif self.charging:
            shoot, shot_range = True, self.reach()
            rel_charge = self.charge
            self.charging = False
            self.charge = 0.0''')
    s = rep(s, "        shoot, shot_range = False, C.SHOT_RANGE\n", "        shoot, shot_range, rel_charge = False, C.SHOT_RANGE, 0.0\n")
    s = rep(s, '''        self.stats["shots"] += 1
''', '''        self.stats["shots"] += 1
        charged = rel_charge >= C.SWISH_MIN_CHARGE
        if charged:
            self.stats["charged"] += 1
''')
    s = rep(s, "        self.ball = Ball(self.px, self.py, self.hoop.x, self.hoop.y, self.hoop, points)",
            "        swish = charged and 0.0 <= shot_range - d <= C.W_SWISH   # ladowany rzut konczy sie tuz za obreczą\n"
            "        if C.SWISH_3PT_ONLY and d <= C.SHOT_RANGE:\n"
            "            swish = False   # wariant: swish tylko za trojke\n"
            "        if C.RIM_ON and charged and shot_range - d > C.RIM_MAX:\n"
            "            # przeladowanie: piłka obija obręcz (rim out)\n"
            "            self.ball = Ball(self.px, self.py, self.hoop.x, self.hoop.y, None, 0)\n"
            "            self.ball.rim = True\n"
            "            return\n"
            "        self.ball = Ball(self.px, self.py, self.hoop.x, self.hoop.y, self.hoop, points, swish)")
    s = rep(s, '''        if b.hoop is None:
            self._add("airball", C.REWARDS["airball"])
            self.stats["airballs"] += 1''', '''        if b.hoop is None and b.rim:
            self._add("rim_out", C.REWARDS["rim_out"])
            self.stats["rim_outs"] += 1
            self.events.append(("miss", b.x, b.y, None))
            return False
        if b.hoop is None:
            self._add("airball", C.REWARDS["airball"])
            self.stats["airballs"] += 1''')
    s = rep(s, "        self.swish = swish\n", "        self.swish = swish\n        self.rim = False\n")
    s = rep(s, "swishes=0, charged=0,", "swishes=0, charged=0, rim_outs=0,")
    s = rep(s, "        self._score(b.points)\n", "        self._score(b.points, b.swish)\n")
    # --- _score
    s = rep(s, "    def _score(self, points):", "    def _score(self, points, swish=False):")
    s = rep(s, '''        keep = []
        for e in self.chasers:
            if dist(e.x, e.y, self.px, self.py) < C.BONK_RADIUS:
                self._add("bonk", C.REWARDS["bonk"])
                self.stats["bonks"] += 1
                self.events.append(("bonk", e.x, e.y, None))
            else:
                keep.append(e)
        self.chasers = keep
''', '''        if swish:
            self._add("swish", C.REWARDS["swish"])
            self.stats["swishes"] += 1
            self.events.append(("swish", self.hoop.x, self.hoop.y, None))
        # bonk: R1 (BONK_ON_MAKE=False): tylko swish; R2 (True): kazdy kosz bonkuje najblizszego,
        # a swish bonkuje SWISH_BONKS najblizszych (w promieniu BONK_RADIUS)
        nb = C.SWISH_BONKS if swish else (1 if C.BONK_ON_MAKE else 0)
        for e in self.nearest_chasers(nb):
            if dist(e.x, e.y, self.px, self.py) < C.BONK_RADIUS:
                self._add("bonk", C.REWARDS["bonk"])
                self.stats["bonks"] += 1
                self.events.append(("bonk", e.x, e.y, None))
                self.chasers = [c for c in self.chasers if c is not e]
''')
    # --- spawn: poprawka timera (okresowy reset przy suficie) + rampa
    i0 = s.index("    def _spawn_chasers(self):"); i1 = s.index("        side = int(self.rng.random() * 4)", i0)
    s = s[:i0] + '''    def spawn_interval(self):
        """Odstęp spawnu maleje liniowo do SPAWN_RAMP_MIN * spawn_every (presja rośnie w czasie)."""
        k = min(1.0, self.ticks * C.DT / C.SPAWN_RAMP_T)
        return self.diff["spawn_every"] * (1.0 - (1.0 - C.SPAWN_RAMP_MIN) * k)

    def _spawn_chasers(self):
        self.spawn_timer -= C.DT
        if self.spawn_timer > 0:
            return
        # Poprawka: timer odnawia się po KAŻDYM okresie, także przy suficie. Wcześniej schodził
        # poniżej zera i po wyczyszczeniu mook pojawiał się natychmiast.
        self.spawn_timer = self.spawn_interval()
        if len(self.chasers) >= self.diff["chasers"]:
            return
''' + s[i1:]
    s = rep(s, '''        self.chasers.append(Chaser(x, y, self.rng.random() < self.diff["fast_share"]))
        self.spawn_timer = self.diff["spawn_every"]''', '''        self.chasers.append(Chaser(x, y, self.rng.random() < self.diff["fast_share"], self.ticks))''')
    return s

def patch_crown(s, ver):
    s = rep(s, "        self.crown_timer = C.CROWN_FIRST\n", "        self.crown_timer = C.CROWN_FIRST\n        self.last_catch_tick = -1\n")
    # król: wyjście liczone jako out
    s = rep(s, '''                    self._add("out", C.REWARDS["out"])
                    self.stats["outs"] += 1
''', '''                    self._add("out", C.REWARDS["out"])
                    self.stats["outs"] += 1
                    self.stats["outs_king"] += 1
                    if e.born > self.last_catch_tick >= 0:
                        self.stats["outs_new"] += 1
''')
    s = rep(s, '''            self.king = C.KING_TIME
            self._add("crown", C.REWARDS["crown"])
            self.stats["crowns"] += 1
''', '''            self.king = C.KING_TIME
            self._add("crown", C.REWARDS["crown"])
            self.stats["crowns"] += 1
            self.last_catch_tick = self.ticks
            # fala: wyautowuje mooki w promieniu R_WAVE (obrońców nie rusza)
            keep = []
            for e in self.chasers:
                if dist(e.x, e.y, self.px, self.py) < C.R_WAVE:
                    self._add("out", C.REWARDS["out"])
                    self.stats["outs"] += 1
                    self.stats["outs_wave"] += 1
                    self.events.append(("out", e.x, e.y, None))
                else:
                    keep.append(e)
            self.chasers = keep
            self.events.append(("wave", self.px, self.py, C.R_WAVE))
''')
    s = rep(s, "                x, y = self._random_point(self.px, self.py, C.CROWN_MIN_DIST, margin=50)\n",
            "                x, y = self._crown_point()\n")
    s = rep(s, "    def _update_crown(self):", '''    def _crown_point(self):
        """Korona: >= CROWN_MIN_DIST od gracza i >= CROWN_HOOP_DIST od obręczy (objazd kosztuje rzut)."""
        best = None
        for _ in range(60):
            x, y = self._random_point(self.px, self.py, C.CROWN_MIN_DIST, margin=50)
            if self.hoop is None or dist(x, y, self.hoop.x, self.hoop.y) >= C.CROWN_HOOP_DIST:
                return x, y
            best = (x, y)
        return best

    def _update_crown(self):''')
    s = rep(s, "            self.last_catch_tick = self.ticks\n", "            self.last_catch_tick = self.ticks\n            if C.CROWN_BREAKS_STREAK and hasattr(self, 'streak'):\n                self.streak = 0\n                self.combo_left = 0.0\n")
    return s

OBS_EXTRA = '''        # presja i okazja do korony (v0.4+): mooki/sufit, mooki w zasięgu fali / 5, czas do kolejnej korony
        o.append(min(1.0, len(self.chasers) / self.diff["chasers"]))
        o.append(min(1.0, sum(1 for e in self.chasers if dist(e.x, e.y, self.px, self.py) < C.R_WAVE) / 5))
        o.append(0.0 if self.crown is not None else min(1.0, max(0.0, self.crown_timer) / C.CROWN_EVERY))
        return o'''
def patch_obs(s):
    j = s.rindex("        return o")
    assert s[j:].strip() == "return o", s[j:]
    s = s[:j] + OBS_EXTRA + "\n"
    s = rep(s, '''OBS_SIZE = len(OBS_NAMES)''', '''OBS_NAMES += ["chasers_frac", "wave_chasers", "crown_eta"]\nOBS_SIZE = len(OBS_NAMES)''')
    return s

def patch_cfg(s, ver):
    s = rep(s, "BONK_RADIUS = 110.0      # trafiony rzut usuwa mooki w tym promieniu",
'''BONK_RADIUS = 110.0      # swish usuwa NAJBLIZSZEGO mooka, jesli jest w tym promieniu
W_SWISH = 25.0           # swish: reach() - d w [0, W_SWISH]
SWISH_MIN_CHARGE = 0.1   # ladunek przy puszczeniu, ponizej: nigdy swish
BONK_ON_MAKE = False     # R1: bonk tylko przy swishu; True = R2: kazdy kosz bonkuje najblizszego
SWISH_BONKS = 1          # ilu najblizszych mookow bonkuje swish (R2: 2)
SWISH_3PT_ONLY = True    # True: swish tylko gdy d > SHOT_RANGE
RIM_ON = True            # True: reach - d > RIM_MAX (przeladowanie) = rim out (pudlo)
RIM_MAX = 60.0''')
    s = rep(s, "    bonk=0.2,", "    bonk=0.2,\n    swish=0.3,\n    rim_out=-0.05,")
    s = re.sub(r"per_tick=-0\.001,", "per_tick=0.0,", s)
    s = s.replace("hoop_expired=-0.5,", "hoop_expired=-0.1,")
    s = rep(s, "# Poziomy trudności", "SPAWN_RAMP_T = 90.0\nSPAWN_RAMP_MIN = 0.6\n\n# Poziomy trudności")
    return s

def patch_cfg_crown(s, ver):
    s = re.sub(r"CROWN_FIRST = [\d.]+ ", "CROWN_FIRST = 8.0 ", s)
    s = re.sub(r"CROWN_EVERY = [\d.]+ ", "CROWN_EVERY = 9.5 ", s)
    s = re.sub(r"CROWN_RETRY = [\d.]+ ", "CROWN_RETRY = 9.0 ", s)
    s = re.sub(r"CROWN_LIFE = [\d.]+", "CROWN_LIFE = 9.0", s)
    s = re.sub(r"CROWN_MIN_DIST = [\d.]+", "CROWN_MIN_DIST = 330.0", s)
    s = re.sub(r"KING_TIME = [\d.]+", "KING_TIME = 2.0\nR_WAVE = 70.0            # fala przy zlapaniu korony\nCROWN_HOOP_DIST = 300.0     # min. odleglosc korony od obreczy\nCROWN_BREAKS_STREAK = False   # zlapanie korony zrywa serie (v0.5)", s)
    s = re.sub(r"    crown=[\d.]+,[^\n]*", "    crown=0.0,            # sama korona nic nie daje", s)
    s = re.sub(r"    out=[\d.]+,[^\n]*", "    out=0.20,             # kazdy wyautowany mook: fala i KING", s)
    return s

DIFFS = {  # (chasers, spawn_every, fast_share) dla D1, D2, D3
    "v0_2": [(3, 6.5, 0.0), (6, 5.0, 0.05), (8, 3.2, 0.15)],
    "v0_3": [(4, 6.0, 0.0), (6, 5.0, 0.05), (8, 3.5, 0.15)],
    "v0_4": [(4, 8.0, 0.0), (6, 5.5, 0.0), (8, 3.5, 0.15)],
    "v0_5": [(4, 6.0, 0.0), (6, 5.5, 0.0), (8, 3.5, 0.15)],
}
def patch_diffs(s, ver):
    it = iter(DIFFS[ver])
    def f(m):
        c, se, fs = next(it); return f"chasers={c}, spawn_every={se}, fast_share={fs}"
    return re.sub(r"chasers=\d+, spawn_every=[\d.]+, fast_share=[\d.]+", f, s)


def patch_spawn(s):
    i0 = s.index("    def _spawn_chasers(self):"); i1 = s.index("        side = int(self.rng.random() * 4)", i0)
    s = s[:i0] + '''    def spawn_interval(self):
        """Odstęp spawnu maleje liniowo do SPAWN_RAMP_MIN * spawn_every (presja rośnie w czasie)."""
        k = min(1.0, self.ticks * C.DT / C.SPAWN_RAMP_T)
        return self.diff["spawn_every"] * (1.0 - (1.0 - C.SPAWN_RAMP_MIN) * k)

    def _spawn_chasers(self):
        self.spawn_timer -= C.DT
        if self.spawn_timer > 0:
            return
        # Poprawka: timer odnawia się po KAŻDYM okresie, także przy suficie.
        self.spawn_timer = self.spawn_interval()
        if len(self.chasers) >= self.diff["chasers"]:
            return
''' + s[i1:]
    s = rep(s, '''        self.chasers.append(Chaser(x, y, self.rng.random() < self.diff["fast_share"]))
        self.spawn_timer = self.diff["spawn_every"]''', '''        self.chasers.append(Chaser(x, y, self.rng.random() < self.diff["fast_share"], self.ticks))''')
    return s

def patch_game_v01(s):
    s = rep(s, "    def __init__(self, x, y, fast):\n        self.x, self.y, self.fast = x, y, fast", "    def __init__(self, x, y, fast, born=0):\n        self.x, self.y, self.fast = x, y, fast\n        self.born = born")
    s = rep(s, '''        keep = []
        for e in self.chasers:
            if dist(e.x, e.y, self.px, self.py) < C.BONK_RADIUS:
                self._add("bonk", C.REWARDS["bonk"])
                self.stats["bonks"] += 1
                self.events.append(("bonk", e.x, e.y, None))
            else:
                keep.append(e)
        self.chasers = keep
''', '''        # bonk: kazdy kosz usuwa tylko NAJBLIZSZEGO mooka w promieniu BONK_RADIUS
        for e in self.nearest_chasers(1):
            if dist(e.x, e.y, self.px, self.py) < C.BONK_RADIUS:
                self._add("bonk", C.REWARDS["bonk"])
                self.stats["bonks"] += 1
                self.events.append(("bonk", e.x, e.y, None))
                self.chasers = [c for c in self.chasers if c is not e]
''')
    # SHOT_ROOT: rzut unieruchamia gracza (koszt rzutu pod presja); 0 = wyłączone
    s = rep(s, "        self.cooldown = 0.0\n", "        self.cooldown = 0.0\n        self.root = 0.0\n")
    s = rep(s, "        self.cooldown = max(0.0, self.cooldown - C.DT)\n", "        self.cooldown = max(0.0, self.cooldown - C.DT)\n        self.root = max(0.0, self.root - C.DT)\n")
    s = rep(s, "    def _move_player(self, move):\n        if move == 0:", "    def _move_player(self, move):\n        if move == 0 or self.root > 0:")
    s = rep(s, "        self.cooldown = C.SHOT_COOLDOWN\n", "        self.cooldown = C.SHOT_COOLDOWN\n        self.root = C.SHOT_ROOT\n")
    # HIT_CANCELS_SHOT: utrata serca w locie piłki anuluje rzut
    s = rep(s, "        self.hearts -= 1\n", "        self.hearts -= 1\n        if C.HIT_CANCELS_SHOT and self.ball is not None:\n            self.events.append((\"miss\", self.ball.x, self.ball.y, None))\n            self.ball = None\n")
    return patch_spawn(s)

def patch_cfg_v01(s):
    s = s.replace("per_tick=-0.001,", "per_tick=0.0,").replace("hoop_expired=-0.5,", "hoop_expired=-0.1,")
    s = rep(s, "BONK_RADIUS = 110.0      # trafiony rzut usuwa mooki w tym promieniu", "BONK_RADIUS = 110.0      # kazdy kosz usuwa NAJBLIZSZEGO mooka w tym promieniu")
    s = rep(s, "# Poziomy trudności", "SHOT_ROOT = 0.0           # s unieruchomienia gracza po rzucie (0 = brak)\nHIT_CANCELS_SHOT = False  # True: strata serca w locie piłki anuluje rzut\n\nSPAWN_RAMP_T = 90.0\nSPAWN_RAMP_MIN = 0.6\n\n# Poziomy trudności")
    return s

DIFFS["v0_1"] = [(3, 6.0, 0.0), (5, 5.0, 0.0), (7, 3.6, 0.1)]

if __name__ == "__main__":
    import shutil
    for ver in sys.argv[1:]:
        for fn in ("game.py", "config.py"): shutil.copy(f"old/{ver}/hoopdodger/{fn}", f"{ver}/hoopdodger/{fn}")
        g = f"{ver}/hoopdodger/game.py"; c = f"{ver}/hoopdodger/config.py"
        s = open(g).read(); s = patch_game_v01(s) if ver == "v0_1" else patch_game(s, ver)
        if ver in ("v0_4", "v0_5"):
            s = patch_crown(s, ver); s = patch_obs(s)
        open(g, "w").write(s)
        new = patch_cfg_v01(open(c).read()) if ver == "v0_1" else patch_cfg(open(c).read(), ver)
        if ver in ("v0_4", "v0_5"): new = patch_cfg_crown(new, ver)
        new = patch_diffs(new, ver)
        open(c, "w").write(new)
        print("ok", ver)
