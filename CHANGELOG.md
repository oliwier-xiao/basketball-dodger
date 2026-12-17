# Changelog

## 2026-12-17: podgląd następnej obręczy z dala od gracza (tylko v0.5)

Powód: pomiar w v0.5 ([raport](docs/superpowers/swish-v05-2026-12-17/pomiar-raport.md), [plan](docs/superpowers/plans/2026-12-17-obrecz-z-dala-od-gracza.md)) pokazał, że agent zna następną obręcz z podglądu, ustawia się pod nią przed powrotem obrońcy i swish staje się dominujący: polityka „ustaw się pod podgląd” bije `plan` o +53,3/+33,6/+17,1 zwrotu na epizod (D1/D2/D3).

- Reguła (tylko v0.5): podgląd leżący bliżej niż `HOOP_PLAYER_DIST` = 330 px od gracza w chwili trafienia albo wygaśnięcia obręczy jest losowany od nowa: co najmniej 330 px od gracza i co najmniej `NEXT_MIN_DIST` = 240 px od obręczy, która znika. Do `HOOP_TRIES` = 80 losowań z marginesem `HOOP_MARGIN`, pierwszy spełniający oba warunki wygrywa, bez rozwiązania bierze się kandydata z największym min(d_gracz / 330, d_obręcz / 240). Obręcz pojawia się tam, gdzie pokazuje podgląd po trafieniu. Pierwsza obręcz epizodu: jak dotąd min. 220 px od gracza (`HOOP_MIN_DIST`)
- Efekt (v0.5, ziarna 7000+): różnica polityka minus `plan` spadła z +53,3/+33,6/+17,1 do −0,8/−2,1/−1,4 (D1/D2/D3); swish przy 3+ mookach (1000 ziaren) wynosi −0,18 ± 0,05
- Gdy 330 px nie da się osiągnąć (gracz w środku areny: najdalszy punkt z marginesem 60 px leży hypot(260, 140) ≈ 295 px od środka), reguła bierze najlepszego kandydata, więc w tych przypadkach odległość jest mniejsza
- Wariant dla wszystkich wydań zmierzono i odrzucono. W v0.1 do v0.4 (bez podglądu) reguła obniżyła mediany przeżycia o 14 do 27% (v0.4 D1: −26,7% heuristic, −13,9% crown3; v0.2 D1 −18,3%; v0.3 D1 −18,0%; v0.4 D2 −14,0%), a korona w v0.4 straciła wczesny koszt (n≤2: z −0,93 do +0,04). Autor zdecydował po pomiarze, że v0.1 do v0.4 wracają do poprzedniej reguły (obręcz min. 220 px od gracza przy pojawieniu się); raport: [pomiar-wszystkie-wydania.md](docs/superpowers/swish-v05-2026-12-17/pomiar-wszystkie-wydania.md), porównanie: [porownanie-wszystkie-wydania.md](docs/superpowers/swish-v05-2026-12-17/porownanie-wszystkie-wydania.md)
- Sprawdzian zgodności ze wzorcem ma trzeci opisany wyjątek po stronie wzorca (`patch_reference_hoops`, tylko v0.5), bo archiwalny kod nie ma tej reguły
- Wyniki v0.5 (akceptacja, agenci bazowi, rysunki, zrzuty ekranu) przeliczone po tej zmianie; v0.1 do v0.4 policzone ponownie wyszły identyczne. Pomiar polityki pod podgląd przed i po: [polityka_podglad.md](results/rewizja_2026-12-17/polityka_podglad.md)

## 2026-12-17: rewizja środowiska

Rewizja wszystkich pięciu wydań według [specu](docs/superpowers/specs/2026-12-17-decyzje-korona-swish-design.md). Powód i przebieg pomiarów opisuje [dokument ewolucji](docs/superpowers/ewolucja-srodowiska-2026-12-17.md). Wydania nadal są addytywne: część wspólna ma w każdym z nich ten sam kod i te same wartości, a wydanie N+1 to wydanie N plus jego mechanika.

Zmiany wspólne (v0.1 do v0.5)
- Nagroda: `per_tick` 0 (było −0,001), `hoop_expired` −0,1 (było −0,5). Czas nie jest już karany, presję daje rosnący tłum
- Poprawka spawnu: licznik odnawia się co okres także przy pełnym suficie, więc mook nie wraca w następnym ticku po czyszczeniu
- Rosnąca presja: sufit mooków `chasers + floor(t / grow)` do 25, odstęp spawnu maleje liniowo do `ramp_min` × `spawn_every` w `ramp_t` s
- Nowe poziomy trudności (chasers / spawn_every [s] / fast_share / grow [s] / ramp_min / ramp_t [s]): D1 4 / 8,0 / 0 / 15 / 0,6 / 90, D2 6 / 5,5 / 0 / 15 / 0,5 / 90, D3 7 / 4,5 / 0,10 / 8 / 0,3 / 60. `hoop_time` i obrońcy bez zmian
- v0.1 nie ma bonka: trafiony kosz daje tylko punkty
- Nowe statystyki: `rim_outs`, `swishes`, `charged`, `outs_wave`, `outs_king`, `outs_new` (tam, gdzie istnieje mechanika)

