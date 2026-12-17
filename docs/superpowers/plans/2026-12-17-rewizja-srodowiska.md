# Rewizja środowiska Basketball Dodger: plan wdrożenia

> **Dla agentów wykonujących:** WYMAGANY SKILL: superpowers:subagent-driven-development (zalecany) albo superpowers:executing-plans. Kroki mają pola wyboru (`- [ ]`).

**Cel:** przenieść zaakceptowaną mechanikę (presja bez stałego sufitu, ładowanie M2, swish, rim out, bonk najbliższego przy swishu, fala korony T20, wspólna tabela trudności) do pięciu wydań w repo, dołożyć narzędzia pomiaru i RL, zweryfikować na niezależnych ziarnach i opisać wszystko w raporcie (rozdziały 1–4, rozdział 5 wstępnie).

**Architektura:** każde wydanie `v0_X/basketball_dodger/` to osobna kopia gry. Wzorcem jest kod spike'a zarchiwizowany w `docs/superpowers/ppo-tests-2026-12-17/crowd/porting/code/v0_X/`. Ten kod, z nałożonymi nadpisaniami z Task 2, to dokładnie ta gra, na której liczyliśmy wszystkie wyniki. Nowy kod ma dawać **identyczne epizody** jak wzorzec, ale bez przełączników eksperymentalnych: wybrane warianty mają być zapisane wprost. Sprawdza to skrypt `analysis/reference.py`.

**Technologie:** Python 3.14, czysty Python w `game.py`, pygame-ce w `render.py`, gymnasium 1.4, stable-baselines3 2.9, matplotlib, LaTeX (latexmk).

**Spec:** `docs/superpowers/specs/2026-12-17-decyzje-korona-swish-design.md` (zaakceptowany 2026-12-17). Historia i liczby: `docs/superpowers/ewolucja-srodowiska-2026-12-17.md`.

## Ograniczenia globalne

- Gałąź `rewizja-srodowiska`. Commity atomowe, po polsku, w trybie rozkazującym, jak w historii repo (np. „Dodaj …”, „Przenieś …”). Bez stopek z atrybucją. Bez push.
- Środowisko: `.venv/bin/python` w katalogu repo. Testy wydania uruchamia się z katalogu wydania: `cd v0_X && ../.venv/bin/python -m pytest -q tests`. Testy wrappera: `.venv/bin/python -m pytest -q rl/tests`.
- `game.py` bez zależności. Każda liczba balansu i nagrody tylko w `config.py`.
- Wydania są addytywne. Część wspólna (§6.1 specu) ma identyczny kod i wartości we wszystkich wydaniach. Wydanie N+1 = wydanie N + jego mechanika.
- Bez przełączników eksperymentalnych w kodzie: `HD_*`, `SHOT_ROOT`, `HIT_CANCELS_SHOT`, `CROWN_BREAKS_STREAK`, `BONK_ON_MAKE`, `SWISH_BONKS`, `SWISH_3PT_ONLY`, `RIM_ON`, `WAVE_NEAR*`, `W_SWISH_MOVE = None`, `CEIL_GROW_EVERY = None`, `CHASER_NORM` (zastępuje go stała w obserwacji).
- Komentarze i docstringi po polsku, w stylu obecnego repo: konkretne liczby, bez „nie X, ale Y”, bez pogrubień, bez myślników jako łącznika.
- Ziarna: 5000+ raport (na nich stroiliśmy), 9000+ walidacja PPO, **7000+ akceptacja rewizji**.
- Prompty z sesji projektowania środowiska nie trafiają do `Raport/transkrypty/` ani do tabeli „Wsparcie AI” (decyzja autora). Tabeli „Wsparcie AI” i transkryptów nie zmieniamy.

### Wartości docelowe (z nadpisań wzorca, zgodne ze specem §6–§7)

