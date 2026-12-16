# rl/

Kod uczący agenta. Polecenia uruchamiam z katalogu głównego repozytorium.

## Wrapper Gymnasium

`env.py` zawiera klasę `BasketballDodgerEnv(release, difficulty)`, czyli `gymnasium.Env` opakowujący `Game` z wybranego wydania (`"v0_1"` do `"v0_5"`, przyjmuje też `"v0.3"` albo `3`). Akcja to `MultiDiscrete([9, 2])`, obserwacja to `Box(-1, 1)` o rozmiarze od 19 (v0.1) do 39 (v0.5).

```python
from rl.env import BasketballDodgerEnv

env = BasketballDodgerEnv("v0_5", difficulty=2)
obs, info = env.reset(seed=5000)   # ten sam epizod co Game(2).reset(5000) w evaluate.py wydania
obs, info = env.reset()            # ziarno gry z env.np_random, zapisane w info["game_seed"]
```

Wydania mają pakiet o tej samej nazwie `basketball_dodger`, więc wrapper ładuje je po ścieżce pod nazwą `basketball_dodger_v0_X`. Gra bez ziarna losuje stan z entropii systemu, dlatego wrapper zawsze podaje jej ziarno: podane w `reset(seed=...)` albo wylosowane z `np_random`. Ciąg epizodów treningowych zależy więc tylko od pierwszego ziarna, które stable-baselines3 ustawia parametrem `seed`.

## Ocena

`evaluate.py` ocenia przez wrapper agenta bazowego albo model stable-baselines3. Domyślnie używa tych samych ziaren co `evaluate.py` w katalogu wydania (5000, 5001, ...), tak samo liczy kolumny i zapisuje CSV w tym samym formacie, więc wyniki można zestawić epizod po epizodzie.

```bash
python -m rl.evaluate --release v0_5 --episodes 30 --csv results/baseline_v0_5.csv
python -m rl.evaluate --release v0_5 --model results/ppo_v0_5/model.zip --csv results/ppo_v0_5/eval.csv
```

Dla modelu agentem w tabeli i CSV jest nazwa pliku (`--name` ją zmienia), a akcje są deterministyczne (`--stochastic` losuje je z polityki). Agenci bazowi czytają stan gry wprost, model widzi tylko obserwację.

Dla wszystkich agentów bazowych pięciu wydań (30 epizodów, poziomy 1-3) CSV z `rl/evaluate.py` jest bajt w bajt taki sam jak z oryginalnego skryptu. Test `rl/tests/test_evaluate.py` sprawdza to na mniejszej próbie przy każdym uruchomieniu testów.

## Testy

```bash
python -m pytest rl/tests
```

47 przypadków, około 15 s. Sprawdzają, że to samo ziarno daje ten sam epizod, że wrapper odtwarza epizody samej gry, że obserwacje agenta losowego i heurystycznego mieszczą się w `Box` na każdym wydaniu i poziomie trudności, że przechodzi `check_env` z Gymnasium i stable-baselines3, że PPO rusza z treningiem i że `evaluate.py` zgadza się z oryginałem.

## Do zrobienia

- `train.py`: trening wybranym algorytmem z ustalonym ziarnem i zapisem krzywych uczenia do `results/`,
- `configs/`: hiperparametry każdego eksperymentu w osobnym pliku, żeby uruchomienie dało się odtworzyć.
