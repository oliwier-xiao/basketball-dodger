# Akceptacja rewizji środowiska (ziarna 7000+)

Ziarna 7000+, niezależne od 5000+ (strojenie) i 9000+ (walidacja PPO). Kryteria ze specu §11, wartości z §12. Parametrów nie stroiłem: rozbieżność zostaje jako FAIL.

## Podsumowanie

| kryterium | wynik |
|---|---|
| mediany przeżycia w granicach 10% (spec §12) | FAIL |
| heurystyka ≫ evader > random (średni zwrot) | PASS |
| korona v0_4: ujemna lub ~0 przy n <= 2 | PASS |
| korona v0_4: n >= 8 wyraźnie wyżej niż n = 3-4 | PASS |
| korona v0_5: ujemna lub ~0 przy n <= 2 | PASS |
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
| v0_4 | D1 | heuristic | 75 | 69.0 | -8.1% | PASS |
| v0_4 | D1 | crown3 | 107 | 98.3 | -8.1% | PASS |
| v0_4 | D2 | heuristic | 57 | 56.9 | -0.2% | PASS |
| v0_4 | D2 | crown3 | 82 | 76.6 | -6.6% | PASS |
| v0_4 | D3 | heuristic | 37 | 34.4 | -7.1% | PASS |
| v0_4 | D3 | crown3 | 48 | 51.4 | +7.2% | PASS |
| v0_5 | D1 | plan | 103 | 92.7 | -10.0% | FAIL |
| v0_5 | D1 | crown3 | 120, limit | 120.0 | +0.0% | PASS |
| v0_5 | D2 | plan | 63 | 63.9 | +1.4% | PASS |
| v0_5 | D2 | crown3 | 83 | 96.1 | +15.7% | FAIL |
| v0_5 | D3 | plan | 38 | 41.8 | +10.1% | FAIL |
| v0_5 | D3 | crown3 | 53 | 53.4 | +0.8% | PASS |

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
| v0_4 | D1 | 21.4±1.0 | -3.3±0.0 | -4.0±0.0 | 23.7 | PASS |
| v0_4 | D2 | 16.7±0.9 | -3.4±0.0 | -4.0±0.0 | 21.2 | PASS |
| v0_4 | D3 | 7.7±0.5 | -3.3±0.0 | -4.0±0.0 | 24.1 | PASS |
| v0_5 | D1 | 38.3±1.8 | -3.5±0.0 | -3.7±0.0 | 23.6 | PASS |
| v0_5 | D2 | 23.9±1.2 | -3.5±0.0 | -3.7±0.1 | 21.9 | PASS |
| v0_5 | D3 | 14.3±0.8 | -3.5±0.0 | -3.6±0.1 | 22.6 | PASS |

## Forki korony D2

- v0_4 D2, 2377 forków: 1: -0.36±0.26 (N=334) / 2: -0.29±0.20 (N=662) / 3: +1.33±0.31 (N=256) / 4: +0.53±0.27 (N=311) / 5: +1.18±0.30 (N=231) / 6: +1.73±0.38 (N=149) / 7: +1.61±0.42 (N=107) / 8-9: +2.94±0.43 (N=154) / 10+: +3.84±0.40 (N=157)
  - n <= 2: -0.32±0.16 (N=1012), kryterium średnia <= 1 SEM: PASS
  - n = 3-4: +0.89±0.21 (N=567), n >= 8: +3.39±0.30 (N=311), różnica 6.9 SEM, kryterium wyżej o > 2 SEM: PASS
- v0_5 D2, 2865 forków: 1: -2.75±0.33 (N=561) / 2: -0.43±0.30 (N=683) / 3: +1.68±0.34 (N=346) / 4: +0.52±0.36 (N=297) / 5: +1.55±0.40 (N=211) / 6: +2.28±0.47 (N=175) / 7: +3.19±0.51 (N=160) / 8-9: +3.96±0.46 (N=197) / 10+: +5.17±0.53 (N=191)
  - n <= 2: -1.54±0.22 (N=1288), kryterium średnia <= 1 SEM: PASS
  - n = 3-4: +1.14±0.25 (N=643), n >= 8: +4.55±0.35 (N=388), różnica 7.9 SEM, kryterium wyżej o > 2 SEM: PASS

## Forki swisha D2

Odczytanie kryterium: bez ścisłej definicji strony progu przyjąłem wariant ostrzejszy, czyli kubełki 0 i 1 dodatnie o więcej niż 2 SEM, 3+ ujemny o więcej niż 2 SEM, a kubełek 2 nieistotnie ujemny i wyżej niż 3+. Liczby na kubełek są niżej, więc łagodniejsze odczytanie da się sprawdzić bez ponownego liczenia.

