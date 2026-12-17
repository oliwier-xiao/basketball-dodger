"""Trening PPO (stable-baselines3) na wybranym wydaniu i poziomie trudności.

    python -m rl.train --release v0_5 --difficulty 2 --steps 1000000 --seed 0

Opcjonalnie: --crowd-p p (część epizodów treningowych startuje z tłumu), --init-model model.zip
(wagi po rl.bc) i --frame-stack n (polityka widzi n ostatnich obserwacji).

Wyniki trafiają do results/<name>/ (domyślnie ppo_<wydanie>_d<trudność>_s<ziarno>):
model.zip, config.json z wszystkimi ustawieniami i polecenie, tensorboard/ z krzywymi,
curve.csv z przebiegiem nauki (opis kolumn w rl/curves.py) i validation.csv z oceną co
--eval-every kroków na ziarnach 9000+. Podgląd krzywych: tensorboard --logdir results

Agent decyduje 15 razy na sekundę (FRAME_SKIP = 4), a epizod ma do 1800 kroków. Domyślne
hiperparametry (gamma, n_steps, ...) pochodzą ze strojenia opisanego w results/tuning/README.md.
"""
import argparse
import csv
import json
import platform
import shlex
import sys
import time
from pathlib import Path

import stable_baselines3
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.vec_env import SubprocVecEnv, VecFrameStack

from rl.curves import export_curve
from rl.env import ROOT, BasketballDodgerEnv, release_name
from rl.evaluate import VALIDATION_SEED0, ModelPolicy, mean_sd, run_episode

# Wartości ze strojenia (results/tuning/README.md).
DEFAULTS = dict(
    n_envs=8,
    n_steps=128,
    batch_size=256,
    n_epochs=10,
    gamma=0.995,
    gae_lambda=0.95,
    learning_rate=3e-4,
    clip_range=0.2,
    ent_coef=0.01,
    vf_coef=0.5,
    max_grad_norm=0.5,
    net_arch=[64, 64],
)


class GameStatsCallback(BaseCallback):
    """Przy końcu epizodu loguje punkty, trafienia i utracone serca gry.

    Liczy od startu agenta: stan po przewinięciu tłumu (info["crowd_base"]) jest odjęty,
    więc przy --crowd-p wartości są porównywalne z treningiem od zera.
    """

    def _on_step(self):
        for done, info in zip(self.locals["dones"], self.locals["infos"]):
            if done:
                base = info["crowd_base"]
                self.logger.record_mean("game/score", info["score"] - base["score"])
                for key in ("makes", "hearts_lost"):
                    self.logger.record_mean(f"game/{key}", info["stats"][key] - base["stats"].get(key, 0))
                self.logger.record_mean("game/seconds", (info["ticks"] - base["ticks"]) / 60)
        return True


