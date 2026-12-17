"""Start PPO z demonstracji. Uruchom z katalogu głównego repo: python -m pytest rl/tests"""
import numpy as np
from stable_baselines3 import PPO

from rl.bc import main


def test_bc_smoke(tmp_path):
    main(["--release", "v0_5", "--difficulty", "2", "--agent", "crown3", "--episodes", "2",
          "--epochs", "1", "--out", str(tmp_path)])
    model = PPO.load(tmp_path / "bc_model.zip", device="cpu")
    assert model.observation_space.shape == (42,)
    demos = np.load(tmp_path / "demos.npz")
    assert len(demos["obs"]) == len(demos["act"]) == len(demos["ret"]) > 0
    action, _ = model.predict(demos["obs"][0], deterministic=True)
    assert len(action) == 2
