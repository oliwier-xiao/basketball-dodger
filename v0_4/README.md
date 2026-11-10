# Basketball Dodger v0.4: Korona

> **Pytanie badawcze:** Czy agent podejmuje rozsądną decyzję: korona czy obręcz?

![Basketball Dodger v0.4](docs/screenshot.png)

## Co nowego
- Korona co ok. 16 s (pierwsza po 12 s), żyje 7 s, losowe miejsce min. 120 px od gracza
- Tryb KING na 6 s: mooki uciekają, gracz jest ×1,15 szybszy i nie traci serc
- Dotknięty goniący w trybie KING: OUT (+0,3); złapana korona +0,3
- Nowe cechy obserwacji: korona (jest, dx, dy, czas), czas KING

**Zmienione względem v0.3:**
- W trybie KING obrońcy w przerwie też uciekają zamiast gonić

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
| spacja | bez zmian |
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
obs = game.reset(seed=0)                 # lista 35 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: trafienia, trójki, blokady, korony, serie...
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (35 liczb)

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
| 20 | `hoop_present` | 1 gdy obręcz jest, 0 w przerwie | v0.3 |
| 21 | `gap_left` | pozostały czas przerwy / 1,0 s | v0.3 |
| 22 | `line_blocked` | 1 gdy obrońca blokuje linię rzutu | v0.3 |
| 23 | `slowed` | 1 gdy gracz jest spowolniony | v0.3 |
| 24 | `orbiter1_dx` | obrońca 1: dx / szerokość | v0.3 |
| 25 | `orbiter1_dy` | obrońca 1: dy / wysokość | v0.3 |
| 26 | `orbiter1_dist` | obrońca 1: odległość / przekątna (brak: 1) | v0.3 |
| 27 | `orbiter2_dx` | obrońca 2: dx / szerokość | v0.3 |
| 28 | `orbiter2_dy` | obrońca 2: dy / wysokość | v0.3 |
| 29 | `orbiter2_dist` | obrońca 2: odległość / przekątna (brak: 1) | v0.3 |
| 30 | `crown_present` | 1 gdy korona leży na boisku | v0.4 **(nowe)** |
| 31 | `crown_dx` | korona − gracz, x / szerokość | v0.4 **(nowe)** |
| 32 | `crown_dy` | korona − gracz, y / wysokość | v0.4 **(nowe)** |
| 33 | `crown_time` | pozostały czas korony / 7 s | v0.4 **(nowe)** |
| 34 | `king_time` | pozostały czas KING / 6 s | v0.4 **(nowe)** |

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
| `crown` | +0.3 | złapana korona |
| `out` | +0.3 | mook wyrzucony w trybie KING |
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
| evader | D1 | -6.9 ± 1.6 | 0 ± 0 | 33 ± 14 | 3.0 |
| evader | D2 | -7.0 ± 3.0 | 0 ± 0 | 33 ± 28 | 2.9 |
| evader | D3 | -6.9 ± 2.8 | 0 ± 0 | 29 ± 21 | 3.0 |
| heuristic | D1 | 26.8 ± 7.7 | 60 ± 14 | 103 ± 24 | 1.9 |
| heuristic | D2 | 11.7 ± 7.6 | 30 ± 15 | 51 ± 27 | 3.0 |
| heuristic | D3 | 5.0 ± 4.4 | 18 ± 9 | 33 ± 18 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- decyzja o koronie w zależności od zegara obręczy i dystansu
- udział nagrody z korony i OUT-ów w sumie (`reward_parts`): reward hacking przez farmienie
- korony i OUT-y na epizod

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
