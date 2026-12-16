# results/

Wyniki eksperymentów jako pliki CSV z pojedynczymi epizodami i krzywymi uczenia. Wykresy do raportu powstają z nich poleceniem `python -m rl.plots` i trafiają do `Raport/fig/`.

| ścieżka | zawartość |
|---|---|
| `baseline_v0_5.csv`, `.md` | agenci bazowi v0.5 na D1, D2, D3, 30 epizodów, ziarna 5000 do 5029 |
| `baseline_v0_5_val.csv`, `.md` | ci sami agenci na ziarnach walidacyjnych 9000 do 9019, 20 epizodów |
| `ppo_v0_5_d2_s0/`, `s1`, `s2` | trzy treningi PPO po 2 mln kroków: `config.json`, `curve.csv`, `validation.csv`, `eval.csv`, `eval.md` |
| `tuning/` | strojenie hiperparametrów, opis w `tuning/README.md` |

Każdy trening dostaje podkatalog `ppo_<wydanie>_d<trudność>_s<ziarno>` (nazwę zmienia `--name`). Ustawienia, polecenie i wersje bibliotek są w jego `config.json`. Pliki `model.zip` i katalogi `tensorboard/` nie trafiają do repozytorium, więc na świeżym klonie model trzeba wytrenować od nowa.

## Odtwarzanie

Polecenia uruchamiam z katalogu głównego repozytorium.

```bash
python -m rl.evaluate --release v0_5 --episodes 30 --csv results/baseline_v0_5.csv > results/baseline_v0_5.md
python -m rl.evaluate --release v0_5 --episodes 20 --seed0 9000 --csv results/baseline_v0_5_val.csv > results/baseline_v0_5_val.md

for s in 0 1 2; do
  python -m rl.train --steps 2000000 --seed $s
  python -m rl.evaluate --model results/ppo_v0_5_d2_s$s/model.zip --name ppo_s$s --episodes 30 \
    --csv results/ppo_v0_5_d2_s$s/eval.csv > results/ppo_v0_5_d2_s$s/eval.md
done

python -m rl.plots
```

`baseline_v0_5.csv` jest taki sam jak plik z `python evaluate.py --episodes 30 --csv ../results/baseline_v0_5.csv` uruchomionego w katalogu `v0_5/`.
