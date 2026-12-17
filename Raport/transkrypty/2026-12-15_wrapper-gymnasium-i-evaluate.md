# Wrapper Gymnasium, evaluate.py i baseline v0.5

Data: 2026-12-15 do 2026-12-16. Model: Claude Opus 5.5.

Zapis zawiera prompty użytkownika bez zmian, odpowiedzi Claude'a i jednowierszowe opisy wywołań narzędzi. Wyniki narzędzi i bloki rozumowania są pominięte. Usunięto e-mail, nazwę użytkownika systemu i ścieżki domowe.

### Użytkownik (2026-12-15 21:57 UTC)

Potrzebuję w rl/env.py wrappera Gymnasium na moją grę, żeby dało się na niej trenować stable-baselines3. Ma umieć załadować dowolne wydanie od v0_1 do v0_5 i dostawać poziom trudności. Uważaj, bo każde wydanie ma pakiet o tej samej nazwie, więc trzeba je ładować po ścieżce. Ważne jest też, że gra bez podanego seeda jest niedeterministyczna, więc wrapper zawsze musi jej jakiś przekazać. Przy ewaluacji chcę móc podać konkretny seed.

Dorzuć do tego testy aby sprawdzic ze seed daje ten sam epizod i test ze obserwacje nie wychodza poza zakres

*Narzędzia:* Bash: List tracked files and project config; Bash: Read rl README and v0_1 game code; Bash: Compare releases' API surface; Bash: Inspect v0_5 observation and Python env; Bash: Check baselines, imports, tooling, README; Bash: Create venv and install gymnasium, SB3, pytest

### Claude

Wersje: gymnasium 1.4.0, stable-baselines3 2.9.2. Teraz piszę wrapper.

*Narzędzia:* Write: ~/Projects/basketball-dodger/rl/env.py

### Claude

Mierzę faktyczne zakresy cech na wszystkich wydaniach i poziomach, z agentem losowym i heurystycznym:

*Narzędzia:* Bash: Measure observation ranges per release and difficulty

### Claude

Wszystkie wydania i poziomy (po 20 epizodów na kombinację) mieszczą się w [-1, 1], więc `Box(-1, 1)` opisuje dane zgodnie z rzeczywistością i nie trzeba niczego przycinać. Teraz testy:

*Narzędzia:* Write: ~/Projects/basketball-dodger/rl/tests/test_env.py; Bash: Run wrapper tests; Edit: ~/Projects/basketball-dodger/rl/tests/test_env.py; Bash: Rerun wrapper tests strictly and release tests; Bash: Find relevant raport sections; Bash: Read raport chapters 3, 4 and AI support; Bash: Update raport chapters 3, 4.2 and AI table; Bash: Fix quote usage and build report PDF; Bash: Check PDF freshness and overfull warning origin

### Claude

Stash nie wrócił, bo `make` zdążył nadpisać śledzony `raport.pdf`. Przywracam zmiany:

*Narzędzia:* Bash: Restore stashed raport changes

### Claude

Zmiany są z powrotem na miejscu. Ostrzeżenie Overfull (0,2 pt) występowało już przed moimi zmianami, w tabeli wyników z szablonu. Przebudowuję PDF i sprawdzam tekst:

*Narzędzia:* Bash: Rebuild PDF and verify new text

### Claude

PDF się buduje i nowy tekst jest na miejscu. Zostały jeszcze `requirements.txt`, `rl/README.md` i tabela stanu prac w głównym README:

*Narzędzia:* Bash: Update requirements, rl README, main README status

### Claude

Wrapper jest w `rl/env.py`, testy w `rl/tests/test_env.py`. Wszystkie 41 testów przechodzi (`python -m pytest rl/tests`, około 7 s). Testy samych wydań też dalej przechodzą.

**Ładowanie wydań.** `BasketballDodgerEnv(release, difficulty)` przyjmuje wydanie `"v0_1"` do `"v0_5"`, a także zapis `"v0.3"` albo `3`. Każde wydanie ładuję po ścieżce pod osobną nazwą `basketball_dodger_v0_X`, więc kilka wydań może działać w jednym procesie bez nadpisywania się. Test to sprawdza: rozmiary obserwacji wychodzą 19, 20, 30, 35 i 39.

