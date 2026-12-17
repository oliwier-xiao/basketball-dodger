"""Strojenie hiperparametrów PPO metodą prób i błędów.

Każda próba to osobny proces rl.train, po którym model jest oceniany na ziarnach walidacyjnych
(9000..9019 przy domyślnych 20 epizodach, inne niż 5000.. z evaluate.py, żeby nie stroić na zbiorze raportowym).
Wiersze trafiają do pliku CSV, kolejne uruchomienia go dopisują. Wyniki strojenia starej gry
(przed rewizją 2026-12-17) leżą w results/stara_gra/tuning/, nowe próby trafiają do results/tuning/.

    python -m rl.tune --grid gamma=0.98,0.99,0.995,0.999 --steps 300000 --seeds 0,1 --tag gamma
"""
import argparse
import csv
import itertools
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from rl.env import ROOT
from rl.evaluate import VALIDATION_SEED0, mean_sd

FIELDS = ["tag", "params", "seed", "steps", "ret", "score", "makes", "hearts_lost", "seconds", "steps_per_second"]


def parse_grid(items):
    """["gamma=0.9,0.99", "n_steps=128"] -> [{"gamma": 0.9, "n_steps": 128}, ...] (iloczyn kartezjański)."""
    keys, values = [], []
    for item in items:
        key, vals = item.split("=", 1)
        keys.append(key)
        values.append(vals.split(";" if key == "net_arch" else ","))
    return [dict(zip(keys, combo)) for combo in itertools.product(*values)]


def flag(key, value):
    # net_arch podaję jako "64 64" (wartości rozdzielone średnikiem w --grid: 64 64;128 128)
    return [f"--{key.replace('_', '-')}", *str(value).split()]


def run(cmd):
    """Uruchamia podproces; przy błędzie pokazuje jego stderr (capture_output ukrywa go domyślnie)."""
    done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{' '.join(cmd)}\n{done.stderr[-2000:]}")


def run_trial(args, params, seed):
    name = f"{args.tag}_" + "_".join(f"{k}{v.replace(' ', 'x')}" for k, v in params.items()) + f"_s{seed}"
    trial = ROOT / args.out / name
    cmd = [sys.executable, "-m", "rl.train", "--release", args.release, "--difficulty", str(args.difficulty),
           "--steps", str(args.steps), "--seed", str(seed), "--name", name, "--out", args.out,
           "--eval-every", "0"]  # próbę ocenia się raz, po treningu
    for k, v in params.items():
        cmd += flag(k, v)
    run(cmd)
    run([sys.executable, "-m", "rl.evaluate", "--release", args.release, "--model", str(trial / "model.zip"),
         "--difficulties", str(args.difficulty), "--episodes", str(args.eval_episodes),
         "--seed0", str(VALIDATION_SEED0), "--csv", str(trial / "eval.csv")])
    with open(trial / "eval.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cfg = json.loads((trial / "config.json").read_text(encoding="utf-8"))
    mean = lambda k: mean_sd([float(r[k]) for r in rows])[0]
    return dict(tag=args.tag, params=json.dumps(params), seed=seed, steps=args.steps, ret=round(mean("ret"), 2),
                score=round(mean("score"), 1), makes=round(mean("makes"), 2),
                hearts_lost=round(mean("hearts_lost"), 2), seconds=round(mean("seconds"), 1),
                steps_per_second=cfg["steps_per_second"])


def main():
    ap = argparse.ArgumentParser(description="Strojenie PPO: siatka wartości, kilka ziaren, ocena na ziarnach walidacyjnych")
    ap.add_argument("--grid", nargs="+", required=True, help="np. gamma=0.98,0.99 ent_coef=0,0.01")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--steps", type=int, default=300_000)
    ap.add_argument("--seeds", default="0,1")
    ap.add_argument("--eval-episodes", type=int, default=20)
    ap.add_argument("--difficulty", type=int, default=2)
    ap.add_argument("--release", default="v0_5")
    ap.add_argument("--jobs", type=int, default=5)
    ap.add_argument("--out", default="results/tuning/runs")
    ap.add_argument("--csv", default="results/tuning/trials.csv")
    args = ap.parse_args()

    seeds = [int(s) for s in args.seeds.split(",")]
    trials = [(p, s) for p in parse_grid(args.grid) for s in seeds]
    path = ROOT / args.csv
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with ThreadPoolExecutor(args.jobs) as pool, open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for row in pool.map(lambda t: run_trial(args, *t), trials):
            w.writerow(row)
            f.flush()
            print(row["params"], "seed", row["seed"], "zwrot", row["ret"], "punkty", row["score"], flush=True)


if __name__ == "__main__":
    main()
