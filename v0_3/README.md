# Basketball Dodger v0.3: Obrońcy kosza

> **Pytanie badawcze:** Czy agent uczy się omijać blokadę, a w przerwie uciekać przed obrońcami, którzy wtedy atakują?

![Basketball Dodger v0.3](docs/screenshot.png)

## Co nowego
- Obrońcy kosza (1–2) krążą po pierścieniu 58 px wokół obręczy i ustawiają się między graczem a obręczą, z falowaniem
- Obrońca, który wejdzie w tor lecącej piłki, blokuje ją (−0,1); obręcz zostaje i można rzucić ponownie; kontakt w obronie spowalnia gracza na 0,7 s
- Przerwa 1,0 s bez obręczy po każdym trafieniu albo wygaśnięciu
- W przerwie obrońcy robią się czerwoni i gonią gracza (70 px/s); kontakt zabiera serce
- Gdy pojawia się nowa obręcz, obrońcy wracają jej bronić
- Trafiony rzut ogłusza obrońców w promieniu 110 px na 0,8 s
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
| spacja | bez zmian (ładuj / puść) |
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
# info["stats"]: trafienia, trójki, blokady, korony, serie...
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
| `bonk` | +0.2 | każdy mook odepchnięty trafionym rzutem |
| `heart_lost` | -1 | utrata serca |
| `hoop_expired` | -0.5 | wygaśnięcie obręczy |
| `airball` | -0.05 | niecelny rzut (poza zasięgiem) |
| `blocked` | -0.1 | rzut zablokowany przez obrońcę |
| `per_tick` | -0.001 | presja czasu, za każdy tick |
| `shaping` | +0.5 | shaping: współczynnik × (zbliżenie do obręczy) / przekątna, za tick |

Shaping jest różnicą potencjału (−odległość do obręczy), pomijaną w ticku, w którym obręcz się zmienia.

## Poziomy trudności (`config.DIFFICULTIES`)

| poziom | chasers | spawn_every | fast_share | hoop_time | orbiters |
|---|---|---|---|---|---|
| D1 | 2 | 3.6 | 0 | 7 | 1 |
| D2 | 3 | 3 | 0.2 | 6 | 1 |
| D3 | 5 | 2.4 | 0.35 | 5 | 2 |

## Agenci bazowi (30 epizodów, ziarna 5000–5029)

| agent | trudność | zwrot | punkty | przeżycie [s] | utracone serca |
|---|---|---|---|---|---|
| random | D1 | -4.9 ± 0.3 | 0 ± 0 | 10 ± 1 | 3.0 |
| random | D2 | -4.9 ± 0.2 | 0 ± 0 | 9 ± 1 | 3.0 |
| random | D3 | -4.9 ± 0.3 | 0 ± 0 | 9 ± 1 | 3.0 |
| evader | D1 | -6.9 ± 1.7 | 0 ± 0 | 33 ± 15 | 3.0 |
| evader | D2 | -7.1 ± 2.8 | 0 ± 0 | 34 ± 28 | 2.8 |
| evader | D3 | -6.3 ± 2.6 | 0 ± 0 | 25 ± 21 | 3.0 |
| heuristic | D1 | 27.1 ± 15.2 | 61 ± 30 | 75 ± 36 | 2.7 |
| heuristic | D2 | 10.7 ± 8.5 | 28 ± 16 | 39 ± 19 | 3.0 |
| heuristic | D3 | 5.5 ± 4.7 | 18 ± 9 | 25 ± 11 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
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