**Ziarna.**
- `reset(seed=s)` przekazuje grze dokładnie `s`. Dzięki temu epizod ewaluacyjny jest taki sam jak `Game(d).reset(s)` w `evaluate.py` wydania i agenta RL można porównać z agentami bazowymi na tych samych ziarnach. Sprawdza to osobny test.
- `reset()` bez ziarna losuje ziarno gry z `np_random`. Gymnasium ustawia ten generator przy pierwszym `reset(seed=...)`, więc cały ciąg epizodów treningowych zależy tylko od ziarna podanego w stable-baselines3.
- Konstruktor też tworzy grę z ziarnem (0), więc gra nigdy nie startuje bez ziarna. Użyte ziarno zapisuję w `info["game_seed"]`.

**Zakres obserwacji.** Gra obiecywała wartości „mniej więcej w [-1, 1]”, więc najpierw to zmierzyłem: po 10 epizodów agenta losowego i 10 heurystycznego na każde wydanie i poziom trudności. Żadna cecha nie wyszła poza [-1, 1], dlatego przestrzeń obserwacji to `Box(-1, 1)` bez przycinania. Agent dostaje dokładnie `Game.observation()`, zamienione tylko na `float32`. Test robi to samo na innych ziarnach (po 5 epizodów każdego agenta) i sprawdza każdą obserwację. Agent heurystyczny jest w teście po to, żeby pokryć stany, do których agent losowy rzadko dochodzi, na przykład koronę i serie trafień.

Pozostałe testy sprawdzają, że inne ziarno daje inny epizod, że przechodzą checkery środowiska z Gymnasium i z stable-baselines3 oraz że PPO rusza z krótkim treningiem.

**Inne zmiany:**
- Założyłem `.venv` (jest w `.gitignore`) z gymnasium 1.4.0 i stable-baselines3 2.9.2. Do `requirements.txt` dopisałem gymnasium, stable-baselines3, numpy i pytest.
- Dodałem pusty `rl/__init__.py`, żeby działał import `from rl.env import ...`.
- W raporcie poprawiłem w rozdziale 3 zdanie o zakresie obserwacji i dopisałem tam akapit o ziarnach. Wypełniłem podrozdział 4.2 „Środowisko” i dodałem do „Wsparcie AI” wiersz z Twoim promptem, bez żadnych poprawek. Uzupełniłem też `rl/README.md` i tabelę stanu prac w README. PDF przebudowany.
- Przy sprawdzaniu, skąd bierze się ostrzeżenie Overfull, chwilowo odłożyłem zmiany w raporcie przez `git stash` i od razu je przywróciłem. Nic nie zginęło. To ostrzeżenie (0,2 pt, tabela wyników z szablonu) było w raporcie już wcześniej.

Niczego nie commitowałem.

Dwie sprawy do zrobienia:
- Surowy transkrypt tej sesji leży w `~/.claude/projects/-home-[usunięto]-Projects-basketball-dodger/*.jsonl`. Trzeba go wyeksportować do `Raport/transkrypty/` po usunięciu danych osobistych i dopisać wiersz do `Raport/transkrypty/README.md`.
- Przed etapem E3 trzeba jeszcze dopisać do tabeli „Wsparcie AI” sesje bez wpisów: wydania v0.1 do v0.5 i sesję z 2026-11-10.

### Użytkownik (2026-12-16 09:21 UTC)

Chcę porównywać agenta RL z moimi agentami bazowymi uczciwie, czyli na tych samych seedach co evaluate.py w folderach wydań. Zrób rl/evaluate.py, który przez nowy wrapper ocenia albo agenta bazowego, albo wytrenowany model i zapisuje CSV w tym samym formacie co oryginał.

Zanim pójdziesz dalej, pokaż mi, że heurystyka przez wrapper daje dokładnie te same wyniki co oryginalny skrypt. Jeśli coś się nie zgadza, najpierw znajdź przyczynę. Po tym za commituj wszystko ladnie atomowo po inzyniersku

