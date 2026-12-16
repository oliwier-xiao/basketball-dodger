"""rl/evaluate.py musi dawać ten sam CSV co evaluate.py wydania. Uruchom: python -m pytest rl/tests"""
import csv
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RELEASES = ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5")
ARGS = ["--episodes", "3", "--difficulties", "1,3", "--seed0", "5000"]


def run(args, cwd, csv_path):
    subprocess.run([sys.executable, *args, *ARGS, "--csv", str(csv_path)],
                   cwd=cwd, check=True, capture_output=True, text=True)
    return csv_path.read_bytes()


@pytest.mark.parametrize("release", RELEASES)
def test_baselines_match_release_evaluate(release, tmp_path):
    """Wszyscy agenci bazowi wydania, bajt w bajt ten sam CSV co oryginalny skrypt."""
    original = run(["evaluate.py"], ROOT / release, tmp_path / "orig.csv")
    wrapped = run(["-m", "rl.evaluate", "--release", release], ROOT, tmp_path / "rl.csv")
    assert wrapped == original


def test_model_evaluation_writes_same_columns(tmp_path):
    from stable_baselines3 import PPO

    sys.path.insert(0, str(ROOT))
    from rl.env import BasketballDodgerEnv

    model = PPO("MlpPolicy", BasketballDodgerEnv("v0_5", 2), n_steps=64, batch_size=64,
                n_epochs=1, seed=0, device="cpu")
    model.learn(total_timesteps=64)
    model.save(tmp_path / "ppo")
    run(["-m", "rl.evaluate", "--release", "v0_5", "--model", str(tmp_path / "ppo.zip")],
        ROOT, tmp_path / "model.csv")
    run(["evaluate.py", "--agents", "heuristic"], ROOT / "v0_5", tmp_path / "orig.csv")
    with open(tmp_path / "model.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with open(tmp_path / "orig.csv", encoding="utf-8") as f:
        header = next(csv.reader(f))
    assert list(rows[0]) == header
    assert {r["agent"] for r in rows} == {"ppo"}
    assert [int(r["seed"]) for r in rows] == [5000, 5001, 5002] * 2
