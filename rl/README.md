# rl/

Tu trafi kod uczący agenta. Na razie katalog jest pusty, bo etap E1 obejmuje temat i formalizację.

Planowana zawartość:

- `env.py`: klasa `gymnasium.Env` opakowująca `Game` z dowolnego wydania (`MultiDiscrete([9, 2])`, `Box` o rozmiarze obserwacji wydania),
- `train.py`: trening wybranym algorytmem z ustalonym ziarnem i zapisem krzywych uczenia do `results/`,
- `evaluate.py`: ocena wytrenowanego agenta na ziarnach, których nie widział w treningu,
- `configs/`: hiperparametry każdego eksperymentu w osobnym pliku, żeby uruchomienie dało się odtworzyć.