*Narzędzia:* Bash: Read evaluate.py tail and baselines

### Claude

Najpierw sprawdzam lokalną tożsamość gita, potem piszę `rl/evaluate.py` z tym samym wyjściem co oryginał.

*Narzędzia:* Bash: Check git identity and evaluate.py differences across releases

### Claude

`evaluate.py` jest identyczny we wszystkich wydaniach. Zbiór agentów bazowych się różni, bo `plan` pojawia się dopiero w nowszych wydaniach.

*Narzędzia:* Write: ~/Projects/basketball-dodger/rl/evaluate.py; Bash: Compare original and wrapper evaluation CSVs per release

### Claude

To mój błąd w skrypcie, a nie różnica w wynikach: listę agentów importuję, zanim wrapper załaduje pakiet wydania. Poprawiam:

*Narzędzia:* Bash: Fix loading order and rerun comparison

### Claude

Wszystkie pięć wydań daje identyczne pliki CSV (sumy MD5 zgodne) i identyczne tabele. Teraz sprawdzam ścieżkę z modelem: krótki trening PPO w scratchpadzie, potem ocena przez `--model`.

*Narzędzia:* Bash: Train a smoke PPO model and evaluate it twice; Bash: Show CSV headers of model and original runs; Write: ~/Projects/basketball-dodger/rl/tests/test_evaluate.py; Bash: Run all rl tests

### Claude

47 testów przechodzi. Teraz dokumentacja dla `rl/evaluate.py`: `rl/README.md`, `results/README.md` i podrozdział 4.2 raportu, plus wiersz w „Wsparcie AI” dla tej rozmowy.

*Narzędzia:* Bash: Update rl and results READMEs; Bash: Add evaluation paragraph and AI support row; rebuild; Bash: Inspect new LaTeX warnings; Bash: Check LaTeX packages and column types

### Claude

Przerabiam tę tabelę na `longtable`, żeby mogła przechodzić na kolejną stronę, i dodaję miejsca podziału w długich ścieżkach:

*Narzędzia:* Bash: Inspect AI table markup; Bash: Show table opening and closing lines; Bash: Switch AI table to longtable and add path breaks

### Claude

Zostało tylko ostrzeżenie, które było już wcześniej. Oglądam strony z tabelą:

*Narzędzia:* Bash: Locate and render AI table pages; Bash: Render pages 9 and 10; Read: /tmp/claude-1000/s/505609019671/scratchpad/wsparcie-09.png; Read: /tmp/claude-1000/s/505609019671/scratchpad/wsparcie-10.png; Bash: Commit code and README changes atomically

### Claude

Teraz raport w trzech krokach. Na każdym etapie buduję wersję pośrednią z pełnego pliku i przebudowuję PDF:

*Narzędzia:* Bash: Prepare intermediate raport version for chapters commit

### Claude

Diff obejmuje tylko rozdziały 3 i 4.2. Buduję i commituję kolejne kroki:

*Narzędzia:* Bash: Build and commit raport changes in three steps

### Claude

Drzewo robocze jest czyste. Na koniec sprawdzam, czy commity z kodem przechodzą testy same z siebie, bez plików, które w danym momencie leżały jeszcze tylko na dysku:

*Narzędzia:* Bash: Run tests on each code commit in a temporary worktree

### Claude

Heurystyka oceniana przez wrapper daje dokładnie te same wyniki co oryginalny skrypt. Wszystko jest zacommitowane w sześciu commitach, niczego nie wypchnąłem.

## Porównanie z oryginałem

Dla każdego wydania uruchomiłem `evaluate.py` z folderu wydania i nowy `rl/evaluate.py` z tymi samymi parametrami: wszyscy agenci bazowi, 30 epizodów, poziomy 1–3, ziarna 5000–5029. Potem porównałem pliki CSV bajt po bajcie.

| wydanie | epizody | CSV | tabela |
|---|---|---|---|
| v0_1 | 270 | identyczny | identyczna |
| v0_2 | 270 | identyczny | identyczna |
| v0_3 | 270 | identyczny | identyczna |
| v0_4 | 270 | identyczny | identyczna |
| v0_5 | 360 (dochodzi agent `plan`) | identyczny (ta sama suma MD5) | identyczna |