| stała | v0.1 | v0.2–v0.3 | v0.4–v0.5 |
|---|---|---|---|
| `REWARDS.per_tick` / `hoop_expired` | 0 / −0,1 | 0 / −0,1 | 0 / −0,1 |
| bonk | brak (`BONK_RADIUS` usunięty z v0.1) | najbliższy mook w 110 px, tylko przy swishu | jak v0.2 |
| `CHARGE_SLOW`, `W_SWISH`, `W_SWISH_MOVE` | – | 0,75; 25; 15 | jak v0.2 |
| `SWISH_MIN_CHARGE`, `RIM_MAX`, `REWARDS.swish`, `REWARDS.rim_out` | – | 0,1; 60; +0,3; −0,05 | jak v0.2 |
| korona | – | – | `CROWN_FIRST` 8, `CROWN_EVERY` 9,5, `CROWN_RETRY` 9, `CROWN_LIFE` 9, `CROWN_MIN_DIST` 330, `CROWN_HOOP_DIST` 300, `KING_TIME` 2,0 |
| fala | – | – | `R_WAVE` 70, `WAVE_PER` 20, `WAVE_N0` 2, `WAVE_CAP` 350; `REWARDS.crown` 0, `REWARDS.out` +0,2 |
| `CEIL_MAX`, normalizacja `chasers_frac` | 25 | 25 | 25; 15 |

`DIFFICULTIES` (wszystkie wydania; `hoop_time` i `orbiters` bez zmian):

| | chasers | spawn_every | fast_share | grow | ramp_min | ramp_t |
|---|---|---|---|---|---|---|
| 1 | 4 | 8,0 | 0,0 | 15 | 0,6 | 90 |
| 2 | 6 | 5,5 | 0,0 | 15 | 0,5 | 90 |
| 3 | 7 | 4,5 | 0,10 | 8 | 0,3 | 60 |

Fallback pozycji korony: jak we wzorcu (60 losowań, a gdy żadne nie spełnia warunku odległości od obręczy, ostatnie losowanie). Decyzja budującego: zostawiamy zachowanie, na którym policzono wyniki. Propozycja ze specu §6.4 nie jest wdrażana, wpis w CHANGELOG.

## Na co uważać w przeglądzie

1. Agent bazowy wpada w różne gałęzie zależnie od `prev_move`. `prev_move` ma się aktualizować raz na krok agenta (w `step`, przed tickami), a nie w każdym ticku. Test: swish z ruchem w poprzednim kroku i bez ruchu, przy tym samym `reach − d` = 20 px.
2. Sufit mooków przy `t` dokładnie równym wielokrotności `grow` (granica `floor`) i przy `CEIL_MAX`. Test: `ceiling()` dla t = 0, 14,99, 15,0 i 10 000 s.
3. Fala korony przy n = 0 (pusta plansza) i przy obrońcach w promieniu. Test: złapanie korony bez mooków nie rzuca wyjątku, `outs_wave == 0`, obrońcy zostają.
4. Bonk przy swishu, gdy najbliższy mook jest dalej niż 110 px. Test: nikt nie znika, a `bonk` w `reward_parts` wynosi 0.
5. Start z tłumu w wrapperze przy `crowd_t0` większym niż długość epizodu bota (bot zginie wcześniej). Test: `reset(options={"crowd_t0": 200})` zwraca grę w stanie nieterminalnym z 3 sercami albo zgłasza czytelny `ValueError`.

---

### Task 1: Archiwum, spec i dokument ewolucji w repo

**Pliki:**
- Utwórz: `docs/superpowers/` (kopia `hoop-dodger-python/hoop-dodger/docs/superpowers/`: `specs/`, `ewolucja-srodowiska-2026-12-17.md`, `spike-2026-12-17/`, `ppo-tests-2026-12-17/`, bez plików `.zip`, `__pycache__`, `.pt`)
- Utwórz: `docs/superpowers/ppo-tests-2026-12-17/crowd/porting/code/README.md`
- Zmień: `.gitignore` (przy `docs/` nic nie ignorować poza `__pycache__`)

