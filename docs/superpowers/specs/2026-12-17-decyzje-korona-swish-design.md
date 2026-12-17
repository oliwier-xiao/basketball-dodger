# Basketball Dodger: decyzje zależne od stanu (presja, swish, korona)

Data: 2026-12-17. Status: **projekt finalny do akceptacji** (wersja 2, zastępuje wersję 1 z tego samego dnia).
Dotyczy wydań v0.1–v0.5 w repozytorium `github.com/oliwier-xiao/basketball-dodger` (pakiet `basketball_dodger`).
Stara kopia gry (poza repozytorium, pakiet `hoopdodger`) ma kod gry identyczny poza nazwą pakietu.
Historia, liczby ze wszystkich rund i ścieżki do plików: `docs/superpowers/ewolucja-srodowiska-2026-12-17.md`. Ścieżki do archiwum (`spike-2026-12-17/`, `ppo-tests-2026-12-17/`) są względne do `docs/superpowers/`.

## 1. Po co

Projekt z uczenia ze wzmocnieniem. Pytanie badawcze repozytorium: *ile strojenia potrzebuje agent uczący się, gdy do gry dochodzą kolejne mechaniki?* Żeby to pytanie miało sens, każda dodana mechanika musi stawiać przed agentem **prawdziwą decyzję**: obie opcje mają zysk i koszt, a lepsza zależy od stanu gry. Nie może być opcji, która wygrywa zawsze.

Trzy zasady autora, które obowiązują w całym projekcie:

1. **Decyzja zależna od stanu** w każdym wydaniu od v0.2 (v0.1 to rozgrzewka, zbadane: tam jedna opcja dominuje).
2. **Wydania są ściśle addytywne.** Każde wydanie tylko dokłada mechanikę; nic nie jest zmieniane ani usuwane między wydaniami. Parametry wspólne (presja, poziomy trudności, nagroda) są identyczne we wszystkich wydaniach.
3. **Poziom trudności = punkt startowy + tempo narastania.** D3 nie jest w żadnym parametrze łagodniejsze od D2, D2 od D1.

**Teza do udokumentowania (cel projektowy korony):** korona to narzędzie późnej gry. Na początku, przy 1–3 mookach, nic nie zmienia albo kosztuje (objazd zabiera obręcz i serię). Gdy presja rośnie i agent nie może dobiec do kosza, korona czyści drogę i znacząco pomaga.

## 2. Stan przed zmianami (stara gra)

Ustalone review kodu, playtestem, forkami kontrfaktycznymi i treningiem PPO (szczegóły w dokumencie ewolucji):

- `per_tick = −0,001` daje −7,2 na epizod, więcej niż 3 serca (−3); evader (−6,8) gorszy od random (−4,9), kontrola „bij evadera” nic nie sprawdzała.
- Bug spawnu: przy suficie timer schodził poniżej zera, po czyszczeniu mook wracał w następnym ticku.
- Kosz był strategią dominującą (punkty + bonk wszystkich mooków w 110 px); bez bonka zwrot heurystyki na D3 spadał o 80%.
- Sufit mooków 2/3/5: stan „za dużo przeciwników” nie występował (średnio 1,5–2,3 mooka).
- Korona nic nie zmieniała: wyłączenie jej nie zmieniało zwrotu; w forkach nie opłacała się w żadnym stanie.
- PPO (repo, v0.5 D2, 3 ziarna × 2 mln kroków) grało „kamikaze”: seria 8,5, życie 22 s, 0 koron w 90 epizodach.

## 3. Cele, nie-cele, anty-cele

