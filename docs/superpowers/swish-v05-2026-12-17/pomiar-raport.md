# Pomiar swisha w v0.5 (Basketball Dodger): mapa wartości, hipoteza "agent się przygotuje", warianty poprawki

Tylko pomiar. Repo `basketball-dodger` nietknięte (odczyt); warianty to monkeypatche w procesach roboczych (`variants.py`).
Skrypty i surowe dane obok: `map1.py`, `nat.py`/`nat_an.py` (`nat.json`), `policy.py`/`pol_run.py`/`pol_an.py` (`pol_*.json`),
`variants.py`/`runvar.py`/`varan.py` (`var_<wariant>.json`), `surv300.py` (`surv300_*.json`), `probe.py` (diagnostyczne forki).
Wszystkie D2, ziarna 7000+ (swish, epizody), 11000+ (korona). SEM = pstdev/sqrt(n). Odtworzenie: wariant `base` daje dokładnie liczby `v05b.json` (3+: +0,09±0,06).

## 1. Mapa wartości swisha (swish minus tap, forki jak `analysis.forks.swish_job`, 1000 ziaren, D2)

### Fakty: brzegi
| | v0.4 | v0.5 |
|---|---|---|
| n110 0-1 | +0,35±0,03 (1826) | +0,23±0,04 (1916) |
| n110 2 | +0,10±0,06 (811) | -0,00±0,08 (790) |
| n110 3+ | -0,10±0,05 (1304) | +0,09±0,06 (1266) |
| obrońca-obręcz <80 px | -0,02±0,06 (806) | -0,14±0,06 (1120) |
| 80-150 px | +0,29±0,09 (337) | +0,12±0,10 (464) |
| >=150 px | +0,18±0,03 (2798) | +0,27±0,04 (2388) |
| wiek obręczy <1 s | +0,19±0,03 (2880) | +0,27±0,04 (2695) |
| 1-2,5 s | +0,04±0,08 (479) | -0,10±0,08 (741) |
| >=2,5 s | +0,02±0,07 (582) | -0,18±0,09 (536) |

Swish przy 3+ mookach wg obrońcy: v0.4: <80 px -0,37±0,12 (257), 80-150 +0,25±0,16 (112), >=150 -0,07±0,06 (935); v0.5: <80 -0,31±0,12 (357), 80-150 -0,17±0,17 (155), >=150 +0,33±0,08 (754).

