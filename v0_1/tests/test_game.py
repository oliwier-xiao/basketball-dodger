"""Testy brzegowe środowiska. Uruchom: python -m pytest tests  albo  python tests/test_game.py"""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from basketball_dodger import config as C  # noqa: E402
from basketball_dodger.baselines import AGENTS  # noqa: E402
from basketball_dodger.game import OBS_NAMES, OBS_SIZE, Chaser, Game  # noqa: E402
from basketball_dodger.game import Hoop  # noqa: E402


def land(g):
    """Puść piłkę i poczekaj, aż doleci."""
    for _ in range(200):
        if g.ball is None:
            return
        g.tick(0, 0)
    raise AssertionError("piłka nie doleciała")


def play(game, agent, limit=100_000):
    total = 0.0
    for _ in range(limit):
        _, r, te, tr, _ = game.step(agent.act(game))
        total += r
        if te or tr:
            return total
    raise AssertionError("epizod się nie skończył")


def test_obs_shape_and_range():
    g = Game(2, seed=1)
    obs = g.reset(1)
    assert len(obs) == OBS_SIZE == len(OBS_NAMES)
    agent = AGENTS["random"](1)
    for _ in range(3000):
        obs, _, te, tr, _ = g.step(agent.act(g))
        assert all(-1.5 <= v <= 1.5 and math.isfinite(v) for v in obs)
        if te or tr:
            g.reset()


def test_same_seed_same_episode():
    a, b = Game(3, seed=7), Game(3, seed=7)
    ra, rb = play(a, AGENTS["heuristic"](7)), play(b, AGENTS["heuristic"](7))
    assert ra == rb and a.score == b.score and a.ticks == b.ticks


def test_invalid_action_rejected():
    g = Game(1, seed=0)
    for bad in [(9, 0), (-1, 0), (0, 2)]:
        try:
            g.step(bad)
        except ValueError:
            continue
        raise AssertionError(f"akcja {bad} przeszła")


def test_wall_clamps_player():
    g = Game(1, seed=0)
    g.chasers.clear()
    g.spawn_timer = 1e9
    for _ in range(200):
        g.step((7, 0))  # w lewo
    assert g.px == C.R_PLAYER


def test_zero_hearts_terminates():
    g = Game(1, seed=0)
    g.hearts = 1
    g.chasers = [Chaser(g.px + 5, g.py, False)]
    _, r, te, tr, _ = g.step((0, 0))
    assert te and not tr and g.hearts == 0 and r <= C.REWARDS["heart_lost"] + 0.1


def test_truncation_at_step_limit():
    g = Game(1, seed=0)
    g.spawn_timer = 1e9
    g.invuln = 1e9
    steps = 0
    while True:
        _, _, te, tr, _ = g.step((0, 0))
        steps += 1
        if te or tr:
            break
    assert tr and not te and steps == C.MAX_STEPS


def test_hoop_expiry_penalised():
    g = Game(1, seed=0)
    g.spawn_timer = 1e9
    g.hoop.time = C.DT
    g.tick(0, 0)
    assert g.stats["expired"] == 1 and g.reward_parts["hoop_expired"] == C.REWARDS["hoop_expired"]


def test_close_shot_scores_two():
    g = Game(1, seed=0)
    g.px, g.py = g.hoop.x + 30, g.hoop.y
    g.tick(0, 1)
    hoop = g.hoop
    assert g.ball is not None and g.hoop is hoop and g.score == 0   # piłka w locie, obręcz jeszcze stoi
    land(g)
    assert g.score == 2 and g.stats["makes"] == 1 and g.hoop is not hoop


def test_baselines_finish_episodes():
    for name in AGENTS:
        play(Game(2, seed=3), AGENTS[name](3))


def test_per_tick_zero():
    assert C.REWARDS["per_tick"] == 0
    assert C.REWARDS["hoop_expired"] == -0.1


def test_spawn_przy_suficie_odnawia_timer():
    g = Game(2, seed=0)
    g.hoop.time = 1e9
    g.chasers = [Chaser(5.0, 5.0, False) for _ in range(g.ceiling())]
    g.spawn_timer = C.DT / 2
    g.tick(0, 0)
    assert len(g.chasers) == g.ceiling()
    assert g.spawn_timer == g.spawn_interval()


def test_sufit_rosnie():
    g = Game(2, seed=0)
    for sekundy, oczekiwany in [(0, 6), (14.99, 6), (15.0, 7), (10_000, 25)]:
        g.ticks = round(sekundy * 60)
        assert g.ceiling() == oczekiwany, sekundy


def test_spawn_interval_ramp():
    g = Game(2, seed=0)
    g.ticks = 0
    assert math.isclose(g.spawn_interval(), 5.5)
    g.ticks = 90 * 60
    assert math.isclose(g.spawn_interval(), 2.75)
    g.ticks = 1000 * 60
    assert math.isclose(g.spawn_interval(), 2.75)


