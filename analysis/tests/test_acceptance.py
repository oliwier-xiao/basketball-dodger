"""Testy akceptacji: kryteria korony i cache z parametrami. Uruchom z katalogu głównego repo."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest  # noqa: E402

from analysis import acceptance  # noqa: E402


def _wiersze(n, d_ret, ile=12):
    return [dict(n=n, d_ret=d_ret + 0.01 * i, streak=0) for i in range(ile)]


def test_kryterium_n_do_2_pomija_n0():
    zle_n0 = _wiersze(0, 5.0)                      # silnie dodatnie, ale to nie jest n = 1-2
    dobre = _wiersze(1, -0.3) + _wiersze(2, -0.2)
    ok_low, _, lines = acceptance.crown_section("v0_4", zle_n0 + dobre)
    assert ok_low
    assert any("N=24" in x for x in lines)


def test_parametry_zapisane_przy_json(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(acceptance, "run_episodes", lambda *a: calls.append(a) or {})
    monkeypatch.setattr(acceptance, "degen", lambda *a: {})
    monkeypatch.setattr(acceptance, "crown_forks", lambda *a: [])
    monkeypatch.setattr(acceptance, "swish_forks", lambda *a: [])
    monkeypatch.setattr(acceptance, "build_report", lambda *a, **k: "raport")
    argv = ["--out", str(tmp_path), "--episodes", "2", "--crown-states", "2", "--swish-seeds", "2"]
    acceptance.main(argv)
    side = json.loads((tmp_path / "forks_crown_v0_4.params.json").read_text())
    assert side == dict(states=2, seed0=11000, difficulty=2)
    n = len(calls)
    acceptance.main(argv)                          # te same parametry: z cache
    assert len(calls) == n
    acceptance.main(argv + ["--seed0", "8000"])    # inne ziarno: od nowa
    assert len(calls) == n + 1
    with pytest.raises(SystemExit):
        acceptance.main(argv + ["--seed0", "8500", "--report-only"])