**Cele**
- v0.2–v0.5: forki kontrfaktyczne głównej decyzji wydania przechodzą przez zero (opłacalny wybór zmienia się ze stanem).
- Korona (v0.4, v0.5): na D2 zysk z korony ujemny lub ~0 przy n ≤ 2 mookach i rosnący do n ≥ 8.
- Swish (v0.2+): opłaca się przy luzie, nie opłaca, gdy w 110 px są ≥ 3 mooki.
- Nagroda nie premiuje szybkiej śmierci: heurystyka ≫ evader > random w każdym wydaniu i na każdym poziomie.
- Przeżycie najlepszej heurystyki (mediana): D1 ok. 70–100 s, D2 ok. 50–70 s, D3 ok. 35–50 s; agent z koroną może żyć dłużej (to jest cel korony).

**Nie-cele**
- Zmiana pytania badawczego repozytorium.
- Pisanie agenta RL do raportu (część autora); wnioski o PPO z tego projektu to rozpoznanie, nie wynik końcowy.
- Dylemat w v0.1 (zbadane dwie decyzje, w obu jedna opcja dominuje; v0.1 to rozgrzewka).

**Anty-cele**
- Nowa strategia dominująca albo degenerat (farmienie, hodowanie mooków, „tylko korony”).
- Losowe wartości nagrody (szum bez zależności od stanu; odrzucone).
- Zmiana lub usunięcie mechaniki między wydaniami; różne parametry wspólne w różnych wydaniach.
- Zerwanie curriculum: obserwacja starszego wydania musi być początkiem obserwacji nowszego.

## 4. Ograniczenia

- Każde wydanie to osobna, kompletna kopia (`v0_X/basketball_dodger/`); zmianę wspólną trzeba nanieść w każdym.
- `game.py` zostaje czystym Pythonem bez zależności; pygame tylko w `render.py`. Liczby tylko w `config.py`.
- Nagroda rozbita na składniki w `info["reward_parts"]`; każdy nowy efekt ma własny składnik.
- Wrapper `rl/env.py` bierze rozmiar i nazwy cech z `OBS_SIZE`/`OBS_NAMES` (sprawdzone: nic w `rl/` nie indeksuje cech po numerze).

## 5. Rozważone podejścia i jak doszliśmy do finału

| podejście | wynik |
|---|---|
| A. Same parametry (bonk najbliższego, fix spawnu, korona częściej) | odrzucone: korona dalej tylko chroni przed ranami |
| **B. Korona z falą + narastająca presja** | **wybrane**, potem rozwinięte (niżej) |
| C. Korona jako ładunek odpalany przez agenta | odrzucone: zmienia pytanie v0.4 |

Kroki rozwoju B (każdy zweryfikowany forkami lub treningiem):
1. Korona-wymiatacz 300 px z pauzą spawnu → korona wygrywa przy każdym n (brak dylematu). Pauza odrzucona.
2. Pomysł autora: **zwabienie** mooków i fala w małym promieniu przy złapaniu → wartość korony zależy od tego, ilu zwabisz.
3. Swish (czysty, ryzykowny rzut) i bonk tylko najbliższego mooka przy swishu; wariant C (tylko za trójkę + obicie obręczy) jako jedyny z przejściem przez zero.
4. PPO grało kamikaze także na nowej grze; zmiany kosztu śmierci (γ, serce −2, kara −3) nie pomogły.
5. Pomysł autora: **presja bez stałego sufitu** (rośnie z czasem), żeby nadszedł moment, gdy nie da się dobiec do kosza.
6. Fala stała 70 px była za słaba na tłum → **fala rosnąca z liczbą mooków** (T20).
7. Zasada addytywności → v0.1 bez bonka, **jedna tabela trudności** dla wszystkich wydań.

Odrzucone po testach: pauza spawnu, korona dopiero przy ≥ 70% sufitu (hodowanie mooków), shaping Φ = −liczba wrogów (nagradza też bonk), bonk przy każdym koszu z dwoma przy swishu (swish przestaje być decyzją), fala T30 (za mocna, gorsza dla PPO), „fala zbija N najbliższych” (korona wygrywa przy n = 2), osobna łagodniejsza presja dla v0.3 (łamie addytywność).

## 6. Mechanika finalna

