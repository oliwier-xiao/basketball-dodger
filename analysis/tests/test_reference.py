"""Testy sprawdzianu zgodności ze wzorcem. Uruchom z katalogu głównego repo: python -m pytest analysis/tests"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from analysis.reference import compare, configure_reference, episode, load_reference  # noqa: E402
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
