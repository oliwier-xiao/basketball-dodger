# Akceptacja rewizji środowiska (ziarna 7000+, forki korony 11000+)

Ziarna 7000+ (forki korony 11000+), niezależne od 5000+ (strojenie) i 9000+ (walidacja PPO). Kryteria ze specu §11, wartości z §12. Parametrów nie stroiłem: rozbieżność zostaje jako FAIL.

Zmiana fallbacku korony (commity 7799721 i c639e94): gdy żaden z 60 kandydatów nie spełnia obu warunków odległości, v0_4 i v0_5 biorą kandydata z największym min(d_gracz / 330, d_obręcz / 300), a nie ostatnie losowanie. Wszystkie wyniki zależne od korony (v0_4, v0_5) są przeliczone. Forki korony leżą na ziarnach 11000+, bo ziarna 7000+ były ziarnami strojenia korony w spike'u; v0_1 do v0_3 nie mają korony i ich epizody wyszły identyczne jak przed zmianą.

Reguła obręczy (tylko v0_5): podgląd następnej obręczy bliższy niż 330 px od gracza jest losowany od nowa w chwili trafienia lub wygaśnięcia obręczy (CHANGELOG, plan 2026-12-17-obrecz-z-dala-od-gracza). Wyniki v0_5 są przeliczone; v0_1 do v0_4 policzone ponownie wyszły identyczne co do liczby.

## Podsumowanie

| kryterium | wynik |
|---|---|
| mediany przeżycia w granicach 10% (spec §12) | FAIL |
| heurystyka ≫ evader > random (średni zwrot) | PASS |
| korona v0_4: ujemna lub ~0 przy n = 1-2 | PASS |
| korona v0_4: n >= 8 wyraźnie wyżej niż n = 3-4 | PASS |
| korona v0_5: ujemna lub ~0 przy n = 1-2 | PASS |
| korona v0_5: n >= 8 wyraźnie wyżej niż n = 3-4 | PASS |
| swish v0_2: znaki i |d| > 2 SEM po obu stronach progu | FAIL |
| swish v0_3: znaki i |d| > 2 SEM po obu stronach progu | PASS |
| swish v0_4: znaki i |d| > 2 SEM po obu stronach progu | FAIL |
| swish v0_5: znaki i |d| > 2 SEM po obu stronach progu | FAIL |
| żaden degenerat nie bije crown3 | PASS |

Razem: 7 z 11 kryteriów PASS.

## Mediany przeżycia

100 epizodów na (wydanie, poziom, agent), ziarna 7000+. Najlepsza heurystyka to `heuristic` (v0_5: `plan`). Wartość 120 s z limitem uznaję za przejście od 108 s.

| wydanie | poziom | agent | spec [s] | zmierzone [s] | różnica | wynik |
|---|---|---|---|---|---|---|
| v0_1 | D1 | heuristic | 71 | 77.8 | +9.6% | PASS |
| v0_1 | D2 | heuristic | 62 | 57.7 | -6.9% | PASS |
| v0_1 | D3 | heuristic | 44 | 44.2 | +0.5% | PASS |
| v0_2 | D1 | heuristic | 98 | 104.5 | +6.7% | PASS |
| v0_2 | D2 | heuristic | 71 | 67.5 | -4.9% | PASS |
| v0_2 | D3 | heuristic | 48 | 46.1 | -3.9% | PASS |
| v0_3 | D1 | heuristic | 71 | 74.9 | +5.6% | PASS |
| v0_3 | D2 | heuristic | 54 | 47.9 | -11.3% | FAIL |
| v0_3 | D3 | heuristic | 35 | 34.9 | -0.4% | PASS |
| v0_4 | D1 | heuristic | 75 | 77.0 | +2.6% | PASS |
| v0_4 | D1 | crown3 | 107 | 105.6 | -1.3% | PASS |
| v0_4 | D2 | heuristic | 57 | 56.4 | -1.1% | PASS |
| v0_4 | D2 | crown3 | 82 | 72.7 | -11.4% | FAIL |
| v0_4 | D3 | heuristic | 37 | 35.0 | -5.4% | PASS |
| v0_4 | D3 | crown3 | 48 | 46.0 | -4.1% | PASS |
| v0_5 | D1 | plan | 103 | 102.8 | -0.2% | PASS |
| v0_5 | D1 | crown3 | 120, limit | 120.0 | +0.0% | PASS |
| v0_5 | D2 | plan | 63 | 65.5 | +3.9% | PASS |
| v0_5 | D2 | crown3 | 83 | 94.5 | +13.8% | FAIL |
| v0_5 | D3 | plan | 38 | 42.2 | +11.0% | FAIL |
| v0_5 | D3 | crown3 | 53 | 55.5 | +4.7% | PASS |

