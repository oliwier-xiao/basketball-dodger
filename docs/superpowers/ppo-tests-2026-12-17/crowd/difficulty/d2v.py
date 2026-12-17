from multiprocessing import Pool
import diff_lib as D
V = {"E1":dict(c=6,sp=5.5,fs=0,g=12,rmin=.5,rt=75), "E2":dict(c=6,sp=5.5,fs=0,g=12,rmin=.4,rt=90), "E3":dict(c=6,sp=5.5,fs=0,g=15,rmin=.5,rt=90), "E4":dict(c=6,sp=5.5,fs=0,g=12,rmin=.6,rt=75), "E5":dict(c=6,sp=5.5,fs=0,g=15,rmin=.6,rt=90)}
if __name__=="__main__":
    with Pool(4) as p:
        for nm,L in V.items():
            o=D.evaluate(p,2,L,100); print(nm,{f"{k[0][-1]}{k[1][0]}":round(v[0]) for k,v in o.items()},flush=True)
