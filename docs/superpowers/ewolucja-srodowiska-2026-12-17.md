# Ewolucja środowiska Basketball Dodger (2026-12-17)

Materiał do raportu (sekcja „Ewolucja środowiska” i „Wsparcie AI”). Opisuje, jak doszliśmy od starej gry do projektu finalnego (`specs/2026-12-17-decyzje-korona-swish-design.md`): co mierzyliśmy, co wyszło, co odrzuciliśmy. Wszystkie liczby pochodzą z symulacji; ścieżki są względne do `docs/superpowers/` w repozytorium. Stara kopia gry (poza repozytorium) nie jest częścią archiwum.

Metody pomiaru użyte w całym dokumencie:
- **Forki kontrfaktyczne**: w chwili decyzji kopiujemy stan gry (`deepcopy`) i gramy dalej dwiema politykami (np. „zwab i złap koronę” vs „ignoruj koronę”, 25 s). Różnica zwrotu ± błąd standardowy, grupowana po stanie (liczba mooków). Przejście przez zero = decyzja zależy od stanu.
- **Test sparowany**: PPO i agenci bazowi grają te same ziarna; podajemy średnią różnic ± SE.
- **Degeneraty**: polityki skrajne („tylko korony”, „tylko kosze”, „zawsze łap od razu”), które nie mogą wygrywać.
- Wszystkie eksperymenty wykonały subagenty Claude (Sonnet) na kopiach kodu; repozytorium i lokalna gra nie były modyfikowane.

## 0. Stara gra i pierwszy PPO

**Review i playtest** (60 epizodów na komórkę):
- `per_tick` sumuje się do −7,2 na epizod, więcej niż 3 serca (−3): random −4,9 lepszy od evadera −6,8.
- Bug spawnu: po czyszczeniu mook wraca w następnym ticku.
- Bonk (wszystkie mooki w 110 px) trzyma trudność: bez niego zwrot heurystyki na D3 −80%, przeżycie 29 → 19 s.
- Średnio 1,5–2,3 mooka; stan „za dużo przeciwników” nie występuje.
- Korona: wyłączenie nie zmienia zwrotu; forki: przy 1–3 mookach korona traci, przy 4–5 remis.

**PPO z repozytorium** (v0.5 D2, 3 ziarna × 2 mln kroków, `results/ppo_v0_5_d2_s*`):

| agent | zwrot | przeżycie | trafienia | seria | korony |
|---|---|---|---|---|---|
| PPO | 24,1 | 22 s | 11,3 | 8,5 | 0,00 |
| heuristic | 22,7 | 46 s | 13,8 | 4,8 | 0,30 |
| plan | 28,9 | 60 s | 17,9 | 4,3 | 0,37 |

PPO = sprinter: rzuca szybciej i trzyma serię, ginie z 3 sercami, korony nie bierze. Review repo: PPO nie bije planu (różnice −3,7…−6,5), względem heurystyki w szumie.

## 1. Spike strojeniowy: dylemat korony i swish (heurystyki, forki)

Pliki: `spike-2026-12-17/` (kopie wydań, `port.py`, skrypty, wyniki `*.txt`, `params_final.md`).

- Runda 1: per_tick 0, hoop_expired −0,1, fix spawnu, rampa spawnu, swish (okno 25 px, +0,3, bonk najbliższego), korona z falą 90 → 70 px i KING 2,5 s, nagroda za OUT zamiast za pickup. Farmienie: 0,2–1,3% OUT-ów na nowych mookach (bez zabezpieczenia).
- Runda 2: uczciwe porównanie (ta sama heurystyka z regułą korony k): optimum k = 3–4 w v0.5. Swish w wariancie C (tylko za trójkę + obicie obręczy) jako jedyny z przejściem przez zero.
- Runda 3: jeden zestaw korony dla v0.4 i v0.5 (min. 330 px od gracza, 300 px od obręczy, KING 2 s, OUT +0,2). Przejście korony przy n ≈ 2,7–2,9. Seria w v0.5 obniża wartość korony (n = 3: +0,94 przy serii 0–1, −1,43 przy ≥ 2).
- Runda 4: v0.1 — dwie decyzje zbadane („rzuć teraz vs uciekaj”, „goń obręcz vs odpuść”), w obu jedna opcja dominuje (+2,1…+3,1). v0.1 zostaje rozgrzewką.

## 2. PPO na nowej grze, runda 1: koszt śmierci (2 mln kroków)

Pliki: `ppo-tests-2026-12-17/round1/`. v0.5 D2, 2 ziarna × 2 mln.

| wariant | zwrot | przeżycie | korony |
|---|---|---|---|
| V0 nowa gra | 33,9 | 26 s | 0,07 |
| V1 γ 0,999 | 25,9 | 24 s | 0,05 |
| V2 serce −2 | 9,5 | 17 s | 0,02 |
| V3 kara za śmierć −3 | 14,9 | 20 s | 0,03 |
| heur_crown3 | 37,3 | 83 s | 2,43 |

