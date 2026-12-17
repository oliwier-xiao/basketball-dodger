# Pomiar po zmianie reguły obręczy (HEAD 00b35c9): przed → po

Wszystkie liczby z uruchomień na HEAD 00b35c9, bez zmian w repo. Przed = `results/rewizja_2026-12-17/*.json`. Po = `acc/` (akceptacja, `--workers 12 --supplement 1000`, ziarna 7000+, forki korony 11000+) i `pol/` (polityki). Pełny dziennik akceptacji: `acc/akceptacja.md`.

## 1. Fakty: warunki stopu

### v0.1–v0.4 (PASS→FAIL albo mediana > 10%)
- Kryterium PASS→FAIL: **swish v0_3** (3+ ze −0,29±0,09 na −0,11±0,09, 300 ziaren; na 1000 ziaren −0,23±0,05 → −0,10±0,05). Poza tym zmiany tylko FAIL→PASS (swish v0_2, podpunkt „2” w v0_5).
- Mediany > 10% (heuristic/crown3): v0_2 D1 −18,3%; v0_3 D1 −18,0%; v0_4 D1 heuristic −26,7%; v0_4 D1 crown3 −13,9%; v0_4 D2 heuristic −14,0%; v0_4 D3 heuristic +12,9%; v0_4 D3 crown3 +12,7%; v0_1 D2 heuristic −10,0% (granica, 57,7→52,0 s).
- Kryterium „mediany w granicach 10%” było FAIL przed i jest FAIL po.
- Zwrot heurystyki spada wyraźnie w v0_1 D1–D3 (−2,4…−3,0) i v0_2 (D1 62,1→33,8; D2 39,4→25,0; D3 22,8→15,0), v0_3 D1 −6,2, v0_4 D1 −6,7.
- Liczba kryteriów głównych PASS: 7/11 przed, 7/11 po.

### v0.5
- Swish 3+ (D2, swish−tap): 300 ziaren −0,05±0,10 (przed +0,19±0,10), **nieistotne** (|d| < 2 SEM). 1000 ziaren −0,18±0,05 (przed +0,09±0,06), istotne (3,6 SEM).
- Korona v0_5: n≤2 −1,52±0,17 (przed −0,86±0,23), czyli nadal ujemna. n≥8 +3,74±0,23 (przed +4,90±0,35), czyli niżej, nie wyżej. n 3–4 +0,24±0,20 (przed +1,73±0,28); różnica n≥8 vs 3–4 nadal istotna.
- Korona v0_4: n≤2 +0,04±0,15 (przed −0,93±0,16), czyli **nie jest ujemna** (≈0, kryterium „≤1 SEM” PASS). n≥8 +3,10±0,26 (przed +3,37±0,30).

## Kryteria przed → po

| kryterium | przed | po |
|---|---|---|
| mediany | FAIL | FAIL |
| porządek | PASS | PASS |
| korona v0_4 n=1-2 | PASS | PASS |
| korona v0_4 n>=8 | PASS | PASS |
| korona v0_5 n=1-2 | PASS | PASS |
| korona v0_5 n>=8 | PASS | PASS |
| swish v0_2 | FAIL | PASS **ZMIANA** |
| swish v0_2 (0,1 +) | PASS | PASS |
| swish v0_2 (3+ −) | FAIL | PASS **ZMIANA** |
| swish v0_2 (2) | PASS | PASS |
| swish v0_3 | PASS | FAIL **ZMIANA** |
| swish v0_3 (0,1 +) | PASS | PASS |
| swish v0_3 (3+ −) | PASS | FAIL **ZMIANA** |
| swish v0_3 (2) | PASS | PASS |
| swish v0_4 | FAIL | FAIL |
| swish v0_4 (0,1 +) | PASS | PASS |
| swish v0_4 (3+ −) | FAIL | FAIL |
| swish v0_4 (2) | PASS | PASS |
| swish v0_5 | FAIL | FAIL |
| swish v0_5 (0,1 +) | FAIL | FAIL |
| swish v0_5 (3+ −) | FAIL | FAIL |
| swish v0_5 (2) | FAIL | PASS **ZMIANA** |
| degeneraty | PASS | PASS |

