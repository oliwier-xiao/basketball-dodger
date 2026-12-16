# Strojenie PPO

Wydanie v0.5, trudność 2, 500 000 kroków na próbę, dwa ziarna treningowe (0 i 1). Każdy model oceniono na 20 epizodach ze ziaren walidacyjnych 9000 do 9019, innych niż 5000 i dalsze z `evaluate.py`, więc zbiór raportowy nie brał udziału w wyborze. Pełne wiersze są w `trials.csv`, a konfiguracja, krzywe i ocena każdej próby w `runs/<nazwa>/` (`config.json`, `eval.csv`).

Agent decyduje 15 razy na sekundę, epizod ma do 1800 kroków, a obręcz żyje 6 s (90 kroków). Przy gamma 0,995 horyzont to około 200 kroków (13 s), czyli dłużej niż życie obręczy.

Punkt odniesienia na tych samych ziarnach walidacyjnych (D2): agent losowy -4,4, heurystyka 19,9, plan 22,8 (zwrot).

Polecenia:

```bash
python -m rl.tune --grid gamma=0.95,0.98,0.99,0.995,0.998 --tag gamma --steps 500000 --seeds 0,1
python -m rl.tune --grid learning_rate=0.0001,0.0003,0.001 ent_coef=0,0.01,0.03 --tag lr_ent --steps 500000 --seeds 0,1
python -m rl.tune --grid "net_arch=64 64;128 128;256 256" n_steps=128,256,512 --tag net_rollout --steps 500000 --seeds 0,1
```

W rundzie `lr_ent` gamma wynosiła 0,995, w rundzie `net_rollout` dodatkowo lr 3e-4 i ent_coef 0,01. Pozostałe ustawienia to wartości domyślne `rl/train.py`: 8 środowisk, batch 256, 10 epok, gae_lambda 0,95, clip 0,2.

| runda | ustawienie | zwrot (średnia ze ziaren) | zwrot na ziarnach 0 / 1 | punkty |
|---|---|---|---|---|
| gamma | 0,95 | 2,9 | 2,9 / 2,9 | 14 |
| gamma | 0,98 | 10,2 | 12,8 / 7,7 | 28 |
| gamma | 0,99 | 15,3 | 15,3 / 15,4 | 38 |
| gamma | 0,995 | 16,3 | 15,2 / 17,4 | 40 |
| gamma | 0,998 | 14,6 | 11,8 / 17,5 | 36 |
| lr_ent | lr 1e-4, ent 0 | 6,2 | 14,6 / -2,3 | 20 |
| lr_ent | lr 1e-4, ent 0,01 | 13,4 | 11,6 / 15,2 | 34 |
| lr_ent | lr 1e-4, ent 0,03 | 4,9 | 9,9 / 0,0 | 17 |
| lr_ent | lr 3e-4, ent 0 | 13,4 | 14,8 / 12,1 | 34 |
| lr_ent | lr 3e-4, ent 0,01 | 16,3 | 15,2 / 17,4 | 40 |
| lr_ent | lr 3e-4, ent 0,03 | 14,6 | 15,9 / 13,3 | 36 |
| lr_ent | lr 1e-3, ent 0 | 11,7 | 11,7 / 11,6 | 31 |
| lr_ent | lr 1e-3, ent 0,01 | 13,2 | 9,8 / 16,5 | 34 |
| lr_ent | lr 1e-3, ent 0,03 | 12,5 | 14,3 / 10,7 | 32 |
| net_rollout | 64×64, n_steps 128 | 17,5 | 17,5 / 17,6 | 42 |
| net_rollout | 64×64, n_steps 256 | 16,3 | 15,2 / 17,4 | 40 |
| net_rollout | 64×64, n_steps 512 | 15,2 | 13,8 / 16,5 | 37 |
| net_rollout | 128×128, n_steps 128 | 13,6 | 18,0 / 9,1 | 35 |
| net_rollout | 128×128, n_steps 256 | 16,4 | 14,8 / 18,0 | 40 |
| net_rollout | 128×128, n_steps 512 | 16,9 | 20,0 / 13,8 | 41 |
| net_rollout | 256×256, n_steps 128 | 7,1 | 4,7 / 9,6 | 22 |
| net_rollout | 256×256, n_steps 256 | 13,5 | 14,1 / 12,9 | 35 |
| net_rollout | 256×256, n_steps 512 | 17,1 | 17,3 / 16,9 | 42 |

Wnioski:

- Gamma 0,95 prawie nie uczy się trafiać (horyzont 20 kroków, czyli 1,3 s, jest krótszy niż lot do obręczy razem z dojściem), a 0,98 jest niestabilne. Od 0,99 w górę wyniki są podobne, 0,995 ma najwyższą średnią.
- Learning rate 3e-4 z ent_coef 0,01 to najlepsza para. Przy 1e-4 jedno z ziaren po 500 000 kroków prawie nic się nie nauczyło (zwrot -2,3 i 0,0), a przy 1e-3 uczenie jest szarpane.
- Różnice między próbami w rundzie sieci i rolloutu są rzędu rozrzutu między ziarnami (do 9 punktów zwrotu). Wybrałem 64×64 z n_steps 128, bo dało 17,5 na obu ziarnach, jest najszybsze (około 2150 kroków/s przy pięciu procesach naraz, 128×128 daje 1000 do 1600) i nie odstaje od większych sieci.
- Dwa ziarna na ustawienie to mało. Tabela wystarcza do odrzucenia skrajnych wartości, ale nie do rankingu ustawień o różnicy poniżej około 3 punktów zwrotu.

Wybrane ustawienia to domyślne wartości w `rl/train.py`: gamma 0,995, lr 3e-4, ent_coef 0,01, sieć 64×64, n_steps 128 na 8 środowisk.

## Trening końcowy

```bash
for s in 0 1 2; do python -m rl.train --steps 2000000 --seed $s; done
python -m rl.evaluate --model results/ppo_v0_5_d2_s0/model.zip --name ppo_s0 --episodes 30 --csv results/ppo_v0_5_d2_s0/eval.csv
```

Wyniki to katalogi `results/ppo_v0_5_d2_s{0,1,2}/` (`config.json`, `eval.csv`, `eval.md`). Oceny na ziarnach 5000 do 5029, trudność 2, zwrot:

| agent | zwrot | punkty |
|---|---|---|
| PPO, ziarno 0 | 25,2 ± 18,4 | 58 |
| PPO, ziarno 1 | 22,4 ± 12,6 | 52 |
| PPO, ziarno 2 | 24,7 ± 15,9 | 57 |
| heurystyka | 22,7 ± 14,6 | 54 |
| plan | 28,9 ± 21,5 | 69 |

PPO po 2 mln kroków dorównuje heurystyce, ale nie plan. Na D3, którego nie widział w treningu, spada do 1,6 do 8,8. Agenci przeżywają wciąż krócej niż agenci bazowi (około 22 s wobec 46 do 60 s) i zawsze tracą wszystkie trzy serca.