### Fakty: pełna mapa n110 x obrońca x wiek (komórki z n<5 pominięte)
```

### v04b N=3941
marginal n110: 0-1: +0.35±0.03 (n=1826) | 2: +0.10±0.06 (n=811) | 3+: -0.10±0.05 (n=1304)
marginal orb_d: <80: -0.02±0.06 (n=806) | 80-150: +0.29±0.09 (n=337) | >=150: +0.18±0.03 (n=2798)
marginal age: <1: +0.19±0.03 (n=2880) | 1-2.5: +0.04±0.08 (n=479) | >=2.5: +0.02±0.07 (n=582)
cells (n110 x orb x age): d_ret±SEM (n)
  n110=0-1  orb=<80    : age<1: -0.46±0.53 (12)      1-2.5: +0.35±0.16 (111)     >=2.5: +0.24±0.09 (250)
  n110=0-1  orb=80-150 : age<1: +0.43±0.14 (116)     1-2.5: +0.12±0.33 (31)      >=2.5: +0.82±0.22 (9)
  n110=0-1  orb=>=150  : age<1: +0.37±0.04 (1222)    1-2.5: +0.22±0.18 (71)      >=2.5: -- (4)
  n110=2    orb=<80    : age<1: -- (4)               1-2.5: -0.08±0.24 (57)      >=2.5: -0.08±0.18 (115)
  n110=2    orb=80-150 : age<1: +0.16±0.21 (49)      1-2.5: +0.17±0.37 (19)      >=2.5: -- (1)
  n110=2    orb=>=150  : age<1: +0.18±0.07 (525)     1-2.5: -0.31±0.31 (39)      >=2.5: -- (2)
  n110=3+   orb=<80    : age<1: -- (2)               1-2.5: -0.60±0.23 (70)      >=2.5: -0.29±0.15 (185)
  n110=3+   orb=80-150 : age<1: +0.23±0.24 (64)      1-2.5: +0.35±0.22 (34)      >=2.5: +0.08±0.34 (14)
  n110=3+   orb=>=150  : age<1: -0.08±0.06 (886)     1-2.5: +0.09±0.32 (47)      >=2.5: -- (2)

### v05b N=3972
marginal n110: 0-1: +0.23±0.04 (n=1916) | 2: -0.00±0.08 (n=790) | 3+: +0.09±0.06 (n=1266)
marginal orb_d: <80: -0.14±0.06 (n=1120) | 80-150: +0.12±0.10 (n=464) | >=150: +0.27±0.04 (n=2388)
marginal age: <1: +0.27±0.04 (n=2695) | 1-2.5: -0.10±0.08 (n=741) | >=2.5: -0.18±0.09 (n=536)
cells (n110 x orb x age): d_ret±SEM (n)
  n110=0-1  orb=<80    : age<1: +0.71±0.36 (31)      1-2.5: -0.06±0.11 (261)     >=2.5: +0.06±0.11 (253)
  n110=0-1  orb=80-150 : age<1: +0.47±0.17 (165)     1-2.5: +0.02±0.27 (48)      >=2.5: +0.06±0.47 (6)
  n110=0-1  orb=>=150  : age<1: +0.30±0.06 (1089)    1-2.5: +0.15±0.20 (63)      >=2.5: -- (0)
  n110=2    orb=<80    : age<1: +0.28±0.86 (10)      1-2.5: -0.48±0.22 (115)     >=2.5: -0.19±0.23 (93)
  n110=2    orb=80-150 : age<1: -0.06±0.33 (67)      1-2.5: +0.25±0.33 (22)      >=2.5: -- (1)
  n110=2    orb=>=150  : age<1: +0.13±0.10 (469)     1-2.5: +0.29±0.59 (13)      >=2.5: -- (0)
  n110=3+   orb=<80    : age<1: -0.26±0.45 (26)      1-2.5: -0.06±0.19 (149)     >=2.5: -0.52±0.16 (182)
  n110=3+   orb=80-150 : age<1: -0.02±0.21 (111)     1-2.5: -0.54±0.31 (43)      >=2.5: -- (1)
  n110=3+   orb=>=150  : age<1: +0.34±0.08 (727)     1-2.5: +0.21±0.35 (27)      >=2.5: -- (0)
```
Uwaga: forki powstają co 5 s od 8 s przy obręczy ustawionej w grze; wiek obręczy przy forku to wiek naturalnej obręczy (obręcz w forku dostaje min. 4 s), więc kubełek "<1 s" to ~70% próby.