PASS przed: 7/11, po: 7/11 (kryteria główne, bez podpunktów swisha).

## Mediana przeżycia i średni zwrot (wszystkie wydania, poziomy, agenci)

| klucz | mediana przed [s] | po [s] | Δ% | zwrot przed | zwrot po | Δ zwrot |
|---|---|---|---|---|---|---|
| v0_1/D1/random | 10.0 | 10.0 | +0.0% | -4.3±0.0 | -4.3±0.0 | +0.0 |
| v0_1/D1/evader | 29.6 | 32.5 | +9.7% | -3.4±0.0 | -3.3±0.0 | +0.0 |
| v0_1/D1/heuristic | 77.8 | 73.1 | -6.1% | 17.4±0.8 | 14.4±0.8 | -3.0 |
| v0_1/D2/random | 10.0 | 10.0 | +0.0% | -4.3±0.0 | -4.3±0.0 | +0.0 |
| v0_1/D2/evader | 26.6 | 27.3 | +2.5% | -3.4±0.0 | -3.3±0.0 | +0.0 |
| v0_1/D2/heuristic | 57.7 | 52.0 | -10.0% **>10%** | 11.6±0.6 | 9.2±0.5 | -2.4 |
| v0_1/D3/random | 9.6 | 9.6 | +0.0% | -4.3±0.0 | -4.3±0.0 | -0.0 |
| v0_1/D3/evader | 25.1 | 25.1 | -0.3% | -3.4±0.0 | -3.4±0.0 | +0.0 |
| v0_1/D3/heuristic | 44.2 | 45.3 | +2.5% | 7.9±0.5 | 5.2±0.4 | -2.7 |
| v0_2/D1/random | 10.0 | 10.0 | +0.0% | -4.0±0.0 | -4.0±0.0 | +0.0 |
| v0_2/D1/evader | 29.6 | 32.5 | +9.7% | -3.4±0.0 | -3.3±0.0 | +0.0 |
| v0_2/D1/heuristic | 104.5 | 85.4 | -18.3% **>10%** | 62.1±2.4 | 33.8±1.5 | -28.3 |
| v0_2/D2/random | 10.0 | 10.0 | +0.0% | -4.0±0.0 | -4.0±0.0 | +0.0 |
| v0_2/D2/evader | 26.6 | 27.3 | +2.5% | -3.4±0.0 | -3.3±0.0 | +0.0 |
| v0_2/D2/heuristic | 67.5 | 61.5 | -8.9% | 39.4±1.7 | 25.0±1.0 | -14.4 |
| v0_2/D3/random | 9.6 | 9.6 | +0.0% | -4.0±0.0 | -4.0±0.0 | -0.0 |
| v0_2/D3/evader | 25.1 | 25.1 | -0.3% | -3.4±0.0 | -3.4±0.0 | +0.0 |
| v0_2/D3/heuristic | 46.1 | 47.6 | +3.1% | 22.8±1.0 | 15.0±0.6 | -7.8 |
| v0_3/D1/random | 10.0 | 10.0 | +0.0% | -4.0±0.0 | -4.0±0.0 | -0.0 |
| v0_3/D1/evader | 31.6 | 30.7 | -2.9% | -3.3±0.0 | -3.3±0.0 | +0.0 |
| v0_3/D1/heuristic | 74.9 | 61.5 | -18.0% **>10%** | 25.7±1.1 | 19.5±0.8 | -6.2 |
| v0_3/D2/random | 10.0 | 10.0 | +0.0% | -4.0±0.0 | -4.0±0.0 | +0.0 |
| v0_3/D2/evader | 27.1 | 27.0 | -0.4% | -3.3±0.0 | -3.3±0.0 | +0.1 |
| v0_3/D2/heuristic | 47.9 | 50.0 | +4.4% | 15.1±0.8 | 13.4±0.7 | -1.7 |
| v0_3/D3/random | 9.6 | 9.6 | +0.0% | -4.0±0.0 | -4.0±0.0 | -0.0 |
| v0_3/D3/evader | 23.4 | 24.8 | +5.8% | -3.4±0.0 | -3.3±0.0 | +0.1 |
| v0_3/D3/heuristic | 34.9 | 33.8 | -3.2% | 8.3±0.4 | 7.2±0.4 | -1.1 |
| v0_4/D1/random | 10.0 | 10.0 | +0.0% | -4.0±0.0 | -4.0±0.0 | -0.0 |
| v0_4/D1/evader | 31.7 | 29.9 | -5.7% | -3.3±0.0 | -3.3±0.0 | -0.0 |
| v0_4/D1/heuristic | 77.0 | 56.4 | -26.7% **>10%** | 24.3±1.2 | 17.6±1.0 | -6.7 |
| v0_4/D1/crown3 | 105.6 | 90.9 | -13.9% **>10%** | 31.4±1.2 | 26.3±1.2 | -5.1 |
| v0_4/D2/random | 10.0 | 10.0 | +0.0% | -4.0±0.0 | -4.0±0.0 | +0.0 |
| v0_4/D2/evader | 26.2 | 27.6 | +5.2% | -3.3±0.0 | -3.2±0.0 | +0.1 |
| v0_4/D2/heuristic | 56.4 | 48.5 | -14.0% **>10%** | 16.7±0.9 | 13.3±0.7 | -3.4 |
| v0_4/D2/crown3 | 72.7 | 78.3 | +7.7% | 21.0±1.0 | 19.9±1.0 | -1.2 |
| v0_4/D3/random | 9.6 | 9.6 | +0.0% | -4.0±0.0 | -4.0±0.0 | -0.0 |
| v0_4/D3/evader | 23.9 | 25.9 | +8.2% | -3.2±0.0 | -3.2±0.0 | -0.0 |
| v0_4/D3/heuristic | 35.0 | 39.5 | +12.9% **>10%** | 8.1±0.5 | 8.2±0.4 | +0.1 |
| v0_4/D3/crown3 | 46.0 | 51.9 | +12.7% **>10%** | 11.9±0.7 | 12.7±0.8 | +0.8 |
| v0_5/D1/random | 9.8 | 9.8 | -0.5% | -3.7±0.0 | -4.0±0.0 | -0.2 |
| v0_5/D1/evader | 32.6 | 37.6 | +15.5% | -3.5±0.0 | -3.3±0.0 | +0.2 |
| v0_5/D1/heuristic | 72.6 | 62.2 | -14.4% | 38.7±1.9 | 20.3±1.1 | -18.4 |
| v0_5/D1/plan | 91.5 | 102.8 | +12.3% | 35.5±1.7 | 32.8±1.4 | -2.6 |
| v0_5/D1/crown3 | 120.0 | 120.0 | +0.0% | 45.2±1.6 | 41.3±1.3 | -3.9 |
| v0_5/D2/random | 9.8 | 9.8 | +0.0% | -3.7±0.1 | -4.0±0.0 | -0.3 |
| v0_5/D2/evader | 27.4 | 27.0 | -1.6% | -3.5±0.0 | -3.2±0.0 | +0.2 |
| v0_5/D2/heuristic | 55.8 | 52.2 | -6.5% | 27.5±1.3 | 15.3±0.9 | -12.2 |
| v0_5/D2/plan | 70.7 | 65.5 | -7.5% | 26.9±1.4 | 22.7±1.2 | -4.2 |
| v0_5/D2/crown3 | 97.3 | 94.5 | -2.9% | 34.3±1.4 | 27.0±1.0 | -7.3 |
| v0_5/D3/random | 9.8 | 9.7 | -0.3% | -3.6±0.1 | -4.0±0.0 | -0.4 |
| v0_5/D3/evader | 25.6 | 23.0 | -10.4% | -3.4±0.0 | -3.2±0.0 | +0.2 |
| v0_5/D3/heuristic | 34.6 | 35.5 | +2.5% | 15.6±0.8 | 8.5±0.5 | -7.1 |
| v0_5/D3/plan | 42.3 | 42.2 | -0.2% | 14.5±0.8 | 11.3±0.6 | -3.3 |
| v0_5/D3/crown3 | 53.8 | 55.5 | +3.0% | 18.3±1.1 | 16.2±0.9 | -2.2 |

