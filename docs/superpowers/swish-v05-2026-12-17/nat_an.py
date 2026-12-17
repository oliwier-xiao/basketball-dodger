import json, statistics as st
R=json.load(open('nat.json'))
def q(xs,p):
    xs=sorted(xs); return xs[min(len(xs)-1,int(p*len(xs)))] if xs else float('nan')
def ms(xs):
    n=len(xs); return (st.mean(xs), st.pstdev(xs)/n**.5 if n>1 else 0, n) if n else (float('nan'),0,0)
out=[]
groups={}
for e in R:
    groups.setdefault((e['release'],e['ag'],e['diff']),[]).append(e)
out.append("## Epizody: przeżycie/zwrot/swishe (300 epizodów, ziarna 7000+)")
for k,v in sorted(groups.items()):
    sec=[e['sec'] for e in v]; ret=[e['ret'] for e in v]
    out.append(f"{k[0]} {k[1]:9s} D{k[2]}: med przeżycia {st.median(sec):.1f}s, zginęło {sum(e['died'] for e in v)/len(v):.0%}, zwrot {ms(ret)[0]:.1f}±{ms(ret)[1]:.1f}, makes {st.mean(e['makes'] for e in v):.1f}, swish/ep {st.mean(e['swishes'] for e in v):.2f}, 3-pt/ep {st.mean(e['threes'] for e in v):.1f}")
H={}
for k,v in groups.items():
    H[k]=[r for e in v for r in e['rows']]
out.append("\n## Dynamika obrońcy: czas od pojawienia się obręczy do wejścia pierwszego obrońcy w pierścień (<72 px)")
for k,rows in sorted(H.items()):
    ok=[r['t_ring'] for r in rows if r['t_ring'] is not None]
    out.append(f"{k[0]} {k[1]:9s} D{k[2]}: hoops={len(rows)}, dotarł {len(ok)/len(rows):.0%}; t_ring (tylko dotarli) med {q(ok,.5):.2f} p25 {q(ok,.25):.2f} p75 {q(ok,.75):.2f} p90 {q(ok,.9):.2f}; już w pierścieniu przy pojawieniu {sum(1 for r in rows if r['orb0']<72)/len(rows):.0%}; orb0 med {q([r['orb0'] for r in rows],.5):.0f}px; t_ring<1s: {sum(1 for r in rows if r['t_ring'] is not None and r['t_ring']<1)/len(rows):.0%}, <2.5s: {sum(1 for r in rows if r['t_ring'] is not None and r['t_ring']<2.5)/len(rows):.0%}")
    if k[2]==3:
        ok2=[r['t_ring_all'] for r in rows if r['t_ring_all'] is not None]
        out.append(f"    D3 oboje w pierścieniu: dotarli {len(ok2)/len(rows):.0%}, med {q(ok2,.5):.2f}")
out.append("\n## Hipoteza 'agent się przygotuje': stan w chwili pojawienia się obręczy")
for k,rows in sorted(H.items()):
    if k[2]!=2: continue
    dp=[r['dp0'] for r in rows]
    zone=sum(r['zone0'] for r in rows)/len(rows)
    both=[r for r in rows if r['t_zone'] is not None]
    # kto pierwszy: gracz w strefie (80,215] przed obrońcą w pierścieniu
    first_p=sum(1 for r in rows if r['t_zone'] is not None and (r['t_ring'] is None or r['t_zone']<=r['t_ring']))
    first_o=sum(1 for r in rows if r['t_ring'] is not None and (r['t_zone'] is None or r['t_ring']<r['t_zone']))
    nei=len(rows)-first_p-first_o
    out.append(f"{k[0]} {k[1]:9s}: hoops={len(rows)} dp0 med {q(dp,.5):.0f}px (p25 {q(dp,.25):.0f}, p75 {q(dp,.75):.0f}); gracz już w strefie 80-215 przy spawnie {zone:.0%}; pierwszy w strefie/pierścieniu: gracz {first_p/len(rows):.0%}, obrońca {first_o/len(rows):.0%}, żaden {nei/len(rows):.0%}; zdarzyło się trafienie {sum(r['makes']>0 for r in rows)/len(rows):.0%}, wygasło {sum(r['expired']>0 for r in rows)/len(rows):.0%}")
out.append("\n## Jak często realny agent rzuca swisha (na obręcz, D2)")
def b110(n): return '0-1' if n<=1 else '2' if n==2 else '3+'
for k,rows in sorted(H.items()):
    if k[2]!=2: continue
    out.append(f"-- {k[0]} {k[1]}: swish/obręcz {sum(r['swishes']>0 for r in rows)/len(rows):.1%}, swish/trafienie {sum(r['swishes'] for r in rows)/max(1,sum(r['makes'] for r in rows)):.1%}")
    for lab,cond in (("zone0=tak",lambda r:r['zone0']),("zone0=nie",lambda r:not r['zone0']),("w oknie serii",lambda r:r['combo0']),("poza oknem serii",lambda r:not r['combo0'])):
        sub=[r for r in rows if cond(r)]
        out.append(f"   {lab:18s}: obręczy {len(sub):5d}, swish/obręcz {sum(r['swishes']>0 for r in sub)/max(1,len(sub)):.1%}, strzał naładowany {sum(1 for r in sub if r['shot'] and r['shot']['charged'])/max(1,len(sub)):.1%}")
    # swish wg tłumu w chwili rzutu
    sh=[r for r in rows if r['shot']]
    for kk in ('0-1','2','3+'):
        sub=[r for r in sh if b110(r['shot']['n110'])==kk]
        out.append(f"   tłum przy rzucie n110={kk}: rzutów {len(sub)}, swish {sum(r['swishes']>0 for r in sub)/max(1,len(sub)):.1%}, trafiony {sum(r['makes']>0 for r in sub)/max(1,len(sub)):.1%}")
    for lab,lo,hi in (("<1s",0,1),("1-2.5s",1,2.5),(">=2.5s",2.5,99)):
        sub=[r for r in sh if lo<=r['shot']['age']<hi]
        out.append(f"   wiek obręczy przy rzucie {lab}: rzutów {len(sub)}, swish {sum(r['swishes']>0 for r in sub)/max(1,len(sub)):.1%}")
    for lab,lo,hi in (("<80",0,80),("80-150",80,150),(">=150",150,999)):
        sub=[r for r in sh if lo<=r['shot']['orb']<hi]
        out.append(f"   obrońca-obręcz przy rzucie {lab}: rzutów {len(sub)}, swish {sum(r['swishes']>0 for r in sub)/max(1,len(sub)):.1%}, zablokowany {sum(r['blocked']>0 for r in sub)/max(1,len(sub)):.1%}")
print("\n".join(out)); open('nat_an.txt','w').write("\n".join(out))
