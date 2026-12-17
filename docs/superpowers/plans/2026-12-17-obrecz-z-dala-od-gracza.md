# Następna obręcz z dala od gracza (wszystkie wydania): plan

Decyzja autora (2026-12-17) po pomiarze `docs/superpowers/swish-v05-2026-12-17/pomiar-raport.md` i researchu (`research-design.md`, `research-rl.md`).

- W v0.5 agent zna następną obręcz z podglądu, ustawia się pod nią przed powrotem obrońcy i swish staje się dominujący. Polityka „ustaw się pod podgląd” bije `plan` o +33,6 ± 3,5 zwrotu na epizod D2.
- Wariant A2 usuwa tę dominację: swish przy 3+ mookach −0,18 ± 0,05, przy 0–1 mookach +0,21. Korona się trzyma. Na decyzję autora A2 wchodzi do wszystkich wydań jako wspólna reguła, ale dopiero po pomiarze.

## Reguła (część wspólna, §6.1 specu)

W chwili trafienia albo wygaśnięcia obręczy ustalana jest pozycja następnej obręczy:
- co najmniej `HOOP_PLAYER_DIST = 330` px od gracza w tej chwili;
- co najmniej `NEXT_MIN_DIST = 240` px od obręczy, która właśnie znika.

Losowanie: do `HOOP_TRIES = 80` punktów jednostajnie na arenie z marginesem `HOOP_MARGIN`. Zwracany jest pierwszy punkt spełniający oba warunki. Gdy żaden nie spełnia, wybierany jest kandydat maksymalizujący min(d_gracz / 330, d_obręcz / 240).

Obręcz pojawia się po przerwie `HOOP_GAP`, tak jak dotąd. Pierwsza obręcz w epizodzie powstaje jak dotąd: ≥ `HOOP_MIN_DIST` (220 px) od gracza.

- **v0.1–v0.4:** pozycję następnej obręczy losuje się w `_hoop_done` według reguły, a `_spawn_hoop` jej używa.
- **v0.5:** podgląd zostaje. Przy pojawieniu się obręczy podgląd losuje się jak dotąd (≥ 240 px od niej). W `_hoop_done` podgląd jest przelosowywany według reguły, jeśli leży bliżej niż 330 px od gracza (wariant A2 z pomiaru). Podgląd mówi więc prawdę, chyba że gracz stoi przy nim w chwili trafienia.

## Zadania

1. Kod i testy we wszystkich wydaniach, opisany trzeci wyjątek po stronie wzorca w `analysis/reference.py` oraz dokumentacja (README wydań, config, CHANGELOG).
2. Przeliczenie akceptacji i pomiar z politykami:
   - akceptacja na ziarnach 7000+, forki korony na 11000+;
   - polityka „ustaw się pod podgląd” kontra `plan` w v0.5;
   - porównanie przed i po we wszystkich wydaniach.
   Jeśli któreś wydanie v0.1–v0.4 wyraźnie pogorszy kryteria, zatrzymać i zapytać autora.
3. Rysunki, tabele agentów bazowych, raport:
   - §3: reguła obręczy;
   - §4: wynik badania swisha i nowe liczby;
   - §5: 5 ziaren treningu z uczciwym opisem mocy testu;
   - źródła z researchu w Literaturze.
4. Przegląd, push do PR #1.
