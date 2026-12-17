from multiprocessing import Pool
import tl, sys
ver=sys.argv[1]
if __name__ == "__main__":
    with Pool(16) as p:
        for se in (5.5,):
            ovr={"DIFF":{2:dict(spawn_every=se)}}
            B=p.map(tl.job_ep,[(ver,2,s,("bait",{}),ovr) for s in range(5000,5100)])
            H=p.map(tl.job_ep,[(ver,2,s,"heur",ovr) for s in range(5000,5100)])
            print(se,"bait med",tl.med(r['sec'] for r in B),"appear>=3",sum(r['appear']>=3 for r in B),"ret",tl.ms(r['ret'] for r in B),"| heur med",tl.med(r['sec'] for r in H),tl.ms(r['ret'] for r in H))
