"""Start z tłumu w wrapperze. Uruchom z katalogu głównego repo: python -m pytest rl/tests"""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from rl.env import BasketballDodgerEnv, episode_reward_parts  # noqa: E402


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


@pytest.mark.parametrize("release", ["v0_1", "v0_2", "v0_3"])
def test_crowd_bez_bota_bez_korony(release):
    with pytest.raises(ValueError, match="bez korony"):
        BasketballDodgerEnv(release, 2).reset(seed=7000, options={"crowd_t0": 60})


def test_crowd_v0_4_przewija_heurystyka_bez_korony():
    env = BasketballDodgerEnv("v0_4", 2)
    _, info = env.reset(seed=7000, options={"crowd_t0": 60})
    g = env.game
    assert g.ticks * env.config.DT >= 60 and g.hearts == 3 and not (g.terminated or g.truncated)
    assert info["crowd_t0"] == 60 and info["crowd_base"]["ticks"] == g.ticks


def test_crowd_t0_zero_wymusza_start_od_zera():
    env = BasketballDodgerEnv("v0_5", 2, crowd_p=1.0)
    _, info = env.reset(seed=7000, options={"crowd_t0": 0})
    assert env.game.ticks == 0 and info["crowd_t0"] == 0.0


def test_wyniki_epizodu_licza_sie_od_startu_agenta():
    """Callback treningu odejmuje info["crowd_base"], więc czas i wyniki nie zawierają przewijania."""
    env = BasketballDodgerEnv("v0_5", 2)
    _, info = env.reset(seed=7000, options={"crowd_t0": 70})
    base = info["crowd_base"]
    assert base["ticks"] >= 70 * 60 and set(base["stats"]) == set(env.game.stats)
    for _ in range(5):
        _, _, _, _, info = env.step((0, 0))
    seconds = (info["ticks"] - info["crowd_base"]["ticks"]) * env.config.DT
    assert seconds == pytest.approx(5 * env.config.FRAME_SKIP * env.config.DT)
    assert info["crowd_base"]["stats"]["makes"] <= info["stats"]["makes"]
    _, info = env.reset(seed=7000)
    assert info["crowd_base"] == dict(score=0, ticks=0, stats={}, reward_parts={})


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


def test_czesci_nagrody_licza_sie_od_startu_agenta():
    env = BasketballDodgerEnv("v0_5", 2)
    _, info = env.reset(seed=7000, options={"crowd_t0": 70})
    assert info["crowd_base"]["reward_parts"] == env.game.reward_parts
    total = 0.0
    for _ in range(40):
        _, r, terminated, truncated, info = env.step((0, 0))
        total += r
        if terminated or truncated:
            break
    parts = episode_reward_parts(info)
    assert sum(parts.values()) == pytest.approx(total)
    assert set(parts) == set(info["reward_parts"])
    _, info = env.reset(seed=7000)
    assert episode_reward_parts(info) == info["reward_parts"]
