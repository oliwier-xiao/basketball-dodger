"""BC: demonstracje z heur_crown3 (przestawionego) -> kopiowanie polityki PPO (cross-entropia) + glowa wartosci (zwroty MC).
usage: bc.py P M OUTDIR [episodes=300]   (srodowisko HD_P/HD_M ustawia ten skrypt; repo_C)"""
import sys, os
P, M, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
EPS = int(sys.argv[4]) if len(sys.argv) > 4 else 300
os.environ['HD_P'] = P; os.environ['HD_M'] = M
sys.path.insert(0, '/tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo_C')
import numpy as np, torch
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from rl.env import BasketballDodgerEnv
from rl.evaluate import BaselinePolicy
torch.set_num_threads(1)
os.makedirs(OUT, exist_ok=True)
GAMMA = 0.999
if os.path.exists(f'{OUT}/demos.npz'):
    z = np.load(f'{OUT}/demos.npz'); O, A, G = z['obs'], z['act'], z['ret']; print('demos wczytane', len(O), flush=True)
else:
    env = BasketballDodgerEnv('v0_5', 2); pol = BaselinePolicy('v0_5', 'heur_crown3')
    O, A, G, secs = [], [], [], []
    for ep in range(EPS):
        seed = 20000 + ep
        obs, _ = env.reset(seed=seed); pol.start(seed)
        eo, ea, er = [], [], []
        while True:
            a = pol.act(env, obs)
            eo.append(obs); ea.append(a)
            obs, r, te, tr, _ = env.step(a); er.append(r)
            if te or tr: break
        g = 0.0; ret = []
        for r in reversed(er):
            g = r + GAMMA * g; ret.append(g)
        G += ret[::-1]; O += eo; A += ea; secs.append(env.game.ticks / 60)
    O = np.array(O, np.float32); A = np.array(A, np.int64); G = np.array(G, np.float32)
    np.savez_compressed(f'{OUT}/demos.npz', obs=O, act=A, ret=G)
    print(f'demos: {len(O)} probek z {EPS} epizodow, przezycie med {np.median(secs):.0f}s sr {np.mean(secs):.0f}s', flush=True)
venv = make_vec_env(BasketballDodgerEnv, n_envs=1, env_kwargs=dict(release='v0_5', difficulty=2))
torch.manual_seed(0)
model = PPO('MlpPolicy', venv, seed=0, device='cpu', policy_kwargs=dict(net_arch=[64, 64]), gamma=GAMMA)
policy = model.policy
n = len(O); idx = np.random.RandomState(0).permutation(n); nv = n // 10
va, tr_ = idx[:nv], idx[nv:]
Ot, At, Gt = torch.tensor(O), torch.tensor(A), torch.tensor(G)
pi_params = [p for nme, p in policy.named_parameters() if not nme.startswith(('mlp_extractor.value_net', 'value_net'))]
v_params = [p for nme, p in policy.named_parameters() if nme.startswith(('mlp_extractor.value_net', 'value_net'))]
opt = torch.optim.Adam(pi_params, lr=1e-3); vopt = torch.optim.Adam(v_params, lr=1e-3)
log = []
for epoch in range(40):
    perm = np.random.permutation(tr_)
    for i in range(0, len(perm), 1024):
        b = perm[i:i + 1024]
        v, lp, ent = policy.evaluate_actions(Ot[b], At[b])
        loss = -lp.mean()
        opt.zero_grad(); loss.backward(); opt.step()
        v, lp, ent = policy.evaluate_actions(Ot[b], At[b])
        vl = torch.nn.functional.smooth_l1_loss(v.squeeze(-1), Gt[b])
        vopt.zero_grad(); vl.backward(); vopt.step()
    with torch.no_grad():
        v, lp, ent = policy.evaluate_actions(Ot[va], At[va])
        dist = policy.get_distribution(Ot[va])
        acts = torch.stack([d.probs.argmax(-1) for d in dist.distribution], -1)
        acc = (acts == At[va]).float().mean(0).tolist()
        vmse = ((v.squeeze(-1) - Gt[va]) ** 2).mean().item()
    print(f'epoch {epoch}: val nll {-lp.mean().item():.3f} acc move/button {acc[0]:.3f}/{acc[1]:.3f} value mse {vmse:.2f}', flush=True)
model.save(f'{OUT}/bc_model.zip')
