"""Wrapper Gymnasium na grę Basketball Dodger z dowolnego wydania v0_1 ... v0_5.

    env = BasketballDodgerEnv(release="v0_5", difficulty=2)
    obs, info = env.reset(seed=5000)

Każde wydanie ma pakiet o nazwie basketball_dodger, więc zwykły import wziąłby to,
które pierwsze trafi na sys.path. Wydania ładuję po ścieżce pod nazwą
basketball_dodger_v0_X, dzięki czemu kilka wydań może żyć w jednym procesie.

Gra bez ziarna losuje stan z entropii systemu, więc wrapper zawsze przekazuje jej ziarno.
reset(seed=s) przekazuje grze dokładnie s, więc epizod jest taki sam jak
Game(difficulty).reset(s) w evaluate.py wydania. reset() bez ziarna losuje ziarno gry
z self.np_random, które Gymnasium ustawia przy pierwszym reset(seed=...).

Start z tłumu: reset(options={"crowd_t0": 70}) przewija grę botem bez korony do 70 s (plan w v0.5, heuristic w v0.4), żeby agent
zaczął w środku narośniętego tłumu. Z crowd_p > 0 każdy epizod bez opcji startuje tak z tym
prawdopodobieństwem, a t0 jest losowe z crowd_range. Przy crowd_p = 0 wrapper działa jak dawniej.
"""
import importlib
import importlib.util
import sys
from pathlib import Path

import gymnasium as gym
import numpy as np
from gymnasium import spaces

ROOT = Path(__file__).resolve().parent.parent
RELEASES = ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5")
GAME_SEED_MAX = 2**31 - 1

# Granice przestrzeni obserwacji. Game.observation() obiecuje wartości „mniej więcej
# w [-1, 1]”; test rl/tests/test_env.py sprawdza, że epizody się w nich mieszczą.
OBS_LOW, OBS_HIGH = -1.0, 1.0

_loaded = {}


def release_name(release):
    """Zamienia "v0.3", "0.3", "v0_3" albo 3 na nazwę katalogu "v0_3"."""
    if isinstance(release, int):
        name = f"v0_{release}"
    else:
        name = "v" + str(release).lstrip("v").replace(".", "_")
    if name not in RELEASES:
        raise ValueError(f"nieznane wydanie {release!r}, dostępne: {', '.join(RELEASES)}")
    return name


def load_release(release):
    """Moduł game z wybranego wydania, załadowany po ścieżce pod unikalną nazwą pakietu."""
    name = release_name(release)
    if name in _loaded:
        return _loaded[name]
    pkg_dir = ROOT / name / "basketball_dodger"
    pkg_name = f"basketball_dodger_{name}"
    spec = importlib.util.spec_from_file_location(
        pkg_name, pkg_dir / "__init__.py", submodule_search_locations=[str(pkg_dir)])
    pkg = importlib.util.module_from_spec(spec)
    sys.modules[pkg_name] = pkg
    spec.loader.exec_module(pkg)
    # względne importy w game.py („from . import config”) trafiają teraz do tego pakietu
    game = importlib.import_module(f"{pkg_name}.game")
    _loaded[name] = game
    return game


def episode_reward_parts(info):
    """Części nagrody epizodu od startu agenta: info["reward_parts"] bez składników z przewijania tłumu."""
    base = info["crowd_base"]["reward_parts"]
    return {k: v - base.get(k, 0.0) for k, v in info["reward_parts"].items()}