### 6.1 Od v0.1 (wspólne dla wszystkich wydań)
- `REWARDS.per_tick`: −0,001 → **0**. `REWARDS.hoop_expired`: −0,5 → **−0,1**.
- **Fix spawnu**: timer odnawia się co okres także przy suficie.
- **Narastająca presja** (parametry per poziom, §7):
  - sufit mooków `ceiling() = chasers + floor(t / grow)`, do `CEIL_MAX = 25`;
  - odstęp spawnu `spawn_interval() = spawn_every · (1 − (1 − ramp_min) · min(1, t / ramp_t))`.
- **Brak bonka** w v0.1: trafiony kosz daje tylko punkty (bonk pojawia się w v0.2 razem ze swishem).
- Statystyki: `rim_outs`, `swishes`, `charged`, `outs_wave`, `outs_king`, `outs_new` (tam, gdzie mechanika istnieje); `Chaser.born`.

### 6.2 Od v0.2: ładowanie M2, swish, bonk
- **Ładowanie** spowalnia do `CHARGE_SLOW = 0,75` (było 0,45).
- **Swish**: rzut ładowany (ładunek ≥ `SWISH_MIN_CHARGE = 0,1`), z odległości `d > 80 px` (tylko trójka), a `reach − d ∈ [0, W]`, gdzie `W = W_SWISH = 25 px`, gdy gracz stał w poprzednim kroku agenta, i `W = W_SWISH_MOVE = 15 px`, gdy się ruszał (`prev_move ≠ 0`).
- Swish daje `REWARDS.swish = +0,3` i **bonk najbliższego** mooka w `BONK_RADIUS = 110` (`bonk` +0,2); zdarzenie `("swish", x, y, None)`, napis **SWISH!**. Kosz bez swisha nie robi bonka.
- **Rim out**: rzut ładowany z `reach − d > RIM_MAX = 60 px` obija obręcz: pudło, `REWARDS.rim_out = −0,05`, zdarzenie `("rim", x, y, None)`, napis **RIM**.

### 6.3 Od v0.3: obrońcy kosza
Bez zmian względem obecnego kodu.

### 6.4 Od v0.4: korona
- Spawn: pierwsza po `CROWN_FIRST = 8 s`, kolejna `CROWN_EVERY = 9,5 s` po złapaniu, `CROWN_RETRY = 9 s` po zniknięciu, żyje `CROWN_LIFE = 9 s`; pozycja ≥ `CROWN_MIN_DIST = 330 px` od gracza i ≥ `CROWN_HOOP_DIST = 300 px` od obręczy (do 60 prób; fallback: punkt maksymalizujący mniejszy z dwóch dystansów).
- **Złapanie: fala T20.** Promień `R = R_WAVE + WAVE_PER · max(0, n − WAVE_N0)` z `R_WAVE = 70`, `WAVE_PER = 20`, `WAVE_N0 = 2`, do `WAVE_CAP = 350 px`; `n` = liczba mooków na planszy w chwili złapania. Fala wyautowuje wszystkie mooki w promieniu (nie obrońców). Zdarzenie `("wave", x, y, R)`, pierścień w rendererze.
- Potem `KING_TIME = 2,0 s`: mooki uciekają (`FLEE_SPEED` 70 / 110), dotknięty = OUT, gracz bez ran, ×1,15 szybciej.
- Nagroda: `REWARDS.crown = 0` (za sam pickup nic); `REWARDS.out = +0,2` za każdego mooka zbitego falą i w KING. Bez pauzy spawnu, bez zabezpieczenia przed farmieniem (zmierzone: ok. 0–2% OUT-ów na mookach zespawnowanych po złapaniu).

### 6.5 Od v0.5: podgląd następnej obręczy i seria
Bez zmian względem obecnego kodu.

## 7. Poziomy trudności (wspólne dla v0.1–v0.5)