### Fakty: dynamika obrońcy (naturalne epizody, 300 ziaren/ komórkę, "w pierścieniu" = <72 px od obręczy)
```
## Dynamika obrońcy: czas od pojawienia się obręczy do wejścia pierwszego obrońcy w pierścień (<72 px)
v0_4 heuristic D1: hoops=4893, dotarł 72%; t_ring (tylko dotarli) med 1.67 p25 1.07 p75 2.40 p90 3.07; już w pierścieniu przy pojawieniu 7%; orb0 med 269px; t_ring<1s: 16%, <2.5s: 56%
v0_4 heuristic D2: hoops=3980, dotarł 75%; t_ring (tylko dotarli) med 1.60 p25 1.00 p75 2.33 p90 3.00; już w pierścieniu przy pojawieniu 9%; orb0 med 264px; t_ring<1s: 19%, <2.5s: 60%
v0_4 heuristic D3: hoops=2620, dotarł 77%; t_ring (tylko dotarli) med 1.47 p25 0.60 p75 2.20 p90 2.93; już w pierścieniu przy pojawieniu 14%; orb0 med 251px; t_ring<1s: 25%, <2.5s: 63%
    D3 oboje w pierścieniu: dotarli 76%, med 1.53
v0_5 heuristic D1: hoops=6002, dotarł 51%; t_ring (tylko dotarli) med 1.60 p25 1.00 p75 2.27 p90 2.87; już w pierścieniu przy pojawieniu 5%; orb0 med 239px; t_ring<1s: 13%, <2.5s: 42%
v0_5 heuristic D2: hoops=4741, dotarł 57%; t_ring (tylko dotarli) med 1.60 p25 0.93 p75 2.40 p90 3.00; już w pierścieniu przy pojawieniu 7%; orb0 med 242px; t_ring<1s: 14%, <2.5s: 45%
v0_5 heuristic D3: hoops=3143, dotarł 60%; t_ring (tylko dotarli) med 1.47 p25 0.73 p75 2.20 p90 2.80; już w pierścieniu przy pojawieniu 10%; orb0 med 231px; t_ring<1s: 19%, <2.5s: 50%
    D3 oboje w pierścieniu: dotarli 59%, med 1.53
v0_5 plan      D1: hoops=6917, dotarł 64%; t_ring (tylko dotarli) med 1.27 p25 0.93 p75 1.80 p90 2.40; już w pierścieniu przy pojawieniu 5%; orb0 med 221px; t_ring<1s: 17%, <2.5s: 58%
v0_5 plan      D2: hoops=5025, dotarł 67%; t_ring (tylko dotarli) med 1.33 p25 0.93 p75 2.00 p90 2.67; już w pierścieniu przy pojawieniu 7%; orb0 med 223px; t_ring<1s: 17%, <2.5s: 59%
v0_5 plan      D3: hoops=3323, dotarł 69%; t_ring (tylko dotarli) med 1.33 p25 0.87 p75 1.87 p90 2.53; już w pierścieniu przy pojawieniu 10%; orb0 med 219px; t_ring<1s: 21%, <2.5s: 62%
    D3 oboje w pierścieniu: dotarli 68%, med 1.40

```
Interpretacja: po pojawieniu się obręczy obrońca potrzebuje mediany ~1,3-1,7 s (p25 ~1 s, p90 ~3 s), niezależnie od poziomu (D3 minimalnie szybciej, bo ma 2 obrońców i częściej jest w pierścieniu od razu: 10-14% vs 5-9%). W v0.5 `plan` obrońca jest szybszy (1,33 s) niż w v0.4 (1,60 s), bo obręcz powstaje bliżej gracza, a obrońca goni gracza w przerwie. Duża część obręczy (v0.5: 33-49%) jest trafiona/wygasa, zanim obrońca w ogóle wróci do pierścienia: to jest okno, w którym swish nie ma przeciwnika.

## 2. Hipoteza autora: "w v0.5 agent wie, gdzie będzie obręcz, więc się przygotuje"

### Fakty: naturalni agenci (D2, 300 epizodów)
```
## Hipoteza 'agent się przygotuje': stan w chwili pojawienia się obręczy
v0_4 heuristic: hoops=3980 dp0 med 272px (p25 243, p75 316); gracz już w strefie 80-215 przy spawnie 0%; pierwszy w strefie/pierścieniu: gracz 59%, obrońca 41%, żaden 0%; zdarzyło się trafienie 83%, wygasło 17%
v0_5 heuristic: hoops=4741 dp0 med 231px (p25 165, p75 297); gracz już w strefie 80-215 przy spawnie 38%; pierwszy w strefie/pierścieniu: gracz 73%, obrońca 26%, żaden 1%; zdarzyło się trafienie 88%, wygasło 12%
v0_5 plan     : hoops=5025 dp0 med 178px (p25 150, p75 231); gracz już w strefie 80-215 przy spawnie 68%; pierwszy w strefie/pierścieniu: gracz 84%, obrońca 15%, żaden 0%; zdarzyło się trafienie 83%, wygasło 17%

## Jak często realny agent rzuca swisha (na obręcz, D2)
-- v0_4 heuristic: swish/obręcz 46.8%, swish/trafienie 56.3%
   zone0=tak         : obręczy     0, swish/obręcz 0.0%, strzał naładowany 0.0%
   zone0=nie         : obręczy  3980, swish/obręcz 46.8%, strzał naładowany 89.2%
   w oknie serii     : obręczy     0, swish/obręcz 0.0%, strzał naładowany 0.0%
   poza oknem serii  : obręczy  3980, swish/obręcz 46.8%, strzał naładowany 89.2%
   tłum przy rzucie n110=0-1: rzutów 2404, swish 51.9%, trafiony 94.9%
   tłum przy rzucie n110=2: rzutów 579, swish 54.1%, trafiony 87.9%
   tłum przy rzucie n110=3+: rzutów 596, swish 51.0%, trafiony 87.1%
   wiek obręczy przy rzucie <1s: rzutów 435, swish 54.5%
   wiek obręczy przy rzucie 1-2.5s: rzutów 1908, swish 53.2%
   wiek obręczy przy rzucie >=2.5s: rzutów 1236, swish 49.4%
   obrońca-obręcz przy rzucie <80: rzutów 2291, swish 52.6%, zablokowany 9.8%
   obrońca-obręcz przy rzucie 80-150: rzutów 448, swish 54.2%, zablokowany 15.2%
   obrońca-obręcz przy rzucie >=150: rzutów 840, swish 49.5%, zablokowany 1.0%
```

