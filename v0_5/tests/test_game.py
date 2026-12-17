"""Testy brzegowe środowiska. Uruchom: python -m pytest tests  albo  python tests/test_game.py"""
import copy
import importlib
import importlib.util
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from basketball_dodger import config as C  # noqa: E402
from basketball_dodger.baselines import AGENTS  # noqa: E402
from basketball_dodger.game import OBS_NAMES, OBS_SIZE, Chaser, Game  # noqa: E402
from basketball_dodger.game import Hoop  # noqa: E402
from basketball_dodger.game import Ball, Crown  # noqa: E402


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
    g.orbiters.clear()
    g.tick(0, 1)   # ładuj jeden tick
    g.tick(0, 0)   # puść
    hoop = g.hoop
    assert g.ball is not None and g.hoop is hoop and g.score == 0   # piłka w locie, obręcz jeszcze stoi
    land(g)
    assert g.score == 2 and g.stats["makes"] == 1 and g.hoop is not hoop


def test_charged_three_pointer():
    g = Game(1, seed=0)
    g.orbiters.clear()
    g.px, g.py = g.hoop.x + 200, g.hoop.y
    if g.px > C.W - C.R_PLAYER:
        g.px = g.hoop.x - 200
    for _ in range(70):                 # ponad 1 s ładowania: pełny zasięg 230 px
        g.tick(0, 1)
    assert g.reach() == C.CHARGE_RANGE_MAX
    g.tick(0, 0)
    land(g)
    assert g.score == 3 and g.stats["threes"] == 1


def test_gap_turns_orbiters_into_chasers():
    g = Game(3, seed=0)
    g.px, g.py = g.hoop.x + 30, g.hoop.y
    g.orbiters[0].x, g.orbiters[0].y = g.hoop.x - 200, g.hoop.y   # daleko, żeby nie ogłuszyć
    g.tick(0, 1)
    g.tick(0, 0)
    land(g)
    assert g.hoop is None and g.gap_left > 0
    g.tick(0, 0)
    assert g.orbiters[0].chasing
    for _ in range(int(C.HOOP_GAP / C.DT) + 2):
        g.tick(0, 0)
    assert g.hoop is not None and not g.orbiters[0].chasing


def test_blocked_line():
    g = Game(1, seed=0)
    h = g.hoop
    g.px, g.py = h.x + 150, h.y
    o = g.orbiters[0]
    o.x, o.y = h.x + 58, h.y
    assert g.line_blocked()
    o.y = h.y + 40
    assert not g.line_blocked()


def test_orbiter_blocks_ball_in_flight():
    g = Game(1, seed=0)
    h = g.hoop
    g.px, g.py = h.x + 150, h.y
    g.ball = Ball(g.px, g.py, h.x, h.y, h, 3)
    o = g.orbiters[0]
    while g.ball is not None:
        o.x, o.y = h.x + 58, h.y            # obrońca stoi w torze lotu
        g.tick(0, 0)
    assert g.stats["blocked"] == 1 and g.score == 0 and g.hoop is h


def test_crown_makes_king_and_chasers_flee():
    g = Game(2, seed=0)
    g.crown_timer = C.DT
    g.tick(0, 0)
    assert g.crown is not None
    g.px, g.py = g.crown.x, g.crown.y
    side = -1 if g.px > C.W / 2 else 1          # mook od strony środka, z dala od ściany
    g.chasers = [Chaser(g.px + side * 100, g.py, False)]   # poza falą n = 1 (R = 70)
    g.tick(0, 0)
    assert g.king > 0 and g.stats["crowns"] == 1
    before = abs(g.chasers[0].x - g.px)
    g.tick(0, 0)
    assert abs(g.chasers[0].x - g.px) > before   # ucieka od gracza


def test_streak_multiplier():
    g = Game(1, seed=0)
    g.orbiters.clear()
    for k in range(1, 5):
        while g.hoop is None:
            g.tick(0, 0)
        g.px, g.py = g.hoop.x + 30, g.hoop.y
        g.tick(0, 1)
        g.tick(0, 0)
        land(g)
        assert g.streak == k
    assert abs(g.multiplier() - min(C.COMBO_MAX, 1 + C.COMBO_STEP * 3)) < 1e-9


