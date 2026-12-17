"""Testy narzędzi forków i polityk zdegenerowanych (małe próbki, tylko kształt wyników)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from analysis.degen import degen  # noqa: E402
from analysis.forks import crown_curve, crown_forks, swish_curve, swish_curve_nearest, swish_forks  # noqa: E402


def test_crown_forks_smoke():
    rows = crown_forks("v0_4", 2, 5, 7000, workers=2)
    assert rows
    assert all({"n", "d_ret"} <= set(r) and math.isfinite(r["d_ret"]) for r in rows)
    curve = crown_curve(rows)
    assert list(curve) == ["1", "2", "3", "4", "5", "6", "7", "8-9", "10+"]
    assert sum(v[2] for v in curve.values()) == len(rows)


def test_swish_forks_smoke():
    rows = swish_forks("v0_2", 2, 3, 9000, workers=2)
    assert rows
    assert all({"n110", "d_ret"} <= set(r) for r in rows)
    curve = swish_curve(rows)
    assert list(curve) == ["0", "1", "2", "3+"]
    assert sum(v[2] for v in curve.values()) == len(rows)
    near = swish_curve_nearest(rows)
    assert list(near) == ["0-70", "70-110", "110-150", "150+"]
    assert sum(v[2] for v in near.values()) == len(rows)


def test_degen_smoke():
    res = degen("v0_4", 2, 2, 7000, workers=2)
    assert set(res) == {"tylko korony", "tylko kosze", "zawsze łap od razu", "crown3"}
    assert all(math.isfinite(m) and math.isfinite(s) for m, s in res.values())
