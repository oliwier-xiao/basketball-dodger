"""Stałe gry Hoop Dodger. Wszystkie liczby balansu i nagrody są tutaj, nigdzie indziej."""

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
BONK_RADIUS = 110.0      # swish usuwa NAJBLIZSZEGO mooka, jesli jest w tym promieniu
W_SWISH_MOVE = None      # okno swisha, gdy gracz sie rusza (None = jak W_SWISH)
W_SWISH = 25.0           # swish: reach() - d w [0, W_SWISH]
SWISH_MIN_CHARGE = 0.1   # ladunek przy puszczeniu, ponizej: nigdy swish
BONK_ON_MAKE = False     # R1: bonk tylko przy swishu; True = R2: kazdy kosz bonkuje najblizszego
SWISH_BONKS = 1          # ilu najblizszych mookow bonkuje swish (R2: 2)
SWISH_3PT_ONLY = True    # True: swish tylko gdy d > SHOT_RANGE
RIM_ON = True            # True: reach - d > RIM_MAX (przeladowanie) = rim out (pudlo)
RIM_MAX = 60.0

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
CROWN_FIRST = 8.0       # s do pierwszej korony
CROWN_EVERY = 9.5       # s do kolejnej po złapaniu
CROWN_RETRY = 9.0       # s do kolejnej, gdy poprzednia zniknęła
CROWN_LIFE = 9.0
CROWN_MIN_DIST = 330.0
KING_TIME = 2.0
R_WAVE = 70.0            # fala przy zlapaniu korony
CROWN_HOOP_DIST = 300.0     # min. odleglosc korony od obreczy
CROWN_BREAKS_STREAK = False   # zlapanie korony zrywa serie (v0.5)
WAVE_PER = 0.0          # fala rosnie z liczba mookow: R_WAVE + WAVE_PER*max(0,n-WAVE_N0), do WAVE_CAP
WAVE_CAP = 350.0
WAVE_N0 = 2
KING_SPEEDUP = 1.15
FLEE_SPEED = 70.0
FLEE_FAST_SPEED = 110.0

# Seria (streak)
COMBO_WINDOW = 1.8       # s na kolejne trafienie, liczone od pojawienia się następnej obręczy
COMBO_STEP = 0.25        # przyrost mnożnika za każde kolejne trafienie
COMBO_MAX = 2.0

CEIL_GROW_EVERY = None   # P1: sufit +1 co tyle s (None = stary sufit)
CEIL_MAX = 25
CHASER_NORM = 15.0       # normalizacja chasers_frac w P1
SPAWN_RAMP_T = 90.0
SPAWN_RAMP_MIN = 0.6

# Poziomy trudności (niezależne od wydania)
DIFFICULTIES = {
    1: dict(
        chasers=4, spawn_every=6.0, fast_share=0.0, hoop_time=7.0,
        orbiters=1,
    ),
    2: dict(
        chasers=6, spawn_every=5.5, fast_share=0.0, hoop_time=6.0,
        orbiters=1,
    ),
    3: dict(
        chasers=8, spawn_every=3.5, fast_share=0.15, hoop_time=5.0,
        orbiters=2,
    ),
}

# Nagroda: każdy składnik osobno, żeby dało się go logować i wyłączać w eksperymentach
REWARDS = dict(
    make_2=1.0,           # trafienie za 2 pkt
    make_3=1.5,           # trafienie za 3 pkt
    bonk=0.2,
    swish=0.3,
    rim_out=-0.05,             # każdy mook odepchnięty trafionym rzutem
    heart_lost=-1.0,
    hoop_expired=-0.1,
    airball=-0.05,
    blocked=-0.1,
    crown=0.0,            # sama korona nic nie daje
    out=0.20,             # kazdy wyautowany mook: fala i KING
    per_tick=0.0,      # presja czasu
    shaping=0.5,          # współczynnik shapingu: zbliżanie do obręczy
)

# SPIKE: warianty ladowania przez zmienna srodowiskowa HD_M
import os as _os
_M = _os.environ.get("HD_M", "M0")
if _M == "M1":
    CHARGE_SLOW, W_SWISH_MOVE = 1.0, 10.0
elif _M == "M2":
    CHARGE_SLOW, W_SWISH_MOVE = 0.75, 15.0

# SPIKE runda 3: presja przez HD_P (P1: rosnacy sufit); ewentualne nadpisania parametrow tempa przez HD_P_GROW/HD_P_RAMP
_P = _os.environ.get("HD_P", "P0")
if _P == "P1":
    CEIL_GROW_EVERY = float(_os.environ.get("HD_P_GROW", "10"))
    SPAWN_RAMP_MIN = float(_os.environ.get("HD_P_RAMP", "0.3"))
if _P == "P1":
    SPAWN_RAMP_T = float(_os.environ.get("HD_P_RT", "60"))

# runda 4: fala T20/T30 przez HD_W
_W = _os.environ.get("HD_W", "")
if _W in ("T20", "T30"):
    WAVE_PER = float(_W[1:])
