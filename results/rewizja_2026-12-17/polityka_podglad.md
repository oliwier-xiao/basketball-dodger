# Polityka „ustaw się pod podgląd” w v0.5, przed i po regule obręczy

Polityka (`policy.py` w docs/superpowers/swish-v05-2026-12-17): w przerwie idzie na punkt około R px od następnej obręczy (podgląd NEXT), z dala od mooków i obrońcy, i ładuje rzut tak, żeby swish był gotowy zaraz po pojawieniu się obręczy. `swish`: R około 95 px, rzut w oknie swisha. `tap`: R około 62 px, rzut od razu. Odniesienie: `plan`.

Pełne epizody v0.5, ziarna 7000 do 7099 (N = 100 na komórkę), te same ziarna dla trzech polityk. Różnica to średnia z różnic parami (ten sam epizod) ± SEM. Skrypty: `pol_run.py`, `pol_an.py` w docs/superpowers/swish-v05-2026-12-17.

| poziom | stan | plan | swish | swish − plan | tap | tap − plan |
|---|---|---|---|---|---|---|
| D1 | przed regułą | 35.5±1.7 | 88.7±4.1 | **+53.3±4.5** | 16.0±0.8 | -19.5±1.9 |
| D1 | po regule | 32.8±1.4 | 32.0±1.9 | **-0.8±2.2** | 13.4±0.7 | -19.4±1.5 |
| D2 | przed regułą | 26.9±1.4 | 60.5±3.2 | **+33.6±3.5** | 11.1±0.7 | -15.8±1.4 |
| D2 | po regule | 22.7±1.2 | 20.6±1.4 | **-2.1±1.8** | 8.9±0.6 | -13.8±1.4 |
| D3 | przed regułą | 14.5±0.8 | 31.7±1.9 | **+17.1±2.1** | 6.1±0.4 | -8.5±0.9 |
| D3 | po regule | 11.3±0.6 | 9.9±0.6 | **-1.4±0.9** | 3.8±0.3 | -7.4±0.7 |

Mediana przeżycia [s] (plan / swish / tap): D1 przed 91.5 / 83.7 / 67.1, po 102.8 / 57.3 / 67.2; D2 przed 70.7 / 60.9 / 49.8, po 65.5 / 45.3 / 51.7; D3 przed 42.3 / 36.6 / 37.7, po 42.2 / 28.0 / 35.1.

Wynik po regule: polityka obozowania pod podglądem przestała bić `plan` (różnica w granicach 1,2 SEM na każdym poziomie), a jej mediany przeżycia spadły poniżej `plan`. Wartości „przed” liczone na kodzie v0.5 sprzed reguły (archiwalny pol_epi_base.json), „po” na kodzie z reguły; liczby „po” powtórzone dwukrotnie na tym samym kodzie dały identyczny plik.

Forki w przerwie po regule (stan po trafieniu `plan`, D2, ziarna 7000 do 7399, horyzont 8 s, N = 4965): swish − tap +0.31±0.03, swish − plan -0.42±0.03. Wszystkie forki mają 0 do 1 mooków w 110 px od następnej obręczy (4950 z 4965), bo reguła odsuwa podgląd od gracza, a tym samym od gromady.