class ValidationCallback(BaseCallback):
    """Co `every` kroków i na końcu treningu ocenia politykę na ziarnach walidacyjnych.

    Akcje są deterministyczne, a środowisko osobne, więc ocena nie zmienia przebiegu treningu.
    Każdy wiersz trafia do CSV od razu, żeby krzywą było widać przed końcem.
    """

    FIELDS = ["steps", "ep_return", "ep_return_sd", "score", "seconds"]

    def __init__(self, release, difficulty, every, episodes, path, stack=1):
        super().__init__()
        self.stack = stack
        self.env = BasketballDodgerEnv(release, difficulty)
        self.every, self.path = every, path
        self.seeds = range(VALIDATION_SEED0, VALIDATION_SEED0 + episodes)
        self.next_eval, self.last_eval, self.seconds = every, None, 0.0

    def _on_training_start(self):
        self._write(self.FIELDS, mode="w")

    def _on_rollout_start(self):
        # początek rolloutu jest tuż po aktualizacji sieci
        if self.model.num_timesteps >= self.next_eval:
            self._evaluate()

    def _on_step(self):
        return True

    def _on_training_end(self):
        if self.last_eval != self.model.num_timesteps:
            self._evaluate()

    def _evaluate(self):
        t0 = time.time()
        steps = self.model.num_timesteps
        policy = ModelPolicy(self.model, "val", deterministic=True, stack=self.stack)
        episodes = [run_episode(self.env, policy, seed) for seed in self.seeds]
        ret, ret_sd = mean_sd([e["ret"] for e in episodes])
        score, seconds = (mean_sd([e[k] for e in episodes])[0] for k in ("score", "seconds"))
        self._write([steps, round(ret, 3), round(ret_sd, 3), round(score, 3), round(seconds, 3)], mode="a")
        self.last_eval, self.next_eval = steps, (steps // self.every + 1) * self.every
        self.seconds += time.time() - t0

    def _write(self, row, mode):
        with open(self.path, mode, newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(row)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Trening PPO na Basketball Dodger")
    ap.add_argument("--release", default="v0_5")
    ap.add_argument("--difficulty", type=int, default=2)
    ap.add_argument("--steps", type=int, default=1_000_000, help="łączna liczba kroków agenta")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--name", default=None, help="podkatalog w --out (domyślnie ppo_<wydanie>_d<trudność>_s<ziarno>)")
    ap.add_argument("--out", default="results", help="katalog wyników, względem katalogu głównego repozytorium")
    ap.add_argument("--subproc", action="store_true", help="każde środowisko w osobnym procesie")
    ap.add_argument("--threads", type=int, default=1, help="wątki torcha")
    ap.add_argument("--frame-stack", type=int, default=1, help="ile ostatnich obserwacji widzi polityka (VecFrameStack)")
    ap.add_argument("--init-model", default=None, help="model .zip (np. z rl.bc), z którego startują wagi polityki")
    ap.add_argument("--crowd-p", type=float, default=0.0,
                    help="szansa, że epizod treningowy startuje z tłumu (t0 losowe z 50 do 90 s), ocena walidacyjna zawsze od zera")
    ap.add_argument("--eval-every", type=int, default=100_000, help="co ile kroków ocena walidacyjna, 0 ją wyłącza")
    ap.add_argument("--eval-episodes", type=int, default=20, help="epizody w jednej ocenie, ziarna 9000, 9001, ...")
    for key, default in DEFAULTS.items():
        flag = "--" + key.replace("_", "-")
        if key == "net_arch":
            ap.add_argument(flag, type=int, nargs="+", default=default, help="rozmiary warstw ukrytych")
        else:
            ap.add_argument(flag, type=type(default), default=default,
                            help="liczba równoległych środowisk" if key == "n_envs" else None)
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    args.release = release_name(args.release)
    name = args.name = args.name or f"ppo_{args.release}_d{args.difficulty}_s{args.seed}"
    out = ROOT / args.out / name
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(args.threads)

    vec_cls = SubprocVecEnv if args.subproc else None  # None: DummyVecEnv
    env = make_vec_env(BasketballDodgerEnv, n_envs=args.n_envs, seed=args.seed, vec_env_cls=vec_cls,
                       env_kwargs=dict(release=args.release, difficulty=args.difficulty, crowd_p=args.crowd_p))
    if args.frame_stack > 1:
        env = VecFrameStack(env, args.frame_stack)
    model = PPO(
        "MlpPolicy", env, seed=args.seed, device="cpu", verbose=0,
        tensorboard_log=str(out / "tensorboard"),
        policy_kwargs=dict(net_arch=args.net_arch),
        **{k: getattr(args, k) for k in DEFAULTS if k not in ("n_envs", "net_arch")},
    )

    if args.init_model:
        model.policy.load_state_dict(PPO.load(args.init_model, device="cpu").policy.state_dict())

    callbacks = [GameStatsCallback()]
    validation = None
    if args.eval_every > 0:
        validation = ValidationCallback(args.release, args.difficulty, args.eval_every, args.eval_episodes,
                                        out / "validation.csv", stack=args.frame_stack)
        callbacks.append(validation)

    t0 = time.time()
    model.learn(total_timesteps=args.steps, callback=callbacks, tb_log_name="ppo")
    validation_seconds = validation.seconds if validation else 0.0
    seconds = time.time() - t0 - validation_seconds  # kroki na sekundę liczę bez czasu ocen
    steps = model.num_timesteps
    model.save(out / "model.zip")
    model.logger.close()  # dopisuje bufor TensorBoarda na dysk
    export_curve(model.logger.dir, out / "curve.csv")

    config = dict(
        vars(args),
        command="python -m rl.train " + shlex.join(argv if argv is not None else sys.argv[1:]),
        steps_done=steps, train_seconds=round(seconds, 1), steps_per_second=round(steps / seconds),
        validation_seconds=round(validation_seconds, 1),
        versions=dict(python=platform.python_version(), torch=torch.__version__,
                      stable_baselines3=stable_baselines3.__version__),
    )
    (out / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    env.close()
    print(f"{name}: {steps} kroków w {seconds:.0f} s ({steps / seconds:.0f} kroków/s), zapisano w {Path(args.out) / name}")


if __name__ == "__main__":
    main()
