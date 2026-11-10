# Basketball Dodger v0.1: Podstawy

> **Pytanie badawcze:** Czy agent uczy się podstaw: podejść do obręczy, rzucić i uciec przed goniącymi?

![Basketball Dodger v0.1](docs/screenshot.png)

## Co nowego
- Arena 640×400, jedna obręcz z zegarem (5–7 s zależnie od trudności); nowa obręcz min. 220 px od gracza
- Rzut z bliska: zasięg 80 px, zawsze 2 pkt, odnowienie 0,35 s
- Piłka leci do obręczy (340 px/s, 0,25–0,7 s); kosz liczy się i obręcz znika dopiero, gdy piłka wpadnie; jedna piłka naraz
- Goniące mooki (zwykłe 55 px/s, szybkie 95 px/s); kontakt zabiera serce i daje 1,2 s nietykalności
- Bonk: trafiony rzut usuwa mooki w promieniu 110 px
- Koniec epizodu: 0 serc (`terminated`) albo 1800 kroków = 120 s (`truncated`)
- Agenci bazowi: losowy, uciekinier (nigdy nie rzuca), heurystyka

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
| spacja | rzut natychmiast (działa tylko w zasięgu 80 px) |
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
obs = game.reset(seed=0)                 # lista 19 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: trafienia, trójki, blokady, korony, serie...
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (19 liczb)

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

## Nagroda (`config.REWARDS`)

| składnik | wartość | kiedy |
|---|---|---|
| `make_2` | +1 | trafienie za 2 pkt (z ≤ 80 px) |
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
| random | D1 | -5.2 ± 0.3 | 0 ± 0 | 10 ± 1 | 3.0 |
| random | D2 | -5.2 ± 0.2 | 0 ± 0 | 9 ± 1 | 3.0 |
| random | D3 | -5.3 ± 0.4 | 0 ± 0 | 9 ± 1 | 3.0 |
| evader | D1 | -6.5 ± 1.7 | 0 ± 0 | 28 ± 14 | 3.0 |
| evader | D2 | -7.6 ± 3.9 | 0 ± 0 | 39 ± 37 | 2.7 |
| evader | D3 | -8.7 ± 5.5 | 0 ± 0 | 42 ± 43 | 2.6 |
| heuristic | D1 | 29.3 ± 14.2 | 58 ± 24 | 99 ± 36 | 1.3 |
| heuristic | D2 | 19.6 ± 10.3 | 45 ± 17 | 95 ± 31 | 2.3 |
| heuristic | D3 | 9.4 ± 8.2 | 27 ± 15 | 68 ± 36 | 2.6 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- punkty i czas przeżycia na epizod
- wygaśnięcia obręczy: czy agent nie jest za bierny
- porównanie z uciekinierem: kontrola reward hackingu (czy samo przeżycie się opłaca)
- pierwsza krzywa uczenia: tabularny Q-learning na dyskretyzacji stanu (E2)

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