Swish na obręcz i w tłumie (D2):
```
-- v0_5 heuristic: swish/obręcz 56.6%, swish/trafienie 64.4%
   zone0=tak         : obręczy  1800, swish/obręcz 78.3%, strzał naładowany 99.9%
   zone0=nie         : obręczy  2941, swish/obręcz 43.4%, strzał naładowany 87.9%
   w oknie serii     : obręczy  3943, swish/obręcz 57.5%, strzał naładowany 92.0%
   poza oknem serii  : obręczy   798, swish/obręcz 52.3%, strzał naładowany 94.6%
   tłum przy rzucie n110=0-1: rzutów 3242, swish 63.6%, trafiony 96.7%
   tłum przy rzucie n110=2: rzutów 602, swish 53.7%, trafiony 92.2%
   tłum przy rzucie n110=3+: rzutów 553, swish 54.1%, trafiony 86.1%
   wiek obręczy przy rzucie <1s: rzutów 2068, swish 72.7%
   wiek obręczy przy rzucie 1-2.5s: rzutów 1410, swish 50.7%
   wiek obręczy przy rzucie >=2.5s: rzutów 919, swish 50.6%
   obrońca-obręcz przy rzucie <80: rzutów 1852, swish 52.2%, zablokowany 9.0%
   obrońca-obręcz przy rzucie 80-150: rzutów 1120, swish 65.4%, zablokowany 8.4%
   obrońca-obręcz przy rzucie >=150: rzutów 1425, swish 69.1%, zablokowany 1.4%
-- v0_5 plan: swish/obręcz 50.8%, swish/trafienie 61.2%
   zone0=tak         : obręczy  3409, swish/obręcz 52.6%, strzał naładowany 98.5%
   zone0=nie         : obręczy  1616, swish/obręcz 47.1%, strzał naładowany 86.4%
   w oknie serii     : obręczy  4002, swish/obręcz 50.2%, strzał naładowany 95.7%
   poza oknem serii  : obręczy  1023, swish/obręcz 53.3%, strzał naładowany 90.3%
   tłum przy rzucie n110=0-1: rzutów 3163, swish 57.8%, trafiony 91.4%
   tłum przy rzucie n110=2: rzutów 809, swish 48.3%, trafiony 81.3%
   tłum przy rzucie n110=3+: rzutów 802, swish 41.8%, trafiony 77.7%
   wiek obręczy przy rzucie <1s: rzutów 1884, swish 55.1%
   wiek obręczy przy rzucie 1-2.5s: rzutów 2122, swish 57.0%
   wiek obręczy przy rzucie >=2.5s: rzutów 768, swish 39.6%
   obrońca-obręcz przy rzucie <80: rzutów 2219, swish 51.1%, zablokowany 9.6%
   obrońca-obręcz przy rzucie 80-150: rzutów 1240, swish 59.5%, zablokowany 11.6%
   obrońca-obręcz przy rzucie >=150: rzutów 1315, swish 51.9%, zablokowany 2.4%```