Wniosek: kamikaze zostaje; zmiany kosztu śmierci tylko psują uczenie. PPO nauczył się swisha (86% trafień to swishe).

## 3. PPO runda 2: uczalność i mechanika ładowania (10 mln kroków)

Pliki: `ppo-tests-2026-12-17/round2/`.

| PPO 10 mln (v0.5 D2) | zwrot | przeżycie śr. | korony | zwrot vs heur_crown3 |
|---|---|---|---|---|
| L0 bazowy | 46,8 | 35 s | 0,07 | +9,6 ± 5,7 |
| L1 pamięć 4 klatek | 33,4 | 29 s | 0,08 | −3,9 ± 4,4 |
| L2 γ 0,999 | 49,7 | 45 s | 0,03 | +12,5 ± 5,1 |

Sprint z szybką śmiercią daje więcej niż długie życie z koroną; PPO ginie przy 1–2 mookach, nie dochodzi do stanów, w których korona się opłaca.

Ładowanie (pomysł autora: jak w oryginale, bez spowolnienia, swish trudniejszy w biegu): M1 (bez spowolnienia, okno w biegu 10 px), M2 (0,75, okno 15 px). Dylematy zostają w obu; korona przy n = 3: M0 +1,8, M1 +2,8, M2 +2,2. Wybrane M2 (kompromis), M1 jako porównanie.

## 4. PPO runda 3: rosnąca presja i start z demonstracji

Pliki: `ppo-tests-2026-12-17/round3/` (w tym `runsC_przerwane/`: krzywe przerwanych runów).

- Presja P1 (pomysł autora: sufit bez twardego limitu): sam rosnący sufit nie działał (swishe zbijały ok. 14 mooków na epizod), potrzebne też szybsze spawnowanie. Po 60 s ok. 11 mooków.
- Forki korony w P1 z falą 70 px: krzywa płaska przy n ≥ 3 (+0,3…+2,4, przy 10+ tylko +0,5). Teza „korona rośnie z n” się nie potwierdzała.
- Behavior cloning z `heur_crown3`: polityka kopiuje chodzenie po koronę (P(idzie) 0,6–1,0 przy n ≥ 3), ale prawie nie rzuca (sieć widzi tylko 3 najbliższych mooków).
- Runy na fali 70 px przerwane na decyzję autora po 3–5 mln kroków (krzywe zachowane).

## 5. Fala korony na tłum (forki, bez RL)

Pliki: `ppo-tests-2026-12-17/crowd/`. P1/M2/D2, ok. 2450 forków na wariant.

| fala | n=1 | 2 | 3 | 4 | 5 | 6 | 7 | 8–9 | 10+ |
|---|---|---|---|---|---|---|---|---|---|
| 70 px | −3,0 | −1,2 | −0,6 | +0,9 | +1,3 | +1,0 | +0,9 | +0,8 | +1,0 |
| T20: 70 + 20(n−2) | −2,9 | −1,1 | −0,5 | +0,9 | +1,8 | +2,1 | +1,9 | +3,0 | +3,0 |
| T30: 70 + 30(n−2) | −2,9 | −1,0 | −0,7 | +1,7 | +2,9 | +3,6 | +3,5 | +4,5 | +3,2 |

Stały większy promień (110, 150 px) nie pomagał: mooki są rozproszone po arenie. „Fala zbija N najbliższych” psuła n = 2 (korona wygrywała). T30 przy 10 mookach czyści ~pół areny (za mocna); wybór między T20 i T30 rozstrzygnął PPO (niżej).

## 6. PPO runda 4: fala T20 vs T30, od zera vs z demonstracji

Pliki: `ppo-tests-2026-12-17/round4/`. v0.5, P1, M2, D2, 2 ziarna × 10 mln, γ 0,999; BC+RL: lr 1e-4, ent 0, start z modelu BC.

| agent | fala | zwrot | przeżycie (med.) | trafienia | seria | korony |
|---|---|---|---|---|---|---|
| heur_crown3 | T20 | 29,3 | 73 s | 14,7 | 3,8 | 3,70 |
| PPO od zera | T20 | 42,3 | 33 s | 16,3 | 10,9 | 0,05 |
| PPO BC+RL | T20 | **75,8** | 59 s | 27,5 | 16,6 | 0,17 |
| PPO BC+RL | T30 | 57,3 | 44 s | 21,8 | 14,2 | 0,08 |

- Start z demonstracji: PPO bije heur_crown3 o +46,5 ± 4,0 zwrotu i żyje ~2× dłużej niż od zera.
- T20 lepsze od T30 dla PPO (od zera i z BC) → wybrane T20.
- RL „oduczył” koronę (P(idzie) z 0,59 po BC do 0,25 po RL): czyści swishem (21,5 swisha na epizod), więc rzadko ma ≥ 3 mooki przy pojawieniu się korony; ginie ok. 56 s, gdy robi się tłoczno.

## 7. PPO runda 5: trening ze startem z tłumu (wynik kluczowy dla tezy)

