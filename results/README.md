# results/

Wyniki eksperymentów jako pliki CSV z pojedynczymi epizodami i krzywymi uczenia. Wyniki obecnej gry leżą w tym katalogu, wyniki starej gry w `stara_gra/`.

## Obecna gra (po rewizji 2026-12-17)

| ścieżka | zawartość |
|---|---|
| `baseline_v0_5.csv`, `.md` | agenci bazowi v0.5 (random, evader, heuristic, plan, crown3) na D1, D2, D3, 30 epizodów, ziarna 5000 do 5029 |
| `baseline_v0_5_val.csv`, `.md` | ci sami agenci na ziarnach walidacyjnych 9000 do 9019, 20 epizodów |
| `rewizja_2026-12-17/` | akceptacja rewizji na ziarnach 7000+: `akceptacja.md` (tabela PASS/FAIL), `eps.json`, `forks_crown_v0_4.json`, `forks_crown_v0_5.json`, `forks_swish.json`, `forks_swish_1000.json` (pomiar uzupełniający swisha na 1000 ziarnach), `degen.json`, `degen.txt`, `polityka_podglad.md` (polityka pod podgląd przed i po regule obręczy v0.5) |

Odtwarzanie, z katalogu głównego repozytorium:

```bash
python -m rl.evaluate --release v0_5 --episodes 30 --csv results/baseline_v0_5.csv > results/baseline_v0_5.md
python -m rl.evaluate --release v0_5 --episodes 20 --seed0 9000 --csv results/baseline_v0_5_val.csv > results/baseline_v0_5_val.md

OMP_NUM_THREADS=1 python -m analysis.acceptance --workers 12
OMP_NUM_THREADS=1 python -m analysis.acceptance --workers 12 --supplement 1000   # forks_swish_1000.json
```

Nowe treningi PPO dostają podkatalog `ppo_<wydanie>_d<trudność>_s<ziarno>` (nazwę zmienia `--name`). Ustawienia, polecenie i wersje bibliotek są w jego `config.json`. Pliki `model.zip` i katalogi `tensorboard/` nie trafiają do repozytorium, więc na świeżym klonie model trzeba wytrenować od nowa.

## Stara gra (przed rewizją 2026-12-17)

Wyniki z gry sprzed rewizji środowiska (inna mechanika, inne poziomy trudności i obserwacja), więc nie da się ich porównać z wynikami obecnej gry. Zostały do raportu jako historia.

| ścieżka | zawartość |
|---|---|
| `stara_gra/baseline_v0_5.csv`, `.md` | agenci bazowi starej v0.5 na D1, D2, D3, 30 epizodów, ziarna 5000 do 5029 |
| `stara_gra/baseline_v0_5_val.csv`, `.md` | ci sami agenci na ziarnach walidacyjnych 9000 do 9019, 20 epizodów |
| `stara_gra/ppo_v0_5_d2_s0/`, `s1`, `s2` | trzy treningi PPO po 2 mln kroków: `config.json`, `curve.csv`, `validation.csv`, `eval.csv`, `eval.md` |
| `stara_gra/tuning/` | strojenie hiperparametrów, opis w `stara_gra/tuning/README.md` |

Ścieżki w poleceniach z `stara_gra/tuning/README.md` i w `config.json` treningów są sprzed przeniesienia: dziś te katalogi leżą w `results/stara_gra/`. Wykresy `Raport/fig/stara_gra_krzywa_uczenia.pdf` i `Raport/fig/stara_gra_porownanie_agentow.pdf` powstają z tych plików poleceniem `python -m rl.plots`. Wyniki sprzed przeniesienia dało się wygenerować tylko na starej grze, więc nie ma polecenia odtwarzającego je na obecnych wydaniach.