v0.2 do v0.5
- Ładowanie spowalnia do 75% prędkości (było 45%)
- Swish: rzut ładowany (ładunek co najmniej 0,1) za 3 pkt, puszczony z zapasem zasięgu od 0 do 25 px (15 px, jeśli w poprzednim kroku agenta gracz szedł), daje +0,3
- Bonk zbija tylko najbliższego mooka w 110 px i tylko przy swishu (+0,2); zwykły kosz nikogo nie zbija
- Rim out: zapas zasięgu powyżej 60 px obija obręcz, pudło z karą −0,05
- Agenci bazowi stają przed swishem, a pętla `play.py` i renderer znają ruch z poprzedniego kroku, SWISH! i RIM

v0.3
- Poza zmianami wspólnymi bez zmian w obrońcach kosza

v0.4
- Korona jako narzędzie późnej gry: pierwsza po 8 s, kolejna 9,5 s po złapaniu (9 s po zniknięciu), żyje 9 s, leży co najmniej 330 px od gracza i 300 px od obręczy
- Złapana korona rzuca falę o promieniu `70 + 20 · max(0, n − 2)` px, najwyżej 350 px, gdzie n to liczba mooków na planszy; fala nie rusza obrońców, a renderer rysuje jej pierścień
- KING trwa 2 s (było 6 s). Nagroda: za koronę 0, za każdy OUT (falą i w KING) +0,2
- Agent bazowy `crown3` z regułą korony: zwabia mooki i łapie, gdy fala trafi co najmniej 3
- Obserwacja 35 → 38 cech: dopisane `chasers_frac`, `wave_chasers`, `crown_eta`
- Pozycja korony: fallback zmieniony 2026-12-17 po pomiarze (crown3, ziarna 7000 do 7099, D1 do D3). Wzorzec brał ostatnie z 60 losowań, gdy żadne nie spełniało warunku, i łamał warunek obręczy w 16% spawnów (czasem 5 do 25 px od kosza), a warunek gracza w 10 do 20%. Teraz losujemy do 60 punktów, bierzemy pierwszy spełniający oba warunki, a bez takiego kandydata z największym min(d_gracz / 330, d_obręcz / 300) (propozycja specu §6.4). Po zmianie najmniejsza zmierzona odległość korony od obręczy to 174 px w v0_4 i 188 px w v0_5 (crown3, ziarna 7000 do 7099), to minimum z pomiaru, nie gwarancja. Kompromis: warunek odległości od gracza łamie teraz 25 do 30% spawnów (wcześniej 10 do 20%), bo nowy algorytm wybiera najlepszy kompromis obu warunków zamiast 50 prób tylko pod gracza. Łącznie 33 do 40% spawnów łamie któryś warunek, gdy oba są niewykonalne. Wyniki policzone wcześniej na starym fallbacku zostają w archiwum jako historia, akceptacja i rysunki będą przeliczone. Sprawdzian zgodności ma drugi opisany wyjątek po stronie wzorca (`reference_crown_point`)
- `wave_chasers` liczy `len(wave_hit()) / 10` (przycięte do 1), czyli wzór ze specu, tak jak w kodzie rund PPO

v0.5
- Mechaniki wspólne, korona i fala jak w v0.4; seria i podgląd następnej obręczy bez zmian
- Obserwacja 39 → 42 cech. Zmiana kolejności: cechy 35 do 37 to te same trzy co w v0.4 (`chasers_frac`, `wave_chasers`, `crown_eta`), a cechy v0.5 (`next_dx`, `next_dy`, `streak`, `combo_left`) mają indeksy 38 do 41. Dzięki temu obserwacja v0.4 jest prefiksem obserwacji v0.5. W eksperymentach spike'a cechy korony stały na końcu, więc modele z tamtych treningów nie pasują do obecnego układu

