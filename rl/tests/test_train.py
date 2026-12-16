import csv
import json

import torch
from stable_baselines3 import PPO

from rl.curves import export_curve, latest_run
from rl.train import main

SHORT = ["--steps", "512", "--n-envs", "2", "--n-steps", "64", "--batch-size", "64", "--seed", "3"]


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_train_zapisuje_model_i_konfiguracje(tmp_path):
    main([*SHORT, "--eval-every", "200", "--eval-episodes", "2", "--out", str(tmp_path)])
    run = tmp_path / "ppo_v0_5_d2_s3"
    cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
    assert (run / "model.zip").exists()
    assert cfg["seed"] == 3 and cfg["steps_done"] >= 512 and cfg["steps_per_second"] > 0
    assert "--seed 3" in cfg["command"]
    assert any((run / "tensorboard").rglob("events.out.tfevents.*"))

    # rollout to 128 kroków: próg 200 mija przy 256, a druga ocena jest na końcu treningu
    assert [int(r["steps"]) for r in read_csv(run / "validation.csv")] == [256, 512]

    curve = read_csv(run / "curve.csv")
    assert list(curve[0]) == ["steps", "ep_return", "score", "seconds"]
    assert curve[-1]["steps"] == "512"
    # skrypt rl.curves odtwarza ten sam plik z samych logów
    export_curve(latest_run(run), tmp_path / "again.csv")
    assert (tmp_path / "again.csv").read_bytes() == (run / "curve.csv").read_bytes()


def test_ocena_walidacyjna_nie_zmienia_treningu(tmp_path):
    main([*SHORT, "--eval-every", "128", "--eval-episodes", "2", "--name", "z", "--out", str(tmp_path)])
    main([*SHORT, "--eval-every", "0", "--name", "bez", "--out", str(tmp_path)])
    assert not (tmp_path / "bez" / "validation.csv").exists()
    a, b = (PPO.load(tmp_path / n / "model.zip", device="cpu").policy.state_dict() for n in ("z", "bez"))
    assert all(torch.equal(a[k], b[k]) for k in a)
