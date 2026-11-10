"""Stałe gry Basketball Dodger. Wszystkie liczby balansu i nagrody są tutaj, nigdzie indziej."""

RELEASE = "v0.5"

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
CHARGE_RANGE_MAX = 230.0  # zasięg przy pełnym ładunku
CHARGE_TIME = 1.0         # s do pełnego ładunku
CHARGE_SLOW = 0.45        # mnożnik prędkości w trakcie ładowania
BONK_RADIUS = 110.0      # trafiony rzut usuwa mooki w tym promieniu

# Obręcz
HOOP_MIN_DIST = 220.0    # nowa obręcz co najmniej tak daleko od gracza
HOOP_MARGIN = 60.0       # odstęp obręczy od krawędzi
HOOP_GAP = 1.0           # przerwa bez obręczy po trafieniu lub wygaśnięciu
NEXT_MIN_DIST = 240.0    # następna obręcz co najmniej tak daleko od obecnej

# Goniące mooki
R_ENEMY = 12.0
CHASER_SPEED = 55.0
FAST_SPEED = 95.0
KNOCKBACK = 45.0

# Obrońcy kosza
ORB_RING = 58.0          # promień pierścienia wokół obręczy
ORB_SPEED = 105.0        # prędkość w obronie
ORB_CHASE_SPEED = 70.0   # prędkość pościgu w przerwie bez obręczy
ORB_FAR = 270.0          # gdy gracz jest dalej, obrońca krąży swobodnie
ORB_BLOCK_WIDTH = 19.0   # odległość od linii rzutu, przy której rzut jest blokowany
ORB_SLOW_TIME = 0.7      # spowolnienie gracza po kontakcie w obronie
ORB_STUN_TIME = 0.8      # ogłuszenie po trafionym rzucie w pobliżu

# Korona
CROWN_FIRST = 12.0       # s do pierwszej korony
CROWN_EVERY = 16.0       # s do kolejnej po złapaniu
CROWN_RETRY = 14.0       # s do kolejnej, gdy poprzednia zniknęła
CROWN_LIFE = 7.0
CROWN_MIN_DIST = 120.0
KING_TIME = 6.0
KING_SPEEDUP = 1.15
FLEE_SPEED = 70.0
FLEE_FAST_SPEED = 110.0

# Seria (streak)
COMBO_WINDOW = 1.8       # s na kolejne trafienie, liczone od pojawienia się następnej obręczy
COMBO_STEP = 0.25        # przyrost mnożnika za każde kolejne trafienie
COMBO_MAX = 2.0

# Poziomy trudności (niezależne od wydania)
DIFFICULTIES = {
    1: dict(
        chasers=2, spawn_every=3.6, fast_share=0.0, hoop_time=7.0,
        orbiters=1,
    ),
    2: dict(
        chasers=3, spawn_every=3.0, fast_share=0.2, hoop_time=6.0,
        orbiters=1,
    ),
    3: dict(
        chasers=5, spawn_every=2.4, fast_share=0.35, hoop_time=5.0,
        orbiters=2,
    ),
}

# Nagroda: każdy składnik osobno, żeby dało się go logować i wyłączać w eksperymentach
REWARDS = dict(
    make_2=1.0,           # trafienie za 2 pkt
    make_3=1.5,           # trafienie za 3 pkt
    bonk=0.2,             # każdy mook odepchnięty trafionym rzutem
    heart_lost=-1.0,
    hoop_expired=-0.5,
    airball=-0.05,
    blocked=-0.1,
    crown=0.3,
    out=0.3,              # mook wyrzucony w trybie KING
    per_tick=-0.001,      # presja czasu
    shaping=0.5,          # współczynnik shapingu: zbliżanie do obręczy
)