- [ ] **Krok 1:** skopiuj katalog (`rsync -a --exclude '*.zip' --exclude __pycache__ --exclude '*.pt'`) i sprawdź, że `du -sh docs/superpowers` ≤ 20 MB.
- [ ] **Krok 2:** w `code/README.md` opisz, że `v0_X/` to wzorzec, a gra z wyników to wzorzec z nadpisaniami: `M2 = {CHARGE_SLOW: 0.75, W_SWISH_MOVE: 15}` od v0.2, `T20 = {KING_TIME: 2, R_WAVE: 70, WAVE_PER: 20, WAVE_N0: 2, WAVE_CAP: 350}` od v0.4, poziomy `C3` (tabela wyżej, `grow` → `CEIL_GROW_EVERY`, `ramp_min` → `SPAWN_RAMP_MIN`, `ramp_t` → `SPAWN_RAMP_T`, reszta do `DIFFICULTIES[d]`). Źródło: `crowd/difficulty/diff_lib.py` i `cand.py`.
- [ ] **Krok 3:** w specu i dokumencie ewolucji popraw ścieżki: lokalny `hoop-dodger/` nazwij „starą kopią gry (poza repo)”, ścieżki do archiwum podaj względem `docs/superpowers/`.
- [ ] **Krok 4:** commity: „Dodaj spec rewizji środowiska i dokument ewolucji”, „Dodaj archiwum spike'a i rund PPO z 17 grudnia”, „Dodaj plan wdrożenia rewizji środowiska”.

### Task 2: Sprawdzian zgodności ze wzorcem (`analysis/reference.py`)

**Pliki:**
- Utwórz: `analysis/__init__.py`, `analysis/reference.py`, `analysis/tests/test_reference.py`

**Interfejsy:**
- Używa: `rl.env.load_release(release)` (moduł `game` wydania z repo), `sys.modules[f"basketball_dodger_{release}.config"]` i `...baselines`.
- Dostarcza:
  - `LEVELS: dict[int, dict]` (tabela `C3`);
  - `load_reference(release) -> types.SimpleNamespace(game, config, baselines)`, pakiet `basketball_dodger_ref_v0_X` z `docs/.../crowd/porting/code/v0_X`;
  - `configure_reference(ref, release, difficulty) -> None` przywraca domyślne wartości i nakłada nadpisania;
  - `episode(mod, release, difficulty, seed, agent) -> dict`, gdzie `agent` to nazwa z `AGENT_MAP`, a wynik to `ret`, `ticks`, `score`, `hearts`, `stats`, `obs_trace` (obserwacje co 30 kroków);
  - `AGENT_MAP = {"random": "random", "evader": "evader", "heuristic": "heuristic", "plan": "plan", "crown3": "heur_crown3"}` (repo → wzorzec);
  - `compare(release, difficulties, seeds, agents) -> list[str]` zwraca listę rozbieżności; pusta lista oznacza zgodność;
  - CLI: `python -m analysis.reference v0_3 --seeds 5000:5030 [--difficulties 1,2,3]` wypisuje rozbieżności i kończy kodem 1, gdy jakaś jest.

Zgodność oznacza: równe `ticks`, `score`, `hearts` i `stats` (wspólne klucze); `|ret_repo − ret_ref| < 1e-6`; obserwacje równe co do 1e-9. W v0.5 porównuj obserwację wzorca po permutacji: cechy wzorca `chasers_frac`, `wave_chasers`, `crown_eta` (na końcu) przechodzą na indeksy 35–37. Agentów `crown3` i `plan` uruchamiaj tylko tam, gdzie istnieją.

- [ ] **Krok 1:** test `test_wzorzec_sam_ze_soba`: `episode(ref, "v0_5", 2, 5000, "heuristic")` dwa razy daje identyczny wynik (determinizm), a `ret` jest liczbą skończoną.
- [ ] **Krok 2:** test `test_compare_wykrywa_rozbieznosc` (monkeypatch `REWARDS["make_2"] = 2.0` w configu wydania v0_1 z repo): `compare("v0_1", [2], [5000], ["heuristic"])` zwraca niepustą listę. Test ma działać także po Task 3, dlatego nie może zależeć od tego, że kod repo jest jeszcze stary. Na koniec sprawdź ręcznie, że na obecnym kodzie CLI zgłasza rozbieżności dla v0_1.
- [ ] **Krok 3:** implementacja. Ładowanie jak `rl/env.py:load_release`. Nadpisania jak `crowd/porting/tl.py:configure`.
- [ ] **Krok 4:** `.venv/bin/python -m pytest -q analysis/tests` → PASS.
- [ ] **Krok 5:** commit „Dodaj sprawdzian zgodności wydań z kodem spike'a”.

