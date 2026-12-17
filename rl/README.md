# rl/

Kod uczący agenta. Polecenia uruchamiam z katalogu głównego repozytorium.

## Wrapper Gymnasium

`env.py` zawiera klasę `BasketballDodgerEnv(release, difficulty, crowd_p=0.0, crowd_range=(50.0, 90.0))`, czyli `gymnasium.Env` opakowujący `Game` z wybranego wydania (`"v0_1"` do `"v0_5"`, przyjmuje też `"v0.3"` albo `3`). Akcja to `MultiDiscrete([9, 2])`, obserwacja to `Box(-1, 1)` o rozmiarze 19 (v0.1), 20 (v0.2), 30 (v0.3), 38 (v0.4) albo 42 (v0.5) cech.

```python
from rl.env import BasketballDodgerEnv

env = BasketballDodgerEnv("v0_5", difficulty=2)
obs, info = env.reset(seed=5000)   # ten sam epizod co Game(2).reset(5000) w evaluate.py wydania
obs, info = env.reset()            # ziarno gry z env.np_random, zapisane w info["game_seed"]
```

Wydania mają pakiet o tej samej nazwie `basketball_dodger`, więc wrapper ładuje je po ścieżce pod nazwą `basketball_dodger_v0_X`. Gra bez ziarna losuje stan z entropii systemu, dlatego wrapper zawsze podaje jej ziarno: podane w `reset(seed=...)` albo wylosowane z `np_random`. Ciąg epizodów treningowych zależy więc tylko od pierwszego ziarna, które stable-baselines3 ustawia parametrem `seed`.

### Start z tłumu

Tłum mooków narasta z czasem, więc agent uczony od zera rzadko widzi późną grę. `reset(options={"crowd_t0": 70})` przewija grę botem bez łapania korony (`plan` w v0.5, `heuristic` z `use_crown=False` w v0.4) do 70 s, uzupełnia serca do 3, nadaje 1,2 s nietykalności i kasuje piłkę oraz ładowany rzut. Nagrody z przewijania nie trafiają do agenta, a `info["crowd_t0"]` mówi, od kiedy liczy się zwrot. Z `crowd_p > 0` każdy epizod bez opcji startuje tak z tym prawdopodobieństwem, a t0 jest losowe z `crowd_range`. Przy `crowd_p = 0` wrapper nic nie przewija i epizod jest taki sam jak dawniej. `info["crowd_base"]` to wynik, czas i statystyki gry zaraz po przewinięciu (zera bez startu z tłumu), a `GameStatsCallback` je odejmuje, więc `curve.csv` liczy epizod od startu agenta jak przy treningu od zera. Wydania v0.1 do v0.3 nie mają takiego bota i `reset` zgłasza `ValueError`. Serca są uzupełniane po każdym kroku, więc osiągalne jest tylko ucięcie epizodu: gdy kończy się przed t0 (limit 120 s), `reset` też zgłasza `ValueError`. `crowd_t0: 0` wymusza start od zera nawet przy `crowd_p > 0`.

```python
env = BasketballDodgerEnv("v0_5", 2)
obs, info = env.reset(seed=7000, options={"crowd_t0": 70})   # ewaluacja od 70 s
env = BasketballDodgerEnv("v0_5", 2, crowd_p=0.5)            # trening: połowa epizodów od 50 do 90 s
```

## Ocena

`evaluate.py` ocenia przez wrapper agenta bazowego albo model stable-baselines3. Domyślnie używa tych samych ziaren co `evaluate.py` w katalogu wydania (5000, 5001, ...), tak samo liczy kolumny i zapisuje CSV w tym samym formacie, więc wyniki można zestawić epizod po epizodzie.

```bash
python -m rl.evaluate --release v0_5 --episodes 30 --csv results/baseline_v0_5.csv
python -m rl.evaluate --release v0_5 --model results/ppo_v0_5/model.zip --csv results/ppo_v0_5/eval.csv
```

Model trenowany z `--frame-stack n` oceniamy z tym samym `--frame-stack n`. Dla modelu agentem w tabeli i CSV jest nazwa pliku (`--name` ją zmienia), a akcje są deterministyczne (`--stochastic` losuje je z polityki). Agenci bazowi czytają stan gry wprost, model widzi tylko obserwację.

Dla wszystkich agentów bazowych pięciu wydań (30 epizodów, poziomy 1-3) CSV z `rl/evaluate.py` jest bajt w bajt taki sam jak z oryginalnego skryptu. Test `rl/tests/test_evaluate.py` sprawdza to na mniejszej próbie przy każdym uruchomieniu testów.

## Trening

`train.py` trenuje PPO ze stable-baselines3 na wybranym wydaniu i trudności.

```bash
python -m rl.train --release v0_5 --difficulty 2 --steps 1000000 --seed 0
tensorboard --logdir results
```

Wyniki trafiają do `results/ppo_<wydanie>_d<trudność>_s<ziarno>/` (zmienia to `--name`): `model.zip`, `config.json` (wszystkie ustawienia, polecenie, wersje bibliotek, kroki na sekundę), `tensorboard/`, `curve.csv` i `validation.csv`. Na końcu skrypt wypisuje liczbę kroków na sekundę. Poza zwykłymi krzywymi SB3 loguje punkty, trafienia, utracone serca i czas życia z epizodów (`game/*`). Na jednym rdzeniu (8 środowisk w jednym procesie) wychodzi około 3000 kroków/s, więc milion kroków to około 6 minut.