def test_next_hoop_becomes_current():
    g = Game(1, seed=0)
    g.orbiters.clear()
    nxt = g.next_hoop
    g.px, g.py = g.hoop.x + 30, g.hoop.y
    g.tick(0, 1)
    g.tick(0, 0)
    land(g)
    while g.hoop is None:
        g.tick(0, 0)
    assert (g.hoop.x, g.hoop.y) == nxt


def test_baselines_finish_episodes():
    for name in AGENTS:
        play(Game(2, seed=3), AGENTS[name](3))


def strzel(g, d, margines, prev_move=0):
    """Ładowany rzut z odległości d, puszczony przy zapasie zasięgu (reach - d) równym margines."""
    g.spawn_timer = 1e9
    g.hoop.time = 1e9
    g.orbiters.clear()
    g.px, g.py = 100.0, 200.0
    g.hoop.x, g.hoop.y = g.px + d, g.py
    g.charge = (d + margines - C.SHOT_RANGE) / (C.CHARGE_RANGE_MAX - C.SHOT_RANGE)
    assert 0.0 <= g.charge <= 1.0
    g.charging = True
    g.prev_move = prev_move
    g.tick(0, 0)
    land(g)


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


def test_swish_tylko_za_trzy():
    g = Game(2, seed=0)
    strzel(g, 75.0, 23.0)          # 2 pkt, zapas 23 px mieści się w oknie, ale swish jest tylko za trójkę
    assert g.stats["makes"] == 1 and g.stats["swishes"] == 0
    g = Game(2, seed=0)
    strzel(g, 150.0, 10.0)
    assert g.stats["makes"] == 1 and g.stats["threes"] == 1 and g.stats["swishes"] == 1
    assert g.reward_parts["swish"] == C.REWARDS["swish"]


def test_okno_swisha_w_ruchu():
    g = Game(2, seed=0)
    strzel(g, 150.0, 20.0, prev_move=0)      # stojąc okno ma 25 px
    assert g.stats["swishes"] == 1
    g = Game(2, seed=0)
    strzel(g, 150.0, 20.0, prev_move=3)      # po ruchu okno ma 15 px
    assert g.stats["makes"] == 1 and g.stats["swishes"] == 0


def test_prev_move_to_ruch_z_poprzedniego_kroku():
    g = Game(1, seed=0)
    g.spawn_timer = 1e9
    g.hoop.time = 1e9
    assert g.prev_move == 0
    g.step((3, 0))
    assert g.prev_move == 0 and g.last_move == 3     # w ticku kroku 1 liczy się ruch kroku 0
    g.step((0, 0))
    assert g.prev_move == 3 and g.last_move == 0
    g.step((0, 0))
    assert g.prev_move == 0


def test_rim_out():
    g = Game(2, seed=0)
    strzel(g, 150.0, 61.0)
    assert g.stats["makes"] == 0 and g.stats["rim_outs"] == 1 and g.stats["airballs"] == 0
    assert g.reward_parts["rim_out"] == C.REWARDS["rim_out"] == -0.05


def test_bonk_najblizszego_przy_swishu():
    g = Game(2, seed=0)
    g.invuln = 1e9
    bliski, daleki = Chaser(100.0 - 40.0, 200.0, False), Chaser(100.0 - 80.0, 200.0, False)
    g.chasers = [daleki, bliski]
    strzel(g, 150.0, 10.0)
    assert g.stats["swishes"] == 1 and g.stats["bonks"] == 1
    assert bliski not in g.chasers and daleki in g.chasers
    assert g.reward_parts["bonk"] == C.REWARDS["bonk"]


