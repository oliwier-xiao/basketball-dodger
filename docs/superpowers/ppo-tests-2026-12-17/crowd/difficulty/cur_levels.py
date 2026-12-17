import diff_lib as D
from multiprocessing import Pool
cur = {1:dict(c=4,sp=6.0,fs=0.0,g=10,rmin=.3,rt=60),2:dict(c=6,sp=5.5,fs=0.0,g=10,rmin=.3,rt=60),3:dict(c=8,sp=3.5,fs=.15,g=10,rmin=.3,rt=60)}
if __name__=="__main__":
  with Pool(4) as p:
    for d in (1,2,3):
        o=D.evaluate(p,d,cur[d],60)
        print(d, {f"{k[0][-1]}{k[1][0]}":round(v[0]) for k,v in o.items()}, round(D.loss(o,d),2), flush=True)
