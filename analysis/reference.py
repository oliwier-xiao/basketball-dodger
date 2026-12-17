"""Sprawdzian zgodności wydań z kodem wzorca (spike), na którym liczyliśmy wyniki.

    python -m analysis.reference v0_3 --seeds 5000:5030 --difficulties 1,2,3

Wzorzec leży w docs/superpowers/ppo-tests-2026-12-17/crowd/porting/code/v0_X. To kod
sprzed rewizji, a wyniki powstały po nałożeniu nadpisań stałych (M2, T20 i poziomy C3,
źródło: crowd/difficulty/diff_lib.py, ovr_for). Wydanie z repo ma te wartości wbudowane,
więc po rewizji musi dać dokładnie te same epizody co wzorzec z nadpisaniami.

Zgodność epizodu: równe ticks, score, hearts i wspólne klucze stats, |ret_repo - ret_ref| < 1e-6,
obserwacje co 30 kroków równe co do 1e-9. Obserwacje porównuję po nazwach cech (OBS_NAMES),
więc kolejność cech może się różnić (v0.5 przenosi chasers_frac, wave_chasers i crown_eta
na indeksy 35 do 37).

Trzy opisane wyjątki po stronie wzorca. Dwa dotyczą v0_4 i v0_5: wave_chasers liczone jak w specu
(reference_obs) oraz pozycja korony (reference_crown_point), bo 2026-12-17 autor zmienił jej fallback po
pomiarze 16% spawnów łamiących warunek obręczy. Wzorzec ma stary fallback (ostatnie losowanie), więc bez
wyjątku epizody z koroną rozjechałyby się od pierwszej korony. Trzeci dotyczy wszystkich pięciu wydań:
następna obręcz z dala od gracza (patch_reference_hoops, reguła z docs/superpowers/plans/2026-12-17-
obrecz-z-dala-od-gracza.md). Wzorzec losuje następną obręcz bez tej reguły, więc bez wyjątku epizody
rozjechałyby się od pierwszego trafienia. Wyjątek obejmuje tylko wybór pozycji następnej obręczy
(_hoop_done, _spawn_hoop i reset w v0_1 do v0_4, _hoop_done w v0_5), cała reszta wzorca jest nietknięta.
"""
import argparse
import copy
import importlib
import importlib.util
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from rl.env import ROOT, RELEASES, load_release, release_name

REF_DIR = ROOT / "docs/superpowers/ppo-tests-2026-12-17/crowd/porting/code"

# Poziomy C3 (crowd/difficulty/cand.py): c = chasers, sp = spawn_every, fs = fast_share,
# g = CEIL_GROW_EVERY, rmin = SPAWN_RAMP_MIN, rt = SPAWN_RAMP_T.
LEVELS = {
    1: dict(c=4, sp=8.0, fs=0.0, g=15, rmin=0.6, rt=90),
    2: dict(c=6, sp=5.5, fs=0.0, g=15, rmin=0.5, rt=90),
    3: dict(c=7, sp=4.5, fs=0.10, g=8, rmin=0.3, rt=60),
}
M2 = dict(CHARGE_SLOW=0.75, W_SWISH_MOVE=15)
T20 = dict(KING_TIME=2, R_WAVE=70, WAVE_PER=20, WAVE_N0=2, WAVE_CAP=350)

# nazwa agenta w repo -> nazwa we wzorcu
AGENT_MAP = {"random": "random", "evader": "evader", "heuristic": "heuristic",
             "plan": "plan", "crown3": "heur_crown3"}

CROWN_TRIES = 60        # parametry algorytmu korony wzorca (w repo: CROWN_TRIES, CROWN_MARGIN w configu)
CROWN_MARGIN = 50.0
HOOP_PLAYER_DIST = 330.0  # reguła następnej obręczy (w repo: HOOP_PLAYER_DIST, HOOP_TRIES w configu)
HOOP_TRIES = 80
NEXT_MIN_DIST = 240.0     # configi v0_1 do v0_4 wzorca go nie mają, v0_5 ma tę samą wartość
TRACE_EVERY = 30        # co ile kroków agenta zapisuję obserwację
RET_TOL = 1e-6
OBS_TOL = 1e-9
MAX_PRINTED = 40

_refs = {}
_defaults = {}          # release -> wartości domyślne stałych wzorca