def test_bonk_poza_promieniem():
    g = Game(2, seed=0)
    g.invuln = 1e9
    daleki = Chaser(100.0 - 150.0, 200.0, False)   # w trakcie lotu piłki zbliża się o około 24 px
    g.chasers = [daleki]
    strzel(g, 150.0, 10.0)
    assert g.stats["swishes"] == 1 and g.stats["bonks"] == 0
    assert daleki in g.chasers and g.reward_parts["bonk"] == 0


def test_kosz_bez_swisha_nie_bonkuje():
    g = Game(2, seed=0)
    g.invuln = 1e9
    g.spawn_timer = 1e9
    g.orbiters.clear()
    g.px, g.py = 100.0, 200.0
    g.hoop.x, g.hoop.y = g.px + 30, g.py
    mook = Chaser(g.px - 50, g.py, False)
    g.chasers = [mook]
    g.tick(0, 1)
    g.tick(0, 0)
    land(g)
    assert g.stats["makes"] == 1 and g.stats["swishes"] == 0
    assert mook in g.chasers and g.stats["bonks"] == 0 and g.reward_parts["bonk"] == 0


def test_heurystyka_staje_przed_swishem():
    from basketball_dodger.baselines import HeuristicAgent
    g = Game(2, seed=0)
    g.chasers = []
    g.orbiters.clear()
    g.hoop.time = 5.0
    g.px, g.py = 100.0, 200.0
    g.hoop.x, g.hoop.y = g.px + 150, g.py
    g.charging = True
    g.charge = (150 + 12 - C.SHOT_RANGE) / (C.CHARGE_RANGE_MAX - C.SHOT_RANGE)   # zapas 12 px, można puścić
    g.last_move = 3
    assert HeuristicAgent().act(g) == (0, 1)       # po ruchu: stoi i jeszcze trzyma
    g.last_move = 0
    assert HeuristicAgent().act(g)[1] == 0         # bez ruchu: puszcza


def test_heurystyka_nie_staje_przy_bloku():
    from basketball_dodger.baselines import HeuristicAgent
    g = Game(2, seed=0)
    g.chasers = []
    g.hoop.time = 5.0
    g.px, g.py = 100.0, 200.0
    g.hoop.x, g.hoop.y = g.px + 150, g.py
    g.orbiters[0].x, g.orbiters[0].y = g.hoop.x - C.ORB_RING, g.hoop.y   # obrońca na linii rzutu
    g.charging = True
    g.charge = (150 + 12 - C.SHOT_RANGE) / (C.CHARGE_RANGE_MAX - C.SHOT_RANGE)
    g.last_move = 3
    assert g.line_blocked()
    move, button = HeuristicAgent().act(g)
    assert move != 0 and button == 1               # blok: nie staje i nie puszcza, obchodzi obrońcę


def zlap_korone(g, mooki):
    """Stan tuż przed złapaniem korony: mooki na podanych pozycjach, gracz na koronie."""
    g.spawn_timer = 1e9
    g.hoop.time = 1e9
    g.orbiters.clear()
    g.crown = Crown(g.px, g.py)
    g.chasers = mooki
    g.tick(0, 0)


def test_promien_fali():
    g = Game(2, seed=0)
    for n, oczekiwany in [(0, 70.0), (2, 70.0), (5, 130.0), (20, 350.0), (40, 350.0)]:
        g.chasers = [Chaser(5.0, 5.0, False) for _ in range(n)]
        assert g.wave_r() == oczekiwany, n


def test_fala_wyautowuje_mooki_w_promieniu():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    zlap_korone(g, [Chaser(g.px + 60, g.py, False), Chaser(g.px + 200, g.py, False)])
    assert g.stats["crowns"] == 1 and g.stats["outs_wave"] == 1 and g.stats["outs"] == 1
    assert len(g.chasers) == 1 and g.chasers[0].x > g.px + 150
    assert ("wave", g.px, g.py, 70.0) in g.events


def test_promien_fali_w_zdarzeniu_liczony_przed_usunieciem_mookow():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    zlap_korone(g, [Chaser(g.px + dx, g.py, False) for dx in (40, 80, 110, 220, 300)])
    assert g.stats["outs_wave"] == 3 and len(g.chasers) == 2
    assert ("wave", g.px, g.py, 130.0) in g.events     # R dla n = 5, nie dla 2 pozostałych