Interpretacja: hipoteza jest prawdziwa. Przy pojawieniu się obręczy `plan` (v0.5) jest od niej mediana 178 px (v0.4: 272 px), w strefie rzutu 80-215 px jest już w 68% obręczy (v0.4: 0%), pierwszy w strefie jest w 84% przypadków (v0.4: 59%). Heurystyka bez planu na v0.5 też ma 38% obręczy już w strefie (sam fakt, że obręcz pojawia się bliżej gracza). Swish z "zone0=tak" wychodzi 52-78% obręczy vs 43-47% bez przygotowania. Natomiast realny agent `plan` w tłumie (n110 3+) swishuje rzadziej (41,8%) niż bez tłumu (57,8%), więc samo `plan` nie wykorzystuje tego w pełni.

### Fakty: polityka "ustaw się pod podgląd" (`policy.py`)
W przerwie idzie na punkt R=95 px od NASTĘPNEJ obręczy (wybór z 24 kątów: koszt = droga + kara za mooki/obrońców w 150 px od punktu), stoi, nastawia ładunek tak, by reach było gotowe zaraz po pojawieniu się obręczy, puszcza w oknie swisha; po opóźnieniu/blokadzie wraca do `plan`. Porównanie "tap": ta sama pozycjonowanie na R=62 px i rzut z miejsca bez ładowania (tap jest tu słaby: obrońca staje na linii 58 px od obręczy, a gracz stoi 62 px od niej).
```
## Pełne epizody v0.5 (100 ziaren od 7000), polityka -> zwrot, med. przeżycia, swish/ep, trafień/ep
D1 plan  : zwrot   35.5±1.7, med przeżycia  91.5s, zginęło 70%, swish/ep  11.5, trafień  19.2
D1 swish : zwrot   88.7±4.1, med przeżycia  83.7s, zginęło 79%, swish/ep  32.8, trafień  34.4
D1 tap   : zwrot   16.0±0.8, med przeżycia  67.1s, zginęło 94%, swish/ep   0.0, trafień  15.5
   swish − plan (parami): +53.3±4.5
   tap − plan (parami): -19.5±1.9
   tap − swish (parami): -72.8±4.2
D2 plan  : zwrot   26.9±1.4, med przeżycia  70.7s, zginęło 92%, swish/ep   9.4, trafień  14.8
D2 swish : zwrot   60.5±3.2, med przeżycia  60.9s, zginęło 100%, swish/ep  23.1, trafień  24.0
D2 tap   : zwrot   11.1±0.7, med przeżycia  49.8s, zginęło 95%, swish/ep   0.0, trafień  11.5
   swish − plan (parami): +33.6±3.5
   tap − plan (parami): -15.8±1.4
   tap − swish (parami): -49.5±3.2
D3 plan  : zwrot   14.5±0.8, med przeżycia  42.3s, zginęło 100%, swish/ep   5.4, trafień   8.9
D3 swish : zwrot   31.7±1.9, med przeżycia  36.6s, zginęło 100%, swish/ep  12.7, trafień  13.3
D3 tap   : zwrot    6.1±0.4, med przeżycia  37.7s, zginęło 100%, swish/ep   0.0, trafień   7.4
   swish − plan (parami): +17.1±2.1
   tap − plan (parami): -8.5±0.9
   tap − swish (parami): -25.6±1.8

```
Forki w przerwie (stan po trafieniu `plan`, D2, 400 ziaren, 4897 forków, horyzont 8 s): preview-swish minus preview-tap +2,26±0,05, minus `plan` +1,68±0,05; przy 3+ mookach w 110 px od gracza +0,83±0,08 (tap) i +0,40±0,07 (plan); przy 3+ w 110 px od NASTĘPNEJ obręczy +2,45±0,13 i +1,44±0,13.

Interpretacja: tak, znajomość następnej obręczy czyni swisha dominującym (+33,6±3,5 zwrotu nad `plan` w D2, +53 w D1, +17 w D3), także w tłumie. To nie jest dowód, że swish jest dominujący w każdej polityce (tap tu jest słaby, a polityka jest zaprojektowana pod swisha), ale pokazuje, że przy pełnej wiedzy o podglądzie nie ma już tłumu, który by swisha karał. Mechanizm: w v0.5 obręcz powstaje tam, gdzie gracz zdąży stanąć przed powrotem obrońcy (mediana 1,3 s), a swish z 95 px potrzebuje ~0,2 s ładunku.