## Forki korony D2 per n (średnia ± SEM, N)

- v0_4 przed: 1: -1.72±0.25 (N=368) / 2: -0.48±0.20 (N=640) / 3: +0.90±0.29 (N=266) / 4: +1.37±0.29 (N=291) / 5: +1.93±0.34 (N=228) / 6: +1.75±0.40 (N=161) / 7: +2.67±0.51 (N=96) / 8-9: +3.54±0.41 (N=160) / 10+: +3.20±0.45 (N=149)
- v0_4 po: 1: -0.67±0.30 (N=272) / 2: +0.34±0.18 (N=642) / 3: +0.68±0.33 (N=203) / 4: +1.18±0.27 (N=291) / 5: +1.42±0.30 (N=246) / 6: +1.11±0.38 (N=145) / 7: +2.95±0.53 (N=112) / 8-9: +2.67±0.36 (N=191) / 10+: +3.58±0.37 (N=170)
  - przed: n≤2 -0.93±0.16; n3-4 +1.15±0.20; n≥8 +3.37±0.30
  - po: n≤2 +0.04±0.15; n3-4 +0.97±0.21; n≥8 +3.10±0.26
- v0_5 przed: 1: -1.30±0.34 (N=498) / 2: -0.54±0.30 (N=684) / 3: +1.54±0.43 (N=282) / 4: +1.91±0.37 (N=295) / 5: +2.17±0.42 (N=232) / 6: +2.90±0.52 (N=162) / 7: +3.45±0.51 (N=144) / 8-9: +4.61±0.49 (N=188) / 10+: +5.18±0.50 (N=199)
- v0_5 po: 1: -2.17±0.26 (N=454) / 2: -1.05±0.23 (N=643) / 3: +0.24±0.28 (N=337) / 4: +0.24±0.29 (N=318) / 5: +1.33±0.35 (N=225) / 6: +1.87±0.33 (N=222) / 7: +2.45±0.41 (N=157) / 8-9: +3.08±0.34 (N=231) / 10+: +4.24±0.31 (N=301)
  - przed: n≤2 -0.86±0.23; n3-4 +1.73±0.28; n≥8 +4.90±0.35
  - po: n≤2 -1.52±0.17; n3-4 +0.24±0.20; n≥8 +3.74±0.23

