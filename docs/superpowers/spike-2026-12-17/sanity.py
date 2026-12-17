import sys
sys.path.insert(0, "/tmp/claude-1000/s/245051813575/scratchpad/spike")
import tl
tl.configure("v0_5")
G, C = tl.M.G, tl.M.C
def setup(d, charge_ticks, extra=()):
    g = G.Game(2, 1); g.chasers = []; g.orbiters = []; g.spawn_timer = 99; g.crown_timer = 1e9
    g.px, g.py = 300.0, 200.0; g.hoop.x, g.hoop.y = 300.0 + d, 200.0; g.hoop.time = 99
    for (x, y) in extra: g.chasers.append(G.Chaser(x, y, False))
    return g
def shoot(g, hold):
    for _ in range(hold): g.step((0, 1)) if False else [g.tick(0, 1) for _ in range(1)]
    for _ in range(400):
        g.tick(0, 0)
        if g.hoop is None or g.hoop is not None and g.ball is None and g.stats["shots"] and g.ticks > hold + 80: break
    return g
# d=150: swish gdy reach in [150,175] -> charge in [0.5333,0.6667] => hold 32..40 ticks
for hold in (20, 33, 38, 45):
    g = setup(150, hold, [(300, 260), (330, 215)])  # dwa mooki w promieniu 110, najblizszy (330,215)
    shoot(g, hold)
    print(f"d=150 hold={hold:2d} reach={80+150*min(1,hold/60):.0f} makes={g.stats['makes']} swish={g.stats['swishes']} bonks={g.stats['bonks']} chasers_left={len(g.chasers)} r_swish={g.reward_parts['swish']:.1f}")
# szybki rzut z bliska bez ladowania: d=65, hold=3
g = setup(65, 3, [(300, 260)]); shoot(g, 3)
print("near tap: makes", g.stats["makes"], "swish", g.stats["swishes"], "bonks", g.stats["bonks"])
# spawn fix: sufit, potem czyszczenie
g = G.Game(2, 3); g.hoop.time = 1e9
cap = g.diff["chasers"]; g.spawn_timer = 0
for _ in range(60 * 40): g.tick(0, 0) if g.hearts > 0 else None; g.invuln = 99
print("po 40 s mookow:", len(g.chasers), "cap", cap)
g.chasers = g.chasers[:-1]; t0 = g.ticks; n0 = len(g.chasers)
while len(g.chasers) == n0 and g.ticks - t0 < 600: g.tick(0, 0); g.invuln = 99
print(f"po zwolnieniu miejsca spawn po {(g.ticks - t0)/60:.2f}s (okres {g.spawn_interval():.2f}s; stara wersja: 0.0 s)")
# fala + KING
g = setup(150, 0, [(330, 215), (300, 250), (300, 400), (600, 100)]); g.crown = G.Crown(g.px + 5, g.py); g.crown_timer = 0
g.tick(0, 0)
print("fala: outs_wave", g.stats["outs_wave"], "left", len(g.chasers), "king", round(g.king, 2), "rew out", g.reward_parts["out"], "crown", g.reward_parts["crown"])
print("obs len", len(g.observation()), G.OBS_NAMES[-5:], g.observation()[-3:])
