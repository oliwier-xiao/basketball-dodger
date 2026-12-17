# Basketball Dodger v0.3: Obrońcy kosza

> **Pytanie badawcze:** Czy agent uczy się omijać blokadę, a w przerwie uciekać przed obrońcami, którzy wtedy atakują?

![Basketball Dodger v0.3](docs/screenshot.png)

## Co nowego
- Następna obręcz powstaje co najmniej 330 px od gracza w chwili trafienia albo wygaśnięcia poprzedniej i co najmniej 240 px od niej (do 80 losowań z marginesem 60 px, bez rozwiązania bierze kandydata z największym min(d_gracz / 330, d_obręcz / 240)). Pierwsza obręcz epizodu jak dotąd: min. 220 px od gracza
- Ładując, gracz idzie z 75% prędkości
- Swish: ładowany rzut (ładunek co najmniej 0,1) za 3 pkt, puszczony z zapasem zasięgu `reach − d` od 0 do 25 px, daje +0,3. Jeśli w poprzednim kroku agenta gracz szedł, okno ma 15 px, więc przed rzutem warto stanąć
- Swish zbija najbliższego mooka w promieniu 110 px (+0,2). Zwykły kosz nikogo nie zbija
- Rim out: przeładowany rzut (zapas zasięgu powyżej 60 px) obija obręcz, to pudło z karą −0,05
- Tłum rośnie: sufit mooków startuje od `chasers` i rośnie o 1 co `grow` s (najwyżej 25), a odstęp spawnu maleje liniowo do `ramp_min` × `spawn_every` w `ramp_t` s. Czas nie jest karany: presję daje rosnący tłum
- Obrońcy kosza (1–2) krążą po pierścieniu 58 px wokół obręczy i ustawiają się między graczem a obręczą, z falowaniem
- Obrońca, który wejdzie w tor lecącej piłki, blokuje ją (−0,1); obręcz zostaje i można rzucić ponownie; kontakt w obronie spowalnia gracza na 0,7 s
- Przerwa 1,0 s bez obręczy po każdym trafieniu albo wygaśnięciu
- W przerwie obrońcy robią się czerwoni i gonią gracza (70 px/s); kontakt zabiera serce
- Gdy pojawia się nowa obręcz, obrońcy wracają jej bronić
- Trafiony rzut ogłusza obrońców w promieniu 110 px na 0,8 s (każdy kosz, nie tylko swish)
- Nowe cechy obserwacji: obecność obręczy, czas przerwy, blokada linii, spowolnienie, 2 obrońców × (dx, dy, dystans)

## Uruchomienie

```bash
pip install -r requirements.txt     # tylko pygame, do grania
python play.py                      # grasz ty
python play.py --autopilot heuristic --difficulty 3
python evaluate.py --episodes 30    # tabela agentów bazowych
python tests/test_game.py           # testy (albo: python -m pytest tests)
```

Sama symulacja (`basketball_dodger/game.py`) nie potrzebuje żadnych bibliotek, pygame jest tylko do rysowania.

## Sterowanie (play.py)

| klawisz | działanie |
|---|---|
| strzałki / WASD | ruch (8 kierunków) |
| spacja | trzymaj, żeby ładować; puszczenie rzuca (swish: zapas zasięgu 0–25 px, po ruchu 0–15 px) |
| R | restart (następne ziarno, jeśli podano `--seed`) |
| 1, 2, 3 | trudność D1–D3 |
| TAB | przełącz autopilota: człowiek → `random`, `evader`, `heuristic` |
| O | podgląd „co widzi agent” (linie do obręczy i wrogów) |
| F | tempo ×1 / ×4 / ×16 |
| P | pauza |
| Esc | wyjście |

`--screenshot plik.png --frames 900` zapisuje klatkę (np. do raportu).

## Interfejs dla agenta

