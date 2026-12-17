import sys, json, random, statistics as st
HERE="/tmp/claude-1000/s/245051813575/scratchpad/swish05"
sys.path.insert(0,HERE)
from runvar import *
if __name__=="__main__":
    variant=sys.argv[1]
    with Pool(12) as p:
        res=p.map(surv_v,[(variant,ag,7000+s) for ag in ("plan","crown3") for s in range(300)],chunksize=4)
    json.dump(res,open(f"{HERE}/surv300_{variant}.json","w"))
    rng=random.Random(1); o=[]
    for ag in ("plan","crown3"):
        v=[r['sec'] for r in res if r['agent']==ag]
        bs=sorted(st.median(rng.choices(v,k=len(v))) for _ in range(1000))
        rt=[r['ret'] for r in res if r['agent']==ag]
        o.append(f"{variant} {ag}: med {st.median(v):.1f}s [90% CI {bs[50]:.1f}-{bs[950]:.1f}], zwrot {st.mean(rt):.1f}±{st.pstdev(rt)/len(rt)**.5:.1f}, zginęło {sum(r['died'] for r in res if r['agent']==ag)/300:.0%}")
    print("\n".join(o))