def load_reference(release):
    """Pakiet game, config i baselines wzorca, załadowany po ścieżce jak rl.env.load_release."""
    name = release_name(release)
    if name in _refs:
        return _refs[name]
    pkg_dir = REF_DIR / name
    pkg_name = f"basketball_dodger_ref_{name}"
    spec = importlib.util.spec_from_file_location(
        pkg_name, pkg_dir / "__init__.py", submodule_search_locations=[str(pkg_dir)])
    pkg = importlib.util.module_from_spec(spec)
    sys.modules[pkg_name] = pkg
    spec.loader.exec_module(pkg)
    ref = SimpleNamespace(game=importlib.import_module(f"{pkg_name}.game"),
                          config=importlib.import_module(f"{pkg_name}.config"),
                          baselines=importlib.import_module(f"{pkg_name}.baselines"),
                          reference=True)
    if hasattr(ref.game.Game, "_crown_point"):
        ref.game.Game._crown_point = reference_crown_point
    patch_reference_hoops(ref.game.Game, name)
    _defaults[name] = {k: copy.deepcopy(getattr(ref.config, k))
                       for k in dir(ref.config) if k.isupper()}
    _refs[name] = ref
    return ref


def overrides(release, difficulty):
    """Nadpisania stałych wzorca dla wydania i poziomu, jak ovr_for z diff_lib.py."""
    lv = LEVELS[difficulty]
    ovr = dict(CEIL_GROW_EVERY=lv["g"], SPAWN_RAMP_MIN=lv["rmin"], SPAWN_RAMP_T=lv["rt"],
               DIFF={difficulty: dict(chasers=lv["c"], spawn_every=lv["sp"], fast_share=lv["fs"])})
    if release != "v0_1":
        ovr.update(M2)
    if release in ("v0_4", "v0_5"):
        ovr.update(T20)
    return ovr


def configure_reference(ref, release, difficulty):
    """Przywraca domyślne stałe wzorca i nakłada nadpisania (jak tl.configure)."""
    name = release_name(release)
    for k, v in _defaults[name].items():
        setattr(ref.config, k, copy.deepcopy(v))
    for k, v in overrides(name, difficulty).items():
        if k == "DIFF":
            for d, kv in v.items():
                ref.config.DIFFICULTIES[d].update(kv)
        else:
            setattr(ref.config, k, v)


def load_repo(release):
    """Moduły wydania z repo w tym samym układzie co load_reference."""
    name = release_name(release)
    game = load_release(name)
    pkg = f"basketball_dodger_{name}"
    return SimpleNamespace(game=game, config=sys.modules[f"{pkg}.config"],
                           baselines=importlib.import_module(f"{pkg}.baselines"))


def make_agent(mod, name, seed):
    """Agent po nazwie z repo (AGENT_MAP) albo po nazwie własnej pakietu."""
    agents = mod.baselines.AGENTS
    key = name if name in agents else AGENT_MAP[name]
    return agents[key](seed)


def reference_obs(game, names, obs):
    """Obserwacja wzorca v0_4 i v0_5 z wave_chasers liczonym jak w kodzie rund PPO.

    Drzewa porting/code liczą wave_chasers jako min(1, liczba mooków bliżej niż R_WAVE / 5).
    Rundy PPO (round4/code/game.py:613) i spec §8 liczą min(1.0, len(wave_hit()) / 10), a repo
    idzie za specem. Zmieniam tylko tę jedną cechę, reszta obserwacji zostaje bez zmian.
    """
    if "wave_chasers" not in names or not hasattr(game, "wave_hit"):
        return list(obs)
    out = list(obs)
    out[names.index("wave_chasers")] = min(1.0, len(game.wave_hit()) / 10)
    return out


def reference_crown_point(self):
    """Nowy algorytm pozycji korony (spec §6.4) dla klasy Game wzorca, bez globali configu repo.

    Do CROWN_TRIES punktów jednostajnie z marginesem CROWN_MARGIN. Pierwszy spełniający oba warunki
    odległości wygrywa, bez rozwiązania wygrywa kandydat z największym min(d_gracz / MIN, d_obręcz / HOOP).
    Stałe pochodzą z configu wzorca (moduł self.__class__), a rozmiar areny z jego W i H.
    Algorytm jest kopią Game._crown_point z v0_4 i v0_5 w repo, test pilnuje zgodności.
    """
    cfg = sys.modules[type(self).__module__.rsplit(".", 1)[0] + ".config"]
    best, best_score = (cfg.W / 2, cfg.H / 2), -1.0
    for _ in range(CROWN_TRIES):
        x = CROWN_MARGIN + self.rng.random() * (cfg.W - 2 * CROWN_MARGIN)
        y = CROWN_MARGIN + self.rng.random() * (cfg.H - 2 * CROWN_MARGIN)
        score = math.hypot(x - self.px, y - self.py) / cfg.CROWN_MIN_DIST
        if self.hoop is not None:
            score = min(score, math.hypot(x - self.hoop.x, y - self.hoop.y) / cfg.CROWN_HOOP_DIST)
        if score >= 1.0:
            return x, y
        if score > best_score:
            best, best_score = (x, y), score
    return best