| parametr | D1 | D2 | D3 |
|---|---|---|---|
| sufit mooków na starcie (`chasers`) | 4 | 6 | 7 |
| `spawn_every` na starcie [s] | 8,0 | 5,5 | 4,5 |
| `fast_share` | 0 | 0 | 0,10 |
| sufit +1 co (`grow`) [s] | 15 | 15 | 8 |
| `ramp_min` | 0,6 | 0,5 | 0,3 |
| `ramp_t` [s] | 90 | 90 | 60 |
| `hoop_time`, obrońcy | bez zmian (7/6/5 s; 1/1/2) | | |

Wymaga przeniesienia `grow`, `ramp_min`, `ramp_t` z globalnych stałych do `DIFFICULTIES`.

## 8. Obserwacja

- v0.1–v0.3: bez zmian (19 / 20 / 30 cech).
- v0.4: 35 → **38**, dopisane na końcu:
  - `chasers_frac` = liczba mooków / 15, przycięte do 1,
  - `wave_chasers` = liczba mooków, które trafiłaby fala teraz (`len(wave_hit())`) / 10, przycięte do 1,
  - `crown_eta` = czas do następnej korony / `CROWN_EVERY`, 0 gdy korona leży.
- v0.5: 39 → **42**, kolejność zachowująca curriculum: 0–34 jak v0.4, **35–37 te same trzy cechy co w v0.4**, **38–41** cechy v0.5 (`next_dx`, `next_dy`, `streak`, `combo_left`). (W eksperymentach cechy korony były na końcu v0.5; przy treningu od zera nie ma to znaczenia, ale łamie zasadę prefiksu.)
- Wszystkie wartości w Box(−1, 1) (sprawdzone na epizodach agentów bazowych).

## 9. Agenci bazowi

- `heuristic`, `plan`: w M2 **stają w miejscu w ostatnim kroku przed puszczeniem swisha**, gdy w poprzednim kroku się ruszali i nie jest „pilnie”; bez tego ich wyniki w M2 są artefaktem.
- `crown3` (v0.4, v0.5): ta sama logika co `heuristic`/`plan` + reguła korony: gdy korona leży i mooków ≥ 3, idź, zwab (łap, gdy `len(wave_hit()) ≥ 3`, najbliższy mook < 60 px albo korona < 1 s życia), złap.
- Opcjonalnie `bait` (z celowaniem w okno swisha i szumem celowania).
- `evaluate.py` wydania: nowe kolumny (swishe, rim outy, OUT-y fala/KING), tabele baseline przeliczone na nowych poziomach.

## 10. Narzędzia pomiaru i opcje RL (poza grą)

- `analysis/forks.py` (od v0.2): forki kontrfaktyczne swisha (tap vs swish wg mooków w 110 px) i korony (zwab − ignoruj wg n, z rozbiciem na serię w v0.5). Protokół i kod: `ppo-tests-2026-12-17/crowd/` i `spike-2026-12-17/`.
- `analysis/degen.py`: „tylko korony”, „tylko kosze”, „zawsze łap od razu”.
- Wrapper `rl/env.py`: opcja startu z tłumu (`crowd_p` w treningu, `options={"crowd_t0": t}` w ewaluacji): gra przewijana botem `plan` bez korony do t0, serca uzupełniane, nagroda z przewijania nie wchodzi do zwrotu. Kod: `ppo-tests-2026-12-17/round5/code/env.py`. To narzędzie eksperymentu RL, nie mechanika gry.
- `rl/bc.py`: start PPO z demonstracji `crown3` (behavior cloning polityki + głowa wartości na zwrotach MC). Kod: `ppo-tests-2026-12-17/round3/bc.py`.

## 11. Kryteria akceptacji po wdrożeniu

Na **niezależnych ziarnach** (np. 7000+, nie 5000+, na których stroiliśmy):
- mediany przeżycia z §12 w granicach ±10%;
- heurystyka ≫ evader > random w każdym wydaniu i na każdym poziomie;
- forki na D2: korona v0.4/v0.5 ujemna lub ~0 przy n ≤ 2 i wyraźnie wyższa przy n ≥ 8 niż przy n = 3–4; swish v0.2–v0.5 przechodzi przez zero między 2 a 3+ mookami w 110 px (te same znaki, |d| > 2 sem po obu stronach progu);
- żaden degenerat nie bije `crown3`;
- testy przechodzą (§13), `rl/tests` przechodzą po aktualizacji oczekiwanych rozmiarów obserwacji (38 i 42).