## Porządek agentów

Średni zwrot epizodu ze SEM. Warunek: heurystyka nad evaderem o więcej niż 2 SEM różnicy i evader nad random.

| wydanie | poziom | heurystyka | evader | random | (heur-evader)/SEM | wynik |
|---|---|---|---|---|---|---|
| v0_1 | D1 | 17.4±0.8 | -3.4±0.0 | -4.3±0.0 | 25.4 | PASS |
| v0_1 | D2 | 11.6±0.6 | -3.4±0.0 | -4.3±0.0 | 23.9 | PASS |
| v0_1 | D3 | 7.9±0.5 | -3.4±0.0 | -4.3±0.0 | 21.3 | PASS |
| v0_2 | D1 | 62.1±2.4 | -3.4±0.0 | -4.0±0.0 | 27.0 | PASS |
| v0_2 | D2 | 39.4±1.7 | -3.4±0.0 | -4.0±0.0 | 25.3 | PASS |
| v0_2 | D3 | 22.8±1.0 | -3.4±0.0 | -4.0±0.0 | 26.4 | PASS |
| v0_3 | D1 | 25.7±1.1 | -3.3±0.0 | -4.0±0.0 | 26.9 | PASS |
| v0_3 | D2 | 15.1±0.8 | -3.3±0.0 | -4.0±0.0 | 24.3 | PASS |
| v0_3 | D3 | 8.3±0.4 | -3.4±0.0 | -4.0±0.0 | 29.1 | PASS |
| v0_4 | D1 | 24.3±1.2 | -3.3±0.0 | -4.0±0.0 | 23.7 | PASS |
| v0_4 | D2 | 16.7±0.9 | -3.3±0.0 | -4.0±0.0 | 21.5 | PASS |
| v0_4 | D3 | 8.1±0.5 | -3.2±0.0 | -4.0±0.0 | 23.9 | PASS |
| v0_5 | D1 | 32.8±1.4 | -3.3±0.0 | -4.0±0.0 | 26.5 | PASS |
| v0_5 | D2 | 22.7±1.2 | -3.2±0.0 | -4.0±0.0 | 21.1 | PASS |
| v0_5 | D3 | 11.3±0.6 | -3.2±0.0 | -4.0±0.0 | 23.6 | PASS |

## Forki korony D2

Forki na ziarnach 11000+, niezależnych od 7000+ (reszta akceptacji) i od 9000+, na których spike stroił koronę (7000+) i swisha (9000+).

- v0_4 D2, 2385 forków: 1: -1.72±0.25 (N=368) / 2: -0.48±0.20 (N=640) / 3: +0.90±0.29 (N=266) / 4: +1.37±0.29 (N=291) / 5: +1.93±0.34 (N=228) / 6: +1.75±0.40 (N=161) / 7: +2.67±0.51 (N=96) / 8-9: +3.54±0.41 (N=160) / 10+: +3.20±0.45 (N=149)
  - n = 1-2: -0.93±0.16 (N=1008), kryterium średnia <= 1 SEM: PASS
  - n = 3-4: +1.15±0.20 (N=557), n >= 8: +3.37±0.30 (N=309), różnica 6.1 SEM, kryterium wyżej o > 2 SEM: PASS
- v0_5 D2, 2940 forków: 1: -2.17±0.26 (N=454) / 2: -1.05±0.23 (N=643) / 3: +0.24±0.28 (N=337) / 4: +0.24±0.29 (N=318) / 5: +1.33±0.35 (N=225) / 6: +1.87±0.33 (N=222) / 7: +2.45±0.41 (N=157) / 8-9: +3.08±0.34 (N=231) / 10+: +4.24±0.31 (N=301)
  - n = 1-2: -1.52±0.17 (N=1097), kryterium średnia <= 1 SEM: PASS
  - n = 3-4: +0.24±0.20 (N=655), n >= 8: +3.74±0.23 (N=532), różnica 11.5 SEM, kryterium wyżej o > 2 SEM: PASS

## Forki swisha D2

Odczytanie kryterium: bez ścisłej definicji strony progu przyjąłem wariant ostrzejszy, czyli kubełki 0 i 1 dodatnie o więcej niż 2 SEM, 3+ ujemny o więcej niż 2 SEM, a kubełek 2 nieistotnie ujemny i wyżej niż 3+. Liczby na kubełek są niżej, więc łagodniejsze odczytanie da się sprawdzić bez ponownego liczenia.

- v0_2 D2, 1190 forków: 0: +0.36±0.07 (N=271) / 1: +0.30±0.11 (N=296) / 2: +0.14±0.13 (N=232) / 3+: -0.14±0.10 (N=391)
  - 0 i 1 dodatnie i istotne: PASS; 3+ ujemne i istotne: FAIL; 2 nieistotnie ujemne i wyżej niż 3+: PASS