Agent decyduje 15 razy na sekundę, a epizod trwa do 1800 kroków, więc `gamma` ma duży wpływ. Wartości domyślne (gamma 0,995, lr 3e-4, ent_coef 0,01, sieć 64×64, 8 środowisk po 128 kroków) pochodzą ze strojenia opisanego w `results/stara_gra/tuning/README.md`.

Trzy opcje zmieniają start treningu, a bez nich `train.py` działa jak dawniej:

- `--crowd-p p`: część epizodów treningowych startuje z tłumu (opis wyżej). Ocena walidacyjna zawsze zaczyna od zera.
- `--init-model plik.zip`: wagi polityki i głowy wartości startują z modelu, np. po `rl.bc`. Rozmiar obserwacji musi się zgadzać.
- `--frame-stack n`: polityka widzi `n` ostatnich obserwacji sklejonych w jeden wektor (`VecFrameStack`).

### Start z demonstracji (BC)

`bc.py` uczy sieć PPO naśladować agenta bazowego z `baselines.AGENTS` wydania. Agent gra `--episodes` epizodów na ziarnach 20000 i dalszych. Polityka uczy się jego akcji przez cross-entropię, a głowa wartości zdyskontowanych zwrotów (gamma jak w `train.py`). Dziesiąta część próbek zostaje do pomiaru dokładności, który skrypt wypisuje po każdej epoce. Wątki torcha i OpenMP są domyślnie ustawione na 1.

```bash
python -m rl.bc --release v0_5 --difficulty 2 --agent crown3 --episodes 300 --out results/bc_v0_5_d2/
python -m rl.train --release v0_5 --difficulty 2 --init-model results/bc_v0_5_d2/bc_model.zip --crowd-p 0.5
```

W `--out` powstają `demos.npz` (obserwacje, akcje, zwroty) i `bc_model.zip`, model SB3 PPO gotowy do `--init-model`.

### Krzywe uczenia do wykresów

Oba pliki CSV nie są w `.gitignore`, więc trafiają do repozytorium razem z wynikiem.

| plik | wiersz | kolumny |
|---|---|---|
| `curve.csv` | co rollout (1024 kroki) | `steps`, `ep_return` (średnia z ostatnich 100 epizodów), `score` i `seconds` (średnie z epizodów zakończonych w rolloucie) |
| `validation.csv` | co `--eval-every` kroków (domyślnie 100 000) i na końcu | `steps`, `ep_return`, `ep_return_sd`, `score`, `seconds` |

`curve.csv` pochodzi z treningu, więc akcje są losowane z polityki, a ziarna gry zmieniają się z epizodu na epizod. `score` i `seconds` to w jednym wierszu zwykle tylko kilka epizodów, więc na wykresie warto je wygładzić średnią kroczącą. `validation.csv` to akcje deterministyczne na zawsze tych samych ziarnach 9000 i dalszych (domyślnie 20 epizodów, `--eval-episodes`). Ocena działa na osobnym środowisku i nie zmienia przebiegu treningu, co sprawdza test. Jej czas nie wlicza się do kroków na sekundę. `--eval-every 0` ją wyłącza.

Dla katalogu, który ma tylko logi TensorBoarda, `curve.csv` powstaje bez ponownego treningu:

```bash
python -m rl.curves results/ppo_v0_5_d2_s0
```

### Wykresy do raportu

```bash
python -m rl.plots
```

`plots.py` czyta pliki starej gry z `results/stara_gra/` i zapisuje dwa wektorowe PDF-y w `Raport/fig/`. `stara_gra_krzywa_uczenia.pdf` to zwrot PPO na D2 uśredniony po trzech ziarnach, z pasmem od najgorszego do najlepszego ziarna i poziomami heurystyki oraz planu policzonymi na tych samych ziarnach co walidacja. `stara_gra_porownanie_agentow.pdf` zestawia PPO z agentami bazowymi na D1, D2 i D3 na ziarnach 5000 do 5029. Ponowne uruchomienie na tych samych danych daje ten sam plik.

`tune.py` uruchamia siatkę ustawień równolegle, każdą próbę na kilku ziarnach, i ocenia modele na ziarnach walidacyjnych 9000 do 9019:

```bash
python -m rl.tune --grid gamma=0.99,0.995 ent_coef=0,0.01 --tag przyklad --steps 300000 --seeds 0,1
```

## Testy

```bash
python -m pytest rl/tests
```

66 przypadków, około 20 s. Sprawdzają, że to samo ziarno daje ten sam epizod, że wrapper odtwarza epizody samej gry, że obserwacje agenta losowego i heurystycznego mieszczą się w `Box` na każdym wydaniu i poziomie trudności, że przechodzi `check_env` z Gymnasium i stable-baselines3, że PPO rusza z treningiem, że start z tłumu przewija grę albo zgłasza czytelny błąd, że `bc.py` zapisuje ładowalny model, że `train.py` zapisuje model, konfigurację i krzywe, przyjmuje flagi tłumu, BC i stosu klatek, a ocena w trakcie nie zmienia treningu, że `plots.py` rysuje powtarzalne PDF-y i że `evaluate.py` zgadza się z oryginałem.

## Do zrobienia

- trening A2C i porównanie z PPO,
- trening na wydaniach v0_1 do v0_4 oraz na trudności 1 i 3.