### Task 3: Wydania v0.1 … v0.5 (niezależne pliki, można równolegle) — jeden przebieg na wydanie (3.1 = v0_1 … 3.5 = v0_5)

Każde zadanie dotyczy jednego katalogu `v0_X/`. Wzorzec: `docs/.../crowd/porting/code/v0_X/{game,config,baselines,render}.py` z nadpisaniami. Co wnosi każde wydanie: spec §6.

**Pliki (dla `v0_X`):**
- Zmień: `v0_X/basketball_dodger/config.py`, `game.py`, `baselines.py`, `render.py`, `v0_X/evaluate.py`, `v0_X/tests/test_game.py`, `v0_X/README.md`

**Interfejsy (dostarcza):**
- `Game.ceiling() -> int`, `Game.spawn_interval() -> float`. Od v0.2 `Game.prev_move: int` (ruch z poprzedniego kroku agenta). Od v0.4 `Game.wave_r() -> float`, `Game.wave_hit() -> list[Chaser]`.
- `Chaser.born: int` (tick pojawienia się).
- Klucze `info["stats"]`: istniejące oraz `swishes`, `rim_outs`, `charged` (od v0.2), `outs_wave`, `outs_king`, `outs_new` (od v0.4). Kolejność kluczy jak we wzorcu.
- Składniki `info["reward_parts"]`: `swish`, `rim_out` (od v0.2).
- Zdarzenia: `("swish", x, y, None)`, `("rim", x, y, None)` (od v0.2), `("wave", x, y, R)` (od v0.4).
- `baselines.AGENTS`: `random`, `evader`, `heuristic`, `plan` (jak dotąd); od v0.4 także `crown3` (logika `BaitAgent(plan=True, aim=False, charge_safe=0.0, k=3, m=3, safe=60)` ze wzorca, przepisana jako klasa `CrownAgent` bez nieużywanych gałęzi `bait`/`aim`).
- `OBS_NAMES`: v0.1–v0.3 bez zmian, v0.4: 35 obecnych + `chasers_frac`, `wave_chasers`, `crown_eta` (38), v0.5: 35 z v0.4 + te 3 + `next_dx`, `next_dy`, `streak`, `combo_left` (42).
- `render.py`: napis SWISH! i RIM przy zdarzeniach, pierścień fali o promieniu z zdarzenia.

- [ ] **Krok 1: testy (failing).** Dopisz do `v0_X/tests/test_game.py` testy ze specu §13, które dotyczą tego wydania. Każdy test buduje stan ręcznie (ustawia `g.px`, `g.chasers`, `g.hoop`, `g.charge` …) i woła `tick`/`step`:
  - wszystkie wydania: `test_per_tick_zero` (`REWARDS["per_tick"] == 0`, a `hoop_expired == -0.1`); `test_spawn_przy_suficie_odnawia_timer` (przy pełnym suficie timer po upływie okresu wraca do `spawn_interval()` zamiast schodzić poniżej 0); `test_sufit_rosnie` (`ceiling()` przy t = 0; 14,99; 15,0 s na D2 daje 6, 6, 7, a przy t = 10 000 s daje 25); `test_spawn_interval_ramp` (D2: przy t = 0 jest 5,5, przy t ≥ 90 jest 2,75); `test_monotonicznosc_trudnosci` (dla każdego klucza D3 nie łagodniejsze od D2, D2 od D1: `chasers`, `fast_share` rosną albo równe, a `spawn_every`, `grow`, `ramp_min`, `ramp_t` maleją albo równe);
  - v0.1: `test_brak_bonka` (trafienie z mookiem w 50 px: mook zostaje, `stats["bonks"] == 0`);
  - v0.2+: `test_swish_tylko_za_trzy` (`reach − d` = 10 przy d = 70: brak swisha; przy d = 150: swish); `test_okno_swisha_w_ruchu` (`reach − d` = 20: swish, gdy `prev_move == 0`, brak, gdy `prev_move != 0`); `test_rim_out` (`reach − d` = 61: pudło, `rim_outs == 1`, `reward_parts["rim_out"] == -0.05`); `test_bonk_najblizszego_przy_swishu` (mooki w 40 i 80 px: znika tylko ten z 40 px); `test_bonk_poza_promieniem` (mook w 120 px: nikt nie znika, `bonk == 0`); `test_kosz_bez_swisha_nie_bonkuje`;
  - v0.4+: `test_promien_fali` (`wave_r()` dla n = 2, 5, 20 to 70, 130, 350); `test_fala_nie_rusza_obroncow`; `test_fala_przy_pustej_planszy`; `test_korona_bez_nagrody_out_za_kazdego` (`reward_parts["crown"] == 0`, a `out` to 0,2 × liczba zbitych mooków);
  - v0.5: `test_obserwacja_v04_prefiksem_v05` (`OBS_NAMES[:38]` z v0.5 równe `OBS_NAMES` z v0.4; test ładuje v0.4 po ścieżce `../v0_4`).