## 3. Warianty lekkiej poprawki

Etykieta: "v0.5-własny" = dotyka tylko podglądu/serii v0.5; "zmienia starszą mechanikę" = dotyka obrońców (v0.3).
Definicje: A1/A2: przy trafieniu lub wygaśnięciu obręczy `next_hoop` jest losowany ponownie, jeśli jest bliżej niż 220/330 px od gracza (nowy: >=240 od obecnej obręczy i >=220/330 od gracza, 80 losowań, inaczej najlepszy kandydat); podgląd pozostaje taki, jaki widać do trafienia, a po trafieniu jest ostateczny (przy 330 px gracz po 1 s przerwy jest ~220 px od obręczy, jak w v0.4). B1: swish płaci make_3 bez mnożnika. B2: swish nie zmienia serii ani okna (płaci bieżący mnożnik). C12/C06: COMBO_WINDOW 1,2/0,6 s. D: obrońca pojawia się w pierścieniu nowej obręczy od strony gracza. E1=A2+C12, E2=A2+B1+C12, F1=A2+C06, F2=A1+C06.

### Fakty: swish (1000 ziaren, forki swisha, d_ret) i korona (200 stanów od 11000, zwab minus ignoruj)
| wariant | typ | swish 0-1 | swish 2 | swish 3+ | 3+ obr<80 | 3+ obr 80-150 | 3+ obr>=150 | korona n<=2 | korona n 3-5 | korona n>=8 |
|---|---|---|---|---|---|---|---|---|---|---|
| base | - | +0.23±0.04(1916) | -0.00±0.08(790) | +0.09±0.06(1266) | -0.31±0.12(357) | -0.17±0.17(155) | +0.33±0.08(754) | -0.66±0.32(599) | +2.35±0.33(412) | +4.00±0.48(196) |
| A1 | v0.5-własny | +0.23±0.04(1794) | +0.02±0.08(843) | +0.03±0.06(1342) | -0.43±0.16(228) | -0.09±0.23(113) | +0.14±0.07(1001) | -1.46±0.29(612) | +1.43±0.28(447) | +4.68±0.45(195) |
| A2 | v0.5-własny | +0.21±0.04(1759) | +0.03±0.07(759) | -0.18±0.05(1466) | -0.31±0.16(157) | -0.48±0.24(84) | -0.15±0.06(1225) | -1.65±0.23(584) | +0.63±0.25(436) | +4.12±0.34(261) |
| B1 | v0.5-własny | -0.02±0.04(1916) | -0.25±0.07(790) | -0.18±0.05(1266) | -0.31±0.11(357) | -0.48±0.15(155) | -0.06±0.07(754) | -0.41±0.27(599) | +2.21±0.30(412) | +3.61±0.43(196) |
| B2 | v0.5-własny | +0.01±0.04(1897) | -0.13±0.06(800) | -0.31±0.05(1280) | -0.53±0.11(354) | -0.30±0.13(179) | -0.20±0.06(747) | -1.10±0.26(587) | +1.11±0.26(453) | +3.56±0.33(234) |
| C12 | v0.5-własny | +0.22±0.04(1886) | +0.16±0.07(789) | -0.00±0.06(1299) | -0.32±0.11(363) | -0.06±0.17(144) | +0.15±0.07(792) | -0.15±0.27(608) | +1.62±0.30(424) | +4.28±0.44(195) |
| C06 | v0.5-własny | +0.14±0.03(1869) | -0.05±0.06(827) | -0.16±0.05(1281) | -0.27±0.12(325) | +0.06±0.14(171) | -0.16±0.06(785) | -0.31±0.27(609) | +1.42±0.29(447) | +3.67±0.41(200) |
| D | zmienia starszą mechanikę | -0.22±0.05(1851) | -0.29±0.08(815) | -0.43±0.07(1311) | -0.43±0.07(1311) | +nan±0.00(0) | +nan±0.00(0) | -1.87±0.33(580) | +1.34±0.27(446) | +4.69±0.42(231) |
| E1 | v0.5-własny | +0.18±0.04(1751) | +0.02±0.07(756) | -0.22±0.05(1475) | -0.43±0.16(164) | -0.41±0.22(88) | -0.18±0.06(1223) | -1.58±0.22(580) | +0.31±0.24(461) | +4.18±0.31(254) |
| E2 | v0.5-własny | +0.04±0.04(1751) | -0.13±0.07(756) | -0.37±0.05(1475) | -0.44±0.16(164) | -0.40±0.22(88) | -0.35±0.05(1223) | -1.59±0.22(580) | +0.31±0.24(461) | +4.17±0.30(254) |
| F1 | v0.5-własny | +0.09±0.04(1755) | -0.10±0.07(769) | -0.31±0.05(1460) | -0.48±0.15(162) | -0.37±0.22(88) | -0.29±0.05(1210) | -1.53±0.22(565) | +0.66±0.24(455) | +3.64±0.33(264) |
| F2 | v0.5-własny | +0.13±0.04(1792) | -0.06±0.06(826) | -0.10±0.05(1365) | -0.11±0.14(238) | -0.52±0.22(114) | -0.05±0.06(1013) | -0.97±0.25(596) | +1.74±0.27(432) | +3.91±0.35(233) |

