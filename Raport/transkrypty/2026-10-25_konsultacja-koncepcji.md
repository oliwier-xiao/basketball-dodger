# Konsultacja koncepcji projektu (skrót)

| | |
|---|---|
| Data | 2026-10-25 |
| Narzędzie/model | Claude Sonnet (poziom wysiłku: high), z wyszukiwaniem Exa MCP |
| Cel | wybór tematu projektu z uczenia ze wzmocnieniem |
| Forma zapisu | skrót: moje prompty są dosłowne, odpowiedzi Claude'a streszczone |

## 1. Pytanie o wykonalność

**Ja (dosłownie):**

> Dumam nad projektem pod ten przedmiot uczenie ze wzmocnieniem, ogolnie jedno z przykladowych jest wlasnie nauczenie sztucznej inteligencji grać w gre ze wzmocnieniem i podrzucilem ci repo last man hooping co myslisz idzie to zrealizowac w tym projekcie? Tylko troche noga jestem z samej inzynierii modelow od srodka te cehcy itd sie chce  mocno poduczyc w trackie realizacji wiec tez zeby nie bylo mocno skomplikowane nwm jakis sandbox tej gierki przygotowac z okrojonymi funkcjami zeby nauczyc go w mirae grać ale no tam bossy sa wszystko jest więc no calosc nauczyc pewnie ciezko by bylo co. Przeresearchuj exa mcp na temat takiego projektu wypisz mi na temat tego last man hooping overview plusy i minusy i tez pare propozycji projektow zaproponuj mi i tak samo po opisuj

**Claude (streszczenie):** Przeczytał wymagania przedmiotu i sprawdził w Exa kilka podobnych projektów. Uznał, że całej gry nie warto uczyć, ale na okrojonym sandboxie da się zrobić mocny projekt.

- *Last Man Hooping:* koszykarska gra typu survivors-like w TypeScripcie (Phaser 4 i React), z kartami, bossami i postępem między biegami. Symulacja jest oddzielona od grafiki i deterministyczna z ziarnem, więc technicznie nadaje się na środowisko RL.
- *Plusy:* gotowe i powtarzalne środowisko, prawdziwy problem sekwencyjny, naturalna nagroda (wynik, serie, serca).
- *Minusy:* duża złożoność (karty, bossowie), opóźniona nagroda za rzut, praca nad mostem TypeScript–Python, duży wektor obserwacji, konieczność zrozumienia MDP, γ, ε i entropii.
- *Propozycje:*
  - A: siatka „Mini-Court” z Q-learningiem (bezpieczna, najprostsza),
  - B: własny mini-LMH w Pythonie (jedna obręcz, goniący przeciwnicy, 3 serca, Gymnasium i PPO/DQN),
  - C: most do prawdziwej symulacji LMH, bez kart i bossów,
  - D: agent wybierający karty w przerwie,
  - E: walka 1 na 1 z bossem, tylko uniki.
- *Rekomendacja:* B jako rdzeń, A jako plan awaryjny, D lub C jako ewentualne rozszerzenie. Wstępny plan: E1 formalizacja MDP, E2 środowisko i agent bazowy, E3 PPO/DQN i wykresy.

## 2. Wybór wariantu B i prośba o wizualizację

**Ja (dosłownie):**

> rozpisz pod B to chyba bedzie najsensowniejszy plan ze niby wlasna gierka ale jednak cos troche innego uproszczonego tez zwizualizuj mi jakos jak bedzie ta giera przebudowana i jak bedzie wygladala

**Claude (streszczenie):** Przygotował stronę z działającym prototypem zasad gry w JavaScripcie. Można na niej oglądać agenta losowego i heurystycznego albo grać samemu klawiaturą, są trzy poziomy trudności i panel z wektorem obserwacji. Prototyp nie zawiera agenta uczącego się. Kolumna PPO czekała na etap E3. Do tego dołożył formalizację MDP (akcje `Discrete(10)`, obserwacja `Box(20)`, nagroda z kształtowaniem, koniec epizodu po utracie serc lub po 120 s),  Wyniki baseline'ów na trzech poziomach: agent losowy około −19 do −4 zwrotu, heurystyka od 91 do 34.



## Co z tego wyszło

Z tej rozmowy pochodzi temat projektu (wariant B: własna uproszczona gra zamiast mostu do oryginału) i podział na wydania, na których badam, ile strojenia wymaga agent uczący się po dodaniu kolejnych mechanik.
