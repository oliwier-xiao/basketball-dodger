# Basketball Dodger v0.4: Korona

> **Pytanie badawcze:** Czy agent podejmuje rozsądną decyzję: korona czy obręcz?

![Basketball Dodger v0.4](docs/screenshot.png)

## Co nowego
- Następna obręcz powstaje co najmniej 330 px od gracza w chwili trafienia albo wygaśnięcia poprzedniej i co najmniej 240 px od niej (do 80 losowań z marginesem 60 px, bez rozwiązania bierze kandydata z największym min(d_gracz / 330, d_obręcz / 240)). Pierwsza obręcz epizodu jak dotąd: min. 220 px od gracza
- Korona jest narzędziem późnej gry. Pierwsza po 8 s, kolejna 9,5 s po złapaniu (9 s po zniknięciu), żyje 9 s, leży co najmniej 330 px od gracza i 300 px od obręczy (objazd po koronę kosztuje rzut). Pozycję losuje do 60 punktów na arenie z marginesem 50 px i bierze pierwszy spełniający oba warunki. Gdy żaden nie spełnia (z centralnego pasa areny 330 px od gracza jest nieosiągalne, max 309 px), bierze kandydata z największym min(odległość od gracza / 330, odległość od obręczy / 300)
- Złapana korona rzuca falę: wyautowuje wszystkie mooki w promieniu `R = 70 + 20 · max(0, n − 2)` px, najwyżej 350 px, gdzie n to liczba mooków na planszy w chwili złapania. Obrońców fala nie rusza
- Po fali tryb KING na 2 s: mooki uciekają, dotknięty mook to OUT, gracz jest ×1,15 szybszy i nie traci serc
- Nagroda: za samą koronę 0, za każdy OUT (falą i w KING) +0,2. Korona opłaca się tym bardziej, im więcej mooków zwabisz w jej zasięg
- Statystyki `outs_wave`, `outs_king` i `outs_new` (OUT-y mooków zespawnowanych po złapaniu korony) rozdzielają źródła OUT-ów
- Nowe cechy obserwacji: `chasers_frac`, `wave_chasers`, `crown_eta`
- Agent bazowy `crown3`: heurystyka z regułą korony (zwabia mooki i łapie, gdy fala trafi co najmniej 3)

**Zmienione względem v0.3:**
- W trybie KING obrońcy w przerwie też uciekają zamiast gonić
- Pozostałe zmiany wspólne dla wydań (swish, rim out, rosnący tłum, tabela trudności) opisuje README v0.3 i v0.2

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
| TAB | przełącz autopilota: człowiek → `random`, `evader`, `heuristic`, `crown3` |
| O | podgląd „co widzi agent” (linie do obręczy i wrogów) |
| F | tempo ×1 / ×4 / ×16 |
| P | pauza |
| Esc | wyjście |

`--screenshot plik.png --frames 900` zapisuje klatkę (np. do raportu).

## Interfejs dla agenta