Bazowa v0.5: korona n<=2 -0,66±0,32 (ujemna), n>=8 +4,00±0,48. Kryterium korony (ujemna przy n<=2 i wyraźnie dodatnia przy n>=8) spełniają wszystkie warianty.

### Fakty: przeżycie i zwrot agentów (D2, 300 epizodów od 7000; mediana z 90% CI bootstrapu)
```
base plan: med 65.6s [90% CI 63.0-69.2], zwrot 24.8±0.7, zginęło 94%
base crown3: med 95.7s [90% CI 90.8-100.0], zwrot 33.1±0.8, zginęło 73%
A1 plan: med 66.3s [90% CI 62.8-70.2], zwrot 24.7±0.7, zginęło 92%
A1 crown3: med 95.3s [90% CI 90.9-99.2], zwrot 30.9±0.8, zginęło 70%
A2 plan: med 66.7s [90% CI 64.0-71.7], zwrot 22.3±0.6, zginęło 90%
A2 crown3: med 97.9s [90% CI 93.7-105.7], zwrot 27.0±0.6, zginęło 69%
C06 plan: med 66.9s [90% CI 62.9-69.9], zwrot 22.1±0.7, zginęło 96%
C06 crown3: med 95.6s [90% CI 92.1-99.0], zwrot 28.4±0.7, zginęło 71%
E1 plan: med 67.0s [90% CI 63.9-70.0], zwrot 20.6±0.6, zginęło 93%
E1 crown3: med 98.7s [90% CI 92.2-105.1], zwrot 25.8±0.6, zginęło 66%
F1 plan: med 64.2s [90% CI 61.4-69.2], zwrot 18.0±0.5, zginęło 92%
F1 crown3: med 99.2s [90% CI 95.5-105.9], zwrot 25.7±0.6, zginęło 65%
D plan: med 65.4s [90% CI 60.8-68.4], zwrot 22.9±0.7, zginęło 96%
D crown3: med 97.7s [90% CI 94.8-103.9], zwrot 29.6±0.8, zginęło 65%
```
(Wersja na 100 epizodach z `runvar.py` wykazywała spadki mediany `plan` do 57-65 s; na 300 epizodach znikają: to szum, CI mediany ~±3-4 s.)

### Fakty: czy polityka "ustaw się pod podgląd" nadal dominuje w wariancie (D2, 100 epizodów, forki w przerwie)
| wariant | swish−plan zwrot epizodu | swish−tap zwrot epizodu | forki: swish−plan, 3+ mooków przy graczu | swish−tap, 3+ |
|---|---|---|---|---|
| base | +33,6±3,5 | +49,5±3,2 | +0,40±0,07 | +0,83±0,08 |
| C06 | +21,0±2,8 | +34,3±2,5 | +0,26±0,07 | +0,61±0,07 |
| A2 | -2,1±1,8 | +11,7±1,4 | -0,29±0,05 | +0,02±0,05 |
| E1 | -2,3±1,4 | +8,1±1,2 | -0,42±0,05 | -0,09±0,04 |
(`pol_an_<wariant>.txt`; zwroty epizodu: "tap−swish" w plikach ma znak odwrotny.)