- [ ] **Krok 2:** `cd v0_X && ../.venv/bin/python -m pytest -q tests` → nowe testy FAIL, stare PASS.
- [ ] **Krok 3:** przepisz `config.py` na wartości docelowe (tabele wyżej). `grow`, `ramp_min` i `ramp_t` przenieś do `DIFFICULTIES`. Usuń przełączniki z listy ograniczeń. Popraw komentarze (np. `BONK_RADIUS`: „swish zbija najbliższego mooka w tym promieniu”).
- [ ] **Krok 4:** przepisz `game.py` według wzorca, z wybranymi wariantami wpisanymi wprost. Usuń martwy kod: `mult = 1.0` w `_score`, `can_press = True` w `_update_orbiters`. Wszystkie obiekty losowe muszą wyciągać liczby z `self.rng` w tej samej kolejności co wzorzec, bo inaczej epizody się rozjadą.
- [ ] **Krok 5:** przepisz `baselines.py` (stanie przed swishem w `HeuristicAgent`, `crown3` od v0.4; usuń podwójne przypisania) i `render.py`.
- [ ] **Krok 6:** `../.venv/bin/python -m pytest -q tests` → PASS.
- [ ] **Krok 7:** z katalogu repo `.venv/bin/python -m analysis.reference v0_X --seeds 5000:5030 --difficulties 1,2,3` → „0 rozbieżności”, kod 0.
- [ ] **Krok 8:** `v0_X/evaluate.py` liczy nowe kolumny (wynikają z kluczy `stats`). Przelicz tabelę agentów bazowych w README wydania (`python evaluate.py`, 30 epizodów, ziarna 5000+) i opisz w README: tabelę trudności, nagrodę, obserwację i mechanikę wydania. Popraw wiersz „spacja: bez zmian”.
- [ ] **Krok 9:** zrób zrzut ekranu wydania do `v0_X/docs/screenshot.png` przez `play.py --screenshot` (podmień obecny).
- [ ] **Krok 10:** commity atomowe, np. dla v0.2: „Wprowadź w v0.2 wspólną presję i nagrodę bez kary za czas”, „Dodaj w v0.2 ładowanie M2, swish, rim out i bonk najbliższego”, „Dodaj stanie przed swishem w agentach bazowych v0.2”, „Pokaż swish i rim out w rendererze v0.2”, „Przelicz tabele i README v0.2”.

### Task 8: Wrapper i narzędzia RL

**Pliki:**
- Zmień: `rl/env.py`, `rl/evaluate.py`, `rl/train.py`, `rl/tests/test_env.py`, `rl/tests/test_evaluate.py`, `rl/README.md`
- Utwórz: `rl/bc.py`, `rl/tests/test_crowd.py`, `rl/tests/test_bc.py`

**Interfejsy:**
- Używa: wydań z Zadań 3–7 (rozmiary obserwacji 19/20/30/38/42, klucze `stats`).
- Dostarcza:
  - `BasketballDodgerEnv(release, difficulty, crowd_p=0.0, crowd_range=(50.0, 90.0))`, gdzie `reset(options={"crowd_t0": t})` przewija grę botem `plan` (bez korony) do t, uzupełnia serca do 3, a `info["crowd_t0"]` mówi, od kiedy liczy się zwrot. Wzorzec: `docs/.../round5/code/env.py`.
  - `rl/train.py`: flagi `--crowd-p`, `--init-model` (wagi po BC), `--frame-stack`. Wzorzec: `round5/code/train.py`, bez dopisku „SPIKE”.
  - `rl/bc.py`: `python -m rl.bc --release v0_5 --difficulty 2 --agent crown3 --episodes N --out results/bc_v0_5_d2/` zapisuje model SB3 PPO z polityką i głową wartości nauczonymi na demonstracjach. Wzorzec: `round4/bc.py`.
  - `rl/evaluate.py`: kolumny CSV bajt w bajt jak w `v0_X/evaluate.py`, agent `crown3`.

