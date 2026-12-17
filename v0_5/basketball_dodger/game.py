"""Symulacja Basketball Dodger: czysty Python, bez grafiki i bez zależności.

Interfejs w stylu Gymnasium:
    game = Game(difficulty=2)
    obs = game.reset(seed=0)
    obs, reward, terminated, truncated, info = game.step((move, button))

move:   0 stój, 1..8 kierunki (N, NE, E, SE, S, SW, W, NW)
button: 0/1, znaczenie opisane w README wydania
"""
import math
import random

from . import config as C

DIRS = [(0, 0), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
ACTION_NVEC = (9, 2)
DMAX = math.hypot(C.W, C.H)

# Nazwy cech obserwacji w kolejności. Każde wydanie dopisuje swoje cechy na końcu,
# więc obserwację starszego wydania da się dopełnić zerami do układu nowszego.
OBS_NAMES = [
    "player_x", "player_y", "hearts",
    "hoop_dx", "hoop_dy", "hoop_time", "cooldown", "reach_margin",
    "chaser1_dx", "chaser1_dy", "chaser1_dist",
    "chaser2_dx", "chaser2_dy", "chaser2_dist",
    "chaser3_dx", "chaser3_dy", "chaser3_dist",
    "invulnerable", "ball_flight",
    "charge",
    "hoop_present", "gap_left", "line_blocked", "slowed",
    "orbiter1_dx", "orbiter1_dy", "orbiter1_dist",
    "orbiter2_dx", "orbiter2_dy", "orbiter2_dist",
    "crown_present", "crown_dx", "crown_dy", "crown_time", "king_time",
    "chasers_frac", "wave_chasers", "crown_eta",
    "next_dx", "next_dy", "streak", "combo_left",
]
OBS_SIZE = len(OBS_NAMES)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


class Hoop:
    def __init__(self, x, y, time):
        self.x, self.y = x, y
        self.time = self.time_max = time


class Ball:
    """Piłka w locie. hoop=None: rzut za krótki (airball) albo rim out (rim=True)."""

    def __init__(self, x0, y0, x1, y1, hoop, points, swish=False, rim=False):
        self.swish, self.rim = swish, rim
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.x, self.y = x0, y0
        self.hoop, self.points = hoop, points
        self.t = 0.0
        self.duration = max(C.BALL_MIN_FLIGHT, dist(x0, y0, x1, y1) / C.BALL_SPEED)


class Chaser:
    def __init__(self, x, y, fast, born=0):
        self.x, self.y, self.fast = x, y, fast
        self.born = born        # tick, w którym mook się pojawił


class Orbiter:
    def __init__(self, x, y, index):
        self.x, self.y = x, y
        self.index = index
        self.phase = index * math.pi
        self.stun = 0.0
        self.chasing = False   # True w przerwie bez obręczy: goni gracza i rani


class Crown:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.time = C.CROWN_LIFE


class Game:
    def __init__(self, difficulty=2, seed=None):
        self.difficulty = difficulty
        self.diff = C.DIFFICULTIES[difficulty]
        self.reset(seed)

    # ------------------------------------------------------------------ API

    def reset(self, seed=None):
        self.seed = seed
        self.rng = random.Random(seed)
        self.px, self.py = C.W / 2, C.H / 2
        self.face = 1
        self.hearts = C.HEARTS
        self.invuln = 0.0
        self.cooldown = 0.0
        self.charge = 0.0
        self.charging = False
        self.last_move = 0      # ruch z ostatnio wykonanego kroku agenta
        self.prev_move = 0      # ruch z kroku przed bieżącym; od niego zależy okno swisha
        self.slowed = 0.0
        self.gap_left = 0.0
        self.orbiters = []
        self.crown = None
        self.crown_timer = C.CROWN_FIRST
        self.last_catch_tick = -1   # tick ostatniego złapania korony, -1 gdy jeszcze nie było
        self.king = 0.0
        self.next_hoop = None
        self.streak = 0
        self.combo_left = 0.0
        self.score = 0
        self.ticks = 0
        self.steps = 0
        self.chasers = []
        self.spawn_timer = 2.0
        self.terminated = False
        self.truncated = False
        self.events = []        # zdarzenia dla renderera: (rodzaj, x, y, dane)
        self.stats = dict(shots=0, makes=0, threes=0, airballs=0, blocked=0, expired=0,
                          hearts_lost=0, bonks=0, crowns=0, outs=0, max_streak=0,
                          swishes=0, charged=0, rim_outs=0, outs_wave=0, outs_king=0, outs_new=0)
        self.reward_parts = {k: 0.0 for k in C.REWARDS}
        self.hoop = None
        self.ball = None
        self._spawn_hoop()
        for i in range(self.diff["orbiters"]):
            a = i * math.pi
            self.orbiters.append(Orbiter(self.hoop.x + math.cos(a) * C.ORB_RING,
                                         self.hoop.y + math.sin(a) * C.ORB_RING, i))
        return self.observation()

    def step(self, action):
        """Jeden krok agenta: akcja trzymana przez FRAME_SKIP ticków."""
        move, button = int(action[0]), int(action[1])
        if not (0 <= move < 9) or button not in (0, 1):
            raise ValueError(f"niepoprawna akcja {action!r}")
        if self.terminated or self.truncated:
            raise RuntimeError("epizod się skończył, wywołaj reset()")
        self.events.clear()
        self.prev_move, self.last_move = self.last_move, move
        total = 0.0
        for _ in range(C.FRAME_SKIP):
            total += self.tick(move, button)
            if self.terminated or self.truncated:
                break
        self.steps += 1
        return self.observation(), total, self.terminated, self.truncated, self.info()

    def info(self):
        return dict(score=self.score, hearts=self.hearts, ticks=self.ticks, steps=self.steps,
                    stats=dict(self.stats), reward_parts=dict(self.reward_parts),
                    release=C.RELEASE, difficulty=self.difficulty)

    # ------------------------------------------------------------ pomocnicze

    def reach(self):
        """Aktualny zasięg rzutu."""
        return C.SHOT_RANGE + (C.CHARGE_RANGE_MAX - C.SHOT_RANGE) * self.charge

    def hoop_dist(self):
        if self.hoop is None:
            return math.inf
        return dist(self.px, self.py, self.hoop.x, self.hoop.y)

    def nearest_chasers(self, k):
        return sorted(self.chasers, key=lambda e: dist(e.x, e.y, self.px, self.py))[:k]

    def multiplier(self):
        return min(C.COMBO_MAX, 1.0 + C.COMBO_STEP * max(0, self.streak - 1))

    def line_blocked(self):
        """Czy obrońca kosza stoi na linii rzutu gracz → obręcz."""
        if self.hoop is None:
            return False
        dx, dy = self.hoop.x - self.px, self.hoop.y - self.py
        l2 = dx * dx + dy * dy or 1.0
        for o in self.orbiters:
            if o.chasing or o.stun > 0:
                continue
            t = ((o.x - self.px) * dx + (o.y - self.py) * dy) / l2
            if t < 0.05 or t > 0.97:
                continue
            if dist(o.x, o.y, self.px + dx * t, self.py + dy * t) < C.ORB_BLOCK_WIDTH:
                return True
        return False

    def _add(self, part, value):
        self.reward_parts[part] += value
        self._reward += value

    def _random_point(self, fx, fy, min_dist, margin=C.HOOP_MARGIN):
        for _ in range(50):
            x = margin + self.rng.random() * (C.W - 2 * margin)
            y = margin + self.rng.random() * (C.H - 2 * margin)
            if dist(x, y, fx, fy) >= min_dist:
                break
        return x, y

    def _far_hoop_point(self, hx, hy):
        """Pozycja następnej obręczy: do HOOP_TRIES punktów jednostajnie na arenie z marginesem HOOP_MARGIN.

        Zwraca pierwszy punkt co najmniej HOOP_PLAYER_DIST od gracza w tej chwili i NEXT_MIN_DIST od
        obręczy (hx, hy), która właśnie znika. Gdy żaden nie spełnia obu warunków (gracz w środku areny,
        gdzie 330 px jest nieosiągalne), zwraca kandydata o największym
        min(d_gracz / HOOP_PLAYER_DIST, d_obręcz / NEXT_MIN_DIST). Reguła odbiera przewagę graczowi, który
        czeka tam, gdzie pojawi się obręcz (w v0.5 podgląd to ujawnia: swish wygrywał z każdą inną polityką).
        """
        best, best_score = (C.W / 2, C.H / 2), -1.0
        for _ in range(C.HOOP_TRIES):
            x = C.HOOP_MARGIN + self.rng.random() * (C.W - 2 * C.HOOP_MARGIN)
            y = C.HOOP_MARGIN + self.rng.random() * (C.H - 2 * C.HOOP_MARGIN)
            score = min(dist(x, y, self.px, self.py) / C.HOOP_PLAYER_DIST,
                        dist(x, y, hx, hy) / C.NEXT_MIN_DIST)
            if score >= 1.0:
                return x, y
            if score > best_score:
                best, best_score = (x, y), score
        return best

    def _spawn_hoop(self):
        if self.next_hoop is None:
            self.next_hoop = self._random_point(self.px, self.py, C.HOOP_MIN_DIST)
        x, y = self.next_hoop
        self.next_hoop = self._random_point(x, y, C.NEXT_MIN_DIST)
        self.hoop = Hoop(x, y, self.diff["hoop_time"])

    def _hoop_done(self):
        """Obręcz trafiona albo wygasła. Podgląd bliżej niż HOOP_PLAYER_DIST od gracza losuję od nowa."""
        if dist(self.next_hoop[0], self.next_hoop[1], self.px, self.py) < C.HOOP_PLAYER_DIST:
            self.next_hoop = self._far_hoop_point(self.hoop.x, self.hoop.y)
        self.hoop = None
        self.gap_left = C.HOOP_GAP

    # --------------------------------------------------------------- symulacja

    def tick(self, move, button):
        """Jeden tick (1/60 s). Zwraca nagrodę z tego ticka."""
        if self.terminated or self.truncated:
            return 0.0
        self._reward = 0.0
        self._add("per_tick", C.REWARDS["per_tick"])
        self.ticks += 1
        self.cooldown = max(0.0, self.cooldown - C.DT)
        self.invuln = max(0.0, self.invuln - C.DT)
        self.slowed = max(0.0, self.slowed - C.DT)
        self.king = max(0.0, self.king - C.DT)
        if self.combo_left > 0:
            self.combo_left -= C.DT
            if self.combo_left <= 0:
                self.combo_left = 0.0
                self.streak = 0

        d0 = self.hoop_dist()
        self._shot(button, d0)
        changed = self._update_ball()
        self._move_player(move)
        changed = self._update_hoop(changed)
        if not changed and self.hoop is not None and d0 != math.inf:
            self._add("shaping", C.REWARDS["shaping"] * (d0 - self.hoop_dist()) / DMAX)
        self._update_crown()
        self._update_chasers()
        self._update_orbiters()
        self._spawn_chasers()

        if self.hearts <= 0:
            self.terminated = True
        elif self.ticks >= C.MAX_STEPS * C.FRAME_SKIP:
            self.truncated = True
        return self._reward

    def _shot(self, button, d):
        """Puszczenie rzutu wypuszcza piłkę; wynik rozstrzyga się, gdy piłka doleci (_update_ball)."""
        shoot, shot_range, rel_charge = False, C.SHOT_RANGE, 0.0
        ready = self.cooldown <= 0 and self.ball is None
        if button and ready:
            self.charging = True
            self.charge = min(1.0, self.charge + C.DT / C.CHARGE_TIME)
        elif self.charging:
            shoot, shot_range = True, self.reach()
            rel_charge = self.charge
            self.charging = False
            self.charge = 0.0
        if not shoot:
            return
        self.cooldown = C.SHOT_COOLDOWN
        self.stats["shots"] += 1
        charged = rel_charge >= C.SWISH_MIN_CHARGE
        if charged:
            self.stats["charged"] += 1
        if d > shot_range:
            # za krótki rzut: piłka spada na granicy zasięgu, w stronę obręczy
            if self.hoop is not None:
                ux, uy = (self.hoop.x - self.px) / d, (self.hoop.y - self.py) / d
            else:
                ux, uy = self.face, 0.0
            self.ball = Ball(self.px, self.py, self.px + ux * shot_range, self.py + uy * shot_range, None, 0)
            return
        points = 2
        if d > C.SHOT_RANGE:
            points = 3
        if charged and shot_range - d > C.RIM_MAX:
            # przeładowanie: piłka obija obręcz
            self.ball = Ball(self.px, self.py, self.hoop.x, self.hoop.y, None, 0, rim=True)
            return
        window = C.W_SWISH_MOVE if self.prev_move != 0 else C.W_SWISH
        swish = charged and points == 3 and 0.0 <= shot_range - d <= window
        self.ball = Ball(self.px, self.py, self.hoop.x, self.hoop.y, self.hoop, points, swish)

    def _update_ball(self):
        """Lot piłki. Zwraca True, jeśli piłka wpadła i obręcz zniknęła."""
        b = self.ball
        if b is None:
            return False
        b.t += C.DT
        k = min(1.0, b.t / b.duration)
        b.x = b.x0 + (b.x1 - b.x0) * k
        b.y = b.y0 + (b.y1 - b.y0) * k
        if b.hoop is not None and 0.08 < k < 0.95:
            for o in self.orbiters:
                if not o.chasing and o.stun <= 0 and dist(o.x, o.y, b.x, b.y) < C.ORB_BLOCK_WIDTH:
                    # obrońca wszedł w tor lotu: blok
                    self._add("blocked", C.REWARDS["blocked"])
                    self.stats["blocked"] += 1
                    self.events.append(("block", b.x, b.y, None))
                    self.ball = None
                    return False
        if k < 1.0:
            return False
        self.ball = None
        if b.rim:
            self._add("rim_out", C.REWARDS["rim_out"])
            self.stats["rim_outs"] += 1
            self.events.append(("rim", b.x, b.y, None))
            return False
        if b.hoop is None:
            self._add("airball", C.REWARDS["airball"])
            self.stats["airballs"] += 1
            self.events.append(("miss", b.x, b.y, None))
            return False
        if b.hoop is not self.hoop:
            # obręcz wygasła, zanim piłka doleciała (kara za wygaśnięcie już naliczona)
            self.events.append(("miss", b.x, b.y, None))
            return False
        self._score(b.points, b.swish)
        return True

    def _score(self, points, swish):
        """Piłka wpadła do obręczy."""
        part = "make_2"
        if points == 3:
            part = "make_3"
            self.stats["threes"] += 1
        self.streak = self.streak + 1 if self.combo_left > 0 else 1
        self.combo_left = C.HOOP_GAP + C.COMBO_WINDOW
        mult = self.multiplier()
        self.stats["max_streak"] = max(self.stats["max_streak"], self.streak)
        self._add(part, C.REWARDS[part] * mult)
        self.score += int(points * mult + 0.5)
        self.stats["makes"] += 1
        self.events.append(("make", self.hoop.x, self.hoop.y, (points, mult)))
        if swish:
            self._add("swish", C.REWARDS["swish"])
            self.stats["swishes"] += 1
            self.events.append(("swish", self.hoop.x, self.hoop.y, None))
            # swish zbija najbliższego mooka, jeśli jest w BONK_RADIUS
            for e in self.nearest_chasers(1):
                if dist(e.x, e.y, self.px, self.py) < C.BONK_RADIUS:
                    self._add("bonk", C.REWARDS["bonk"])
                    self.stats["bonks"] += 1
                    self.events.append(("bonk", e.x, e.y, None))
                    self.chasers.remove(e)
        for o in self.orbiters:
            if dist(o.x, o.y, self.px, self.py) < C.BONK_RADIUS:
                o.stun = C.ORB_STUN_TIME
        self._hoop_done()

    def _move_player(self, move):
        if move == 0:
            return
        dx, dy = DIRS[move]
        norm = 0.7071 if dx and dy else 1.0
        speed = C.SPEED
        if self.charging:
            speed *= C.CHARGE_SLOW
        if self.slowed > 0:
            speed *= 0.5
        if self.king > 0:
            speed *= C.KING_SPEEDUP
        self.px = clamp(self.px + dx * norm * speed * C.DT, C.R_PLAYER, C.W - C.R_PLAYER)
        self.py = clamp(self.py + dy * norm * speed * C.DT, C.R_PLAYER, C.H - C.R_PLAYER)
        if dx:
            self.face = dx

    def _update_hoop(self, changed):
        if self.hoop is None:
            self.gap_left -= C.DT
            if self.gap_left <= 0:
                self.gap_left = 0.0
                self._spawn_hoop()
            return True
        if changed:
            return True
        self.hoop.time -= C.DT
        if self.hoop.time <= 0:
            self._add("hoop_expired", C.REWARDS["hoop_expired"])
            self.stats["expired"] += 1
            self.events.append(("expired", self.hoop.x, self.hoop.y, None))
            self.streak = 0
            self.combo_left = 0.0
            self._hoop_done()
            return True
        return False

    def wave_r(self):
        """Promień fali: R_WAVE + WAVE_PER na każdego mooka ponad WAVE_N0, najwyżej WAVE_CAP."""
        extra = C.WAVE_PER * max(0, len(self.chasers) - C.WAVE_N0)
        return min(C.WAVE_CAP, C.R_WAVE + extra)

    def wave_hit(self):
        """Mooki, które fala wyautowałaby teraz (w promieniu wave_r od gracza)."""
        r = self.wave_r()
        return [e for e in self.chasers if dist(e.x, e.y, self.px, self.py) < r]

    def _crown_point(self):
        """Pozycja korony: do CROWN_TRIES punktów jednostajnie na arenie z marginesem CROWN_MARGIN.

        Zwraca pierwszy punkt co najmniej CROWN_MIN_DIST od gracza i CROWN_HOOP_DIST od obręczy
        (gdy obręcz jest). Gdy żaden nie spełnia obu warunków, zwraca kandydata o największym
        min(d_gracz / CROWN_MIN_DIST, d_obręcz / CROWN_HOOP_DIST), bez obręczy o największym
        d_gracz / CROWN_MIN_DIST. Poprzedni fallback brał ostatnie losowanie: w pomiarze łamał
        warunek obręczy w 16% spawnów (czasem 5 do 25 px od kosza), a warunek gracza w 10 do 20%,
        bo 330 px od gracza w centralnym pasie areny jest nieosiągalne (najdalszy punkt z marginesem
        leży w hypot(270, 150) = 309 px).
        """
        best, best_score = (C.W / 2, C.H / 2), -1.0
        for _ in range(C.CROWN_TRIES):
            x = C.CROWN_MARGIN + self.rng.random() * (C.W - 2 * C.CROWN_MARGIN)
            y = C.CROWN_MARGIN + self.rng.random() * (C.H - 2 * C.CROWN_MARGIN)
            score = dist(x, y, self.px, self.py) / C.CROWN_MIN_DIST
            if self.hoop is not None:
                score = min(score, dist(x, y, self.hoop.x, self.hoop.y) / C.CROWN_HOOP_DIST)
            if score >= 1.0:
                return x, y
            if score > best_score:
                best, best_score = (x, y), score
        return best

    def _update_crown(self):
        if self.crown is None:
            self.crown_timer -= C.DT
            if self.crown_timer <= 0:
                x, y = self._crown_point()
                self.crown = Crown(x, y)
                self.events.append(("crown", x, y, None))
            return
        self.crown.time -= C.DT
        if dist(self.crown.x, self.crown.y, self.px, self.py) < C.R_PLAYER + 14:
            self._catch_crown()
        elif self.crown.time <= 0:
            self.crown = None
            self.crown_timer = C.CROWN_RETRY

    def _catch_crown(self):
        """Złapana korona: fala wyautowuje mooki w promieniu (obrońców nie rusza), potem KING."""
        self.king = C.KING_TIME
        self._add("crown", C.REWARDS["crown"])
        self.stats["crowns"] += 1
        self.last_catch_tick = self.ticks
        radius = self.wave_r()
        hit = self.wave_hit()
        for e in hit:
            self._add("out", C.REWARDS["out"])
            self.stats["outs"] += 1
            self.stats["outs_wave"] += 1
            self.events.append(("out", e.x, e.y, None))
        self.chasers = [e for e in self.chasers if e not in hit]
        self.events.append(("wave", self.px, self.py, radius))
        self.events.append(("king", self.px, self.py, None))
        self.crown = None
        self.crown_timer = C.CROWN_EVERY

    def _hit_player(self, enemy, dx, dy, d):
        """Kontakt, który zabiera serce; wroga odrzuca od gracza."""
        self.hearts -= 1
        self.invuln = C.INVULN_TIME
        self.stats["hearts_lost"] += 1
        self._add("heart_lost", C.REWARDS["heart_lost"])
        enemy.x = clamp(enemy.x - dx / d * C.KNOCKBACK, C.R_ENEMY, C.W - C.R_ENEMY)
        enemy.y = clamp(enemy.y - dy / d * C.KNOCKBACK, C.R_ENEMY, C.H - C.R_ENEMY)
        self.events.append(("hit", self.px, self.py, None))

    def _update_chasers(self):
        alive = []
        for e in self.chasers:
            dx, dy = self.px - e.x, self.py - e.y
            d = math.hypot(dx, dy) or 1.0
            if self.king > 0:
                fs = C.FLEE_FAST_SPEED if e.fast else C.FLEE_SPEED
                e.x = clamp(e.x - dx / d * fs * C.DT, C.R_ENEMY, C.W - C.R_ENEMY)
                e.y = clamp(e.y - dy / d * fs * C.DT, C.R_ENEMY, C.H - C.R_ENEMY)
                if d < C.R_PLAYER + C.R_ENEMY + 4:
                    self._add("out", C.REWARDS["out"])
                    self.stats["outs"] += 1
                    self.stats["outs_king"] += 1
                    if e.born > self.last_catch_tick >= 0:
                        self.stats["outs_new"] += 1   # mook zespawnowany po złapaniu korony
                    self.events.append(("out", e.x, e.y, None))
                    continue
                alive.append(e)
                continue
            sp = C.FAST_SPEED if e.fast else C.CHASER_SPEED
            e.x += dx / d * sp * C.DT
            e.y += dy / d * sp * C.DT
            if d < C.R_PLAYER + C.R_ENEMY and self.invuln <= 0:
                self._hit_player(e, dx, dy, d)
            alive.append(e)
        self.chasers = alive

    def ceiling(self):
        """Sufit liczby mooków: chasers + 1 co grow sekund, najwyżej CEIL_MAX."""
        return min(C.CEIL_MAX, self.diff["chasers"] + int(self.ticks * C.DT / self.diff["grow"]))

    def spawn_interval(self):
        """Odstęp spawnu maleje liniowo do ramp_min * spawn_every w ciągu ramp_t sekund."""
        k = min(1.0, self.ticks * C.DT / self.diff["ramp_t"])
        return self.diff["spawn_every"] * (1.0 - (1.0 - self.diff["ramp_min"]) * k)

    def _update_orbiters(self):
        t = self.ticks * C.DT
        for o in self.orbiters:
            o.chasing = self.hoop is None
            if o.stun > 0:
                o.stun -= C.DT
                continue
            if o.chasing:
                # przerwa bez obręczy: obrońca goni gracza jak zwykły mook i rani
                dx, dy = self.px - o.x, self.py - o.y
                d = math.hypot(dx, dy) or 1.0
                if self.king > 0:
                    o.x = clamp(o.x - dx / d * C.FLEE_SPEED * C.DT, C.R_ENEMY, C.W - C.R_ENEMY)
                    o.y = clamp(o.y - dy / d * C.FLEE_SPEED * C.DT, C.R_ENEMY, C.H - C.R_ENEMY)
                    continue
                o.x += dx / d * C.ORB_CHASE_SPEED * C.DT
                o.y += dy / d * C.ORB_CHASE_SPEED * C.DT
                if d < C.R_PLAYER + C.R_ENEMY and self.invuln <= 0:
                    self._hit_player(o, dx, dy, d)
                continue
            # obręcz jest: obrońca ustawia się między graczem a obręczą
            h = self.hoop
            if dist(self.px, self.py, h.x, h.y) > C.ORB_FAR:
                ang = t * 1.3 + o.phase
            else:
                wobble = math.sin(t * 0.9 + o.phase) * 1.15 * (-1 if o.index else 1)
                ang = math.atan2(self.py - h.y, self.px - h.x) + wobble
            tx, ty = h.x + math.cos(ang) * C.ORB_RING, h.y + math.sin(ang) * C.ORB_RING
            ox, oy = tx - o.x, ty - o.y
            od = math.hypot(ox, oy)
            if od > 1.5:
                s = min(od, C.ORB_SPEED * C.DT)
                o.x += ox / od * s
                o.y += oy / od * s
            if self.king <= 0 and self.slowed <= 0 and dist(o.x, o.y, self.px, self.py) < C.R_PLAYER + C.R_ENEMY + 2:
                self.slowed = C.ORB_SLOW_TIME
                self.events.append(("press", self.px, self.py, None))

    def _spawn_chasers(self):
        self.spawn_timer -= C.DT
        if self.spawn_timer > 0:
            return
        # timer odnawia się po każdym okresie, także gdy sufit blokuje spawn
        self.spawn_timer = self.spawn_interval()
        if len(self.chasers) >= self.ceiling():
            return
        side = int(self.rng.random() * 4)
        if side == 0:
            x, y = self.rng.random() * C.W, -10.0
        elif side == 1:
            x, y = C.W + 10.0, self.rng.random() * C.H
        elif side == 2:
            x, y = self.rng.random() * C.W, C.H + 10.0
        else:
            x, y = -10.0, self.rng.random() * C.H
        self.chasers.append(Chaser(x, y, self.rng.random() < self.diff["fast_share"], self.ticks))

    # -------------------------------------------------------------- obserwacja

    def observation(self):
        """Wektor cech, kolejność jak w OBS_NAMES, wartości mniej więcej w [-1, 1]."""
        h = self.hoop
        if h is not None:
            d = self.hoop_dist()
            hoop = [(h.x - self.px) / C.W, (h.y - self.py) / C.H, h.time / h.time_max,
                    clamp((self.reach() - d) / C.REACH_NORM, -1.0, 1.0)]
        else:
            hoop = [0.0, 0.0, 0.0, 0.0]
        o = [self.px / C.W * 2 - 1, self.py / C.H * 2 - 1, self.hearts / C.HEARTS,
             hoop[0], hoop[1], hoop[2], self.cooldown / C.SHOT_COOLDOWN, hoop[3]]
        near = self.nearest_chasers(3)
        for i in range(3):
            if i < len(near):
                e = near[i]
                o += [(e.x - self.px) / C.W, (e.y - self.py) / C.H, dist(e.x, e.y, self.px, self.py) / DMAX]
            else:
                o += [0.0, 0.0, 1.0]
        o.append(1.0 if self.invuln > 0 else 0.0)
        o.append(1.0 - self.ball.t / self.ball.duration if self.ball is not None else 0.0)
        o.append(self.charge)
        o += [1.0 if h is not None else 0.0, self.gap_left / C.HOOP_GAP,
              1.0 if self.line_blocked() else 0.0, 1.0 if self.slowed > 0 else 0.0]
        for i in range(2):
            if i < len(self.orbiters):
                b = self.orbiters[i]
                o += [(b.x - self.px) / C.W, (b.y - self.py) / C.H, dist(b.x, b.y, self.px, self.py) / DMAX]
            else:
                o += [0.0, 0.0, 1.0]
        if self.crown is not None:
            o += [1.0, (self.crown.x - self.px) / C.W, (self.crown.y - self.py) / C.H, self.crown.time / C.CROWN_LIFE]
        else:
            o += [0.0, 0.0, 0.0, 0.0]
        o.append(self.king / C.KING_TIME)
        # presja i okazja do korony: tłum, mooki w zasięgu fali teraz, czas do kolejnej korony
        o.append(min(1.0, len(self.chasers) / C.OBS_CHASERS_NORM))
        o.append(min(1.0, len(self.wave_hit()) / C.OBS_WAVE_NORM))
        o.append(0.0 if self.crown is not None else min(1.0, max(0.0, self.crown_timer) / C.CROWN_EVERY))
        nx, ny = self.next_hoop
        o += [(nx - self.px) / C.W, (ny - self.py) / C.H,
              min(1.0, self.streak / 5), self.combo_left / (C.HOOP_GAP + C.COMBO_WINDOW)]
        return o