### Ranking wariantów (cel: 3+ istotnie ujemne >2 SEM i 0-1 dodatnie, korona nietknięta)
| # | wariant | 3+ | 0-1 | korona n<=2 / n>=8 | koszt |
|---|---|---|---|---|---|
| 1 | E1 = A2+C12 | -0,22±0,05 (4,4 SEM) | +0,18±0,04 | -1,58 / +4,18 | dwa pokrętła v0.5; zwrot `plan` 20,6 vs 24,8 (-4); przeżycie bez zmian; polityka pod podgląd traci dominację |
| 2 | A2 | -0,18±0,05 (3,6 SEM) | +0,21±0,04 | -1,65 / +4,12 | jedno pokrętło v0.5; zwrot `plan` 22,3 vs 24,8; korona n 3-5 spada z +2,35 do +0,63; przeżycie bez zmian; zabija dominację polityki pod podgląd (swish−plan -2,1±1,8) |
| 3 | C06 | -0,16±0,05 (3,2 SEM) | +0,14±0,03 | -0,31 / +3,67 | najtańszy; dominacja polityki pod podgląd zostaje (+21,0±2,8 nad `plan`), więc nie leczy mechanizmu |
| 4 | F1 = A2+C06 | -0,31±0,05 | +0,09±0,04 (2,2 SEM) | -1,53 / +3,64 | zwrot `plan` 18,0 (-6,8): najdroższy z dobrych |
| 5 | B2 | -0,31±0,05 | +0,01±0,04 (nie dodatnie) | -1,10 / +3,56 | gaśnie sens swisha przy 0-1 |
| 6 | B1, E2, D, F2, A1, C12 | patrz tabela | B1 -0,02, E2 +0,04, D -0,22 psują 0-1; A1 3+ +0,03, C12 0,00 i F2 -0,10 za słabe | | D zmienia starszą mechanikę (obrońcy) |

Interpretacja: (a) najsilniejsza dźwignia to rozstawienie następnej obręczy względem gracza (A), bo leczy mechanizm ("podgląd jest prawdziwy tylko, gdy obręcz da się dobiec przed obrońcą"); skraca też natychmiastową przewagę polityki pod podgląd do zera. (b) Skrócenie okna serii (C) i usunięcie premii serii ze swisha (B) tylko przesuwają wartość swisha w dół, nie zmieniają relacji do obrońcy; B psuje 0-1. (c) A+C12 jest addytywne i v0.5-własne; D działa najmocniej na 3+ (-0,43), ale łamie 0-1 (-0,22) i zmienia starszą mechanikę (v0.3). (d) E1 vs A2 różnią się w granicach szumu (0,04 przy SEM 0,05), więc C12 dokłada niewiele.

### Ograniczenia
- Efekty wariantów A liczą się na forkach z naturalnych epizodów `plan` wariantu, więc rozkład obrońców/tłumu też się zmienia (to zamierzone, ale różni się od "stałego tła").
- Przeżycie `plan` i `crown3` w D2 jest nieczułe na wszystkie warianty w granicach CI (±3-4 s); zmienia się zwrot.
- Polityka pod podgląd nie jest dostrojona pod A2: jej wynik "brak dominacji" to dolna granica, ale spadek +33,6 → -2,1 jest duży względem SEM.
- Tap-polityka jest prosta (zwrot 11 vs swish 60 w base): nie traktować "swish−tap w epizodzie" jako optymalnego tapu.

## Rekomendacja
Pierwsze: A2 (albo E1, jeśli autor chce przy okazji skrócić okno serii do 1,2 s): `next_hoop` losowany przy trafieniu >=330 px od gracza. Spełnia cel (3+ -0,18/-0,22, czyli 3,6-4,4 SEM, próg 2 SEM to ok. 0,10; 0-1 +0,2), nie psuje korony (n<=2 ujemna, n>=8 +4,1) ani przeżycia i usuwa mechanizm "przygotuj się pod podgląd". Koszt: korona przy n 3-5 słabsza (+2,35 → +0,63/+0,31) i zwrot `plan` -2,5/-4. C06 jest tańszym zapasowym wyborem, ale zostawia dominację polityki pod podgląd.