## 12. Oczekiwane wartości (z eksperymentów, ziarna 5000+)

Mediana przeżycia najlepszej heurystyki [s] (w nawiasie `crown3`):

| wydanie | D1 | D2 | D3 |
|---|---|---|---|
| v0.1 (bez bonka) | 71 | 62 | 44 |
| v0.2 | 98 | 71 | 48 |
| v0.3 | 71 | 54 | 35 |
| v0.4 | 75 (107) | 57 (82) | 37 (48) |
| v0.5 | 103 (120, limit) | 63 (83) | 38 (53) |

Forki korony na D2 (zwab − ignoruj, wg n = 1, 2, 3, 4, 5, 6, 7, 8–9, 10+):
- v0.5: −2,8 / −0,4 / +1,7 / +0,5 / +1,6 / +2,3 / +3,2 / +4,0 / +5,2;
- v0.4: −0,4 / −0,3 / +1,3 / +0,5 / +1,2 / +1,7 / +1,6 / +2,9 / +3,8.

Forki swisha na D2 (swish − tap wg mooków w 110 px = 0 / 1 / 2 / 3+): v0.2 +0,27/+0,26/+0,01/−0,29; v0.3 +0,46/+0,18/+0,02/−0,10; v0.4 +0,41/+0,36/+0,20/−0,20; v0.5 +0,27/+0,29/+0,16/−0,13.

## 13. Zostawione budującemu

- Fallback pozycji korony (propozycja w §6.4).
- Martwy kod do usunięcia: `mult = 1.0` w `_score`, `can_press = True` w `_update_orbiters`, podwójne przypisania w `baselines.py`.
- Bez przełączników eksperymentalnych w kodzie (`HD_*`, `SHOT_ROOT`, `HIT_CANCELS_SHOT`, `CROWN_BREAKS_STREAK`, `BONK_ON_MAKE`, `SWISH_BONKS`, `SWISH_3PT_ONLY`, `RIM_ON`): wybrane warianty zapisane wprost.
- Testy w `tests/test_game.py` każdego wydania: brak bonka w v0.1; swish tylko w oknie i tylko za trójkę, węższe okno w ruchu; rim out powyżej `RIM_MAX`; bonk zbija dokładnie najbliższego przy swishu; fix spawnu; sufit rośnie co `grow` s do 25; fala T20 (promień dla n = 2, 5, 20), fala nie rusza obrońców; `crown` = 0, `out` za każdego; obserwacja v0.4 jest prefiksem v0.5; per_tick = 0; monotoniczność tabeli trudności.
- README każdego wydania i główne: nowe tabele (trudność, nagroda, obserwacja, baseline), wiersz „spacja: bez zmian” poprawiony. CHANGELOG: wpis o rewizji środowiska.
- **Wszystkie wyniki w `results/` (baseline, PPO, tuning) tracą ważność** i trzeba je policzyć od nowa.

## 14. Ryzyka

- Tabela trudności dopasowana na ziarnach 5000+; stąd weryfikacja na niezależnych ziarnach w kryteriach.
- Forki mierzą wartość decyzji przy kontynuacji heurystyką, nie agentem RL.
- PPO od zera nie bierze korony (czyści swishem i ginie przed tłumem); koronę w tłumie zaczyna brać dopiero przy treningu ze startem z tłumu (dokument ewolucji, runda 5). To jest wynik do raportu, nie wada gry.
- 2 ziarna treningu na wariant w eksperymentach PPO; różnice < 2 SE traktować jako niepewne.
- W v0.4 korona przy n = 1–2 jest tylko słabo ujemna (−0,3…−0,4), bo nie ma serii.