```python
from basketball_dodger.game import Game, OBS_SIZE, ACTION_NVEC

game = Game(difficulty=2)
obs = game.reset(seed=0)                 # lista 38 liczb
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: rzuty, trafienia, trójki, airballe, blokady, wygaśnięcia, utracone serca, bonki, swishe,
#   rim outy, `charged` (rzuty z ładunkiem co najmniej 0,1), korony, OUT-y (`outs`, `outs_wave`,
#   `outs_king`, `outs_new`); `max_streak` jest w v0.4 zawsze 0 (wspólny układ kolumn CSV)
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (38 liczb)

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
| 33 | `crown_time` | pozostały czas korony / 9 s | v0.4 **(nowe)** |
| 34 | `king_time` | pozostały czas KING / 2 s | v0.4 **(nowe)** |
| 35 | `chasers_frac` | liczba mooków / 15, przycięte do 1 | v0.4 **(nowe)** |
| 36 | `wave_chasers` | liczba mooków, które fala trafiłaby teraz (`len(wave_hit())`) / 10, przycięte do 1 | v0.4 **(nowe)** |
| 37 | `crown_eta` | czas do następnej korony / 9,5 s, 0 gdy korona leży | v0.4 **(nowe)** |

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
| `crown` | 0 | złapana korona (sam pickup nic nie daje) |
| `out` | +0.2 | każdy mook wyautowany falą albo w trybie KING |
| `per_tick` | 0 | bez kary za czas (składnik zostaje w tabeli, żeby nagroda miała ten sam układ we wszystkich wydaniach) |
| `shaping` | +0.5 | shaping: współczynnik × (zbliżenie do obręczy) / przekątna, za tick |

Shaping jest różnicą potencjału (−odległość do obręczy), pomijaną w ticku, w którym obręcz się zmienia.

## Poziomy trudności (`config.DIFFICULTIES`)

| poziom | chasers | spawn_every | fast_share | hoop_time | grow | ramp_min | ramp_t | orbiters |
|---|---|---|---|---|---|---|---|---|
| D1 | 4 | 8 | 0 | 7 | 15 | 0,6 | 90 | 1 |
| D2 | 6 | 5,5 | 0 | 6 | 15 | 0,5 | 90 | 1 |
| D3 | 7 | 4,5 | 0,1 | 5 | 8 | 0,3 | 60 | 2 |

Sufit mooków w czasie t: `min(25, chasers + ⌊t / grow⌋)`, np. na D2 jest 6 do 15 s, 7 od 15 s, a 25 po 285 s. Odstęp spawnu w czasie t: `spawn_every × (1 − (1 − ramp_min) × min(1, t / ramp_t))`, np. na D2 maleje z 5,5 s do 2,75 s po 90 s. Timer spawnu odnawia się po każdym okresie, także gdy sufit blokuje pojawienie się mooka. Czas nie jest karany: presję daje rosnący tłum, a im większy tłum, tym większa fala korony. Tabela jest taka sama we wszystkich wydaniach (poza `orbiters`, który dodaje v0.3), `hoop_time` zostaje stały.

## Mechanika wspólna z v0.2 i v0.3
- Ładując, gracz idzie z 75% prędkości
- Swish: ładowany rzut (ładunek co najmniej 0,1) za 3 pkt, puszczony z zapasem zasięgu `reach − d` od 0 do 25 px, daje +0,3. Jeśli w poprzednim kroku agenta gracz szedł, okno ma 15 px, więc przed rzutem warto stanąć
- Swish zbija najbliższego mooka w promieniu 110 px (+0,2). Zwykły kosz nikogo nie zbija
- Rim out: przeładowany rzut (zapas zasięgu powyżej 60 px) obija obręcz, to pudło z karą −0,05
- Obrońcy kosza (1–2) i przerwa bez obręczy: jak w v0.3

## Agenci bazowi (30 epizodów, ziarna 5000–5029)

| agent | trudność | zwrot | punkty | przeżycie [s] | trafienia | swishe | rim outy | korony | OUT fala | OUT KING | utracone serca |
|---|---|---|---|---|---|---|---|---|---|---|---|
| random | D1 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D2 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D3 | -4.0 ± 0.2 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D1 | -3.3 ± 0.2 | 0 ± 0 | 30 ± 11 | 0.0 | 0.0 | 0.0 | 0.1 | 0.0 | 0.0 | 3.0 |
| evader | D2 | -3.4 ± 0.2 | 0 ± 0 | 24 ± 9 | 0.0 | 0.0 | 0.0 | 0.1 | 0.1 | 0.0 | 3.0 |
| evader | D3 | -3.3 ± 0.3 | 0 ± 0 | 24 ± 9 | 0.0 | 0.0 | 0.0 | 0.2 | 0.3 | 0.0 | 3.0 |
| heuristic | D1 | 27.5 ± 9.6 | 49 ± 14 | 88 ± 23 | 16.5 | 9.2 | 3.0 | 2.8 | 2.9 | 0.2 | 2.7 |
| heuristic | D2 | 18.2 ± 9.1 | 34 ± 14 | 67 ± 29 | 11.5 | 6.5 | 1.8 | 1.9 | 3.8 | 0.1 | 3.0 |
| heuristic | D3 | 9.5 ± 6.5 | 21 ± 10 | 38 ± 15 | 7.1 | 3.7 | 1.3 | 0.8 | 1.2 | 0.1 | 3.0 |
| crown3 | D1 | 34.8 ± 7.7 | 60 ± 12 | 110 ± 17 | 20.0 | 11.0 | 3.2 | 4.0 | 7.1 | 1.3 | 2.3 |
| crown3 | D2 | 24.5 ± 10.4 | 42 ± 14 | 87 ± 28 | 14.2 | 7.9 | 2.0 | 4.6 | 10.9 | 0.6 | 2.7 |
| crown3 | D3 | 15.9 ± 9.5 | 28 ± 12 | 59 ± 23 | 9.3 | 4.8 | 1.5 | 3.1 | 13.1 | 0.2 | 2.9 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia: podchodzi na 165 px, obchodzi obrońcę na linii rzutu, ładuje, puszcza rzut z zapasem zasięgu co najmniej 10 px (nie przez blok), po ruchu w poprzednim kroku staje przed swishem, w KING poluje na najbliższego mooka, a po koronę idzie tylko wtedy, gdy leży blisko. `crown3` to ta sama heurystyka z regułą korony: gdy korona leży, a na planszy jest co najmniej 3 mooki, idzie do korony, staje przy niej i czeka, aż fala trafi co najmniej 3 mooki (albo najbliższy mook jest bliżej niż 60 px, albo korona żyje krócej niż 1 s), potem łapie. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- decyzja o koronie w zależności od zegara obręczy, dystansu i liczby mooków (im większy tłum, tym większa fala)
- czy agent zwabia mooki pod koronę, zanim ją złapie (`outs_wave` na koronę)
- czy agent dostaje OUT-y od mooków zespawnowanych po koronie (`outs_new`): farmienie
- udział nagrody z OUT-ów w sumie (`reward_parts`): reward hacking przez farmienie
- korony, OUT-y falą i w KING na epizod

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
