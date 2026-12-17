"""Testy sprawdzianu zgodności ze wzorcem. Uruchom z katalogu głównego repo: python -m pytest analysis/tests"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from analysis.reference import (compare, compare_episodes, configure_reference, episode,  # noqa: E402
                                reference_obs, reference_crown_point, reference_far_hoop_point,
                                load_reference)  # noqa: E402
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


def test_korona_wzorca_ma_nowy_algorytm():
    """Wzorzec v0_4 i v0_5 dostaje pozycję korony z nowego algorytmu, nie ostatnie losowanie."""
    for release in ("v0_4", "v0_5"):
        ref = load_reference(release)
        configure_reference(ref, release, 2)
        assert ref.game.Game._crown_point is reference_crown_point
        cfg = ref.config
        for seed in range(100):
            g = ref.game.Game(2, seed)
            g.px, g.py = cfg.W / 2, cfg.H / 2
            g.hoop.x, g.hoop.y = 60.0, 60.0
            x, y = g._crown_point()
            # stary fallback często lądował przy koszu, nowy trzyma co najmniej 100 px
            assert math.hypot(x - 60.0, y - 60.0) >= 100.0


def test_korona_wzorca_zgodna_z_repo():
    for release in ("v0_4", "v0_5"):
        ref = load_reference(release)
        configure_reference(ref, release, 2)
        repo = load_release(release)
        for seed in range(50):
            a, b = ref.game.Game(2, seed), repo.Game(2, seed)
            for g in (a, b):
                g.px, g.py = 320.0, 200.0
                g.hoop.x, g.hoop.y = 60.0, 60.0
            assert a._crown_point() == b._crown_point()


def test_wzorzec_ma_regule_obreczy_z_dala_od_gracza():
    for release in ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5"):
        ref = load_reference(release)
        configure_reference(ref, release, 2)
        assert ref.game.Game._far_hoop_point is reference_far_hoop_point
        cfg = ref.config
        for seed in range(30):
            g = ref.game.Game(2, seed)
            g.spawn_timer = 1e9
            g.chasers.clear()
            g.invuln = 1e9
            g.px, g.py = 60.0, 60.0
            g.hoop.x, g.hoop.y = 200.0, 300.0
            if getattr(g, "next_hoop", None) is not None:       # v0_5: podgląd 240 px od obręczy
                g.next_hoop = g._random_point(200.0, 300.0, 240.0)
            g._hoop_done()
            for _ in range(300):
                if g.hoop is not None:
                    break
                g.tick(0, 0)
            assert math.hypot(g.hoop.x - 60.0, g.hoop.y - 60.0) >= 330.0
            assert math.hypot(g.hoop.x - 200.0, g.hoop.y - 300.0) >= 240.0
            assert cfg.HOOP_MARGIN <= g.hoop.x <= cfg.W - cfg.HOOP_MARGIN


def test_obrecz_wzorca_zgodna_z_repo():
    for release in ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5"):
        ref = load_reference(release)
        configure_reference(ref, release, 2)
        repo = load_release(release)
        for seed in range(60):
            a, b = ref.game.Game(2, seed), repo.Game(2, seed)
            for g in (a, b):
                g.px, g.py = (320.0, 200.0) if seed % 2 else (60.0, 60.0)   # nieosiągalne i osiągalne 330 px
            assert a._far_hoop_point(100.0, 100.0) == b._far_hoop_point(100.0, 100.0)
            assert a.rng.random() == b.rng.random()                           # to samo zużycie losowań


def test_podglad_wzorca_v05_przelosowany_jak_w_repo():
    ref = load_reference("v0_5")
    configure_reference(ref, "v0_5", 2)
    repo = load_release("v0_5")
    for seed in range(60):
        a, b = ref.game.Game(2, seed), repo.Game(2, seed)
        assert (a.hoop.x, a.hoop.y) == (b.hoop.x, b.hoop.y) and a.next_hoop == b.next_hoop
        for g in (a, b):
            g.px, g.py = g.next_hoop[0] + 20.0, g.next_hoop[1]               # gracz przy podglądzie
            g._hoop_done()
        assert a.next_hoop == b.next_hoop