```python
from basketball_dodger.game import Game, OBS_SIZE, ACTION_NVEC

game = Game(difficulty=2)
obs = game.reset(seed=0)                 # lista 30 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: rzuty, trafienia, trójki, airballe, blokady, wygaśnięcia, utracone serca, bonki, swishe,
#   rim outy i `charged` (rzuty z ładunkiem co najmniej 0,1); klucze `crowns`, `outs`, `max_streak`,
#   `outs_wave`, `outs_king`, `outs_new` są w v0.3 zawsze 0 (wspólny układ kolumn CSV)
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (30 liczb)

Każde wydanie dopisuje swoje cechy na końcu, więc obserwację tego wydania da się dopełnić zerami do układu v0.5 (przydatne przy curriculum).

| # | nazwa | opis | od |
|---|---|---|---|
| 0 | `player_x` | pozycja gracza x, [-1, 1] | v0.1 |
| 1 | `player_y` | pozycja gracza y, [-1, 1] | v0.1 |
| 2 | `hearts` | serca / 3 | v0.1 |
| 3 | `hoop_dx` | obręcz − gracz, x / szerokość | v0.1 |
| 4 | `hoop_dy` | obręcz − gracz, y / wysokość | v0.1 |
| 5 | `hoop_time` | pozostały czas obręczy / czas początkowy | v0.1 |
| 6 | `cooldown` | odnowienie rzutu / 0,35 s | v0.1 |
| 7 | `reach_margin` | (zasięg − odległość do obręczy) / 230 | v0.1 |
| 8 | `chaser1_dx` | 1. najbliższy goniący: dx / szerokość (brak: 0) | v0.1 |
| 9 | `chaser1_dy` | 1. najbliższy goniący: dy / wysokość (brak: 0) | v0.1 |
| 10 | `chaser1_dist` | 1. najbliższy goniący: odległość / przekątna (brak: 1) | v0.1 |
| 11 | `chaser2_dx` | 2. najbliższy goniący: dx / szerokość (brak: 0) | v0.1 |
| 12 | `chaser2_dy` | 2. najbliższy goniący: dy / wysokość (brak: 0) | v0.1 |
| 13 | `chaser2_dist` | 2. najbliższy goniący: odległość / przekątna (brak: 1) | v0.1 |
| 14 | `chaser3_dx` | 3. najbliższy goniący: dx / szerokość (brak: 0) | v0.1 |
| 15 | `chaser3_dy` | 3. najbliższy goniący: dy / wysokość (brak: 0) | v0.1 |
| 16 | `chaser3_dist` | 3. najbliższy goniący: odległość / przekątna (brak: 1) | v0.1 |
| 17 | `invulnerable` | 1 w czasie nietykalności | v0.1 |
| 18 | `ball_flight` | pozostała część lotu piłki (1 tuż po rzucie, 0 gdy piłki nie ma) | v0.1 |
| 19 | `charge` | ładunek rzutu 0–1 | v0.2 |
| 20 | `hoop_present` | 1 gdy obręcz jest, 0 w przerwie | v0.3 **(nowe)** |
| 21 | `gap_left` | pozostały czas przerwy / 1,0 s | v0.3 **(nowe)** |
| 22 | `line_blocked` | 1 gdy obrońca blokuje linię rzutu | v0.3 **(nowe)** |
| 23 | `slowed` | 1 gdy gracz jest spowolniony | v0.3 **(nowe)** |
| 24 | `orbiter1_dx` | obrońca 1: dx / szerokość | v0.3 **(nowe)** |
| 25 | `orbiter1_dy` | obrońca 1: dy / wysokość | v0.3 **(nowe)** |
| 26 | `orbiter1_dist` | obrońca 1: odległość / przekątna (brak: 1) | v0.3 **(nowe)** |
| 27 | `orbiter2_dx` | obrońca 2: dx / szerokość | v0.3 **(nowe)** |
| 28 | `orbiter2_dy` | obrońca 2: dy / wysokość | v0.3 **(nowe)** |
| 29 | `orbiter2_dist` | obrońca 2: odległość / przekątna (brak: 1) | v0.3 **(nowe)** |

## Nagroda (`config.REWARDS`)

| składnik | wartość | kiedy |
|---|---|---|
| `make_2` | +1 | trafienie za 2 pkt (z ≤ 80 px) |
| `make_3` | +1.5 | trafienie za 3 pkt (zza 80 px) |
| `bonk` | +0.2 | mook zbity swishem (najbliższy w promieniu 110 px) |
| `swish` | +0.3 | swish: ładowany rzut za 3 pkt, zapas zasięgu 0–25 px (po ruchu 0–15 px) |
| `rim_out` | -0.05 | przeładowany rzut (zapas zasięgu powyżej 60 px) obija obręcz |
| `heart_lost` | -1 | utrata serca |
| `hoop_expired` | -0.1 | wygaśnięcie obręczy |
| `airball` | -0.05 | niecelny rzut (poza zasięgiem) |
| `blocked` | -0.1 | rzut zablokowany przez obrońcę |
| `per_tick` | 0 | bez kary za czas (składnik zostaje w tabeli, żeby nagroda miała ten sam układ we wszystkich wydaniach) |
| `shaping` | +0.5 | shaping: współczynnik × (zbliżenie do obręczy) / przekątna, za tick |

Shaping jest różnicą potencjału (−odległość do obręczy), pomijaną w ticku, w którym obręcz się zmienia.

## Poziomy trudności (`config.DIFFICULTIES`)

| poziom | chasers | spawn_every | fast_share | hoop_time | grow | ramp_min | ramp_t | orbiters |
|---|---|---|---|---|---|---|---|---|
| D1 | 4 | 8 | 0 | 7 | 15 | 0,6 | 90 | 1 |
| D2 | 6 | 5,5 | 0 | 6 | 15 | 0,5 | 90 | 1 |
| D3 | 7 | 4,5 | 0,1 | 5 | 8 | 0,3 | 60 | 2 |

Sufit mooków w czasie t: `min(25, chasers + ⌊t / grow⌋)`, np. na D2 jest 6 do 15 s, 7 od 15 s, a 25 po 285 s. Odstęp spawnu w czasie t: `spawn_every × (1 − (1 − ramp_min) × min(1, t / ramp_t))`, np. na D2 maleje z 5,5 s do 2,75 s po 90 s. Timer spawnu odnawia się po każdym okresie, także gdy sufit blokuje pojawienie się mooka. Obrońcy się nie liczą do sufitu. Tabela jest taka sama we wszystkich wydaniach (poza `orbiters`, który dodaje to wydanie), `hoop_time` zostaje stały.

## Agenci bazowi (30 epizodów, ziarna 5000–5029)

| agent | trudność | zwrot | punkty | przeżycie [s] | trafienia | swishe | rim outy | utracone serca |
|---|---|---|---|---|---|---|---|---|
| random | D1 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D2 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D3 | -4.0 ± 0.2 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D1 | -3.3 ± 0.2 | 0 ± 0 | 31 ± 11 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D2 | -3.3 ± 0.1 | 0 ± 0 | 25 ± 8 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D3 | -3.4 ± 0.1 | 0 ± 0 | 23 ± 11 | 0.0 | 0.0 | 0.0 | 3.0 |
| heuristic | D1 | 26.1 ± 10.9 | 48 ± 17 | 76 ± 23 | 16.1 | 9.5 | 2.8 | 2.9 |
| heuristic | D2 | 13.1 ± 7.2 | 28 ± 12 | 52 ± 21 | 9.2 | 4.5 | 2.0 | 3.0 |
| heuristic | D3 | 9.0 ± 4.3 | 20 ± 7 | 35 ± 10 | 6.8 | 3.8 | 1.3 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia: podchodzi na 165 px, obchodzi obrońcę na linii rzutu, ładuje, puszcza rzut z zapasem zasięgu co najmniej 10 px (nie przez blok), a po ruchu w poprzednim kroku staje przed swishem. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- udział trójek wśród trafień i swishy wśród trójek (`swishes`, `charged`), rim outy i airballe
- czy agent staje przed swishem (okno 25 px zamiast 15 px po ruchu)
- zablokowane rzuty na epizod
- reakcja po bloku: czy agent odsuwa się w bok i rzuca ponownie (czas od bloku do kolejnego rzutu, zmiana kąta względem obrońcy)
- utracone serca w przerwie vs w czasie gry: czy agent rzuca z daleka, żeby obrońcy nie zdążyli dobiec
- czas od pojawienia się obręczy do rzutu

## Pliki

| plik | co zawiera |
|---|---|
| `basketball_dodger/config.py` | wszystkie liczby: balans, trudność, nagroda |
| `basketball_dodger/game.py` | symulacja: `reset`, `step`, `tick`, `observation` |
| `basketball_dodger/baselines.py` | agenci bazowi |
| `basketball_dodger/render.py` | rysowanie (pygame, wygładzone kształty) |
| `basketball_dodger/assets/fonts/` | czcionka Barlow (licencja SIL OFL 1.1, plik `OFL.txt`) |
| `play.py` | granie i podgląd agentów |
| `evaluate.py` | tabela agentów bazowych, opcjonalnie CSV |
| `tests/test_game.py` | testy brzegowe |
