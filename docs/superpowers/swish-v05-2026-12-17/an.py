import json, statistics as st, sys
def ms(xs):
    return (st.mean(xs), (st.pstdev(xs)/len(xs)**.5 if len(xs)>1 else 0), len(xs)) if xs else (float('nan'),0,0)
def b(n): return "3+" if n>=3 else str(n)
for tag in sys.argv[1:]:
    R = json.load(open(tag+".json"))
    print(f"\n== {tag} (N={len(R)})")
    print("d_ret wg n110:", " | ".join(f"{k}: {m:+.2f}±{s:.2f} ({c})" for k in ("0","1","2","3+") for m,s,c in [ms([r['d_ret'] for r in R if b(r['n110'])==k])]))
    if "streak" in R[0]:
        for lab, cond in (("seria 0 (combo=0)", lambda r: r['combo']<=0), ("w oknie serii (combo>0)", lambda r: r['combo']>0)):
            sub=[r for r in R if cond(r)]
            print(f"  {lab} N={len(sub)}:", " | ".join(f"{k}: {m:+.2f}±{s:.2f} ({c})" for k in ("0","1","2","3+") for m,s,c in [ms([r['d_ret'] for r in sub if b(r['n110'])==k])]))
    hot=[r for r in R if b(r['n110'])=="3+"]
    keys=sorted({k for r in hot for k in r['swish']['parts']} | {k for r in hot for k in r['safe']['parts']})
    dd={k: st.mean(x['swish']['parts'].get(k,0)-x['safe']['parts'].get(k,0) for x in hot) for k in keys}
    print("  składniki przy 3+ (swish − tap):", ", ".join(f"{k} {v:+.3f}" for k,v in dd.items() if abs(v)>0.005))
    for mode in ("safe","swish"):
        tm=[r[mode]['t_make'] for r in hot if r[mode]['t_make'] is not None]
        print(f"  3+ {mode}: trafienie w {len(tm)/len(hot):.0%} forków, krok trafienia med {st.median(tm) if tm else '-'}; serca stracone śr {st.mean(r[mode]['hl'] for r in hot):.2f}" if False else f"  3+ {mode}: trafienie w {len(tm)/len(hot):.0%}, mediana kroku trafienia {st.median(tm) if tm else '-'}")
