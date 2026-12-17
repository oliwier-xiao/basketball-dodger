import sys
from multiprocessing import Pool
import tl
import json
SEEDS = list(range(5000, 5040))
OVR = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
if __name__ == "__main__":
    ver = sys.argv[1]
    with Pool(int(__import__('os').environ.get('NPROC','4'))) as p:
        for d in (2,):
            for name, spec in (("random","random"),("evader","evader"),("heur","heur"),("bait",("bait",{})),("only-crowns",("farm",dict(kind="crowns"))),("only-shots(ignore crown)",("farm",dict(kind="shots"))),("always-catch",("farm",dict(kind="always")))):
                R = p.map(tl.job_ep, [(ver, d, s, spec, OVR) for s in SEEDS])
                o = sum(r["outs"] for r in R); on = sum(r["outs_new"] for r in R)
                print(f"D{d} {name:26s} ret={tl.ms(r['ret'] for r in R):>12s} sec med={tl.med(r['sec'] for r in R):3.0f} makes={tl.ms(r['makes'] for r in R):>10s} crowns={tl.ms(r['crowns'] for r in R):>10s} outs={tl.ms(r['outs'] for r in R):>11s} (wave {sum(r['outs_wave'] for r in R)/len(R):.1f} king {sum(r['outs_king'] for r in R)/len(R):.1f}) outs_new={on/len(R):.2f}/ep = {on/max(o,1):.1%} of outs; hearts={tl.ms(r['hearts_lost'] for r in R)}")