## Swish−tap wg n110, 300 ziaren

| wydanie | 0 | 1 | 2 | 3+ |
|---|---|---|---|---|
| v0_2 przed | +0.36±0.07 (N=271) | +0.30±0.11 (N=296) | +0.14±0.13 (N=232) | -0.14±0.10 (N=391) |
| v0_2 po | +0.39±0.06 (N=263) | +0.35±0.10 (N=294) | +0.03±0.11 (N=256) | -0.27±0.10 (N=384) |
| v0_3 przed | +0.38±0.07 (N=275) | +0.26±0.09 (N=283) | +0.06±0.12 (N=226) | -0.29±0.09 (N=391) |
| v0_3 po | +0.36±0.07 (N=249) | +0.40±0.10 (N=270) | +0.08±0.10 (N=240) | -0.11±0.09 (N=412) |
| v0_4 przed | +0.38±0.08 (N=253) | +0.20±0.09 (N=305) | +0.11±0.11 (N=247) | -0.12±0.09 (N=374) |
| v0_4 po | +0.39±0.06 (N=258) | +0.33±0.09 (N=289) | +0.28±0.10 (N=226) | -0.10±0.09 (N=404) |
| v0_5 przed | +0.33±0.10 (N=280) | +0.20±0.11 (N=310) | +0.04±0.15 (N=232) | +0.19±0.10 (N=371) |
| v0_5 po | +0.41±0.07 (N=274) | +0.12±0.10 (N=283) | +0.00±0.13 (N=219) | -0.05±0.10 (N=417) |

## Swish−tap wg n110, 1000 ziaren