def test_fala_nie_rusza_obroncow():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    g.hoop.time = 1e9
    obronca = g.orbiters[0]
    obronca.x, obronca.y = g.px + 20, g.py
    g.crown = Crown(g.px, g.py)
    g.chasers = [Chaser(g.px + 30, g.py, False)]
    g.spawn_timer = 1e9
    g.tick(0, 0)
    assert g.stats["outs_wave"] == 1 and g.orbiters == [obronca]


def test_fala_przy_pustej_planszy():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    zlap_korone(g, [])
    assert g.stats["crowns"] == 1 and g.stats["outs_wave"] == 0 and g.stats["outs"] == 0
    assert g.king > 0 and g.reward_parts["out"] == 0


def test_korona_bez_nagrody_out_za_kazdego():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    zlap_korone(g, [Chaser(g.px + 40, g.py, False), Chaser(g.px - 50, g.py, False),
                    Chaser(g.px, g.py + 60, False)])
    assert g.reward_parts["crown"] == 0
    assert math.isclose(g.reward_parts["out"], 0.2 * 3)


def test_king_trwa_dwie_sekundy_i_liczy_outy():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    zlap_korone(g, [Chaser(g.px + 110, g.py, False)])    # poza falą n = 1 (R = 70)
    assert g.king == C.KING_TIME == 2.0
    for _ in range(120):
        g.tick(3, 0)                                      # idzie w stronę mooka, mook ucieka wolniej
        if g.stats["outs_king"]:
            break
    assert g.stats["outs_king"] == 1 and g.stats["outs_wave"] == 0 and g.stats["outs_new"] == 0


def test_outs_new_liczy_mooki_po_zlapaniu():
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    zlap_korone(g, [])
    g.chasers = [Chaser(g.px + 15, g.py, False, born=g.ticks + 1)]
    g.tick(0, 0)
    assert g.stats["outs_king"] == 1 and g.stats["outs_new"] == 1


def test_korona_daleko_od_gracza_i_obreczy():
    """W rogu da się spełnić oba warunki, więc korona je spełnia. Z centrum areny 330 px od gracza
    jest nieosiągalne (najdalszy punkt z marginesem 50 leży w 309 px), wtedy gwarancji nie ma."""
    for seed in range(20):
        g = Game(2, seed=seed)
        g.px, g.py = 30.0, 30.0
        g.crown_timer = C.DT
        g.tick(0, 0)
        c = g.crown
        assert c is not None
        assert math.hypot(c.x - g.px, c.y - g.py) >= C.CROWN_MIN_DIST
        assert math.hypot(c.x - g.hoop.x, c.y - g.hoop.y) >= C.CROWN_HOOP_DIST


class _ZapisRng:
    """Zapisuje wylosowane liczby, żeby test odtworzył 60 kandydatów korony."""

    def __init__(self, rng):
        self.rng, self.values = rng, []

    def random(self):
        v = self.rng.random()
        self.values.append(v)
        return v


def _ocena(g, x, y):
    return min(math.hypot(x - g.px, y - g.py) / C.CROWN_MIN_DIST,
               math.hypot(x - g.hoop.x, y - g.hoop.y) / C.CROWN_HOOP_DIST)


def test_korona_bez_rozwiazania_bierze_najlepszego_kandydata():
    """Gracz w centrum, obręcz w rogu: oba warunki naraz nie dają się spełnić. Korona ma być
    kandydatem o największym min(d_gracz / 330, d_obręcz / 300) spośród wszystkich 60."""
    for seed in range(200):
        g = Game(2, seed=seed)
        g.px, g.py = C.W / 2, C.H / 2
        g.hoop.x, g.hoop.y = 60.0, 60.0
        g.rng = _ZapisRng(g.rng)
        x, y = g._crown_point()
        v = g.rng.values
        assert len(v) == 120
        kand = [(50 + v[2 * i] * (C.W - 100), 50 + v[2 * i + 1] * (C.H - 100)) for i in range(60)]
        assert _ocena(g, x, y) >= max(_ocena(g, cx, cy) for cx, cy in kand) - 1e-12


