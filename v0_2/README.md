# Basketball Dodger v0.2: Ładowany rzut

> **Pytanie badawcze:** Czy agent odkrywa, ile ładować rzut zależnie od odległości i kiedy opłaca się trójka?

![Basketball Dodger v0.2](docs/screenshot.png)

## Co nowego
- Następna obręcz powstaje co najmniej 330 px od gracza w chwili trafienia albo wygaśnięcia poprzedniej i co najmniej 240 px od niej (do 80 losowań z marginesem 60 px, bez rozwiązania bierze kandydata z największym min(d_gracz / 330, d_obręcz / 240)). Pierwsza obręcz epizodu jak dotąd: min. 220 px od gracza
- Trzymanie przycisku ładuje zasięg z 80 do 230 px w 1 s; puszczenie rzuca
- Ładując, gracz idzie z 75% prędkości
- Trafienie zza 80 px to 3 pkt (+1,5 nagrody)
- Swish: ładowany rzut (ładunek co najmniej 0,1) za 3 pkt, puszczony z zapasem zasięgu `reach − d` od 0 do 25 px, daje +0,3. Jeśli w poprzednim kroku agenta gracz szedł, okno ma 15 px, więc przed rzutem warto stanąć
- Swish zbija najbliższego mooka w promieniu 110 px (+0,2). Zwykły kosz nikogo nie zbija
- Rim out: przeładowany rzut (zapas zasięgu powyżej 60 px) obija obręcz, to pudło z karą −0,05
- Tłum rośnie: sufit mooków startuje od `chasers` i rośnie o 1 co `grow` s (najwyżej 25), a odstęp spawnu maleje liniowo do `ramp_min` × `spawn_every` w `ramp_t` s. Czas nie jest karany: presję daje rosnący tłum
- Nowa cecha obserwacji: `charge`

**Zmienione względem v0.1:**
- Przycisk zmienia znaczenie: 1 = ładuj, przejście 1 → 0 = rzut
- Bonk wraca w innej formie: tylko przy swishu i tylko najbliższy mook (w v0.1 kosz nie bonkuje wcale)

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
obs = game.reset(seed=0)                 # lista 20 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: rzuty, trafienia, trójki, airballe, wygaśnięcia, utracone serca, bonki, swishe,
#   rim outy i `charged` (rzuty z ładunkiem co najmniej 0,1); klucze `blocked`, `crowns`, `outs`,
#   `max_streak`, `outs_wave`, `outs_king`, `outs_new` są w v0.2 zawsze 0 (wspólny układ kolumn CSV)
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
| `bonk` | +0.2 | mook zbity swishem (najbliższy w promieniu 110 px) |
| `swish` | +0.3 | swish: ładowany rzut za 3 pkt, zapas zasięgu 0–25 px (po ruchu 0–15 px) |
| `rim_out` | -0.05 | przeładowany rzut (zapas zasięgu powyżej 60 px) obija obręcz |
| `heart_lost` | -1 | utrata serca |
| `hoop_expired` | -0.1 | wygaśnięcie obręczy |
| `airball` | -0.05 | niecelny rzut (poza zasięgiem) |
| `per_tick` | 0 | bez kary za czas (składnik zostaje w tabeli, żeby nagroda miała ten sam układ we wszystkich wydaniach) |
| `shaping` | +0.5 | shaping: współczynnik × (zbliżenie do obręczy) / przekątna, za tick |

Shaping jest różnicą potencjału (−odległość do obręczy), pomijaną w ticku, w którym obręcz się zmienia.

## Poziomy trudności (`config.DIFFICULTIES`)

| poziom | chasers | spawn_every | fast_share | hoop_time | grow | ramp_min | ramp_t |
|---|---|---|---|---|---|---|---|
| D1 | 4 | 8 | 0 | 7 | 15 | 0,6 | 90 |
| D2 | 6 | 5,5 | 0 | 6 | 15 | 0,5 | 90 |
| D3 | 7 | 4,5 | 0,1 | 5 | 8 | 0,3 | 60 |

Sufit mooków w czasie t: `min(25, chasers + ⌊t / grow⌋)`, np. na D2 jest 6 do 15 s, 7 od 15 s, a 25 po 285 s. Odstęp spawnu w czasie t: `spawn_every × (1 − (1 − ramp_min) × min(1, t / ramp_t))`, np. na D2 maleje z 5,5 s do 2,75 s po 90 s. Timer spawnu odnawia się po każdym okresie, także gdy sufit blokuje pojawienie się mooka. Tabela jest taka sama we wszystkich wydaniach, `hoop_time` zostaje stały.

## Agenci bazowi (30 epizodów, ziarna 5000–5029)

| agent | trudność | zwrot | punkty | przeżycie [s] | trafienia | swishe | rim outy | utracone serca |
|---|---|---|---|---|---|---|---|---|
| random | D1 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D2 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D3 | -4.0 ± 0.2 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D1 | -3.4 ± 0.2 | 0 ± 0 | 31 ± 13 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D2 | -3.4 ± 0.2 | 0 ± 0 | 29 ± 11 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D3 | -3.5 ± 0.2 | 0 ± 0 | 25 ± 7 | 0.0 | 0.0 | 0.0 | 3.0 |
| heuristic | D1 | 60.7 ± 24.8 | 106 ± 39 | 96 ± 28 | 35.2 | 17.0 | 0.6 | 2.1 |
| heuristic | D2 | 36.4 ± 13.5 | 66 ± 21 | 72 ± 21 | 21.9 | 11.7 | 0.5 | 2.9 |
| heuristic | D3 | 23.0 ± 9.7 | 43 ± 15 | 47 ± 16 | 14.6 | 7.9 | 0.6 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia: podchodzi na 165 px, ładuje, puszcza rzut z zapasem zasięgu co najmniej 10 px, a po ruchu w poprzednim kroku staje przed swishem. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- wykres: ładunek przy zwolnieniu a odległość od obręczy (czy agent znalazł optymalne c*(d))
- udział trójek wśród trafień i swishy wśród trójek (`swishes`, `charged`)
- czy agent staje przed swishem (okno 25 px zamiast 15 px po ruchu)
- rim outy i airballe, czyli rzuty ładowane za mało albo za bardzo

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
