import json

from rl.train import main


def test_train_zapisuje_model_i_konfiguracje(tmp_path):
    main(["--steps", "512", "--n-envs", "2", "--n-steps", "64", "--batch-size", "64",
          "--seed", "3", "--out", str(tmp_path)])
    run = tmp_path / "ppo_v0_5_d2_s3"
    cfg = json.loads((run / "config.json").read_text(encoding="utf-8"))
    assert (run / "model.zip").exists()
    assert cfg["seed"] == 3 and cfg["steps_done"] >= 512 and cfg["steps_per_second"] > 0
    assert "--seed 3" in cfg["command"]
    assert any((run / "tensorboard").rglob("events.out.tfevents.*"))
