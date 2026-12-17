"""Start PPO z demonstracji (behavior cloning): polityka kopiuje agenta bazowego, głowa wartości uczy się jego zwrotów.

    python -m rl.bc --release v0_5 --difficulty 2 --agent crown3 --episodes 300 --out results/bc_v0_5_d2/

Agent z baselines.AGENTS wydania gra --episodes epizodów na ziarnach 20000+ (osobne od 5000+, 7000+ i 9000+).
Polityka uczy się jego akcji przez cross-entropię, głowa wartości zwrotów z epizodu (zdyskontowanych
gammą z rl/train.py), a 10% próbek zostaje do pomiaru dokładności. Do --out trafiają demos.npz
i bc_model.zip, model SB3 PPO gotowy do rl.train --init-model.
"""
import os

# Wątki ustawiam przed importem torcha, żeby jedno uruchomienie nie zajęło wszystkich rdzeni.
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402
from stable_baselines3 import PPO  # noqa: E402
from stable_baselines3.common.env_util import make_vec_env  # noqa: E402

from rl.env import ROOT, BasketballDodgerEnv, release_name  # noqa: E402
from rl.evaluate import BaselinePolicy  # noqa: E402
from rl.train import DEFAULTS  # noqa: E402

DEMO_SEED0 = 20000
VALIDATION_SHARE = 0.1
BATCH = 1024


def collect_demos(env, policy, episodes, gamma):
    """Zbiera (obserwacja, akcja, zdyskontowany zwrot) z pełnych epizodów agenta bazowego."""
    obs_all, act_all, ret_all, seconds = [], [], [], []
    for i in range(episodes):
        seed = DEMO_SEED0 + i
        obs, _ = env.reset(seed=seed)
        policy.start(seed)
        observations, actions, rewards = [], [], []
        while True:
            action = policy.act(env, obs)
            observations.append(obs)
            actions.append(action)
            obs, reward, terminated, truncated, _ = env.step(action)
            rewards.append(reward)
            if terminated or truncated:
                break
        g, returns = 0.0, []
        for reward in reversed(rewards):
            g = reward + gamma * g
            returns.append(g)
        obs_all += observations
        act_all += actions
        ret_all += returns[::-1]
        seconds.append(env.game.ticks * env.config.DT)
    demos = dict(obs=np.array(obs_all, np.float32), act=np.array(act_all, np.int64), ret=np.array(ret_all, np.float32))
    return demos, seconds


def fit(policy, demos, epochs, lr, seed):
    """Uczy politykę i głowę wartości na demonstracjach, osobnymi optymalizatorami, i drukuje wynik każdej epoki."""
    obs, act, ret = (torch.tensor(demos[k]) for k in ("obs", "act", "ret"))
    rng = np.random.RandomState(seed)
    idx = rng.permutation(len(obs))
    n_val = max(1, int(len(obs) * VALIDATION_SHARE))
    val, train = idx[:n_val], idx[n_val:]
    is_value = lambda name: name.startswith(("mlp_extractor.value_net", "value_net"))  # noqa: E731
    pi_params = [p for n, p in policy.named_parameters() if not is_value(n)]
    v_params = [p for n, p in policy.named_parameters() if is_value(n)]
    pi_opt, v_opt = torch.optim.Adam(pi_params, lr=lr), torch.optim.Adam(v_params, lr=lr)
    for epoch in range(epochs):
        order = rng.permutation(train)
        for i in range(0, len(order), BATCH):
            b = order[i:i + BATCH]
            _, log_prob, _ = policy.evaluate_actions(obs[b], act[b])
            pi_opt.zero_grad()
            (-log_prob.mean()).backward()
            pi_opt.step()
            value, _, _ = policy.evaluate_actions(obs[b], act[b])
            v_opt.zero_grad()
            torch.nn.functional.smooth_l1_loss(value.squeeze(-1), ret[b]).backward()
            v_opt.step()
        with torch.no_grad():
            value, log_prob, _ = policy.evaluate_actions(obs[val], act[val])
            heads = policy.get_distribution(obs[val]).distribution
            acc = (torch.stack([d.probs.argmax(-1) for d in heads], -1) == act[val]).float().mean(0).tolist()
            mse = ((value.squeeze(-1) - ret[val]) ** 2).mean().item()
        print(f"epoka {epoch}: nll {-log_prob.mean().item():.3f}, dokładność ruch/przycisk {acc[0]:.3f}/{acc[1]:.3f}, mse wartości {mse:.2f}",
              flush=True)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Start PPO z demonstracji agenta bazowego")
    ap.add_argument("--release", default="v0_5")
    ap.add_argument("--difficulty", type=int, default=2)
    ap.add_argument("--agent", default="crown3", help="agent z baselines.AGENTS wydania")
    ap.add_argument("--episodes", type=int, default=300, help="epizody demonstracji, ziarna 20000, 20001, ...")
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--gamma", type=float, default=DEFAULTS["gamma"], help="dyskonto zwrotów, jak w rl.train")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=1, help="wątki torcha")
    ap.add_argument("--out", required=True, help="katalog wyników, względem katalogu głównego repozytorium")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    release = release_name(args.release)
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(args.threads)

    demos, seconds = collect_demos(BasketballDodgerEnv(release, args.difficulty),
                                   BaselinePolicy(release, args.agent), args.episodes, args.gamma)
    np.savez_compressed(out / "demos.npz", **demos)
    print(f"demonstracje: {len(demos['obs'])} próbek z {args.episodes} epizodów, "
          f"przeżycie mediana {np.median(seconds):.0f} s, średnia {np.mean(seconds):.0f} s", flush=True)

    env = make_vec_env(BasketballDodgerEnv, n_envs=1, env_kwargs=dict(release=release, difficulty=args.difficulty))
    torch.manual_seed(args.seed)
    model = PPO("MlpPolicy", env, seed=args.seed, device="cpu", gamma=args.gamma,
                policy_kwargs=dict(net_arch=DEFAULTS["net_arch"]))
    fit(model.policy, demos, args.epochs, args.lr, args.seed)
    model.save(out / "bc_model.zip")
    env.close()
    print(f"zapisano {Path(args.out) / 'bc_model.zip'}")


if __name__ == "__main__":
    main()
