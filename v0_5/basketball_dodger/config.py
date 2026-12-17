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
CHARGE_SLOW = 0.75        # mnożnik prędkości w trakcie ładowania

# Swish: ładowany rzut z zapasem zasięgu (reach - d) w oknie [0, W_SWISH] za obręczą, tylko za 3 pkt
W_SWISH = 25.0            # px, okno swisha, gdy gracz stał w poprzednim kroku agenta
W_SWISH_MOVE = 15.0       # px, okno swisha, gdy gracz szedł w poprzednim kroku agenta
SWISH_MIN_CHARGE = 0.1    # ładunek przy puszczeniu, poniżej którego rzut nigdy nie jest swishem
RIM_MAX = 60.0            # px: zapas zasięgu większy niż to (przeładowanie) to rim out, czyli pudło
BONK_RADIUS = 110.0       # swish zbija najbliższego mooka w tym promieniu

# Obręcz
HOOP_MIN_DIST = 220.0    # pierwsza obręcz epizodu co najmniej tak daleko od gracza
HOOP_MARGIN = 60.0       # odstęp obręczy od krawędzi
HOOP_PLAYER_DIST = 330.0 # następna obręcz co najmniej tak daleko od gracza w chwili trafienia lub wygaśnięcia obecnej
HOOP_TRIES = 80          # tyle losowań punktu; bez rozwiązania bierzemy najlepszego kandydata
HOOP_GAP = 1.0           # przerwa bez obręczy po trafieniu lub wygaśnięciu
NEXT_MIN_DIST = 240.0    # następna obręcz co najmniej tak daleko od obecnej

# Goniące mooki
R_ENEMY = 12.0
CHASER_SPEED = 55.0
FAST_SPEED = 95.0
KNOCKBACK = 45.0
CEIL_MAX = 25            # twardy sufit liczby mooków, do którego rośnie sufit z czasem

# Obrońcy kosza
ORB_RING = 58.0          # promień pierścienia wokół obręczy
ORB_SPEED = 105.0        # prędkość w obronie
ORB_CHASE_SPEED = 70.0   # prędkość pościgu w przerwie bez obręczy
ORB_FAR = 270.0          # gdy gracz jest dalej, obrońca krąży swobodnie
ORB_BLOCK_WIDTH = 19.0   # odległość od linii rzutu, przy której rzut jest blokowany
ORB_SLOW_TIME = 0.7      # spowolnienie gracza po kontakcie w obronie
ORB_STUN_TIME = 0.8      # ogłuszenie po trafionym rzucie w pobliżu

# Korona: narzędzie późnej gry. Złapana rzuca falę, potem na KING_TIME robi z gracza króla
CROWN_FIRST = 8.0        # s do pierwszej korony
CROWN_EVERY = 9.5        # s do kolejnej po złapaniu
CROWN_RETRY = 9.0        # s do kolejnej, gdy poprzednia zniknęła
CROWN_LIFE = 9.0         # s życia korony na planszy
CROWN_MIN_DIST = 330.0   # korona co najmniej tak daleko od gracza (z centralnego pasa areny nieosiągalne)
CROWN_HOOP_DIST = 300.0  # i co najmniej tak daleko od obręczy (objazd po koronę kosztuje rzut)
CROWN_MARGIN = 50.0      # odstęp korony od krawędzi areny
CROWN_TRIES = 60         # tyle losowań punktu; bez rozwiązania bierzemy najlepszego kandydata
KING_TIME = 2.0          # s KING po fali
KING_SPEEDUP = 1.15
FLEE_SPEED = 70.0
FLEE_FAST_SPEED = 110.0

# Fala przy złapaniu korony: promień R = R_WAVE + WAVE_PER * max(0, n - WAVE_N0), najwyżej WAVE_CAP,
# gdzie n to liczba mooków na planszy. Fala wyautowuje mooki w promieniu R, obrońców nie rusza.
R_WAVE = 70.0
WAVE_PER = 20.0          # px na każdego mooka ponad WAVE_N0
WAVE_N0 = 2
WAVE_CAP = 350.0

# Seria (streak)
COMBO_WINDOW = 1.8       # s na kolejne trafienie, liczone od pojawienia się następnej obręczy
COMBO_STEP = 0.25        # przyrost mnożnika za każde kolejne trafienie
COMBO_MAX = 2.0

# Normalizacja cech obserwacji dopisanych w v0.4
OBS_CHASERS_NORM = 15    # chasers_frac = liczba mooków / 15, przycięte do 1
OBS_WAVE_NORM = 10       # wave_chasers = liczba mooków w fali / 10, przycięte do 1

# Poziomy trudności (te same we wszystkich wydaniach).
# chasers: sufit mooków na starcie, rośnie o 1 co grow sekund do CEIL_MAX.
# spawn_every: odstęp między spawnami na starcie, w ramp_t sekund maleje liniowo
# do ramp_min * spawn_every i dalej już się nie zmienia.
DIFFICULTIES = {
    1: dict(
        chasers=4, spawn_every=8.0, fast_share=0.0, hoop_time=7.0,
        grow=15, ramp_min=0.6, ramp_t=90, orbiters=1,
    ),
    2: dict(
        chasers=6, spawn_every=5.5, fast_share=0.0, hoop_time=6.0,
        grow=15, ramp_min=0.5, ramp_t=90, orbiters=1,
    ),
    3: dict(
        chasers=7, spawn_every=4.5, fast_share=0.10, hoop_time=5.0,
        grow=8, ramp_min=0.3, ramp_t=60, orbiters=2,
    ),
}

# Nagroda: każdy składnik osobno, żeby dało się go logować i wyłączać w eksperymentach
REWARDS = dict(
    make_2=1.0,           # trafienie za 2 pkt
    make_3=1.5,           # trafienie za 3 pkt
    bonk=0.2,             # mook zbity swishem
    swish=0.3,            # swish: ładowany rzut za 3 pkt z zapasem zasięgu w oknie
    rim_out=-0.05,        # rim out: przeładowany rzut obija obręcz
    heart_lost=-1.0,
    hoop_expired=-0.1,
    airball=-0.05,
    blocked=-0.1,
    crown=0.0,            # za sam pickup korony nic
    out=0.2,              # mook wyautowany falą albo w KING
    per_tick=0.0,         # bez kary za czas: presję daje rosnący tłum
    shaping=0.5,          # współczynnik shapingu: zbliżanie do obręczy
)