Heurystyka na v0.5 w obu skryptach:

```
| heuristic | D1 | 47.1 ± 26.1 | 104 ± 53 | 74 ± 33 | 25.0 | 2.8 |
| heuristic | D2 | 22.7 ± 14.6 | 54 ± 30 | 46 ± 26 | 13.8 | 3.0 |
| heuristic | D3 | 9.7 ± 9.3 | 28 ± 18 | 28 ± 16 | 7.3 | 3.0 |
```

Pierwsze uruchomienie się wysypało. Powodem był błąd w moim skrypcie, a nie różnica w wynikach: listę agentów bazowych importowałem, zanim wrapper załadował pakiet wydania. Po poprawce wszystkie pliki się zgadzają. Żeby to się nie rozjechało przy przyszłych zmianach, `rl/tests/test_evaluate.py` uruchamia oba skrypty na mniejszej próbie i porównuje pliki CSV.

## `rl/evaluate.py`

- `--agents heuristic,...` ocenia agentów bazowych. Bez tej opcji bierze wszystkich agentów z wydania.
- `--model plik.zip` ocenia model stable-baselines3, z `--algo` do wyboru `ppo` albo `a2c`. Akcje są deterministyczne, a `--stochastic` losuje je z polityki. W kolumnie `agent` trafia nazwa pliku albo wartość `--name`.
- Model widzi tylko obserwację. Agenci bazowi czytają stan gry wprost, tak jak w oryginale.
- Model wytrenowany na innym wydaniu dostaje czytelny błąd, na przykład: model oczekuje obserwacji (39,), a wydanie v0_1 daje (19,).
- Ścieżkę z modelem sprawdziłem na krótko wytrenowanym PPO. Nagłówek CSV jest taki sam jak w oryginale, a dwa przebiegi dają identyczny plik.

Wszystkie 47 testów przechodzi.

## Commity

```
7e1b119 Dopisz do Wsparcia AI wpisy z 2026-12-15 i 2026-12-16
f1fed2c Przenieś tabelę Wsparcie AI na longtable
ebabc25 Opisz wrapper i ocenę agentów w rozdziałach 3 i 4.2 raportu
5e9cbfd Opisz wrapper i ocenę agentów w README
414509e Dodaj ocenę agentów przez wrapper na ziarnach evaluate.py wydań
c6648a0 Dodaj wrapper Gymnasium na wydania gry
```

- Kod jest zawsze w jednym commicie razem ze swoimi testami. Oba commity z kodem uruchomiłem osobno w tymczasowym katalogu roboczym (`git worktree`): pierwszy przechodzi 41 testów, drugi 47.
- Każdy commit raportu ma przebudowany `raport.pdf`, zgodny z jego `raport.tex`.
- Commity są w trybie rozkazującym i bez stopek, zgodnie z CLAUDE.md. Wcześniejsze commity mają prefiksy w rodzaju `raport:` i `docs:`. Trzymałem się CLAUDE.md, ale jeśli wolisz prefiksy, łatwo to zmienić, dopóki nic nie jest wypchnięte.

Jedna zmiana, o którą nie prosiłeś: wiersz z dosłownym promptem nie mieścił się na stronie, bo zwykły `tabular` nie przechodzi na następną stronę. Dlatego przeniosłem tabelę „Wsparcie AI” na `longtable` w osobnym commicie. Teraz zajmuje strony 9–10, a nagłówek powtarza się na drugiej stronie.

## Do zrobienia

- Transkrypt tej sesji leży w `~/.claude/projects/-home-[usunięto]-Projects-basketball-dodger/*.jsonl`. Trzeba go wyeksportować do `Raport/transkrypty/`, usunąć z niego dane osobiste i dopisać wiersz do `Raport/transkrypty/README.md`. Wpisy w raporcie odsyłają do tego eksportu.
- Przed E3 trzeba dopisać do tabeli „Wsparcie AI” wcześniejsze sesje: wydania v0.1–v0.5 i sesję z 2026-11-10.