| wydanie | 0 | 1 | 2 | 3+ |
|---|---|---|---|---|
| v0_2 przed | +0.34±0.04 (N=859) | +0.37±0.06 (N=945) | +0.19±0.07 (N=805) | -0.17±0.06 (N=1356) |
| v0_2 po | +0.41±0.03 (N=872) | +0.33±0.05 (N=906) | +0.09±0.06 (N=822) | -0.22±0.05 (N=1369) |
| v0_3 przed | +0.37±0.04 (N=893) | +0.20±0.05 (N=915) | +0.12±0.06 (N=802) | -0.23±0.05 (N=1319) |
| v0_3 po | +0.35±0.04 (N=829) | +0.33±0.05 (N=893) | +0.06±0.06 (N=785) | -0.10±0.05 (N=1380) |
| v0_4 przed | +0.45±0.04 (N=865) | +0.25±0.05 (N=961) | +0.10±0.06 (N=811) | -0.10±0.05 (N=1304) |
| v0_4 po | +0.33±0.04 (N=836) | +0.25±0.05 (N=947) | +0.05±0.06 (N=742) | -0.19±0.05 (N=1391) |
| v0_5 przed | +0.32±0.06 (N=898) | +0.15±0.07 (N=1018) | -0.00±0.08 (N=790) | +0.09±0.06 (N=1266) |
| v0_5 po | +0.32±0.04 (N=848) | +0.11±0.06 (N=911) | +0.03±0.07 (N=759) | -0.18±0.05 (N=1466) |

## Swish−tap wg najbliższego mooka [px], 300 ziaren

| wydanie | 0-70 | 70-110 | 110-150 | 150+ |
|---|---|---|---|---|
| v0_2 przed | -0.05±0.08 (N=662) | +0.40±0.11 (N=257) | +0.51±0.17 (N=75) | +0.31±0.07 (N=196) |
| v0_2 po | -0.18±0.07 (N=677) | +0.49±0.10 (N=257) | +0.58±0.13 (N=78) | +0.31±0.06 (N=185) |
| v0_3 przed | -0.21±0.07 (N=657) | +0.47±0.09 (N=243) | +0.48±0.15 (N=68) | +0.35±0.07 (N=207) |
| v0_3 po | -0.02±0.07 (N=683) | +0.40±0.11 (N=239) | +0.59±0.11 (N=68) | +0.28±0.08 (N=181) |
| v0_4 przed | -0.07±0.07 (N=678) | +0.37±0.10 (N=248) | +0.37±0.19 (N=62) | +0.38±0.08 (N=191) |
| v0_4 po | +0.05±0.07 (N=685) | +0.35±0.10 (N=234) | +0.84±0.10 (N=67) | +0.24±0.07 (N=191) |
| v0_5 przed | +0.05±0.08 (N=635) | +0.38±0.12 (N=278) | +0.65±0.22 (N=80) | +0.20±0.11 (N=200) |
| v0_5 po | -0.14±0.08 (N=689) | +0.46±0.10 (N=230) | +0.43±0.15 (N=76) | +0.40±0.08 (N=198) |

## Swish−tap wg najbliższego mooka [px], 1000 ziaren

| wydanie | 0-70 | 70-110 | 110-150 | 150+ |
|---|---|---|---|---|
| v0_2 przed | -0.05±0.04 (N=2286) | +0.47±0.06 (N=820) | +0.55±0.08 (N=271) | +0.25±0.04 (N=588) |
| v0_2 po | -0.14±0.04 (N=2315) | +0.48±0.05 (N=782) | +0.55±0.08 (N=254) | +0.35±0.04 (N=618) |
| v0_3 przed | -0.16±0.04 (N=2240) | +0.41±0.05 (N=796) | +0.41±0.09 (N=264) | +0.36±0.04 (N=629) |
| v0_3 po | -0.06±0.04 (N=2315) | +0.46±0.06 (N=743) | +0.47±0.09 (N=250) | +0.30±0.05 (N=579) |
| v0_4 przed | -0.05±0.04 (N=2258) | +0.38±0.05 (N=818) | +0.55±0.08 (N=250) | +0.41±0.04 (N=615) |
| v0_4 po | -0.13±0.04 (N=2313) | +0.40±0.06 (N=767) | +0.42±0.08 (N=245) | +0.30±0.04 (N=591) |
| v0_5 przed | +0.02±0.05 (N=2180) | +0.25±0.07 (N=894) | +0.51±0.12 (N=275) | +0.24±0.06 (N=623) |
| v0_5 po | -0.20±0.04 (N=2400) | +0.44±0.06 (N=736) | +0.30±0.09 (N=249) | +0.33±0.05 (N=599) |

## Degeneraty D2 (zwrot ± SEM)

