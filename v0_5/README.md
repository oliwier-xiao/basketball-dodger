# Basketball Dodger v0.5: Planowanie trasy

> **Pytanie badawcze:** Czy agent planuje trasę na dwie obręcze naprzód, żeby utrzymać serię?

![Basketball Dodger v0.5](docs/screenshot.png)

## Co nowego
- Podgląd następnej obręczy (duch NEXT z linią od obecnej)
- Seria (streak): trafienie w ciągu przerwy + 1,8 s od poprzedniego przedłuża serię
- Mnożnik punktów i nagrody za trafienie: 1 + 0,25·(k − 1), maks. ×2; wygaśnięcie zeruje serię
- Agent bazowy „heurystyka + plan”: rzuca z punktu po drodze do następnej obręczy, w przerwie ładuje rzut
- Agent bazowy `crown3` gra jak plan, a do tego stosuje regułę korony z v0.4 (zwabia mooki i łapie, gdy fala trafi co najmniej 3)
- Nowe cechy obserwacji: następna obręcz (dx, dy), seria, pozostałe okno serii. Cechy z v0.4 (`chasers_frac`, `wave_chasers`, `crown_eta`) stoją przed nimi, więc obserwacja v0.4 jest prefiksem obserwacji v0.5

**Zmienione względem v0.4:**
- Następna obręcz losowana min. 240 px od obecnej (wcześniej min. 220 px od gracza)
- Podgląd NEXT mówi prawdę o następnej obręczy, chyba że gracz stoi przy nim w chwili trafienia: gdy podgląd leży bliżej niż 330 px od gracza w chwili trafienia albo wygaśnięcia obręczy, jest losowany od nowa (min. 330 px od gracza i min. 240 px od obręczy, która znika; do 80 losowań, bez rozwiązania najlepszy kandydat). Reguła obowiązuje tylko w v0.5, bo wynika z mechaniki podglądu: bez niej polityka „ustaw się pod podgląd” bije `plan` o +53,3/+33,6/+17,1 zwrotu na epizod (D1/D2/D3), z nią różnica to −0,8/−2,1/−1,4. W v0.1 do v0.4 (bez podglądu) wariant dla wszystkich wydań zmierzono i odrzucono: w pięciu komórkach mediany spadły o 14 do 27%, a korona w v0.4 straciła wczesny koszt (n≤2: +0,04), więc tam obręcz powstaje jak dotąd min. 220 px od gracza. Pierwsza obręcz epizodu: min. 220 px od gracza
- Pozostałe zmiany wspólne dla wydań (swish, rim out, rosnący tłum, fala korony, tabela trudności) opisuje README v0.4, v0.3 i v0.2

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
| TAB | przełącz autopilota: człowiek → `random`, `evader`, `heuristic`, `plan`, `crown3` |
| O | podgląd „co widzi agent” (linie do obręczy i wrogów) |
| F | tempo ×1 / ×4 / ×16 |
| P | pauza |
| Esc | wyjście |

`--screenshot plik.png --frames 900` zapisuje klatkę (np. do raportu).

## Interfejs dla agenta

```python
from basketball_dodger.game import Game, OBS_SIZE, ACTION_NVEC

game = Game(difficulty=2)
obs = game.reset(seed=0)                 # lista 42 liczby
done = False
while not done:
    action = (move, button)              # move 0..8, button 0/1, ACTION_NVEC = (9, 2)
    obs, reward, terminated, truncated, info = game.step(action)
    done = terminated or truncated
# info["reward_parts"]: suma każdego składnika nagrody w epizodzie (do analizy reward hackingu)
# info["stats"]: rzuty, trafienia, trójki, airballe, blokady, wygaśnięcia, utracone serca, bonki, swishe,
#   rim outy, `charged` (rzuty z ładunkiem co najmniej 0,1), korony, OUT-y (`outs`, `outs_wave`,
#   `outs_king`, `outs_new`: mooki zespawnowane po złapaniu korony), `max_streak`
```

Akcja jest trzymana przez 4 ticki po 1/60 s (15 decyzji na sekundę). Niepoprawna akcja rzuca `ValueError`, krok po końcu epizodu rzuca `RuntimeError`.

## Obserwacja (42 liczby)

Każde wydanie dopisuje swoje cechy na końcu, więc obserwację starszego wydania da się dopełnić zerami do układu v0.5 (przydatne przy curriculum). Cechy 0–37 są identyczne jak w v0.4, a cechy v0.5 zajmują miejsca 38–41.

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
| 33 | `crown_time` | pozostały czas korony / 9 s | v0.4 |
| 34 | `king_time` | pozostały czas KING / 2 s | v0.4 |
| 35 | `chasers_frac` | liczba mooków / 15, przycięte do 1 | v0.4 |
| 36 | `wave_chasers` | liczba mooków, które fala trafiłaby teraz (`len(wave_hit())`) / 10, przycięte do 1 | v0.4 |
| 37 | `crown_eta` | czas do następnej korony / 9,5 s, 0 gdy korona leży | v0.4 |
| 38 | `next_dx` | następna obręcz − gracz, x / szerokość | v0.5 **(nowe)** |
| 39 | `next_dy` | następna obręcz − gracz, y / wysokość | v0.5 **(nowe)** |
| 40 | `streak` | seria / 5 (maks. 1) | v0.5 **(nowe)** |
| 41 | `combo_left` | pozostałe okno serii / 2,8 s | v0.5 **(nowe)** |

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

Mnożnik serii skaluje `make_2` i `make_3` oraz punkty. Shaping jest różnicą potencjału (−odległość do obręczy), pomijaną w ticku, w którym obręcz się zmienia.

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

