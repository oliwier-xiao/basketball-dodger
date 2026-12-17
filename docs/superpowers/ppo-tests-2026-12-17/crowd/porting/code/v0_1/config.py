"""Stałe gry Hoop Dodger. Wszystkie liczby balansu i nagrody są tutaj, nigdzie indziej."""

RELEASE = "v0.1"

# Arena i czas
W, H = 640, 400
DT = 1 / 60              # jeden tick symulacji
FRAME_SKIP = 4           # agent decyduje co 4 ticki (15 razy na sekundę)
MAX_STEPS = 1800         # limit epizodu w krokach agenta (120 s)

# Gracz
SPEED = 110.0            # px/s
R_PLAYER = 12.0
INVULN_TIME = 1.2        # s nietykalności po utracie serca
HEARTS = 3

# Rzut
SHOT_RANGE = 80.0        # zasięg rzutu z bliska (2 pkt)
SHOT_COOLDOWN = 0.35
BALL_SPEED = 340.0       # px/s: piłka leci do obręczy, kosz liczy się dopiero gdy wpadnie
BALL_MIN_FLIGHT = 0.25   # s, najkrótszy lot
REACH_NORM = 230.0       # normalizacja „zapasu zasięgu” w obserwacji
BONK_RADIUS = 0.0        # v0.1: brak bonka (kosz daje tylko punkty); bonk od v0.2 razem ze swishem

# Obręcz
HOOP_MIN_DIST = 220.0    # nowa obręcz co najmniej tak daleko od gracza
HOOP_MARGIN = 60.0       # odstęp obręczy od krawędzi

# Goniące mooki
R_ENEMY = 12.0
CHASER_SPEED = 55.0
FAST_SPEED = 95.0
KNOCKBACK = 45.0

SHOT_ROOT = 0.0           # s unieruchomienia gracza po rzucie (0 = brak)
HIT_CANCELS_SHOT = False  # True: strata serca w locie piłki anuluje rzut

CEIL_GROW_EVERY = None
CEIL_MAX = 25
CHASER_NORM = 15.0
SPAWN_RAMP_T = 90.0
SPAWN_RAMP_MIN = 0.6

# Poziomy trudności (niezależne od wydania)
DIFFICULTIES = {
    1: dict(
        chasers=3, spawn_every=6.0, fast_share=0.0, hoop_time=7.0,
    ),
    2: dict(
        chasers=5, spawn_every=5.0, fast_share=0.0, hoop_time=6.0,
    ),
    3: dict(
        chasers=7, spawn_every=3.6, fast_share=0.1, hoop_time=5.0,
    ),
}

# Nagroda: każdy składnik osobno, żeby dało się go logować i wyłączać w eksperymentach
REWARDS = dict(
    make_2=1.0,           # trafienie za 2 pkt
    bonk=0.2,             # każdy mook odepchnięty trafionym rzutem
    heart_lost=-1.0,
    hoop_expired=-0.1,
    airball=-0.05,
    per_tick=0.0,      # presja czasu
    shaping=0.5,          # współczynnik shapingu: zbliżanie do obręczy
)