| wydanie | polityka | przed | po |
|---|---|---|---|
| v0_4 | tylko korony | -1.58±0.13 | -1.60±0.14 |
| v0_4 | tylko kosze | 7.41±0.50 | 8.23±0.49 |
| v0_4 | zawsze łap od razu | 9.32±0.64 | 10.62±0.68 |
| v0_4 | crown3 | 21.04±0.96 | 19.88±0.99 |
| v0_5 | tylko korony | -2.36±0.09 | -1.54±0.12 |
| v0_5 | tylko kosze | 10.17±0.58 | 8.36±0.51 |
| v0_5 | zawsze łap od razu | 14.36±0.80 | 11.47±0.72 |
| v0_5 | crown3 | 34.31±1.41 | 27.03±1.05 |

## FLAGI
- kryterium swish v0_3: PASS→FAIL
- kryterium swish v0_3 (3+ −): PASS→FAIL
- mediana v0_1/D2/heuristic: 57.7→52.0 s (-10.0%)
- mediana v0_2/D1/heuristic: 104.5→85.4 s (-18.3%)
- mediana v0_3/D1/heuristic: 74.9→61.5 s (-18.0%)
- mediana v0_4/D1/heuristic: 77.0→56.4 s (-26.7%)
- mediana v0_4/D1/crown3: 105.6→90.9 s (-13.9%)
- mediana v0_4/D2/heuristic: 56.4→48.5 s (-14.0%)
- mediana v0_4/D3/heuristic: 35.0→39.5 s (+12.9%)
- mediana v0_4/D3/crown3: 46.0→51.9 s (+12.7%)
- v0_5 swish 3+ (300): -0.05±0.10, nieistotnie ujemny
- korona v0_4 n≤2 dodatnia: +0.04


## 2. Polityka „ustaw się pod podgląd” w v0.5 (HEAD, 100 epizodów, ziarna 7000+)

Polityka = `PreviewPol` mode swish (tap dla porównania). Skrypty: `pol/pol_run.py`, `pol/policy.py`, `pol/pol_an.py`, adaptowane (bez monkeypatch, bez `variants`). Wynik nowy odtwarza archiwalny wariant A2 co do liczby (−0,8/−2,1/−1,4).

| poziom | swish − plan przed | swish − plan po | tap − plan przed | tap − plan po |
|---|---|---|---|---|
| D1 | +53,3±4,5 | −0,8±2,2 | −19,5±1,9 | −19,4±1,5 |
| D2 | +33,6±3,5 | −2,1±1,8 | −15,8±1,4 | −13,8±1,4 |
| D3 | +17,1±2,1 | −1,4±0,9 | −8,5±0,9 | −7,4±0,7 |

(Przed = archiwalny `pol_epi_base.json`, który w planie figuruje jako +33,6±3,5 dla D2.)

Pełny wynik `pol_an.py`:

