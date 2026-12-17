import sys, statistics as st
sys.path.insert(0, "/tmp/claude-1000/s/245051813575/scratchpad/swish05")
sys.path.insert(0, "/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/basketball-dodger")
from analysis.common import modules, ret_of
import policy
def run(release, mode, seed, diff=2, **kw):
    mod = modules(release); g = mod.game.Game(diff, seed)
    ag = policy.PreviewPol(mod, seed, mode, **kw) if mode in ("swish","tap") else mod.baselines.AGENTS[mode](seed)
    while True:
        _, _, te, tr, _ = g.step(ag.act(g))
        if te or tr: break
    return dict(ret=ret_of(g), sec=g.ticks/60, died=te, sw=g.stats['swishes'], mk=g.stats['makes'], ex=g.stats['expired'], bl=g.stats['blocked'], hl=g.stats['hearts_lost'], rim=g.stats['rim_outs'], air=g.stats['airballs'], sh=g.stats['shots'])
if __name__=="__main__":
    for m in ("plan","swish","tap"):
        rs=[run("v0_5",m,7000+s) for s in range(20)]
        print(m, {k: round(st.mean(r[k] for r in rs),2) for k in rs[0]})
