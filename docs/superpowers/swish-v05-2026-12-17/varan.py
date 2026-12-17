import json, sys, statistics as st, math
def ms(xs):
    n=len(xs); return (st.mean(xs), st.pstdev(xs)/n**.5 if n>1 else 0, n) if n else (float('nan'),0,0)
def b110(n): return '0-1' if n<=1 else '2' if n==2 else '3+'
def fmt(m): return f"{m[0]:+.2f}±{m[1]:.2f}({m[2]})"
def summarize(tag):
    R=json.load(open(f"var_{tag}.json")); o={}
    if "swish" in R:
        S=R["swish"]
        o["s_all"]=ms([r['d_ret'] for r in S])
        for k in ('0-1','2','3+'): o["s"+k]=ms([r['d_ret'] for r in S if b110(r['n110'])==k])
        o["s01"]=ms([r['d_ret'] for r in S if r['n110']<=1])
        for lab,lo,hi in (("<80",0,80),("80-150",80,150),(">=150",150,999)):
            o["so"+lab]=ms([r['d_ret'] for r in S if lo<=r['orb_d']<hi])
            o["s3o"+lab]=ms([r['d_ret'] for r in S if r['n110']>=3 and lo<=r['orb_d']<hi])
        o["s3age<1"]=ms([r['d_ret'] for r in S if r['n110']>=3 and 6-r['hoop_t']<1])
        o["s3win"]=ms([r['d_ret'] for r in S if r['n110']>=3 and r['combo']>0])
    if "crown" in R:
        C=R["crown"]
        for lab,f in (("n<=2",lambda r:r['n']<=2),("n1",lambda r:r['n']==1),("n2",lambda r:r['n']==2),("n3-5",lambda r:3<=r['n']<=5),("n6-7",lambda r:6<=r['n']<=7),("n>=8",lambda r:r['n']>=8)):
            o["c"+lab]=ms([r['d_ret'] for r in C if f(r)])
    if "surv" in R:
        for ag in ("plan","crown3"):
            v=[r for r in R["surv"] if r['agent']==ag]
            o["med_"+ag]=st.median(r['sec'] for r in v); o["ret_"+ag]=ms([r['ret'] for r in v]); o["sw_"+ag]=st.mean(r['sw'] for r in v)
    return o
if __name__=="__main__":
    for t in sys.argv[1:]:
        o=summarize(t); print("==",t)
        for k,v in o.items(): print("  ",k, fmt(v) if isinstance(v,tuple) else f"{v:.2f}")
