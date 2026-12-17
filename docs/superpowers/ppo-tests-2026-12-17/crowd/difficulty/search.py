import sys, random, json
from multiprocessing import Pool
import diff_lib as D
SP = {1: dict(c=[3,4,5], sp=[6,7,8,9], fs=[0.0], g=[12,15,20,25], rmin=[.45,.6,.8], rt=[60,90,120]),
      2: dict(c=[4,5,6], sp=[5,5.5,6,6.5], fs=[0.0,.05], g=[10,12,15], rmin=[.3,.4,.5,.6], rt=[60,75,90]),
      3: dict(c=[5,6,7,8], sp=[3.5,4,4.5,5], fs=[0.0,.05,.1,.15], g=[8,10,12], rmin=[.2,.3,.4,.5], rt=[45,60,75])}
if __name__ == "__main__":
    d = int(sys.argv[1]); N = int(sys.argv[2]); rng = random.Random(d)
    res = []
    with Pool(4) as p:
        for i in range(N):
            L = {k: rng.choice(v) for k, v in SP[d].items()}
            o = D.evaluate(p, d, L, 60)
            res.append((D.loss(o, d), L, {f"{k[0][-1]}{k[1][0]}": round(v[0]) for k, v in o.items()}))
            print(round(res[-1][0], 3), L, res[-1][2], flush=True)
    res.sort(key=lambda r: r[0]); json.dump(res, open(f"search_D{d}.json", "w"))
