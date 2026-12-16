# results/

Wyniki eksperymentów: CSV z pojedynczymi epizodami, krzywe uczenia i wykresy do raportu. Każdy eksperyment dostaje podkatalog nazwany tak jak jego konfiguracja z `rl/configs/`.

Wyniki agentów bazowych można odtworzyć poleceniem `python evaluate.py --episodes 30 --csv ../results/baseline_v0_5.csv` z katalogu wydania. Polecenie `python -m rl.evaluate --release v0_5 --episodes 30 --csv results/baseline_v0_5.csv` z katalogu głównego daje ten sam plik, a z opcją `--model` ocenia wytrenowanego agenta na tych samych ziarnach.
