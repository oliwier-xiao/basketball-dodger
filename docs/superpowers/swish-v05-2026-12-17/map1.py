import json, statistics as st, sys
def ms(xs):
    n=len(xs)
    return (st.mean(xs), st.pstdev(xs)/n**.5 if n>1 else 0, n) if n else (float('nan'),0,0)
def b110(r): n=r['n110']; return '0-1' if n<=1 else '2' if n==2 else '3+'
def borb(r): d=r['orb_d']; return '<80' if d<80 else '80-150' if d<150 else '>=150'
def bage(r): a=6.0-r['hoop_t']; return '<1' if a<1 else '1-2.5' if a<2.5 else '>=2.5'
out=[]
for tag in sys.argv[1:]:
    R=json.load(open(tag+'.json'))
    out.append(f"\n### {tag} N={len(R)}")
    out.append("marginal n110: "+" | ".join(f"{k}: {m:+.2f}±{s:.2f} (n={c})" for k in ('0-1','2','3+') for m,s,c in [ms([r['d_ret'] for r in R if b110(r)==k])]))
    out.append("marginal orb_d: "+" | ".join(f"{k}: {m:+.2f}±{s:.2f} (n={c})" for k in ('<80','80-150','>=150') for m,s,c in [ms([r['d_ret'] for r in R if borb(r)==k])]))
    out.append("marginal age: "+" | ".join(f"{k}: {m:+.2f}±{s:.2f} (n={c})" for k in ('<1','1-2.5','>=2.5') for m,s,c in [ms([r['d_ret'] for r in R if bage(r)==k])]))
    out.append("cells (n110 x orb x age): d_ret±SEM (n)")
    for k1 in ('0-1','2','3+'):
        for k2 in ('<80','80-150','>=150'):
            row=[]
            for k3 in ('<1','1-2.5','>=2.5'):
                m,s,c=ms([r['d_ret'] for r in R if b110(r)==k1 and borb(r)==k2 and bage(r)==k3])
                row.append(f"{m:+.2f}±{s:.2f} ({c})" if c>=5 else f"-- ({c})")
            out.append(f"  n110={k1:4s} orb={k2:7s}: age<1: {row[0]:20s} 1-2.5: {row[1]:20s} >=2.5: {row[2]}")
print("\n".join(out))
