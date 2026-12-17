"""Testy wrappera Gymnasium. Uruchom z katalogu głównego repo: python -m pytest rl/tests"""
import importlib
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from rl.env import RELEASES, BasketballDodgerEnv, load_release  # noqa: E402


def run_episode(env, seed, action_seed, reset_seed=True):
    """Pełny epizod z akcjami z ustalonego generatora. Zwraca listę kroków do porównania."""
    obs, info = env.reset(seed=seed) if reset_seed else env.reset()
    rng = np.random.default_rng(action_seed)
    trace = [(obs.tobytes(), info["game_seed"])]
    while True:
        action = rng.integers(0, env.action_space.nvec)
        obs, reward, terminated, truncated, info = env.step(action)
        trace.append((obs.tobytes(), reward, terminated, truncated, info["score"], info["hearts"]))
        if terminated or truncated:
            return trace


@pytest.mark.parametrize("release", RELEASES)
def test_same_seed_same_episode(release):
    a = run_episode(BasketballDodgerEnv(release, 3), seed=123, action_seed=0)
    b = run_episode(BasketballDodgerEnv(release, 3), seed=123, action_seed=0)
    assert a == b


@pytest.mark.parametrize("release", RELEASES)
def test_different_seed_different_episode(release):
    a = run_episode(BasketballDodgerEnv(release, 3), seed=123, action_seed=0)
    b = run_episode(BasketballDodgerEnv(release, 3), seed=124, action_seed=0)
    assert a != b


def test_reset_without_seed_is_reproducible_after_seeding():
    """Kolejne reset() bez ziarna biorą ziarno gry z np_random, więc cały ciąg epizodów się powtarza."""
    traces = []
    for _ in range(2):
        env = BasketballDodgerEnv("v0_5", 2)
        env.reset(seed=7)
        traces.append([run_episode(env, None, action_seed=i, reset_seed=False) for i in range(3)])
    assert traces[0] == traces[1]
    game_seeds = [t[0][1] for t in traces[0]]
    assert len(set(game_seeds)) == 3


def test_reset_without_seed_always_seeds_game():
    env = BasketballDodgerEnv("v0_5", 2)
    _, info = env.reset()
    assert isinstance(info["game_seed"], int)
    assert env.game.seed == info["game_seed"]


@pytest.mark.parametrize("release", RELEASES)
def test_seed_matches_raw_game(release):
    """reset(seed=s) daje ten sam epizod co Game(d).reset(s) w evaluate.py wydania."""
    env = BasketballDodgerEnv(release, 2)
    game = load_release(release).Game(2)
    obs, _ = env.reset(seed=5000)
    assert np.array_equal(obs, np.asarray(game.reset(5000), dtype=np.float32))
    rng = np.random.default_rng(1)
    for _ in range(300):
        action = rng.integers(0, env.action_space.nvec)
        obs, reward, terminated, truncated, _ = env.step(action)
        raw_obs, raw_reward, raw_te, raw_tr, _ = game.step(action)
        assert np.array_equal(obs, np.asarray(raw_obs, dtype=np.float32))
        assert (reward, terminated, truncated) == (raw_reward, raw_te, raw_tr)
        if terminated or truncated:
            break


@pytest.mark.parametrize("release", RELEASES)
@pytest.mark.parametrize("difficulty", [1, 2, 3])
def test_observations_within_space(release, difficulty):
    """Agent losowy i heurystyczny, po 5 pełnych epizodów: każda obserwacja mieści się w Box."""
    env = BasketballDodgerEnv(release, difficulty)
    agents = importlib.import_module(f"basketball_dodger_{release}.baselines").AGENTS
    for name in ("random", "heuristic"):
        for ep in range(5):
            obs, _ = env.reset(seed=200 + ep)
            agent = agents[name](ep)
            while True:
                assert env.observation_space.contains(obs), (name, ep, _out_of_range(env, obs))
                obs, _, terminated, truncated, _ = env.step(agent.act(env.game))
                if terminated or truncated:
                    break
            assert env.observation_space.contains(obs), (name, ep, _out_of_range(env, obs))


def _out_of_range(env, obs):
    space = env.observation_space
    return {n: float(v) for n, v, lo, hi in zip(env.obs_names, obs, space.low, space.high)
            if not (lo <= v <= hi) or not np.isfinite(v)}


def test_releases_load_side_by_side():
    """Pakiety o tej samej nazwie z różnych wydań nie nadpisują się nawzajem."""
    sizes = {r: BasketballDodgerEnv(r).observation_space.shape[0] for r in RELEASES}
    assert sizes == {"v0_1": 19, "v0_2": 20, "v0_3": 30, "v0_4": 38, "v0_5": 42}
    assert load_release("v0_1").C.RELEASE == "v0.1"
    assert load_release("v0_5").C.RELEASE == "v0.5"
    assert load_release("v0_3").__name__ == "basketball_dodger_v0_3.game"


def test_release_and_difficulty_validation():
    assert BasketballDodgerEnv("v0.3").release == "v0_3"
    assert BasketballDodgerEnv(4).release == "v0_4"
    with pytest.raises(ValueError):
        BasketballDodgerEnv("v0_6")
    with pytest.raises(ValueError):
        BasketballDodgerEnv("v0_5", difficulty=4)


def test_step_before_reset_fails():
    with pytest.raises(RuntimeError):
        BasketballDodgerEnv("v0_5").step((0, 0))


@pytest.mark.parametrize("release", RELEASES)
def test_gymnasium_env_checker(release):
    from gymnasium.utils.env_checker import check_env
    check_env(BasketballDodgerEnv(release, 2), skip_render_check=True)


def test_stable_baselines3_smoke():
    """SB3 akceptuje środowisko i PPO przechodzi krótki trening."""
    from stable_baselines3 import PPO
    from stable_baselines3.common.env_checker import check_env

    env = BasketballDodgerEnv("v0_5", 2)
    check_env(env, warn=False)
    model = PPO("MlpPolicy", env, n_steps=128, batch_size=64, n_epochs=1, seed=0, device="cpu")
    model.learn(total_timesteps=256)
    action, _ = model.predict(env.reset(seed=1)[0], deterministic=True)
    assert env.action_space.contains(action)