class BasketballDodgerEnv(gym.Env):
    """Agent widzi wyłącznie Game.observation(), akcja to (ruch 0..8, przycisk 0/1)."""

    metadata = {"render_modes": []}

    def __init__(self, release="v0_5", difficulty=2, crowd_p=0.0, crowd_range=(50.0, 90.0)):
        self.crowd_p, self.crowd_range = crowd_p, crowd_range
        self.crowd_t0 = 0.0
        self.crowd_base = dict(score=0, ticks=0, stats={}, reward_parts={})
        self.release = release_name(release)
        self.game_module = load_release(self.release)
        self.config = sys.modules[f"basketball_dodger_{self.release}.config"]
        if difficulty not in self.config.DIFFICULTIES:
            raise ValueError(f"nieznany poziom trudności {difficulty!r}, "
                             f"dostępne: {sorted(self.config.DIFFICULTIES)}")
        self.difficulty = difficulty
        self.obs_names = list(self.game_module.OBS_NAMES)
        self.observation_space = spaces.Box(
            OBS_LOW, OBS_HIGH, shape=(self.game_module.OBS_SIZE,), dtype=np.float32)
        self.action_space = spaces.MultiDiscrete(self.game_module.ACTION_NVEC)
        # ziarno 0 tylko po to, żeby konstruktor gry nie sięgał po entropię systemu;
        # właściwy epizod zaczyna się w reset()
        self.game = self.game_module.Game(difficulty, seed=0)
        self.game_seed = None

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.game_seed = int(seed)
        else:
            self.game_seed = int(self.np_random.integers(0, GAME_SEED_MAX))
        obs = self.game.reset(self.game_seed)
        t0 = 0.0
        if options and "crowd_t0" in options:
            t0 = float(options["crowd_t0"])  # ewaluacja: stałe t0, 0 wymusza start od zera
        elif self.crowd_p > 0 and self.np_random.random() < self.crowd_p:
            t0 = float(self.np_random.uniform(*self.crowd_range))  # trening: losowy start z tłumu
        self.crowd_t0 = t0
        self.crowd_base = dict(score=0, ticks=0, stats={}, reward_parts={})
        if t0 > 0:
            obs = self._rewind(t0)
        return self._obs(obs), self._info(self.game.info())

    def _rewind(self, t0):
        """Przewija grę botem bez korony do t0 s. Nagrody z przewijania nie trafiają do agenta.

        Bot to plan (v0.5) albo heuristic z use_crown=False (v0.4). Starsze wydania nie mają
        takiego bota i dostają ValueError. Serca wracają do pełnych po każdym kroku, więc bot
        nie ginie, a agent startuje z 3 sercami i pełną nietykalnością (INVULN_TIME). Piłka w
        locie i ładowany rzut są kasowane. Osiągalne jest tylko ucięcie epizodu: gdy kończy się
        przed t0 (limit 120 s), zgłasza ValueError.
        """
        g, cfg = self.game, self.config
        agents = importlib.import_module(f"basketball_dodger_{self.release}.baselines").AGENTS
        bot = agents["plan" if "plan" in agents else "heuristic"](self.game_seed)
        if not hasattr(bot, "use_crown"):
            raise ValueError(f"wydanie {self.release} nie ma agenta plan ani heurystyki bez korony, "
                             "start z tłumu jest niedostępny")
        bot.use_crown = False  # tłum ma narastać, więc bot nie łapie korony
        while g.ticks * cfg.DT < t0:
            _, _, terminated, truncated, _ = g.step(bot.act(g))
            if terminated or truncated:
                raise ValueError(f"crowd_t0={t0:g} s jest za duże: bot kończy epizod w {g.ticks * cfg.DT:g} s "
                                 f"(limit {cfg.MAX_STEPS * cfg.FRAME_SKIP * cfg.DT:g} s)")
            g.hearts = cfg.HEARTS
        g.hearts = cfg.HEARTS
        g.invuln = cfg.INVULN_TIME
        g.ball, g.charging, g.charge = None, False, 0.0
        # stan gry po przewinięciu: info["crowd_base"] pozwala liczyć wyniki epizodu od startu agenta
        self.crowd_base = dict(score=g.score, ticks=g.ticks, stats=dict(g.stats),
                               reward_parts=dict(g.reward_parts))
        return g.observation()

    def step(self, action):
        if self.game_seed is None:
            raise RuntimeError("wywołaj reset() przed step()")
        obs, reward, terminated, truncated, info = self.game.step(action)
        return self._obs(obs), float(reward), terminated, truncated, self._info(info)

    def _obs(self, obs):
        return np.asarray(obs, dtype=np.float32)

    def _info(self, info):
        info["game_seed"] = self.game_seed
        info["crowd_t0"] = self.crowd_t0
        info["crowd_base"] = dict(self.crowd_base, stats=dict(self.crowd_base["stats"]),
                                  reward_parts=dict(self.crowd_base["reward_parts"]))
        return info