- [ ] **Krok 1:** w `test_env.py` zmień oczekiwane rozmiary na `{"v0_1": 19, "v0_2": 20, "v0_3": 30, "v0_4": 38, "v0_5": 42}`. Dopisz `test_crowd.py`:
  - `test_crowd_t0_przewija` (`reset(seed=7000, options={"crowd_t0": 70})`: czas gry ≥ 70 s, serca = 3, `info["crowd_t0"] == 70`);
  - `test_crowd_t0_za_dlugi` (Na co uważać, pkt 5);
  - `test_crowd_p_zero_bez_przewijania`.
  Dopisz `test_bc.py::test_bc_smoke` (2 epizody, 1 epoka, plik modelu się ładuje przez `PPO.load`).
- [ ] **Krok 2:** testy FAIL.
- [ ] **Krok 3:** implementacja według wzorców.
- [ ] **Krok 4:** `.venv/bin/python -m pytest -q rl/tests` → PASS, razem z bajtową zgodnością `test_evaluate.py`.
- [ ] **Krok 5:** README `rl/`: start z tłumu, BC, nowe rozmiary obserwacji.
- [ ] **Krok 6:** commity: „Zaktualizuj wrapper do obserwacji 38 i 42 cech”, „Dodaj start z tłumu w wrapperze”, „Dodaj start PPO z demonstracji w rl/bc.py”, „Dodaj flagi tłumu i BC w train.py”, „Opisz start z tłumu i BC w README rl”.

### Task 9: Narzędzia pomiaru środowiska (`analysis/forks.py`, `analysis/degen.py`)

**Pliki:**
- Utwórz: `analysis/forks.py`, `analysis/degen.py`, `analysis/common.py`, `analysis/tests/test_forks.py`, `analysis/README.md`

**Interfejsy:**
- Używa: `rl.env.load_release`, `baselines.AGENTS` wydań.
- Dostarcza:
  - `crown_forks(release, difficulty, n_states, seed0, workers) -> list[dict]` (wiersz: `n`, `d_ret`, `d_streak` dla v0.5);
  - `crown_curve(rows) -> dict[str, tuple[float, float, int]]` (kubełki `1,2,3,4,5,6,7,8-9,10+` → średnia, SEM, liczność);
  - `swish_forks(release, difficulty, n_seeds, seed0, workers) -> list[dict]`, `swish_curve(rows)` (kubełki `0,1,2,3+` mooków w 110 px);
  - `degen(release, difficulty, n, seed0) -> dict[str, tuple[float, float]]` dla polityk „tylko korony”, „tylko kosze”, „zawsze łap od razu” i `crown3`;
  - CLI: `python -m analysis.forks crown v0_5 --difficulty 2 --states 400 --seed0 7000`, `python -m analysis.forks swish ...`, `python -m analysis.degen v0_5 ...`.

Protokół forków bez zmian względem spike'a (`docs/.../crowd/crowd_forks.py`, `crowd/porting/swfork.py`, `spike-2026-12-17/degen.py`): `deepcopy` stanu, dwie polityki kontynuacji, różnica zwrotów do końca epizodu, grupowanie po stanie.

- [ ] **Krok 1:** testy `test_crown_forks_smoke` (5 stanów v0.4 D2: wiersze z kluczami `n`, `d_ret`) i `test_swish_forks_smoke` (3 ziarna v0.2), `test_degen_smoke` (2 epizody).
- [ ] **Krok 2:** FAIL → implementacja → PASS (`.venv/bin/python -m pytest -q analysis/tests`).
- [ ] **Krok 3:** commity: „Dodaj forki kontrfaktyczne korony i swisha”, „Dodaj pomiar polityk zdegenerowanych”.

### Task 10: Akceptacja na ziarnach 7000+ i porządek w `results/`