Narzędzia i wyniki
- `analysis/`: porównanie z kodem wzorca, forki kontrfaktyczne korony i swisha, polityki zdegenerowane, skrypt akceptacji, rysunki i zrzuty ekranu do raportu
- `rl/`: wrapper z obserwacją 38 i 42 cech, start z tłumu (`crowd_t0`, `crowd_p`) i start PPO z demonstracji (`rl/bc.py`)
- Wyniki starej gry są w `results/stara_gra/` i nie dają się porównać z wynikami obecnej
- Akceptacja na ziarnach 7000+ (forki korony na ziarnach 11000+, 300 ziaren w forkach swisha, 100 epizodów w pozostałych pomiarach), przeliczona po regule obręczy w v0.5 (v0.1 do v0.4 bez zmian): 7 z 11 kryteriów PASS. FAIL dostały mediany przeżycia (4 z 21 komórek poza 10%: v0_3 D2, v0_4 crown3 D2, v0_5 plan D3 +11,0% i v0_5 crown3 D2 +13,8%) i znaki forków swisha w v0.2, v0.4 i v0.5. Korona w v0.5: n = 1-2 −1,52 ± 0,17, n = 3-4 +0,24 ± 0,20, n ≥ 8 +3,74 ± 0,23 (2940 forków), oba kryteria PASS. Pomiar uzupełniający na 1000 ziarnach pokazuje dylemat swisha (dodatni przy 0 do 1 mooków w 110 px, ujemny przy 3 i więcej) w v0.2 i v0.3 (−0,17 ± 0,06 i −0,23 ± 0,05) oraz w v0.5 (−0,18 ± 0,05, po regule obręczy; przed nią +0,09 ± 0,06), a w v0.4 różnica przy 3 i więcej mookach to −0,10 ± 0,05 (około 2 SEM, nieistotna w przyjętym kryterium); na 300 ziarnach v0.5 daje −0,05 ± 0,10 (FAIL). Tabele i odczytanie kryteriów: [results/rewizja_2026-12-17/akceptacja.md](results/rewizja_2026-12-17/akceptacja.md)

## v0.5: Planowanie trasy

- Podgląd następnej obręczy (duch NEXT z linią od obecnej)
- Seria (streak): trafienie w ciągu przerwy + 1,8 s od poprzedniego przedłuża serię
- Mnożnik punktów i nagrody za trafienie: 1 + 0,25·(k − 1), maks. ×2; wygaśnięcie zeruje serię
- Agent bazowy „heurystyka + plan”: rzuca z punktu po drodze do następnej obręczy, w przerwie ładuje rzut
- Nowe cechy obserwacji: następna obręcz (dx, dy), seria, pozostałe okno serii
- Zmiana: Następna obręcz losowana min. 240 px od obecnej (wcześniej min. 220 px od gracza)

## v0.4: Korona

- Korona co ok. 16 s (pierwsza po 12 s), żyje 7 s, losowe miejsce min. 120 px od gracza
- Tryb KING na 6 s: mooki uciekają, gracz jest ×1,15 szybszy i nie traci serc
- Dotknięty goniący w trybie KING: OUT (+0,3); złapana korona +0,3
- Nowe cechy obserwacji: korona (jest, dx, dy, czas), czas KING
- Zmiana: W trybie KING obrońcy w przerwie też uciekają zamiast gonić

## v0.3: Obrońcy kosza

- Obrońcy kosza (1–2) krążą po pierścieniu 58 px wokół obręczy i ustawiają się między graczem a obręczą, z falowaniem
- Obrońca, który wejdzie w tor lecącej piłki, blokuje ją (−0,1); obręcz zostaje i można rzucić ponownie; kontakt w obronie spowalnia gracza na 0,7 s
- Przerwa 1,0 s bez obręczy po każdym trafieniu albo wygaśnięciu
- W przerwie obrońcy robią się czerwoni i gonią gracza (70 px/s); kontakt zabiera serce
- Gdy pojawia się nowa obręcz, obrońcy wracają jej bronić
- Trafiony rzut ogłusza obrońców w promieniu 110 px na 0,8 s
- Nowe cechy obserwacji: obecność obręczy, czas przerwy, blokada linii, spowolnienie, 2 obrońców × (dx, dy, dystans)

## v0.2: Ładowany rzut

- Trzymanie przycisku ładuje zasięg z 80 do 230 px w 1 s; puszczenie rzuca
- Ładując, gracz idzie z 45% prędkości
- Trafienie zza 80 px to 3 pkt (+1,5 nagrody)
- Nowa cecha obserwacji: `charge`
- Zmiana: Przycisk zmienia znaczenie: 1 = ładuj, przejście 1 → 0 = rzut

## v0.1: Podstawy

- Arena 640×400, jedna obręcz z zegarem (5–7 s zależnie od trudności); nowa obręcz min. 220 px od gracza
- Rzut z bliska: zasięg 80 px, zawsze 2 pkt, odnowienie 0,35 s
- Piłka leci do obręczy (340 px/s, 0,25–0,7 s); kosz liczy się i obręcz znika dopiero, gdy piłka wpadnie; jedna piłka naraz
- Goniące mooki (zwykłe 55 px/s, szybkie 95 px/s); kontakt zabiera serce i daje 1,2 s nietykalności
- Bonk: trafiony rzut usuwa mooki w promieniu 110 px
- Koniec epizodu: 0 serc (`terminated`) albo 1800 kroków = 120 s (`truncated`)
- Agenci bazowi: losowy, uciekinier (nigdy nie rzuca), heurystyka
