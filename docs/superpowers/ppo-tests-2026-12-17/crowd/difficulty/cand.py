import sys, json
from multiprocessing import Pool
import diff_lib as D
C = {
 "A": {1:dict(c=4,sp=8,fs=0,g=15,rmin=.6,rt=90), 2:dict(c=6,sp=6.5,fs=.05,g=12,rmin=.4,rt=75), 3:dict(c=7,sp=4.5,fs=.15,g=8,rmin=.2,rt=60)},
 "B": {1:dict(c=4,sp=8,fs=0,g=15,rmin=.6,rt=90), 2:dict(c=6,sp=6.5,fs=.05,g=12,rmin=.4,rt=75), 3:dict(c=7,sp=4.5,fs=.1,g=8,rmin=.3,rt=60)},
 "C": {1:dict(c=4,sp=8,fs=0,g=15,rmin=.6,rt=90), 2:dict(c=5,sp=6,fs=.05,g=12,rmin=.4,rt=75), 3:dict(c=7,sp=4.5,fs=.15,g=10,rmin=.3,rt=60)},
 "C2": {1:dict(c=4,sp=8,fs=0,g=15,rmin=.6,rt=90), 2:dict(c=6,sp=5.5,fs=0,g=12,rmin=.4,rt=75), 3:dict(c=7,sp=4.5,fs=.1,g=8,rmin=.3,rt=60)},
 "C3": {1:dict(c=4,sp=8,fs=0,g=15,rmin=.6,rt=90), 2:dict(c=6,sp=5.5,fs=0,g=15,rmin=.5,rt=90), 3:dict(c=7,sp=4.5,fs=.1,g=8,rmin=.3,rt=60)},
}
if __name__ == "__main__":
    n = int(sys.argv[1]); names = sys.argv[2:]
    with Pool(4) as p:
        for nm in names:
            for d in (1,2,3):
                o = D.evaluate(p, d, C[nm][d], n)
                print(nm, d, {f"{k[0][-1]}{k[1][0]}":round(v[0]) for k,v in o.items()}, round(D.loss(o,d),3), flush=True)