def test_korona_nie_laduje_przy_obreczy():
    for seed in range(200):
        g = Game(2, seed=seed)
        g.px, g.py = C.W / 2, C.H / 2
        g.hoop.x, g.hoop.y = 60.0, 60.0
        x, y = g._crown_point()
        assert math.hypot(x - g.hoop.x, y - g.hoop.y) >= 100.0


def test_korona_bez_obreczy_liczy_tylko_gracza():
    g = Game(2, seed=3)
    g.hoop = None
    g.px, g.py = 30.0, 30.0
    x, y = g._crown_point()
    assert math.hypot(x - g.px, y - g.py) >= C.CROWN_MIN_DIST


def test_czasy_korony():
    assert (C.CROWN_FIRST, C.CROWN_EVERY, C.CROWN_RETRY, C.CROWN_LIFE) == (8.0, 9.5, 9.0, 9.0)
    g = Game(2, seed=0)
    assert g.crown_timer == C.CROWN_FIRST
    g.crown_timer = C.DT
    g.hoop.time = 1e9
    g.tick(0, 0)
    g.crown.time = C.DT
    g.tick(0, 0)                                          # korona znika, nikt jej nie złapał
    assert g.crown is None and g.crown_timer == C.CROWN_RETRY


def _obs_names_v04():
    """OBS_NAMES z v0.4, załadowane po ścieżce ../v0_4 pod osobną nazwą pakietu."""
    pkg_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                           "v0_4", "basketball_dodger")
    name = "basketball_dodger_v0_4_test"
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(pkg_dir, "__init__.py"), submodule_search_locations=[pkg_dir])
    pkg = importlib.util.module_from_spec(spec)
    sys.modules[name] = pkg
    spec.loader.exec_module(pkg)
    return list(importlib.import_module(f"{name}.game").OBS_NAMES)


def test_obserwacja_v04_prefiksem_v05():
    assert len(OBS_NAMES) == 42 and OBS_NAMES[:38] == _obs_names_v04()
    assert OBS_NAMES[35:] == ["chasers_frac", "wave_chasers", "crown_eta",
                              "next_dx", "next_dy", "streak", "combo_left"]


def test_obserwacja_ma_42_cechy():
    assert OBS_SIZE == 42 and OBS_NAMES[35:38] == ["chasers_frac", "wave_chasers", "crown_eta"]
    g = Game(2, seed=0)
    g.px, g.py = 320.0, 200.0
    g.chasers = [Chaser(g.px + 30, g.py, False)] + [Chaser(5.0, 5.0, False) for _ in range(6)]
    o = dict(zip(OBS_NAMES, g.observation()))
    assert math.isclose(o["chasers_frac"], 7 / 15)
    assert math.isclose(o["wave_chasers"], len(g.wave_hit()) / 10) and len(g.wave_hit()) == 1
    assert math.isclose(o["crown_eta"], g.crown_timer / C.CROWN_EVERY)
    g.chasers = [Chaser(5.0, 5.0, False) for _ in range(40)]
    o = dict(zip(OBS_NAMES, g.observation()))
    assert o["chasers_frac"] == 1.0 and o["wave_chasers"] == 0.0
    g.crown = Crown(10.0, 10.0)
    assert dict(zip(OBS_NAMES, g.observation()))["crown_eta"] == 0.0


def test_crown3_czeka_na_wabienie():
    g = Game(2, seed=0)
    g.hoop.time = 5.0
    g.orbiters.clear()
    g.px, g.py = 320.0, 200.0
    g.crown = Crown(g.px + 30, g.py)
    g.chasers = [Chaser(g.px + 200, g.py + s * 40, False) for s in (-1, 0, 1)]   # 3 mooki daleko
    assert AGENTS["crown3"](0).act(g) == (0, 0)        # korona < 40 px, w fali 0 mooków, nikt blisko: czeka
    g.chasers[0].x = g.px + 50                          # mook < 60 px: łap
    g.chasers[0].y = g.py
    assert AGENTS["crown3"](0).act(g)[0] != 0


