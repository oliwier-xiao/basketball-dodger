# analysis

Narzędzia pomiaru środowiska. Wszystkie uruchamiaj z katalogu głównego repo przez `.venv/bin/python -m`.

## reference.py

Sprawdza, że wydanie z repo daje te same epizody co kod wzorca (spike) z nałożonymi nadpisaniami stałych.
Porównuje ticks, score, serca, statystyki, zwrot i obserwacje co 30 kroków.

    python -m analysis.reference v0_5 --seeds 5000:5030 --difficulties 1,2,3

Kod wzorca ma trzy opisane wyjątki, każdy węższy niż nadpisanie całej gry: `reference_obs` (v0_4, v0_5: `wave_chasers` jak w specu),
`reference_crown_point` (v0_4, v0_5: nowy fallback pozycji korony) i `patch_reference_hoops` (tylko v0_5: przelosowanie podglądu
następnej obręczy bliżej niż 330 px od gracza, reguła z `docs/superpowers/plans/2026-12-17-obrecz-z-dala-od-gracza.md`). Trzeci podmienia we wzorcu v0_5 tylko wybór
pozycji podglądu (`_hoop_done`), stałe 330, 240 i 80 trzyma w module, bo config wzorca ich nie ma. Bez niego epizody v0_5
rozjeżdżają się od pierwszego trafienia. Wydania v0_1 do v0_4 biegną na wzorcu bez łatki (autor wycofał tam regułę po pomiarze).

## forks.py

Forki kontrfaktyczne: ze stanu gry (deepcopy) dwie polityki kontynuacji i różnica zwrotów.
`crown` (v0_4, v0_5) mierzy zwab minus ignoruj wg liczby mooków n, `swish` (v0_2 do v0_5) mierzy swish minus tap
wg liczby mooków w 110 px. `--states` to liczba epizodów, z każdego wychodzi zwykle kilka forków.

    python -m analysis.forks crown v0_5 --difficulty 2 --states 400 --seed0 11000
    python -m analysis.forks swish v0_2 --difficulty 2 --seeds 300 --seed0 7000

Oczekiwane znaki (spec §12): korona ujemna lub bliska zera przy n = 1 do 2 i dodatnia, rosnąca przy dużym n;
swish dodatni przy 0 do 1 mooków w 110 px i ujemny przy 3 i więcej.

## degen.py

Polityki zdegenerowane (tylko korony, tylko kosze, zawsze łap od razu) i crown3 jako punkt odniesienia.
Żadna z trzech nie powinna bić crown3.

    python -m analysis.degen v0_5 --difficulty 2 --episodes 60 --seed0 7000

## figures.py i screens.py

Rysunki PDF do raportu (korona_decyzja, swish_decyzja, presja, ewolucja_ppo) i zrzuty ekranu wydań
(scr_*.png, renderer wydania bez okna). Dane bierze z results/rewizja_2026-12-17 i docs/superpowers.
Rysunek presji gra epizody heurystyki w starej grze (v0_5 z commita 9e69882, stanu przed rewizją, przez git archive) i w nowej.

    python -m analysis.figures --episodes 50
    python -m analysis.screens

## Wspólne

`common.py` trzyma agentów `Bait` i `Farmer`, runner epizodu i SEM. Opcja `--workers` (domyślnie 4)
ustawia liczbę procesów, a ziarna 5000+ to raport, 9000+ walidacja PPO, 7000+ akceptacja rewizji (forki korony 11000+, bo spike stroił koronę na 7000+).
Testy: `python -m pytest -q analysis/tests`.
