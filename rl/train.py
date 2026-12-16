"""Trening PPO (stable-baselines3) na wybranym wydaniu i poziomie trudności.

    python -m rl.train --release v0_5 --difficulty 2 --steps 1000000 --seed 0

Wyniki trafiają do results/<name>/ (domyślnie ppo_<wydanie>_d<trudność>_s<ziarno>):
model.zip, config.json z wszystkimi ustawieniami i polecenie, tensorboard/ z krzywymi.
Podgląd krzywych: tensorboard --logdir results

Agent decyduje 15 razy na sekundę (FRAME_SKIP = 4), a epizod ma do 1800 kroków. Domyślne
hiperparametry (gamma, n_steps, ...) pochodzą ze strojenia opisanego w results/tuning/README.md.
"""
import argparse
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
from stable_baselines3.common.vec_env import SubprocVecEnv

from rl.env import ROOT, BasketballDodgerEnv, release_name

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
    """Przy końcu epizodu loguje punkty, trafienia i utracone serca gry."""

    def _on_step(self):
        for done, info in zip(self.locals["dones"], self.locals["infos"]):
            if done:
                self.logger.record_mean("game/score", info["score"])
                self.logger.record_mean("game/makes", info["stats"]["makes"])
                self.logger.record_mean("game/hearts_lost", info["stats"]["hearts_lost"])
                self.logger.record_mean("game/seconds", info["ticks"] / 60)
        return True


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
                       env_kwargs=dict(release=args.release, difficulty=args.difficulty))
    model = PPO(
        "MlpPolicy", env, seed=args.seed, device="cpu", verbose=0,
        tensorboard_log=str(out / "tensorboard"),
        policy_kwargs=dict(net_arch=args.net_arch),
        **{k: getattr(args, k) for k in DEFAULTS if k not in ("n_envs", "net_arch")},
    )

    t0 = time.time()
    model.learn(total_timesteps=args.steps, callback=GameStatsCallback(), tb_log_name="ppo")
    seconds = time.time() - t0
    steps = model.num_timesteps
    model.save(out / "model.zip")

    config = dict(
        vars(args),
        command="python -m rl.train " + shlex.join(argv if argv is not None else sys.argv[1:]),
        steps_done=steps, train_seconds=round(seconds, 1), steps_per_second=round(steps / seconds),
        versions=dict(python=platform.python_version(), torch=torch.__version__,
                      stable_baselines3=stable_baselines3.__version__),
    )
    (out / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    env.close()
    print(f"{name}: {steps} kroków w {seconds:.0f} s ({steps / seconds:.0f} kroków/s), zapisano w {Path(args.out) / name}")


if __name__ == "__main__":
    main()