def respawn_at(g, px, py, old=(200.0, 300.0), preview_set=False):
    """Gracz stoi w (px, py), obręcz stoi w old i znika. Zwraca pozycję nowej obręczy po jej pojawieniu się.

    Bez preview_set podgląd (g.next_hoop) losuję jak gra, 240 px od old. Z preview_set podgląd ustawiony
    przez test zostaje, jaki jest, a _hoop_done przelosuje go tylko wtedy, gdy leży < 330 px od gracza.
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


def test_preview_kept_when_player_far_from_it():
    for seed in range(30):
        g = Game(2, seed=seed)
        g.next_hoop = (C.W - 60.0, C.H - 60.0)
        preview = g.next_hoop
        x, y = respawn_at(g, 60.0, 60.0, preview_set=True)
        assert (x, y) == preview
        assert math.hypot(x - 60.0, y - 60.0) >= C.HOOP_PLAYER_DIST


def test_preview_redrawn_when_player_near_it():
    for seed in range(30):
        g = Game(2, seed=seed)
        g.next_hoop = (100.0, 100.0)               # 40 px od gracza
        x, y = respawn_at(g, 60.0, 60.0, preview_set=True)
        assert (x, y) != (100.0, 100.0)
        assert math.hypot(x - 60.0, y - 60.0) >= C.HOOP_PLAYER_DIST
        assert math.hypot(x - 200.0, y - 300.0) >= C.NEXT_MIN_DIST


def test_spawned_hoop_equals_preview_after_redraw():
    for seed in range(30):
        g = Game(2, seed=seed)
        g.next_hoop = (100.0, 100.0)
        g.spawn_timer = 1e9
        g.chasers.clear()
        g.invuln = 1e9
        g.px, g.py = 60.0, 60.0
        g.hoop = Hoop(200.0, 300.0, 5.0)
        g._hoop_done()
        redrawn = g.next_hoop
        assert redrawn != (100.0, 100.0)           # podgląd mówi już prawdę o następnej obręczy
        for _ in range(300):
            if g.hoop is not None:
                break
            g.tick(0, 0)
        assert (g.hoop.x, g.hoop.y) == redrawn
        assert math.hypot(g.next_hoop[0] - g.hoop.x, g.next_hoop[1] - g.hoop.y) >= C.NEXT_MIN_DIST


def test_hoop_expiring_through_tick_applies_preview_rule():
    """Obręcz wygasa w ticku (nie trafienie): podgląd < 330 px od gracza jest przelosowany, daleki zostaje."""
    for preview, redrawn in (((100.0, 100.0), True), ((C.W - 60.0, C.H - 60.0), False)):
        for seed in range(30):
            g = Game(2, seed=seed)
            g.next_hoop = preview
            g.spawn_timer = 1e9
            g.chasers.clear()
            g.invuln = 1e9
            g.px, g.py = 60.0, 60.0
            g.hoop = Hoop(200.0, 300.0, C.DT / 2)          # wygaśnie w najbliższym ticku
            g.tick(0, 0)
            assert g.stats["expired"] == 1
            assert (g.next_hoop != preview) is redrawn
            want = g.next_hoop
            if redrawn:
                assert math.hypot(g.next_hoop[0] - 60.0, g.next_hoop[1] - 60.0) >= C.HOOP_PLAYER_DIST
                assert math.hypot(g.next_hoop[0] - 200.0, g.next_hoop[1] - 300.0) >= C.NEXT_MIN_DIST
            for _ in range(300):
                if g.hoop is not None:
                    break
                g.tick(0, 0)
            assert (g.hoop.x, g.hoop.y) == want
            assert math.hypot(g.hoop.x - 60.0, g.hoop.y - 60.0) >= C.HOOP_PLAYER_DIST


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for n, f in tests:
        f()
        print("ok ", n)
    print(f"{len(tests)} testów zaliczonych")