- v0_3 D2, 1175 forków: 0: +0.38±0.07 (N=275) / 1: +0.26±0.09 (N=283) / 2: +0.06±0.12 (N=226) / 3+: -0.29±0.09 (N=391)
  - 0 i 1 dodatnie i istotne: PASS; 3+ ujemne i istotne: PASS; 2 nieistotnie ujemne i wyżej niż 3+: PASS
- v0_4 D2, 1179 forków: 0: +0.38±0.08 (N=253) / 1: +0.20±0.09 (N=305) / 2: +0.11±0.11 (N=247) / 3+: -0.12±0.09 (N=374)
  - 0 i 1 dodatnie i istotne: PASS; 3+ ujemne i istotne: FAIL; 2 nieistotnie ujemne i wyżej niż 3+: PASS
- v0_5 D2, 1193 forków: 0: +0.41±0.07 (N=274) / 1: +0.12±0.10 (N=283) / 2: +0.00±0.13 (N=219) / 3+: -0.05±0.10 (N=417)
  - 0 i 1 dodatnie i istotne: FAIL; 3+ ujemne i istotne: FAIL; 2 nieistotnie ujemne i wyżej niż 3+: PASS

## Degeneraty kontra crown3

100 epizodów na D2, zwrot średni ze SEM.

| wydanie | polityka | zwrot D2 | nie bije crown3 |
|---|---|---|---|
| v0_4 | tylko korony | -1.58±0.13 | PASS |
| v0_4 | tylko kosze | 7.41±0.50 | PASS |
| v0_4 | zawsze łap od razu | 9.32±0.64 | PASS |
| v0_4 | crown3 (odniesienie) | 21.04±0.96 | - |
| v0_5 | tylko korony | -1.54±0.12 | PASS |
| v0_5 | tylko kosze | 8.36±0.51 | PASS |
| v0_5 | zawsze łap od razu | 11.47±0.72 | PASS |
| v0_5 | crown3 (odniesienie) | 27.03±1.05 | - |

## Pomiar uzupełniający swisha (1000 ziaren)

Te same forki swisha D2 na 1000 ziarnach od 7000, wyłącznie jako dodatek. Wiersze FAIL z 300 ziaren wyżej zostają bez zmian, kryteria też.

Swish minus tap wg liczby mooków w 110 px:

| wydanie | 0 | 1 | 2 | 3+ |
|---|---|---|---|---|
| v0_2 | +0.34±0.04 (N=859) | +0.37±0.06 (N=945) | +0.19±0.07 (N=805) | -0.17±0.06 (N=1356) |
| v0_3 | +0.37±0.04 (N=893) | +0.20±0.05 (N=915) | +0.12±0.06 (N=802) | -0.23±0.05 (N=1319) |
| v0_4 | +0.45±0.04 (N=865) | +0.25±0.05 (N=961) | +0.10±0.06 (N=811) | -0.10±0.05 (N=1304) |
| v0_5 | +0.32±0.04 (N=848) | +0.11±0.06 (N=911) | +0.03±0.07 (N=759) | -0.18±0.05 (N=1466) |

Swish minus tap wg odległości do najbliższego mooka [px]:

| wydanie | 0-70 | 70-110 | 110-150 | 150+ |
|---|---|---|---|---|
| v0_2 | -0.05±0.04 (N=2286) | +0.47±0.06 (N=820) | +0.55±0.08 (N=271) | +0.25±0.04 (N=588) |
| v0_3 | -0.16±0.04 (N=2240) | +0.41±0.05 (N=796) | +0.41±0.09 (N=264) | +0.36±0.04 (N=629) |
| v0_4 | -0.05±0.04 (N=2258) | +0.38±0.05 (N=818) | +0.55±0.08 (N=250) | +0.41±0.04 (N=615) |
| v0_5 | -0.20±0.04 (N=2400) | +0.44±0.06 (N=736) | +0.30±0.09 (N=249) | +0.33±0.05 (N=599) |

Uwaga: własny przebieg spike'a na 300 ziarnach z 9000+ (docs/superpowers/ppo-tests-2026-12-17/crowd/difficulty/res_final_C3.txt, linie 54 do 61) miał kubełek 3+ w granicach około 1 SEM dla v0_3 (-0,10±0,10) i v0_5 (-0,13±0,11), a dla v0_2 -0,29±0,10 i v0_4 -0,20±0,10. Kryterium |d| > 2 SEM na 300 ziarnach było więc ostrzejsze niż to, co pokazał sam spike.

