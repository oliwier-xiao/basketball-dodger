"""Start z tłumu w wrapperze. Uruchom z katalogu głównego repo: python -m pytest rl/tests"""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from rl.env import BasketballDodgerEnv  # noqa: E402


def test_crowd_t0_przewija():
    env = BasketballDodgerEnv("v0_5", 2)
    obs, info = env.reset(seed=7000, options={"crowd_t0": 70})
    g = env.game
    assert g.ticks * env.config.DT >= 70
    assert g.hearts == env.config.HEARTS == 3
    assert g.invuln == env.config.INVULN_TIME
    assert not (g.terminated or g.truncated)
    assert len(g.chasers) > 0
    assert info["crowd_t0"] == 70
    assert env.observation_space.contains(obs)
    # dalsza gra idzie normalnie
    _, _, terminated, truncated, info = env.step((0, 0))
    assert not (terminated or truncated) and info["crowd_t0"] == 70


def test_crowd_t0_jest_powtarzalne():
    a, b = (BasketballDodgerEnv("v0_5", 2).reset(seed=7001, options={"crowd_t0": 60})[0] for _ in range(2))
    assert np.array_equal(a, b)


def test_crowd_t0_za_dlugi():
    """Bot kończy epizod przed t0 (limit 120 s): czytelny ValueError zamiast pętli albo stanu terminalnego."""
    env = BasketballDodgerEnv("v0_5", 2)
    with pytest.raises(ValueError, match="crowd_t0"):
        env.reset(seed=7000, options={"crowd_t0": 200})


def test_crowd_bez_agenta_plan():
    with pytest.raises(ValueError, match="plan"):
        BasketballDodgerEnv("v0_3", 2).reset(seed=7000, options={"crowd_t0": 60})


def test_crowd_p_zero_bez_przewijania():
    env = BasketballDodgerEnv("v0_5", 2)
    obs, info = env.reset(seed=7000)
    assert env.game.ticks == 0 and info["crowd_t0"] == 0.0
    raw = env.game_module.Game(2)
    assert np.array_equal(obs, np.asarray(raw.reset(7000), dtype=np.float32))


def test_crowd_p_jeden_losuje_start_z_zakresu():
    env = BasketballDodgerEnv("v0_5", 2, crowd_p=1.0, crowd_range=(50.0, 60.0))
    _, info = env.reset(seed=7000)
    assert 50.0 <= info["crowd_t0"] <= 60.0
    assert env.game.ticks * env.config.DT >= info["crowd_t0"]