Pliki: `ppo-tests-2026-12-17/round5/` (`evE/report_a_t0.txt`, `evE/report_b_crowd70.txt`). Gra bez zmian (T20); w treningu połowa epizodów zaczyna się w 50–90 s (gra przewinięta botem `plan` bez korony). FT = dotrenowanie BC+RL z rundy 4 (5 mln), CR = BC+RL od nowa z tłumem (10 mln). 2 ziarna.

**Ocena od tłumu** (identyczny stan w 70. sekundzie, ok. 10+ mooków; metryki od chwili przejęcia):

| agent | zwrot | przeżycie (med.) | korony | OUT falą | P(idzie po koronę), n ≥ 10 |
|---|---|---|---|---|---|
| heuristic | 6,3 | 22 s | 0,50 | 6,4 | 0,54 |
| heur_crown3 | 8,0 | 37 s | 1,73 | 14,3 | 0,90 |
| PPO BC+RL (runda 4) | 6,7 | 19 s | 0,08 | 1,1 | 0,33 |
| PPO FT | 18,4 | 34 s | 0,28 | 3,6 | 0,53 |
| **PPO CR** | **18,3** | **43 s** | **0,70** | **8,6** | **0,74** |

Testy sparowane w tłumie: CR vs BC+RL z rundy 4: zwrot +11,6 ± 1,3, przeżycie +17,7 ± 2,0 s; CR vs heur_crown3: +10,3 ± 1,7, +7,5 ± 3,9 s.

**Ocena od początku gry (t = 0)**:

| agent | zwrot | przeżycie (med.) | korony | P(idzie) n=1 / 2 / 3 / 4 / 5 |
|---|---|---|---|---|
| PPO BC+RL (runda 4) | 75,8 | 59 s | 0,17 | 0,19 / 0,30 / 0,29 / 0,00 / 0,00 |
| PPO FT | 74,4 | 64 s | 0,22 | 0,24 / 0,29 / 0,74 / 0,46 / 0,67 |
| PPO CR | 50,1 | 45 s | 0,28 | 0,29 / 0,38 / 0,60 / 0,62 / 1,00 |

Wnioski:
- **Teza potwierdzona na agencie RL**: agent, który w treningu widział tłum, w tłumie idzie po koronę (P = 0,74 vs 0,33), zbija falą 8× więcej mooków i żyje +18 s dłużej. Na początku gry (1–2 mooki) idzie po koronę tak rzadko jak agent bez tłumu (0,24–0,38, czyli poziom przypadku), przy n ≥ 3 częściej: zachowanie zależy od stanu.
- FT zachowuje wynik od t = 0 (74,4 vs 75,8, różnica w szumie) i zyskuje w tłumie; CR traci we wczesnej grze (50,1), bo połowę treningu spędza w późnej fazie.
- Agent RL nadal ginie z 3 sercami; korona jest u niego narzędziem przetrwania tłumu, nie strategią na cały epizod.
- Ograniczenia: 2 ziarna treningu; stany tłumu generowane botem; P(idzie) ma poziom tła ok. 0,3 (agent i tak biega po planszy).

## 8. Przeniesienie na v0.1–v0.4 i wspólna tabela trudności

Pliki: `ppo-tests-2026-12-17/crowd/porting/`, `crowd/difficulty/`.

- Z presją P1 v0.3 było za trudne (heurystyka 37 s). Autor odrzucił łagodzenie tylko w v0.3 (wydania mają być addytywne) → jedna tabela trudności dla wszystkich wydań (projekt §7) i v0.1 bez bonka (bonk dochodzi w v0.2 ze swishem).
- Wyniki tabeli: projekt §12. Odrzucone warianty: łagodniejsze D2 (spawn 6,5 s, 5% szybkich) psuło dylemat korony (n = 2 dodatnie), wariant „B” też (korona dodatnia przy n = 2).

## 9. Co z tego wynika dla pytania badawczego

- Każda dodana mechanika zmienia, ile pracy trzeba włożyć w agenta: przy samym PPO agent zostaje sprinterem; korona wymaga demonstracji **i** treningu na stanach, w których korona ma sens (tłum). To jest mierzalny „koszt strojenia” dla v0.4/v0.5.
- Propozycja miary do raportu: liczba prób i kroków potrzebnych do osiągnięcia X% wyniku najlepszej heurystyki, osobno na każdym wydaniu, plus wymagane składniki (strojenie hiperparametrów, demonstracje, curriculum stanów).

## 10. Wsparcie AI (do tabeli w raporcie)

Wszystkie analizy, review, strojenie i treningi z tego dokumentu wykonały modele Claude (Opus jako koordynator, Sonnet jako subagenty: review kodu, playtest, research Exa, krytyk, spike strojeniowy, treningi PPO, forki), 2026-12-17, w Claude Code. Decyzje projektowe podejmował autor (zapisane w projekcie §5 i w tym dokumencie). Przed oddaniem autor powinien sprawdzić kluczowe liczby (np. odpalając `analysis/forks.py` i ewaluację na niezależnych ziarnach) i opisać, co z wyników AI zweryfikował, zmienił lub odrzucił.
