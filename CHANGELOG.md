# Changelog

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