- v0_2 D2, 1190 forków: 0: +0.36±0.07 (N=271) / 1: +0.30±0.11 (N=296) / 2: +0.14±0.13 (N=232) / 3+: -0.14±0.10 (N=391)
  - 0 i 1 dodatnie i istotne: PASS; 3+ ujemne i istotne: FAIL; 2 nieistotnie ujemne i wyżej niż 3+: PASS
- v0_3 D2, 1175 forków: 0: +0.38±0.07 (N=275) / 1: +0.26±0.09 (N=283) / 2: +0.06±0.12 (N=226) / 3+: -0.29±0.09 (N=391)
  - 0 i 1 dodatnie i istotne: PASS; 3+ ujemne i istotne: PASS; 2 nieistotnie ujemne i wyżej niż 3+: PASS
- v0_4 D2, 1184 forków: 0: +0.32±0.07 (N=254) / 1: +0.08±0.10 (N=302) / 2: +0.18±0.11 (N=247) / 3+: -0.23±0.09 (N=381)
  - 0 i 1 dodatnie i istotne: FAIL; 3+ ujemne i istotne: PASS; 2 nieistotnie ujemne i wyżej niż 3+: PASS
- v0_5 D2, 1191 forków: 0: +0.30±0.10 (N=278) / 1: +0.19±0.12 (N=299) / 2: +0.00±0.14 (N=243) / 3+: +0.12±0.11 (N=371)
  - 0 i 1 dodatnie i istotne: FAIL; 3+ ujemne i istotne: FAIL; 2 nieistotnie ujemne i wyżej niż 3+: FAIL

## Degeneraty kontra crown3

100 epizodów na D2, zwrot średni ze SEM.

| wydanie | polityka | zwrot D2 | nie bije crown3 |
|---|---|---|---|
| v0_4 | tylko korony | -1.66±0.15 | PASS |
| v0_4 | tylko kosze | 7.11±0.54 | PASS |
| v0_4 | zawsze łap od razu | 9.44±0.67 | PASS |
| v0_4 | crown3 (odniesienie) | 21.27±1.03 | - |
| v0_5 | tylko korony | -2.26±0.10 | PASS |
| v0_5 | tylko kosze | 10.95±0.69 | PASS |
| v0_5 | zawsze łap od razu | 15.64±0.84 | PASS |
| v0_5 | crown3 (odniesienie) | 31.88±1.44 | - |

## Pomiar uzupełniający swisha (1000 ziaren)

Te same forki swisha D2 na 1000 ziarnach od 7000, wyłącznie jako dodatek. Wiersze FAIL z 300 ziaren wyżej zostają bez zmian, kryteria też.

Swish minus tap wg liczby mooków w 110 px:

| wydanie | 0 | 1 | 2 | 3+ |
|---|---|---|---|---|
| v0_2 | +0.34±0.04 (N=859) | +0.37±0.06 (N=945) | +0.19±0.07 (N=805) | -0.17±0.06 (N=1356) |
| v0_3 | +0.37±0.04 (N=893) | +0.20±0.05 (N=915) | +0.12±0.06 (N=802) | -0.23±0.05 (N=1319) |
| v0_4 | +0.39±0.04 (N=859) | +0.22±0.05 (N=965) | +0.08±0.06 (N=808) | -0.20±0.05 (N=1303) |
| v0_5 | +0.30±0.06 (N=891) | +0.15±0.07 (N=987) | +0.03±0.08 (N=803) | -0.01±0.06 (N=1293) |

Swish minus tap wg odległości do najbliższego mooka [px]:

| wydanie | 0-70 | 70-110 | 110-150 | 150+ |
|---|---|---|---|---|
| v0_2 | -0.05±0.04 (N=2286) | +0.47±0.06 (N=820) | +0.55±0.08 (N=271) | +0.25±0.04 (N=588) |
| v0_3 | -0.16±0.04 (N=2240) | +0.41±0.05 (N=796) | +0.41±0.09 (N=264) | +0.36±0.04 (N=629) |
| v0_4 | -0.13±0.04 (N=2240) | +0.38±0.05 (N=836) | +0.46±0.08 (N=248) | +0.37±0.04 (N=611) |
| v0_5 | -0.02±0.05 (N=2211) | +0.21±0.07 (N=872) | +0.48±0.12 (N=279) | +0.21±0.06 (N=612) |

Uwaga: własny przebieg spike'a na 300 ziarnach z 9000+ (docs/superpowers/ppo-tests-2026-12-17/crowd/difficulty/res_final_C3.txt, linie 54 do 61) miał kubełek 3+ w granicach około 1 SEM dla v0_3 (-0,10±0,10) i v0_5 (-0,13±0,11), a dla v0_2 -0,29±0,10 i v0_4 -0,20±0,10. Kryterium |d| > 2 SEM na 300 ziarnach było więc ostrzejsze niż to, co pokazał sam spike.