**Pliki:**
- Utwórz: `analysis/acceptance.py`, `results/rewizja_2026-12-17/` (`akceptacja.md`, `eps.json`, `forks_crown_v0_4.json`, `forks_crown_v0_5.json`, `forks_swish.json`, `degen.txt`)
- Przenieś: `results/ppo_v0_5_d2_s*`, `results/tuning/`, `results/baseline_v0_5*` → `results/stara_gra/` (`git mv`). Zmień domyślne ścieżki w `rl/plots.py` i `rl/tests/test_plots.py`. `Raport/fig/krzywa_uczenia.pdf` i `porownanie_agentow.pdf` → `Raport/fig/stara_gra_*.pdf`.
- Utwórz: nowe `results/baseline_v0_5.csv`, `results/baseline_v0_5_val.csv` (nowa gra).
- Zmień: `results/README.md`

- [ ] **Krok 1:** `analysis/acceptance.py` liczy kryteria specu §11 na 7000+:
  - 100 epizodów na (wydanie, poziom, agent `heuristic` albo `plan` dla v0.5, `crown3`, `evader`, `random`);
  - mediany przeżycia porównane ze specem §12 (±10%);
  - porządek heurystyka ≫ evader > random;
  - forki korony D2 (400 stanów, v0.4 i v0.5) i swisha D2 (300 ziaren, v0.2–v0.5) z kryterium znaków i |d| > 2 SEM;
  - degeneraty kontra `crown3`.
  Wypisuje tabelę PASS/FAIL do `akceptacja.md`.
- [ ] **Krok 2:** uruchom (`--workers 4`, `OMP_NUM_THREADS=1`). **Gdy któreś kryterium nie przechodzi, nie stroić parametrów.** Zapisz wynik i zgłoś rozbieżność koordynatorowi.
- [ ] **Krok 3:** `git mv` starych wyników, nowe CSV agentów bazowych (`python -m rl.evaluate` jak w `results/README.md`), README z sekcją „Stara gra (przed rewizją 2026-12-17)”.
- [ ] **Krok 4:** `.venv/bin/python -m pytest -q rl/tests analysis/tests` → PASS.
- [ ] **Krok 5:** commity: „Dodaj skrypt akceptacji rewizji środowiska”, „Dodaj wyniki akceptacji na ziarnach 7000+”, „Przenieś wyniki starej gry do results/stara_gra”, „Przelicz wyniki agentów bazowych v0.5 na nowej grze”.

### Task 11: Rysunki i zrzuty do raportu

**Pliki:**
- Utwórz: `analysis/figures.py`, `analysis/screens.py`; `Raport/fig/korona_decyzja.pdf`, `Raport/fig/swish_decyzja.pdf`, `Raport/fig/presja.pdf`, `Raport/fig/ewolucja_ppo.pdf`, `Raport/fig/scr_*.png`

Rysunki:
- `korona_decyzja.pdf` (dwa panele, oś X: liczba mooków n): z lewej wartość korony z forków (v0.4 i v0.5 D2, średnia ± SEM, z danych akceptacji); z prawej P(idzie po koronę | n) dla agentów PPO CR i BC+RL (runda 4) z `docs/.../round5/evE/*_crown.csv`. Sposób liczenia P weź z `round5/analyze_gen.py`.
- `swish_decyzja.pdf`: swish − tap według mooków w 110 px, v0.2–v0.5.
- `presja.pdf`: średnia liczba mooków na planszy w czasie dla starej gry i nowej (D2, heurystyka; stara gra to kod wydania v0_5 z gałęzi `main`, wyeksportowany przez `git archive main v0_5` do katalogu tymczasowego i załadowany po ścieżce).
- `ewolucja_ppo.pdf`: zwrot i przeżycie PPO w rundach 1–5 (z raportów w archiwum).
- `scr_*.png` (`analysis/screens.py`, `SDL_VIDEODRIVER=dummy`, renderer wydania): v0.1 na początku; v0.2 klatka z napisem SWISH!; v0.3 obrońcy; v0.5 tłum około 70 s; v0.5 pierścień fali w chwili złapania korony. Ziarno i tick wybierz tak, żeby zdarzenie było widoczne. Zapisz je w `analysis/screens.py`.

