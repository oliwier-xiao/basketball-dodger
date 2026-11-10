# Basketball Dodger v0.2: Ładowany rzut

> **Pytanie badawcze:** Czy agent odkrywa, ile ładować rzut zależnie od odległości i kiedy opłaca się trójka?

![Basketball Dodger v0.2](docs/screenshot.png)

## Co nowego
- Trzymanie przycisku ładuje zasięg z 80 do 230 px w 1 s; puszczenie rzuca
- Ładując, gracz idzie z 45% prędkości
- Trafienie zza 80 px to 3 pkt (+1,5 nagrody)
- Nowa cecha obserwacji: `charge`

**Zmienione względem v0.1:**
- Przycisk zmienia znaczenie: 1 = ładuj, przejście 1 → 0 = rzut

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
| spacja | trzymaj 1, żeby ładować; przejście na 0 rzuca |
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
obs = game.reset(seed=0)                 # lista 20 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: trafienia, trójki, blokady, korony, serie...
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (20 liczb)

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
| 19 | `charge` | ładunek rzutu 0–1 | v0.2 **(nowe)** |

## Nagroda (`config.REWARDS`)

| składnik | wartość | kiedy |
|---|---|---|
| `make_2` | +1 | trafienie za 2 pkt (z ≤ 80 px) |
| `make_3` | +1.5 | trafienie za 3 pkt (zza 80 px) |
| `bonk` | +0.2 | każdy mook odepchnięty trafionym rzutem |
| `heart_lost` | -1 | utrata serca |
| `hoop_expired` | -0.5 | wygaśnięcie obręczy |
| `airball` | -0.05 | niecelny rzut (poza zasięgiem) |
| `per_tick` | -0.001 | presja czasu, za każdy tick |
| `shaping` | +0.5 | shaping: współczynnik × (zbliżenie do obręczy) / przekątna, za tick |

Shaping jest różnicą potencjału (−odległość do obręczy), pomijaną w ticku, w którym obręcz się zmienia.

## Poziomy trudności (`config.DIFFICULTIES`)

| poziom | chasers | spawn_every | fast_share | hoop_time |
|---|---|---|---|---|
| D1 | 2 | 3.6 | 0 | 7 |
| D2 | 3 | 3 | 0.2 | 6 |
| D3 | 5 | 2.4 | 0.35 | 5 |

## Agenci bazowi (30 epizodów, ziarna 5000–5029)

| agent | trudność | zwrot | punkty | przeżycie [s] | utracone serca |
|---|---|---|---|---|---|
| random | D1 | -4.9 ± 0.3 | 0 ± 0 | 10 ± 1 | 3.0 |
| random | D2 | -4.9 ± 0.2 | 0 ± 0 | 9 ± 1 | 3.0 |
| random | D3 | -5.0 ± 0.4 | 0 ± 0 | 9 ± 1 | 3.0 |
| evader | D1 | -6.5 ± 1.7 | 0 ± 0 | 28 ± 14 | 3.0 |
| evader | D2 | -7.6 ± 3.9 | 0 ± 0 | 39 ± 37 | 2.7 |
| evader | D3 | -8.7 ± 5.5 | 0 ± 0 | 42 ± 43 | 2.6 |
| heuristic | D1 | 75.9 ± 20.9 | 150 ± 38 | 110 ± 23 | 1.3 |
| heuristic | D2 | 46.2 ± 23.6 | 95 ± 44 | 75 ± 32 | 2.8 |
| heuristic | D3 | 27.3 ± 20.5 | 58 ± 37 | 48 ± 26 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- wykres: ładunek przy zwolnieniu a odległość od obręczy (czy agent znalazł optymalne c*(d))
- udział trójek wśród trafień
- airballe, czyli rzuty ładowane za krótko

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
