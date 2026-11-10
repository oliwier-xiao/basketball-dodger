# Basketball Dodger v0.5: Planowanie trasy

> **Pytanie badawcze:** Czy agent planuje trasę na dwie obręcze naprzód, żeby utrzymać serię?

![Basketball Dodger v0.5](docs/screenshot.png)

## Co nowego
- Podgląd następnej obręczy (duch NEXT z linią od obecnej)
- Seria (streak): trafienie w ciągu przerwy + 1,8 s od poprzedniego przedłuża serię
- Mnożnik punktów i nagrody za trafienie: 1 + 0,25·(k − 1), maks. ×2; wygaśnięcie zeruje serię
- Agent bazowy „heurystyka + plan”: rzuca z punktu po drodze do następnej obręczy, w przerwie ładuje rzut
- Nowe cechy obserwacji: następna obręcz (dx, dy), seria, pozostałe okno serii

**Zmienione względem v0.4:**
- Następna obręcz losowana min. 240 px od obecnej (wcześniej min. 220 px od gracza)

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
| TAB | przełącz autopilota: człowiek → `random`, `evader`, `heuristic`, `plan` |
| O | podgląd „co widzi agent” (linie do obręczy i wrogów) |
| F | tempo ×1 / ×4 / ×16 |
| P | pauza |
| Esc | wyjście |

`--screenshot plik.png --frames 900` zapisuje klatkę (np. do raportu).

## Interfejs dla agenta

```python
from basketball_dodger.game import Game, OBS_SIZE, ACTION_NVEC

game = Game(difficulty=2)
obs = game.reset(seed=0)                 # lista 39 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: trafienia, trójki, blokady, korony, serie...
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (39 liczb)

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
| 30 | `crown_present` | 1 gdy korona leży na boisku | v0.4 |
| 31 | `crown_dx` | korona − gracz, x / szerokość | v0.4 |
| 32 | `crown_dy` | korona − gracz, y / wysokość | v0.4 |
| 33 | `crown_time` | pozostały czas korony / 7 s | v0.4 |
| 34 | `king_time` | pozostały czas KING / 6 s | v0.4 |
| 35 | `next_dx` | następna obręcz − gracz, x / szerokość | v0.5 **(nowe)** |
| 36 | `next_dy` | następna obręcz − gracz, y / wysokość | v0.5 **(nowe)** |
| 37 | `streak` | seria / 5 (maks. 1) | v0.5 **(nowe)** |
| 38 | `combo_left` | pozostałe okno serii / 2,8 s | v0.5 **(nowe)** |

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
| random | D1 | -4.9 ± 0.4 | 0 ± 1 | 10 ± 2 | 3.0 |
| random | D2 | -4.8 ± 0.4 | 0 ± 1 | 10 ± 2 | 3.0 |
| random | D3 | -4.8 ± 0.5 | 0 ± 1 | 9 ± 2 | 3.0 |
| evader | D1 | -6.8 ± 1.5 | 0 ± 0 | 32 ± 12 | 3.0 |
| evader | D2 | -6.1 ± 2.1 | 0 ± 0 | 24 ± 18 | 3.0 |
| evader | D3 | -6.2 ± 2.0 | 0 ± 0 | 23 ± 14 | 3.0 |
| heuristic | D1 | 47.1 ± 26.1 | 104 ± 53 | 74 ± 33 | 2.8 |
| heuristic | D2 | 22.7 ± 14.6 | 54 ± 30 | 46 ± 26 | 3.0 |
| heuristic | D3 | 9.7 ± 9.3 | 28 ± 18 | 28 ± 16 | 3.0 |
| plan | D1 | 59.4 ± 15.3 | 132 ± 31 | 106 ± 21 | 1.9 |
| plan | D2 | 28.9 ± 21.5 | 69 ± 45 | 60 ± 34 | 2.9 |
| plan | D3 | 14.9 ± 8.0 | 39 ± 17 | 36 ± 16 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia, `plan` to heurystyka korzystająca z podglądu następnej obręczy. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- najdłuższa seria i rozkład długości serii
- pozycja rzutu względem następnej obręczy: czy agent rzuca „po drodze”
- X7: wyzerowanie cech `next_dx`, `next_dy`; spadek wyniku znaczy, że agent z nich korzysta
- heurystyka bez planu vs z planem vs agent RL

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