def reference_far_hoop_point(self, hx, hy):
    """Punkt następnej obręczy wg reguły z planu: do HOOP_TRIES losowań, pierwszy z d_gracz >= 330 i d_obręcz >= 240.

    Bez rozwiązania wygrywa kandydat z największym min(d_gracz / 330, d_obręcz / 240). Algorytm jest kopią
    Game._far_hoop_point z repo, stałe z configu wzorca (W, H, HOOP_MARGIN) i z tego modułu, test pilnuje zgodności.
    """
    cfg = sys.modules[type(self).__module__.rsplit(".", 1)[0] + ".config"]
    next_min = getattr(cfg, "NEXT_MIN_DIST", NEXT_MIN_DIST)
    best, best_score = (cfg.W / 2, cfg.H / 2), -1.0
    for _ in range(HOOP_TRIES):
        x = cfg.HOOP_MARGIN + self.rng.random() * (cfg.W - 2 * cfg.HOOP_MARGIN)
        y = cfg.HOOP_MARGIN + self.rng.random() * (cfg.H - 2 * cfg.HOOP_MARGIN)
        score = min(math.hypot(x - self.px, y - self.py) / HOOP_PLAYER_DIST,
                    math.hypot(x - hx, y - hy) / next_min)
        if score >= 1.0:
            return x, y
        if score > best_score:
            best, best_score = (x, y), score
    return best


def patch_reference_hoops(game_cls, name):
    """Nakłada na klasę Game wzorca regułę następnej obręczy z repo (trzeci wyjątek po stronie wzorca).

    v0_5: _hoop_done przelosowuje podgląd (next_hoop), jeśli leży bliżej niż 330 px od gracza.
    v0_1 do v0_4: _hoop_done zapisuje pozycję następnej obręczy w next_hoop, _spawn_hoop ją zużywa
    (pierwsza obręcz epizodu jak dotąd, >= HOOP_MIN_DIST od gracza), reset czyści next_hoop.
    Patch nakładam raz na klasę, a ponowne wywołanie nic nie zmienia.
    """
    if getattr(game_cls, "_hoops_patched", False):
        return
    game_cls._hoops_patched = True
    game_cls._far_hoop_point = reference_far_hoop_point
    done = game_cls._hoop_done
    if name == "v0_5":
        def _hoop_done(self):
            if math.hypot(self.next_hoop[0] - self.px, self.next_hoop[1] - self.py) < HOOP_PLAYER_DIST:
                self.next_hoop = self._far_hoop_point(self.hoop.x, self.hoop.y)
            done(self)
        game_cls._hoop_done = _hoop_done
        return
    reset = game_cls.reset

    def _reset(self, seed=None):
        self.next_hoop = None
        return reset(self, seed)

    def _hoop_done(self):
        self.next_hoop = self._far_hoop_point(self.hoop.x, self.hoop.y)
        done(self)

    def _spawn_hoop(self):
        cfg = sys.modules[type(self).__module__.rsplit(".", 1)[0] + ".config"]
        if self.next_hoop is None:
            self.next_hoop = self._random_point(self.px, self.py, cfg.HOOP_MIN_DIST)
        x, y = self.next_hoop
        self.next_hoop = None
        self.hoop = sys.modules[type(self).__module__].Hoop(x, y, self.diff["hoop_time"])

    game_cls.reset, game_cls._hoop_done, game_cls._spawn_hoop = _reset, _hoop_done, _spawn_hoop


def episode(mod, release, difficulty, seed, agent):
    """Pełny epizod agenta na grze z mod. Obserwacje zapisuję na starcie, co 30 kroków i na końcu."""
    g = mod.game.Game(difficulty, seed)
    a = make_agent(mod, agent, seed)
    names = list(mod.game.OBS_NAMES)
    fix = reference_obs if getattr(mod, "reference", False) else (lambda _g, _n, o: list(o))
    trace = [(0, fix(g, names, g.observation()))]
    while True:
        obs, _, terminated, truncated, _ = g.step(a.act(g))
        done = terminated or truncated
        if g.steps % TRACE_EVERY == 0 or done:
            trace.append((g.steps, fix(g, names, obs)))
        if done:
            break
    return dict(ret=sum(g.reward_parts.values()), ticks=g.ticks, score=g.score,
                hearts=g.hearts, stats=dict(g.stats), obs_trace=trace)


