import sys, statistics as st
from multiprocessing import Pool
import tl, run_port as R
PR = {"P1(10/.3/60)": dict(CEIL_GROW_EVERY=10, SPAWN_RAMP_MIN=.3, SPAWN_RAMP_T=60),
      "g12/.4/75": dict(CEIL_GROW_EVERY=12, SPAWN_RAMP_MIN=.4, SPAWN_RAMP_T=75),
      "g15/.45/90": dict(CEIL_GROW_EVERY=15, SPAWN_RAMP_MIN=.45, SPAWN_RAMP_T=90),
      "g15/.3/60": dict(CEIL_GROW_EVERY=15, SPAWN_RAMP_MIN=.3, SPAWN_RAMP_T=60),
      "g10/.45/90": dict(CEIL_GROW_EVERY=10, SPAWN_RAMP_MIN=.45, SPAWN_RAMP_T=90),
      "g20/.6/90": dict(CEIL_GROW_EVERY=20, SPAWN_RAMP_MIN=.6, SPAWN_RAMP_T=90)}
if __name__ == "__main__":
    with Pool(4) as p:
        for ver in ("v0_2", "v0_3", "v0_4"):
            for nm, pr in PR.items():
                o = dict(R.M2, **pr) if ver != "v0_1" else dict(pr)
                if ver == "v0_4": o.update(R.T20)
                row = []
                for d in (1, 2, 3):
                    Rr = p.map(R.ep, [(ver, d, 5000 + s, o, "heuristic") for s in range(100)])
                    row.append(f"D{d} med={st.median(r['sec'] for r in Rr):5.1f} ret={st.mean(r['ret'] for r in Rr):6.1f}")
                print(ver, f"{nm:13s}", " | ".join(row), flush=True)
