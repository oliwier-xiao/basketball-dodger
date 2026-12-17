import json, statistics as st, sys
V=sys.argv[1] if len(sys.argv)>1 else 'base'
def ms(xs):
    n=len(xs); return (st.mean(xs), st.pstdev(xs)/n**.5 if n>1 else 0, n) if n else (float('nan'),0,0)
E=json.load(open(f'pol_epi_{V}.json')); G=json.load(open(f'pol_gap_{V}.json'))
out=["## Pełne epizody v0.5 (100 ziaren od 7000), polityka -> zwrot, med. przeżycia, swish/ep, trafień/ep"]
for d in (1,2,3):
    for m in ("plan","swish","tap"):
        v=[e for e in E if e['diff']==d and e['mode']==m]
        r=ms([e['ret'] for e in v])
        out.append(f"D{d} {m:6s}: zwrot {r[0]:6.1f}±{r[1]:.1f}, med przeżycia {st.median(e['sec'] for e in v):5.1f}s, zginęło {sum(e['died'] for e in v)}%, swish/ep {st.mean(e['sw'] for e in v):5.1f}, trafień {st.mean(e['mk'] for e in v):5.1f}")
    # sparowane
    for m in ("swish","tap"):
        pl={e['seed']:e['ret'] for e in E if e['diff']==d and e['mode']=="plan"}
        df=[e['ret']-pl[e['seed']] for e in E if e['diff']==d and e['mode']==m]
        r=ms(df); out.append(f"   {m} − plan (parami): {r[0]:+.1f}±{r[1]:.1f}")
    sw={e['seed']:e['ret'] for e in E if e['diff']==d and e['mode']=="swish"}
    df=[e['ret']-sw[e['seed']] for e in E if e['diff']==d and e['mode']=="tap"]
    r=ms(df); out.append(f"   tap − swish (parami): {r[0]:+.1f}±{r[1]:.1f}")
out.append(f"\n## Forki w przerwie (stan po trafieniu planu, D2, 400 ziaren), horyzont 8 s: N={len(G)}")
def b(n): return '0-1' if n<=1 else '2' if n==2 else '3+'
def rep(name,key,keys):
    out.append(f"-- wg {name}")
    for k in keys:
        sub=[r for r in G if b(r[key])==k]
        s=ms([r['swish']['ret']-r['tap']['ret'] for r in sub]); p=ms([r['swish']['ret']-r['plan']['ret'] for r in sub])
        out.append(f"   {k:4s} (n={len(sub):4d}): preview-swish − preview-tap {s[0]:+.2f}±{s[1]:.2f}; preview-swish − plan {p[0]:+.2f}±{p[1]:.2f}; swish/fork {st.mean([r['swish']['sw'] for r in sub] or [0]):.2f} vs plan {st.mean([r['plan']['sw'] for r in sub] or [0]):.2f}; serca straconych swish {st.mean([r['swish']['hl'] for r in sub] or [0]):.2f} tap {st.mean([r['tap']['hl'] for r in sub] or [0]):.2f}")
rep("mooków w 110 px od NASTĘPNEJ obręczy (n110_nh)","n110_nh",('0-1','2','3+'))
rep("mooków w 110 px od gracza w chwili forka (n110_p)","n110_p",('0-1','2','3+'))
s=ms([r['swish']['ret']-r['tap']['ret'] for r in G]); p=ms([r['swish']['ret']-r['plan']['ret'] for r in G])
out.append(f"-- razem: swish−tap {s[0]:+.2f}±{s[1]:.2f}, swish−plan {p[0]:+.2f}±{p[1]:.2f}")
out.append("-- wg odległości obrońcy od następnej obręczy w chwili forka")
for lab,lo,hi in (("<80",0,80),("80-150",80,150),(">=150",150,999)):
    sub=[r for r in G if lo<=r['orb_nh']<hi]
    s=ms([r['swish']['ret']-r['tap']['ret'] for r in sub]); out.append(f"   {lab:7s} (n={len(sub)}): swish−tap {s[0]:+.2f}±{s[1]:.2f}")
print("\n".join(out)); open(f'pol_an_{V}.txt','w').write("\n".join(out))
