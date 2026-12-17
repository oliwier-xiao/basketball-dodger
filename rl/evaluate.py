"""Ocena agenta bazowego albo wytrenowanego modelu przez wrapper Gymnasium.

Ziarna, kolumny CSV i tabela są takie same jak w evaluate.py wydania, więc wyniki
agenta RL i agentów bazowych można zestawić epizod po epizodzie.

    python -m rl.evaluate --release v0_5 --agents heuristic --csv results/heuristic_v0_5.csv
    python -m rl.evaluate --release v0_5 --model results/ppo_v0_5/model.zip --csv results/ppo_v0_5/eval.csv
"""
import argparse
import csv
import importlib
import statistics
import time
from pathlib import Path

import numpy as np

from rl.env import BasketballDodgerEnv, load_release, release_name

ALGOS = ("ppo", "a2c")
# ziarna do strojenia i oceny w trakcie treningu, osobne od raportowych 5000+
VALIDATION_SEED0 = 9000


def baseline_agents(release):
    """Słownik AGENTS z baselines.py wydania (pakiet ładuje load_release)."""
    load_release(release)
    return importlib.import_module(f"basketball_dodger_{release}.baselines").AGENTS


class BaselinePolicy:
    """Agent bazowy wydania. Czyta stan gry wprost, tak jak w evaluate.py wydania."""

    def __init__(self, release, name):
        agents = baseline_agents(release)
        if name not in agents:
            raise ValueError(f"wydanie {release} nie ma agenta {name!r}, dostępni: {', '.join(agents)}")
        self.name, self.make = name, agents[name]

    def start(self, seed):
        self.agent = self.make(seed)

    def act(self, env, obs):
        return self.agent.act(env.game)


class ModelPolicy:
    """Model stable-baselines3. Widzi wyłącznie obserwację z wrappera.

    Dla modelu trenowanego z --frame-stack n składa n ostatnich obserwacji tak jak VecFrameStack:
    najstarsza pierwsza, a na początku epizodu zera.
    """

    def __init__(self, model, name, deterministic, stack=1):
        self.model, self.name, self.deterministic, self.stack = model, name, deterministic, stack
        self.frames = None

    def start(self, seed):
        self.frames = None

    def act(self, env, obs):
        if self.stack > 1:
            if self.frames is None:
                self.frames = np.zeros(self.stack * len(obs), dtype=obs.dtype)
            self.frames = np.concatenate([self.frames[len(obs):], obs])
            obs = self.frames
        action, _ = self.model.predict(obs, deterministic=self.deterministic)
        return action


def load_model(path, algo):
    import stable_baselines3

    return getattr(stable_baselines3, algo.upper()).load(path, device="cpu")


def run_episode(env, policy, seed):
    obs, _ = env.reset(seed=seed)
    policy.start(seed)
    total = 0.0
    while True:
        obs, reward, terminated, truncated, info = env.step(policy.act(env, obs))
        total += reward
        if terminated or truncated:
            g = env.game
            return dict(ret=total, score=g.score, seconds=g.ticks * env.config.DT, steps=g.steps, **info["stats"])


def mean_sd(xs):
    return statistics.mean(xs), (statistics.pstdev(xs) if len(xs) > 1 else 0.0)


def main():
    ap = argparse.ArgumentParser(description="Ocena agenta Basketball Dodger przez wrapper Gymnasium")
    ap.add_argument("--release", default="v0_5")
    ap.add_argument("--agents", default=None, help="agenci bazowi po przecinku (domyślnie wszyscy z wydania)")
    ap.add_argument("--model", default=None, help="plik .zip modelu stable-baselines3 zamiast agentów bazowych")
    ap.add_argument("--algo", default="ppo", choices=ALGOS)
    ap.add_argument("--name", default=None, help="nazwa modelu w tabeli i CSV (domyślnie nazwa pliku)")
    ap.add_argument("--frame-stack", type=int, default=1, help="ile ostatnich obserwacji widział model (rl.train --frame-stack)")
    ap.add_argument("--stochastic", action="store_true", help="losuj akcje z polityki zamiast brać najbardziej prawdopodobną")
    ap.add_argument("--episodes", type=int, default=30)
    ap.add_argument("--difficulties", default="1,2,3")
    ap.add_argument("--seed0", type=int, default=5000, help="ziarna: seed0, seed0+1, ...")
    ap.add_argument("--csv", default=None, help="zapisz każdy epizod do pliku CSV")
    args = ap.parse_args()

    release = release_name(args.release)
    if args.model and args.agents:
        ap.error("podaj --agents albo --model, nie oba")
    if args.model:
        name = args.name or Path(args.model).stem
        model = load_model(args.model, args.algo)
        size = BasketballDodgerEnv(release, 1).observation_space.shape[0]
        if model.observation_space.shape != (size * args.frame_stack,):
            ap.error(f"model oczekuje obserwacji {model.observation_space.shape}, a wydanie {release} z "
                     f"--frame-stack {args.frame_stack} daje ({size * args.frame_stack},)")
        policies = [ModelPolicy(model, name, not args.stochastic, args.frame_stack)]
    else:
        names = args.agents.split(",") if args.agents else list(baseline_agents(release))
        policies = [BaselinePolicy(release, n) for n in names]

    difficulties = [int(x) for x in args.difficulties.split(",")]
    envs = {d: BasketballDodgerEnv(release, d) for d in difficulties}

    rows, t0, steps = [], time.time(), 0
    release_label = envs[difficulties[0]].config.RELEASE
    print(f"Basketball Dodger {release_label}, {args.episodes} epizodów, ziarna {args.seed0}..{args.seed0 + args.episodes - 1}\n")
    print("| agent | trudność | zwrot | punkty | przeżycie [s] | trafienia | utracone serca |")
    print("|---|---|---|---|---|---|---|")
    for policy in policies:
        for d in difficulties:
            eps = [run_episode(envs[d], policy, args.seed0 + i) for i in range(args.episodes)]
            for i, e in enumerate(eps):
                rows.append(dict(agent=policy.name, difficulty=d, seed=args.seed0 + i, **e))
            steps += sum(e["steps"] for e in eps)
            r, s, v = (mean_sd([e[k] for e in eps]) for k in ("ret", "score", "seconds"))
            mk = statistics.mean(e["makes"] for e in eps)
            hl = statistics.mean(e["hearts_lost"] for e in eps)
            print(f"| {policy.name} | D{d} | {r[0]:.1f} ± {r[1]:.1f} | {s[0]:.0f} ± {s[1]:.0f} | {v[0]:.0f} ± {v[1]:.0f} | {mk:.1f} | {hl:.1f} |")
    dt = time.time() - t0
    print(f"\n{steps} kroków agenta w {dt:.1f} s ({steps / dt:.0f} kroków/s)")
    if args.csv:
        Path(args.csv).parent.mkdir(parents=True, exist_ok=True)
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"zapisano {len(rows)} epizodów do {args.csv}")


if __name__ == "__main__":
    main()
