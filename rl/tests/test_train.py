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


def test_flaga_crowd_p_wlacza_start_z_tlumu(tmp_path):
    main([*SHORT, "--eval-every", "0", "--crowd-p", "1.0", "--out", str(tmp_path)])
    cfg = json.loads((tmp_path / "ppo_v0_5_d2_s3" / "config.json").read_text(encoding="utf-8"))
    assert cfg["crowd_p"] == 1.0 and cfg["steps_done"] >= 512


def test_init_model_startuje_z_wag_po_bc(tmp_path):
    from rl.bc import main as bc

    bc(["--episodes", "1", "--epochs", "1", "--out", str(tmp_path / "bc")])
    start = PPO.load(tmp_path / "bc" / "bc_model.zip", device="cpu").policy.state_dict()
    # learning_rate 0: po treningu wagi muszą zostać takie jak po BC
    main([*SHORT, "--eval-every", "0", "--learning-rate", "0",
          "--init-model", str(tmp_path / "bc" / "bc_model.zip"), "--out", str(tmp_path)])
    end = PPO.load(tmp_path / "ppo_v0_5_d2_s3" / "model.zip", device="cpu").policy.state_dict()
    assert all(torch.equal(start[k], end[k]) for k in start)


def test_frame_stack_trenuje_i_ocenia(tmp_path):
    import subprocess
    import sys

    from rl.env import ROOT

    main([*SHORT, "--eval-every", "256", "--eval-episodes", "1", "--frame-stack", "2", "--out", str(tmp_path)])
    run = tmp_path / "ppo_v0_5_d2_s3"
    assert PPO.load(run / "model.zip", device="cpu").observation_space.shape == (84,)
    assert [int(r["steps"]) for r in read_csv(run / "validation.csv")] == [256, 512]
    cmd = [sys.executable, "-m", "rl.evaluate", "--model", str(run / "model.zip"), "--frame-stack", "2",
           "--episodes", "1", "--difficulties", "2", "--csv", str(tmp_path / "e.csv")]
    subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
    assert len(read_csv(tmp_path / "e.csv")) == 1


def test_statystyki_gry_przy_tlumie_licza_sie_od_startu_agenta(tmp_path):
    main([*SHORT, "--eval-every", "0", "--crowd-p", "1.0", "--out", str(tmp_path)])
    curve = read_csv(tmp_path / "ppo_v0_5_d2_s3" / "curve.csv")
    seconds = [float(r["seconds"]) for r in curve if r["seconds"]]
    assert all(0 < s < 50 for s in seconds)  # t0 to 50 do 90 s, więc nie wchodzi do czasu epizodu
