"""Testy sprawdzianu zgodności ze wzorcem. Uruchom z katalogu głównego repo: python -m pytest analysis/tests"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from analysis.reference import (compare, compare_episodes, configure_reference, episode,  # noqa: E402
                                reference_obs, load_reference)  # noqa: E402
from rl.env import load_release  # noqa: E402


def test_wzorzec_sam_ze_soba():
    ref = load_reference("v0_5")
    configure_reference(ref, "v0_5", 2)
    a = episode(ref, "v0_5", 2, 5000, "heuristic")
    configure_reference(ref, "v0_5", 2)
    b = episode(ref, "v0_5", 2, 5000, "heuristic")
    assert a == b
    assert math.isfinite(a["ret"])
    assert a["obs_trace"]


def test_compare_wykrywa_rozbieznosc(monkeypatch):
    load_release("v0_1")
    config = sys.modules["basketball_dodger_v0_1.config"]
    monkeypatch.setitem(config.REWARDS, "make_2", 2.0)
    assert compare("v0_1", [2], [5000], ["heuristic"])


def _wynik(**zmiany):
    w = dict(ret=1.0, ticks=10, score=1, hearts=3, stats=dict(shots=1, swishes=0),
             obs_trace=[(0, [0.0, 0.5])])
    w.update(zmiany)
    return w


def test_nan_jest_rozbieznoscia():
    nazwy = ["a", "b"]
    assert not compare_episodes(_wynik(), _wynik(), nazwy, nazwy)
    assert compare_episodes(_wynik(ret=float("nan")), _wynik(), nazwy, nazwy)
    assert compare_episodes(_wynik(obs_trace=[(0, [0.0, float("nan")])]), _wynik(), nazwy, nazwy)


def test_brakujacy_klucz_stats_w_repo():
    nazwy = ["a", "b"]
    repo = _wynik(stats=dict(shots=1))
    assert any("swishes" in x for x in compare_episodes(repo, _wynik(), nazwy, nazwy))
    # klucz tylko w repo wolno pominąć
    assert not compare_episodes(_wynik(), repo, nazwy, nazwy)


def test_zero_epizodow_to_rozbieznosc():
    assert compare("v0_1", [2], [], ["heuristic"])
    assert compare("v0_1", [], [5000], ["heuristic"])
    assert compare("v0_1", [2], [5000], [])


def test_wave_chasers_wzorca_jak_w_rundach_ppo():
    ref = load_reference("v0_4")
    configure_reference(ref, "v0_4", 2)
    g = ref.game.Game(2, 5000)
    names = list(ref.game.OBS_NAMES)
    agent = ref.baselines.AGENTS["evader"](5000)
    raw_nonzero = False
    for _ in range(600):
        obs, _, terminated, truncated, _ = g.step(agent.act(g))
        got = reference_obs(g, names, obs)[names.index("wave_chasers")]
        assert got == min(1.0, len(g.wave_hit()) / 10)
        raw_nonzero |= got > 0
        if terminated or truncated:
            break
    assert raw_nonzero
