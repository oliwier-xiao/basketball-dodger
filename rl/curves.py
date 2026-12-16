"""Krzywa uczenia z logów TensorBoarda do pliku curve.csv.

    python -m rl.curves results/ppo_v0_5_d2_s0 results/ppo_v0_5_d2_s1

train.py zapisuje curve.csv sam po treningu. Ten skrypt jest dla katalogów, które mają
tylko tensorboard/, czyli starszych treningów i treningów przerwanych w połowie.

Jeden wiersz to jeden rollout (n_envs * n_steps kroków, domyślnie 1024).
ep_return to średni zwrot z ostatnich 100 epizodów (rollout/ep_rew_mean z SB3).
score i seconds (czas życia) to średnie z epizodów zakończonych w danym rolloucie,
więc skaczą mocniej, a gdy żaden epizod się nie skończył, pole jest puste.
"""
import argparse
import csv
from pathlib import Path

from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

# kolumna w CSV -> tag w TensorBoardzie
TAGS = {"ep_return": "rollout/ep_rew_mean", "score": "game/score", "seconds": "game/seconds"}


def latest_run(result_dir):
    """Najnowszy podkatalog tensorboard/ppo_N (SB3 numeruje kolejne uruchomienia)."""
    runs = list((Path(result_dir) / "tensorboard").glob("ppo_*"))
    if not runs:
        raise FileNotFoundError(f"brak logów TensorBoarda w {result_dir}")
    return max(runs, key=lambda p: int(p.name.rsplit("_", 1)[1]))


def export_curve(tb_run_dir, csv_path):
    """Zapisuje krzywą z jednego uruchomienia i zwraca liczbę wierszy."""
    events = EventAccumulator(str(tb_run_dir), size_guidance={"scalars": 0})  # 0: bez próbkowania
    events.Reload()
    logged = events.Tags()["scalars"]
    series = {col: {e.step: round(e.value, 3) for e in events.Scalars(tag)} if tag in logged else {}
              for col, tag in TAGS.items()}
    steps = sorted(set().union(*series.values()))
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["steps", *TAGS])
        for step in steps:
            w.writerow([step, *(series[col].get(step, "") for col in TAGS)])
    return len(steps)


def main():
    ap = argparse.ArgumentParser(description="Krzywe uczenia z TensorBoarda do CSV")
    ap.add_argument("dirs", nargs="+", help="katalogi wyników z podkatalogiem tensorboard/")
    args = ap.parse_args()
    for d in args.dirs:
        rows = export_curve(latest_run(d), Path(d) / "curve.csv")
        print(f"{Path(d) / 'curve.csv'}: {rows} wierszy")


if __name__ == "__main__":
    main()
