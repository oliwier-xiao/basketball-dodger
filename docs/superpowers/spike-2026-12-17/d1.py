from multiprocessing import Pool
import tl
if __name__ == "__main__":
    with Pool(16) as p:
        for se, cap in ((6.0,4),(7.0,4),(8.0,4),(7.0,3),(8.0,3)):
            ovr={"DIFF":{1:dict(spawn_every=se,chasers=cap)}}
            R=p.map(tl.job_ep,[("v0_4",1,s,"heur",ovr) for s in range(5000,5100)])
            B=p.map(tl.job_ep,[("v0_4",1,s,("bait",dict(aim=False,charge_safe=0.0,k=3)),ovr) for s in range(5000,5100)])
            print(se,cap,"heur med",tl.med(r['sec'] for r in R),"dead",sum(r['died'] for r in R),"ret",tl.ms(r['ret'] for r in R),"| bait3 med",tl.med(r['sec'] for r in B),"ret",tl.ms(r['ret'] for r in B))