def test_monotonicznosc_trudnosci():
    rosnace = ("chasers", "fast_share")
    malejace = ("spawn_every", "grow", "ramp_min", "ramp_t")
    for lekki, trudny in [(1, 2), (2, 3)]:
        a, b = C.DIFFICULTIES[lekki], C.DIFFICULTIES[trudny]
        for k in rosnace:
            assert b[k] >= a[k], (k, lekki, trudny)
        for k in malejace:
            assert b[k] <= a[k], (k, lekki, trudny)


def test_chaser_pamieta_tick_urodzenia():
    g = Game(1, seed=0)
    g.chasers.clear()
    g.ticks = 500
    g.spawn_timer = C.DT / 2
    g.tick(0, 0)
    assert len(g.chasers) == 1 and g.chasers[0].born == 501


def test_brak_bonka():
    g = Game(1, seed=0)
    g.spawn_timer = 1e9
    g.px, g.py = 320.0, 200.0
    g.hoop.x, g.hoop.y = g.px + 30, g.py
    mook = Chaser(g.px - 50, g.py, False)
    g.chasers = [mook]
    g.tick(0, 1)
    land(g)
    assert g.stats["makes"] == 1
    assert mook in g.chasers and g.stats["bonks"] == 0
    assert "bonk" not in g.reward_parts


def respawn_at(g, px, py, old=(200.0, 300.0), preview_set=False):
    """Gracz stoi w (px, py), obręcz stoi w old i znika. Zwraca pozycję nowej obręczy po jej pojawieniu się.

    W v0.5 podgląd (g.next_hoop) zostaje, jaki jest; jeśli go nie ma w teście, losuję go jak gra, 240 px od old.
    """
    g.spawn_timer = 1e9
    g.chasers.clear()
    g.invuln = 1e9
    g.px, g.py = px, py
    g.hoop = Hoop(old[0], old[1], 5.0)
    if g.next_hoop is not None and not preview_set:
        g.next_hoop = g._random_point(old[0], old[1], C.NEXT_MIN_DIST)
    g._hoop_done()
    for _ in range(300):                # v0.3+ czeka HOOP_GAP, v0.1 i v0.2 spawnują od razu
        if g.hoop is not None:
            break
        g.tick(0, 0)
    assert g.hoop is not None
    return g.hoop.x, g.hoop.y


def test_next_hoop_far_from_player_and_old_hoop():
    for seed in range(40):
        g = Game(2, seed=seed)
        x, y = respawn_at(g, 60.0, 60.0)
        assert math.hypot(x - 60.0, y - 60.0) >= C.HOOP_PLAYER_DIST == 330.0
        assert math.hypot(x - 200.0, y - 300.0) >= C.NEXT_MIN_DIST == 240.0
        assert C.HOOP_MARGIN <= x <= C.W - C.HOOP_MARGIN and C.HOOP_MARGIN <= y <= C.H - C.HOOP_MARGIN


def test_next_hoop_rule_uses_player_position_at_hit_time():
    for seed in range(40):
        g = Game(2, seed=seed)
        x, y = respawn_at(g, C.W - 60.0, C.H - 60.0, old=(400.0, 100.0))
        assert math.hypot(x - (C.W - 60.0), y - (C.H - 60.0)) >= C.HOOP_PLAYER_DIST
        assert math.hypot(x - 400.0, y - 100.0) >= C.NEXT_MIN_DIST


def test_next_hoop_infeasible_returns_best_candidate():
    """Gracz w środku areny: 330 px nie da się osiągnąć, wynik ma wynik >= każdego kandydata."""
    cx, cy = C.W / 2, C.H / 2
    for seed in range(20):
        g = Game(2, seed=seed)
        g.px, g.py = cx, cy
        rng = copy.deepcopy(g.rng)
        cands = []
        for _ in range(C.HOOP_TRIES):
            x = C.HOOP_MARGIN + rng.random() * (C.W - 2 * C.HOOP_MARGIN)
            y = C.HOOP_MARGIN + rng.random() * (C.H - 2 * C.HOOP_MARGIN)
            cands.append((min(math.hypot(x - cx, y - cy) / C.HOOP_PLAYER_DIST,
                              math.hypot(x - cx, y - cy) / C.NEXT_MIN_DIST), x, y))
        x, y = g._far_hoop_point(cx, cy)
        score = min(math.hypot(x - cx, y - cy) / C.HOOP_PLAYER_DIST, math.hypot(x - cx, y - cy) / C.NEXT_MIN_DIST)
        assert score < 1.0
        assert score >= max(s for s, _, _ in cands) - 1e-12
        assert (x, y) in [(cx_, cy_) for _, cx_, cy_ in cands]


def test_first_hoop_keeps_old_rule():
    for diff in (1, 2, 3):
        for seed in range(40):
            g = Game(diff, seed=seed)
            assert math.hypot(g.hoop.x - g.px, g.hoop.y - g.py) >= C.HOOP_MIN_DIST == 220.0


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for n, f in tests:
        f()
        print("ok ", n)
    print(f"{len(tests)} testów zaliczonych")