Osie podpisane z jednostkami, legenda, przecinek dziesiętny, `metadata={"CreationDate": None}`, styl jak `rl/plots.py`.

- [ ] **Krok 1:** test `analysis/tests/test_figures.py::test_figury_powstaja` (tmp_path, wszystkie pliki niepuste).
- [ ] **Krok 2:** implementacja, wygenerowanie plików, obejrzenie każdego PNG/PDF (Read).
- [ ] **Krok 3:** commity: „Dodaj rysunki decyzji korony i swisha”, „Dodaj rysunek presji i ewolucji PPO”, „Dodaj zrzuty ekranu wydań do raportu”.

### Task 12: README główne, CHANGELOG

- [ ] **Krok 1:** `CHANGELOG.md`: wpis „2026-12-17: rewizja środowiska” z listą zmian, decyzją o fallbacku korony i informacją, że wyniki starej gry są w `results/stara_gra/`.
- [ ] **Krok 2:** `README.md`: tabela wydań (obserwacja 19/20/30/38/42), tabela trudności, odnośniki do specu, dokumentu ewolucji, `analysis/`.
- [ ] **Krok 3:** commit „Opisz rewizję środowiska w README i CHANGELOG”.

### Task 13: Raport, rozdziały 1–4 i rozdział 5 (wstępnie)

Piszą agenci Sonnet, jeden po drugim (wspólny plik `Raport/raport.tex`):

- **13a. Pisanie** (`latex-engineer`). Treść:
  - §2: tabela wydań (38, 42 cechy); w pytaniu badawczym dodaj obserwację, że przed treningiem trzeba było dostroić samą mechanikę, bo bez tego gra nie stawiała agentowi decyzji, i że to strojenie okazało się trudniejsze niż strojenie agenta.
  - §3: tabele obserwacji i nagrody, zakończenie epizodu, założenia; poziomy trudności jako punkt startowy i tempo narastania.
  - §4: struktura repo (rzeczywista), środowisko, agenci bazowi (`random`, `evader`, `heuristic`, `plan`, `crown3`), agent uczący się (PPO z SB3, hiperparametry ze strojenia, BC, start z tłumu). Nowe podrozdziały:
    - „Strojenie środowiska”: stan wyjściowy z liczbami, rundy 1–5 skrótowo z liczbami, co odrzucono i dlaczego, teza o koronie z rysunkiem `korona_decyzja.pdf`, zrzuty ekranu;
    - „Wnioski ze strojenia środowiska”: mechanika okazała się trudniejsza do ustawienia niż agent.
  - §5 wstępnie: tabela E1–E3 (np. E1 PPO od zera na v0.1–v0.5, E2 BC+RL, E3 start z tłumu na v0.4–v0.5), metryki (zwrot, przeżycie, P(korona | n), swishe), ziarna (trening 0–2, walidacja 9000+, raport 5000+, akceptacja 7000+), porównanie z agentami bazowymi. Oznacz rozdział jako wstępny.

  Bez promptów i bez transkryptów. Tabela „Wsparcie AI” bez zmian. Liczby tylko z `results/rewizja_2026-12-17/`, specu i dokumentu ewolucji. Na koniec kompilacja `cd Raport && make` bez błędów. Commity po jednym na rozdział.
- **13b. Humanizacja** (`/humanizer:humanizer`) tekstu rozdziałów 1–5, z zachowaniem liczb i odwołań. Commit „Wygładź styl rozdziałów 1–5”.
- **13c. Skład** (`/impeccable:impeccable typeset`): typografia PDF-a, czyli tabele, podpisy, rozmiary i rozmieszczenie rysunków, dzielenie wyrazów, wdowy i bękarty. Obejrzyj strony PDF jako obrazy (`pdftoppm`). Commit „Popraw skład raportu”.
- [ ] Po każdym etapie: `make` bez błędów, przegląd strony z każdą zmianą.

### Task 14: Przegląd całej gałęzi i przekazanie

- [ ] Wszystkie testy: rl, analysis i każde wydanie.
- [ ] `analysis.reference` dla 5 wydań, `git log --oneline main..` i `git status` czysty.
- [ ] Raport dla autora: co zrobione, wyniki akceptacji, czego nie zrobiono. Pytanie o merge do `main` i push.