```
## Pełne epizody v0.5 (100 ziaren od 7000), polityka -> zwrot, med. przeżycia, swish/ep, trafień/ep
D1 plan  : zwrot   32.8±1.4, med przeżycia 102.8s, zginęło 69%, swish/ep  11.9, trafień  18.8
D1 swish : zwrot   32.0±1.9, med przeżycia  57.3s, zginęło 98%, swish/ep  15.6, trafień  16.0
D1 tap   : zwrot   13.4±0.7, med przeżycia  67.2s, zginęło 91%, swish/ep   0.0, trafień  13.7
   swish − plan (parami): -0.8±2.2
   tap − plan (parami): -19.4±1.5
   tap − swish (parami): -18.6±2.1
D2 plan  : zwrot   22.7±1.2, med przeżycia  65.5s, zginęło 89%, swish/ep   8.4, trafień  13.5
D2 swish : zwrot   20.6±1.4, med przeżycia  45.3s, zginęło 100%, swish/ep  10.7, trafień  10.9
D2 tap   : zwrot    8.9±0.6, med przeżycia  51.7s, zginęło 97%, swish/ep   0.0, trafień  10.1
   swish − plan (parami): -2.1±1.8
   tap − plan (parami): -13.8±1.4
   tap − swish (parami): -11.7±1.4
D3 plan  : zwrot   11.3±0.6, med przeżycia  42.2s, zginęło 100%, swish/ep   4.9, trafień   7.7
D3 swish : zwrot    9.9±0.6, med przeżycia  28.0s, zginęło 100%, swish/ep   6.0, trafień   6.1
D3 tap   : zwrot    3.8±0.3, med przeżycia  35.1s, zginęło 100%, swish/ep   0.0, trafień   5.8
   swish − plan (parami): -1.4±0.9
   tap − plan (parami): -7.4±0.7
   tap − swish (parami): -6.0±0.7

## Forki w przerwie (stan po trafieniu planu, D2, 400 ziaren), horyzont 8 s: N=4965
-- wg mooków w 110 px od NASTĘPNEJ obręczy (n110_nh)
   0-1  (n=4950): preview-swish − preview-tap +0.31±0.03; preview-swish − plan -0.42±0.03; swish/fork 0.89 vs plan 0.58; serca straconych swish 0.76 tap 0.38
   2    (n=  15): preview-swish − preview-tap +0.54±0.37; preview-swish − plan +0.51±0.54; swish/fork 0.73 vs plan 0.40; serca straconych swish 0.73 tap 0.47
   3+   (n=   0): preview-swish − preview-tap +nan±0.00; preview-swish − plan +nan±0.00; swish/fork 0.00 vs plan 0.00; serca straconych swish 0.00 tap 0.00
-- wg mooków w 110 px od gracza w chwili forka (n110_p)
   0-1  (n=2816): preview-swish − preview-tap +0.49±0.04; preview-swish − plan -0.45±0.04; swish/fork 1.06 vs plan 0.71; serca straconych swish 0.68 tap 0.28
   2    (n= 958): preview-swish − preview-tap +0.12±0.05; preview-swish − plan -0.47±0.06; swish/fork 0.75 vs plan 0.47; serca straconych swish 0.77 tap 0.41
   3+   (n=1191): preview-swish − preview-tap +0.02±0.05; preview-swish − plan -0.29±0.05; swish/fork 0.62 vs plan 0.34; serca straconych swish 0.92 tap 0.60
-- razem: swish−tap +0.31±0.03, swish−plan -0.42±0.03
-- wg odległości obrońcy od następnej obręczy w chwili forka
   <80     (n=0): swish−tap +nan±0.00
   80-150  (n=15): swish−tap +0.43±0.42
   >=150   (n=4950): swish−tap +0.31±0.03
```

Forki 8 s (D2, 400 ziaren, 4965 stanów): polityka swish − plan **−0,42±0,03** łącznie. Mooki liczone od następnej obręczy (n110_nh) 3+: **N=0**, bo reguła trzyma następną obręcz ≥330 px od gracza, a mooki idą za graczem; kubełek jest pusty i nie da się go ocenić. Przy mookach liczonych od gracza (n110_p): 0–1 −0,45±0,04 (N=2816), 2 −0,47±0,06 (N=958), 3+ −0,29±0,05 (N=1191).

## 3. Interpretacja (osobno od faktów)
- Reguła osiąga cel w v0.5: polityka kempingu przestaje bić `plan` (różnica ≈ 0 do −2 SEM na każdym poziomie; w D2/D3 swish jest nieznacznie gorszy). Dominacja swisha zniknęła.
- Koszt: reguła zmienia też balans v0.1–v0.4; największe spadki w D1. Hipoteza (niezweryfikowana): heurystyka traci na tym, że następna obręcz nie pojawia się już blisko gracza. Kryterium median było FAIL i wcześniej, ale skala zmian (do −27%) przekracza próg z planu: zgodnie z zadaniem 2 to powód, żeby zapytać autora, a nie iść dalej.
- Swish 3+ w v0.5 jest ujemny w obu próbach, ale na 300 ziarnach nieistotnie, więc kryterium ostre (|d| > 2 SEM) dalej FAIL; na 1000 ziarnach istotnie.
- Korona v0_4 traci ujemność przy n≤2 (≈0), v0_5 ją zachowuje; w obu wydaniach przewaga n≥8 maleje, ale nadal wyraźna.
- W v0_5 `heuristic` spada mocno (np. D1 zwrot 38,7→20,3), `plan` mniej (D1 35,5→32,8).