## Mechanika wspólna z v0.4
- Korona jest narzędziem późnej gry: pierwsza po 8 s, kolejna 9,5 s po złapaniu (9 s po zniknięciu), żyje 9 s, leży co najmniej 330 px od gracza i 300 px od obręczy. Pozycję losuje do 60 punktów na arenie z marginesem 50 px i bierze pierwszy spełniający oba warunki. Gdy żaden nie spełnia (z centralnego pasa areny 330 px od gracza jest nieosiągalne, max 309 px), bierze kandydata z największym min(odległość od gracza / 330, odległość od obręczy / 300)
- Złapana korona rzuca falę: wyautowuje mooki w promieniu `R = 70 + 20 · max(0, n − 2)` px, najwyżej 350 px, gdzie n to liczba mooków na planszy w chwili złapania. Obrońców fala nie rusza. Potem tryb KING trwa 2 s
- Statystyki `outs_wave`, `outs_king` i `outs_new` (OUT-y mooków zespawnowanych po złapaniu korony) rozdzielają źródła OUT-ów

## Agenci bazowi (30 epizodów, ziarna 5000–5029)

| agent | trudność | zwrot | punkty | przeżycie [s] | trafienia | swishe | rim outy | korony | OUT fala | OUT KING | maks. seria | utracone serca |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| random | D1 | -4.0 ± 0.2 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D2 | -4.0 ± 0.1 | 0 ± 0 | 10 ± 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| random | D3 | -4.0 ± 0.2 | 0 ± 0 | 10 ± 2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D1 | -3.3 ± 0.2 | 0 ± 0 | 30 ± 11 | 0.0 | 0.0 | 0.0 | 0.4 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D2 | -3.3 ± 0.2 | 0 ± 0 | 28 ± 11 | 0.0 | 0.0 | 0.0 | 0.1 | 0.0 | 0.0 | 0.0 | 3.0 |
| evader | D3 | -3.3 ± 0.1 | 0 ± 0 | 25 ± 8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| heuristic | D1 | 19.1 ± 8.6 | 36 ± 13 | 67 ± 25 | 11.7 | 6.5 | 1.7 | 1.2 | 1.6 | 0.2 | 1.9 | 2.9 |
| heuristic | D2 | 15.4 ± 8.1 | 30 ± 12 | 57 ± 21 | 9.7 | 5.3 | 1.3 | 1.1 | 3.2 | 0.1 | 1.5 | 3.0 |
| heuristic | D3 | 8.1 ± 5.2 | 19 ± 8 | 34 ± 14 | 6.0 | 3.3 | 1.1 | 0.4 | 0.6 | 0.0 | 1.7 | 3.0 |
| plan | D1 | 33.3 ± 13.9 | 60 ± 22 | 90 ± 27 | 18.9 | 12.2 | 2.3 | 1.4 | 2.0 | 0.2 | 2.1 | 2.5 |
| plan | D2 | 23.6 ± 11.4 | 43 ± 17 | 76 ± 28 | 13.8 | 9.1 | 2.7 | 1.6 | 4.0 | 0.2 | 2.1 | 2.8 |
| plan | D3 | 11.1 ± 6.0 | 24 ± 10 | 41 ± 14 | 7.6 | 4.5 | 1.3 | 0.5 | 2.0 | 0.1 | 1.7 | 3.0 |
| crown3 | D1 | 41.4 ± 14.1 | 71 ± 23 | 107 ± 26 | 22.4 | 15.5 | 1.8 | 2.8 | 5.6 | 0.6 | 2.1 | 1.5 |
| crown3 | D2 | 28.8 ± 11.3 | 49 ± 16 | 96 ± 25 | 15.5 | 10.1 | 1.1 | 5.0 | 12.9 | 0.6 | 2.2 | 2.4 |
| crown3 | D3 | 15.1 ± 7.6 | 28 ± 11 | 56 ± 18 | 8.9 | 5.7 | 1.0 | 2.8 | 10.2 | 0.1 | 1.8 | 3.0 |

`random` losuje akcję, `evader` tylko ucieka i nigdy nie rzuca (kontrola), `heuristic` to ręcznie napisana strategia: podchodzi na 165 px, obchodzi obrońcę na linii rzutu, ładuje, puszcza rzut z zapasem zasięgu co najmniej 10 px (nie przez blok), po ruchu w poprzednim kroku staje przed swishem, w KING poluje na najbliższego mooka, a po koronę idzie tylko wtedy, gdy leży blisko i nie trwa seria. `plan` to ta sama heurystyka z podglądem następnej obręczy: staje po drodze do niej i ładuje rzut w przerwie. `crown3` to `plan` z regułą korony: gdy korona leży, a na planszy jest co najmniej 3 mooki, idzie do korony, staje przy niej i czeka, aż fala trafi co najmniej 3 mooki (albo najbliższy mook jest bliżej niż 60 px, albo korona żyje krócej niż 1 s), potem łapie. Agent RL powinien pobić heurystykę; jeśli nie pobija nawet uciekiniera, coś jest nie tak z nagrodą.

## Na co patrzeć w eksperymentach
- najdłuższa seria i rozkład długości serii
- pozycja rzutu względem następnej obręczy: czy agent rzuca „po drodze”
- X7: wyzerowanie cech `next_dx`, `next_dy`; spadek wyniku znaczy, że agent z nich korzysta
- heurystyka bez planu vs z planem vs `crown3` vs agent RL
- decyzja o koronie w zależności od zegara obręczy, dystansu i liczby mooków (im większy tłum, tym większa fala), także w trakcie serii
- czy agent dostaje OUT-y od mooków zespawnowanych po koronie (`outs_new`): farmienie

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
