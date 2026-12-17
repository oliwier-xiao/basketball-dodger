import sys, json
from multiprocessing import Pool
import forks5 as F
if __name__ == "__main__":
    ver, diff, nseed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); caps = [int(c) for c in sys.argv[4].split(",")]
    cfgs = json.loads(sys.argv[5]); plan = (ver == "v0_5") if len(sys.argv) < 7 else bool(int(sys.argv[6]))
    with Pool(16) as p:
        for ovr in cfgs:
            rows = F.collect(p, ver, diff, nseed, ovr, caps, plan)
            print(json.dumps(ovr), f"[{len(rows)} forks]")
            print("  bait-ign        :", F.curve(rows))
            for nm, lo, hi in (("streak 0-1", 0, 1), ("streak>=2 ", 2, 99)):
                L = [r for r in rows if lo <= r[4] <= hi]
                print(f"  bait-ign {nm}:", F.table(L, key=lambda r: r[0]))
            print("  catch-ign       :", F.table(rows, pairs=(("catch","ign"),)))
            print("  bait-catch      :", F.table(rows, pairs=(("bait","catch"),)))
            print("  hearts crown phase bait/catch (all n): %.2f/%.2f" % (sum(r[5]["bait"]["hp"] for r in rows)/len(rows), sum(r[5]["catch"]["hp"] for r in rows)/len(rows)), flush=True)