def compare_episodes(repo, ref, repo_names, ref_names):
    """Lista różnic między dwoma wynikami episode(); obserwacje po nazwach cech."""
    out = []
    for key in ("ticks", "score", "hearts"):
        if repo[key] != ref[key]:
            out.append(f"{key}: repo {repo[key]}, wzorzec {ref[key]}")
    for key in sorted(ref["stats"]):
        if key not in repo["stats"]:
            out.append(f"stats.{key}: jest we wzorcu, brak w repo")
        elif repo["stats"][key] != ref["stats"][key]:
            out.append(f"stats.{key}: repo {repo['stats'][key]}, wzorzec {ref['stats'][key]}")
    # NaN nie przechodzi porównania "< tolerancja", więc jest zgłaszany
    if not abs(repo["ret"] - ref["ret"]) < RET_TOL:
        out.append(f"ret: repo {repo['ret']:.6f}, wzorzec {ref['ret']:.6f}")
    if len(repo["obs_trace"]) != len(ref["obs_trace"]):
        out.append(f"obs_trace: repo {len(repo['obs_trace'])} próbek, wzorzec {len(ref['obs_trace'])}")
        return out
    order = [ref_names.index(n) for n in repo_names]
    for (step, o_repo), (_, o_ref) in zip(repo["obs_trace"], ref["obs_trace"]):
        diff = np.abs(np.asarray(o_repo) - np.asarray(o_ref)[order])
        if not diff.max() < OBS_TOL:
            i = int(np.argmax(np.isnan(diff) | (diff == diff.max())))
            out.append(f"obs w kroku {step}, cecha {repo_names[i]}: "
                       f"repo {o_repo[i]:.9f}, wzorzec {o_ref[order[i]]:.9f}")
            break
    return out


def compare(release, difficulties, seeds, agents):
    """Rozbieżności wydania z repo względem wzorca. Pusta lista oznacza zgodność.

    Agenta, którego nie ma we wzorcu, pomijam. Rozbieżnością jest: agent z wzorca bez
    odpowiednika w repo, klucz stats z wzorca bez odpowiednika w repo, zero porównanych epizodów.
    """
    name = release_name(release)
    repo, ref = load_repo(name), load_reference(name)
    repo_names, ref_names = list(repo.game.OBS_NAMES), list(ref.game.OBS_NAMES)
    if set(repo_names) != set(ref_names) or len(repo_names) != len(ref_names):
        extra = sorted(set(repo_names) - set(ref_names))
        missing = sorted(set(ref_names) - set(repo_names))
        return [f"{name}: OBS_NAMES różne od wzorca, nadmiar w repo {extra}, brak w repo {missing}"]
    problems = []
    compared = 0
    for agent in agents:
        if AGENT_MAP[agent] not in ref.baselines.AGENTS:
            continue
        if agent not in repo.baselines.AGENTS:
            problems.append(f"{name} agent {agent}: jest we wzorcu, brak w repo")
            continue
        for d in difficulties:
            for seed in seeds:
                configure_reference(ref, name, d)
                compared += 1
                diffs = compare_episodes(episode(repo, name, d, seed, agent),
                                         episode(ref, name, d, seed, agent),
                                         repo_names, ref_names)
                problems += [f"{name} d{d} seed {seed} {agent}: {x}" for x in diffs]
    if compared == 0 and not problems:
        problems.append(f"{name}: nie porównano żadnego epizodu (puste ziarna, poziomy albo agenci)")
    return problems


def default_agents(release):
    """Agenci porównywani domyślnie: wspólni, plan od v0.5, crown3 od v0.4."""
    agents = ["random", "evader", "heuristic"]
    if release == "v0_5":
        agents.append("plan")
    if release in ("v0_4", "v0_5"):
        agents.append("crown3")
    return agents


def parse_seeds(text):
    """"5000:5030" to ziarna 5000 do 5029, "5000" to samo 5000."""
    if ":" in text:
        lo, hi = text.split(":")
        return list(range(int(lo), int(hi)))
    return [int(text)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("release", choices=RELEASES)
    p.add_argument("--seeds", default="5000:5030")
    p.add_argument("--difficulties", default="1,2,3")
    p.add_argument("--agents", default=None, help="po przecinku, domyślnie zależnie od wydania")
    args = p.parse_args(argv)
    agents = args.agents.split(",") if args.agents else default_agents(args.release)
    problems = compare(args.release, [int(x) for x in args.difficulties.split(",")],
                       parse_seeds(args.seeds), agents)
    for line in problems[:MAX_PRINTED]:
        print(line)
    if len(problems) > MAX_PRINTED:
        print(f"... i {len(problems) - MAX_PRINTED} więcej")
    print(f"{args.release}: {len(problems)} rozbieżności" if problems else f"{args.release}: zgodne")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
