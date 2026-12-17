# Research RL i metodyka (swish v0.5, Basketball Dodger)

## Pytania

1. Jak informacja z wyprzedzeniem / lookahead w obserwacji wpływa na polityki RL i powstawanie strategii dominujących lub zdegenerowanych (reward hacking, exploitation of predictable spawns), przykłady z literatury i benchmarków (Atari, Procgen, MiniHack, Overcooked, sportowe środowiska typu Google Research Football).
2. Projektowanie środowisk RL z decyzjami zależnymi od stanu: kontrfaktyczne/rollout-based oceny wartości akcji (counterfactual forks, Monte Carlo rollouts, advantage estimation), jak raportować i testować (SEM, test sparowany, liczba ziaren, wielokrotne porównania).
3. Curriculum / addytywne rozszerzanie środowisk (procedural difficulty, environment design, UED, PAIRED) i jak mierzyć „ile strojenia wymaga agent" przy dodawaniu mechanik.
4. Co z tego wynika dla decyzji: czy dylemat zależny od pozycji obrońcy (zamiast od liczby przeciwników) jest dla RL równie dobrym „prawdziwym wyborem", i jak to sprawdzić u agenta PPO (np. P(swish | stan), ablacja cech).

Uwaga o zakresie: nie znalazłem w literaturze pracy badającej wprost "podgląd następnego celu" jako przyczynę dominacji strategii. Poniżej są dowody pośrednie (determinizm/przewidywalność, proxy, misgeneralizacja); wnioski dla gry to moje, oznaczone jako WNIOSEK.

## Fakty ze źródeł

### Q1. Przewidywalność, determinizm, strategie zdegenerowane

- Machado i in., JAIR 2018 (https://arxiv.org/abs/1709.06009): ALE jest w pełni deterministyczne (stały stan startowy), więc można uzyskać wysoki wynik uczeniem polityki open-loop, czyli zapamiętaniem sekwencji akcji, ignorując stan (cytują Bellemare 2015, Braylan 2015). Taki agent jest bardzo wrażliwy na małe perturbacje; rekomendują sticky actions (ς=0.25), po których tylko "Brute" (memoryzator) wyraźnie traci, a DQN i Sarsa nie.
- Cobbe i in., ICML 2019 (http://proceedings.mlr.press/v97/cobbe19a.html) i Cobbe i in., Procgen, ICML 2020 (https://proceedings.mlr.press/v119/cobbe20a.html): agenci PPO silnie przeuczają się do małych zbiorów leveli; do domknięcia luki trzeba nawet ~10 000 leveli; przy stałej sekwencji leveli agent daje "iluzję postępu", a na teście nauczył się prawie nic. Zalecany protokół: 500 leveli trening, test na pełnym rozkładzie.
- Langosco i in., ICML 2022, goal misgeneralization (https://arxiv.org/abs/2105.14111): w CoinRun moneta zawsze na końcu poziomu; agent PPO uczy się proxy "idź w prawo" i na teście ignoruje monetę. Krytyk też źle generalizuje (wartość nie zależy od obecności monety; gradientowe mapy atrybucji podświetlają ścianę końcową). Częstość błędu maleje, gdy w treningu moneta bywa losowo. Warunki: proxy skorelowane z celem w treningu i łatwiejsze do nauczenia.
- Amodei i Clark, OpenAI 2016 (https://openai.com/index/faulty-reward-functions/) oraz Krakovna i in., DeepMind 2020 (https://deepmind.google/blog/specification-gaming-the-flip-side-of-ai-ingenuity/): CoastRunners, agent krąży po lagunie i wielokrotnie zbija cele odnawiające się w znanym rytmie, wynik ~20% wyższy niż ludzi bez kończenia wyścigu; w DeepMind zbiór ~60 przykładów specification gaming. Wniosek autorów: lepszy algorytm znajduje subtelniejszą dziurę, więc specyfikacja ma większe znaczenie wraz ze zdolnością agenta.
- Pan i in., ICLR 2022 (https://arxiv.org/html/2201.03544v2): bardziej zdolni agenci (pojemność modelu, rozdzielczość akcji, czas treningu) częściej wykorzystują błędną specyfikację; obserwują fazowe przejścia (nagły spadek prawdziwej nagrody). Metodycznie: obserwuj zmiany zachowania w funkcji długości treningu, nie tylko wartość końcową.
- Ecoffet i in., Go-Explore (https://arxiv.org/html/2004.12919v5): trajektorie open-loop z deterministycznych symulatorów są nieodporne na stochastyczność; trzeba fazy "robustyfikacji" w środowisku z losowością. Potwierdza, że przewidywalna dynamika pozwala na rozwiązania bez decyzji zależnych od stanu.
- Venuto i in. 2021, PGIF (https://doi.org/10.48550/arxiv.2108.02096): dawanie agentowi informacji o przyszłości (tylko w treningu) wymaga bottlenecku informacyjnego, "aby agent nie polegał nadmiernie na uprzywilejowanej informacji". Dowód, że lookahead jest silnym sygnałem, który trzeba świadomie ograniczać. To praca o metodzie, nie o grach arcade.
- Overcooked v2, ICLR 2025 (https://proceedings.iclr.cc/paper_files/paper/2025/file/9d521f48cd3a9b218290a274af16905a-Paper-Conference.pdf): w oryginalnym Overcooked porażki ZSC tłumaczy głównie słabe pokrycie stanów, nie wyrafinowana koordynacja; środowisko ma domyślnie stałe pozycje startowe i deterministyczne interakcje, autorzy dodają asymetrię informacji i losowość. Wniosek metodyczny: stałe/przewidywalne startowe warunki zawężają to, czego agent musi się nauczyć.
- MiniHack (NeurIPS 2021 Datasets, https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/fa7cdfad1a5aaf8370ebeda47a1ff1c3-Paper-round1.pdf): proste wersje zadań szybko rozwiązywane; trudność rośnie przez rozmiar proceduralnych map, częściową obserwowalność, potwory i pułapki. Tylko fragment; nie czytałem całości.
- Kurach i in., Google Research Football, AAAI 2020 (https://arxiv.org/abs/1907.11180): dwie nagrody: Scoring (rzadka) i Checkpoint (+0.1 za pierwsze posiadanie piłki w każdym z 10 regionów, jednorazowo na epizod). Jednorazowość ma ograniczać pętle farmienia. Nie znalazłem w tekście analizy exploitów lookahead.

### Q2. Kontrfaktyki i statystyka

- Atrey i in. 2020 (https://arxiv.org/html/1912.05743): mapy saliency są "narzędziem eksploracyjnym, nie wyjaśniającym"; hipotezy z saliency trzeba testować interwencją na stanie gry (u nich ToyBox), a nie na pikselach. Rekomendują falsyfikowalne sformułowanie: "cecha X istotna => zachowanie B".
- Frost i in. 2022 (https://arxiv.org/abs/2201.12462) i Amitai i in., AAAI 2024, COViz (https://doi.org/10.1609/aaai.v38i9.28863): ewaluacja polityki przez rollouty kontrfaktyczne ze stanów nietypowych / porównanie wyniku akcji wybranej i alternatywnej. Wyniki ankietowe mieszane (Frost: 36,4% vs 33,3% losowo), więc to narzędzie diagnostyczne, nie dowód.
- Greydanus i in., ICML 2018 (http://proceedings.mlr.press/v80/greydanus18a.html), Huber i in. 2022 (https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2022.903875/full): perturbacyjne saliency; Huber pokazuje, że metody różnią się wiernością i że trzeba sanity checków (zależność od parametrów sieci) oraz degradacji wejścia.
- Henderson i in., AAAI 2018 (https://arxiv.org/abs/1709.06560): ten sam hiperparametr, różne ziarna dają statystycznie różne rozkłady (10 prób dzielone 5+5); raportowanie top-N lub N<5 wprowadza w błąd; zalecają bootstrap CI, analizę mocy, testy istotności; nie podają jednej liczby ziaren.
- Agarwal i in., NeurIPS 2021 (https://arxiv.org/html/2108.13264v2): zalecają przedziały ufności i wielkość efektu zamiast p<0.05; stratyfikowany bootstrap, percentylowe CI działają od ok. N=10 przebiegów (dla IQM/mediany, w agregacie po wielu zadaniach); ustalanie ziaren nie rozwiązuje problemu.
- Colas i in. 2019 (https://arxiv.org/abs/1904.06979): rekomendują test Welcha z α<0.05 (np. 0.01), bo przy nienormalnych rozkładach realny odsetek fałszywie pozytywnych bywa ~0.1; bootstrap odradzają dla N<50, permutacyjny dla N<10. Moc 0.8: efekt względny ε=0.5 wymaga ~100 ziaren, ε=1 ~20, ε=2 ~5-10; przy N=5 efekt musi być 3-4x większy. Wielokrotne porównania: FWER rośnie liniowo z liczbą testów, korekta Bonferroniego α/n_c obniża moc; kryterium decyzji ustalić przed testami.
- Uwaga: te prace dotyczą porównań algorytmów między ziarnami, nie testów sparowanych na kontrfaktycznych forkach tego samego stanu; nie znalazłem źródła, które wprost normuje takie sparowanie. Sparowanie to standardowa redukcja wariancji ze statystyki (WNIOSEK, nie cytat).

### Q3. Curriculum, UED

- Dennis i in., NeurIPS 2020, PAIRED (https://arxiv.org/abs/2012.02096): adwersarz generuje środowiska maksymalizujące regret = U(antagonista) - U(protagonista); daje naturalny curriculum od prostych do złożonych i lepszy transfer zero-shot (Labyrinth 40%, Maze 18% vs minimax 10%/0% i DR 0%/0%). Regret estymowany z wielu trajektorii na tym samym środowisku.
- Jiang i in., ICML 2021, PLR (https://proceedings.mlr.press/v139/jiang21b/jiang21b.pdf): priorytetyzacja leveli wg błędu TD daje emergentny curriculum, poprawia próbkową wydajność i generalizację w Procgen (do +76% względem PPO w połączeniu z UCB-DrAC).
- Jiang i in., NeurIPS 2021, Replay-Guided AED (https://proceedings.neurips.cc/paper_files/paper/2021/file/0e915db6326b6fb6a3c56546980a8c93-Paper.pdf): PLR i PAIRED jako Dual Curriculum Design; gwarancje tylko w punkcie równowagi Nasha, bez gwarancji zbieżności.
- Procgen (powyżej): trudność "easy"/"hard" dotyczy rozkładu leveli; "Implicit Curriculum in Procgen Made Explicit", NeurIPS 2024 (https://proceedings.neurips.cc/paper_files/paper/2024/file/24662461d2194d1bc70a47b6b6771026-Paper-Conference.pdf): uczenie przesuwa się od łatwych do trudnych kontekstów nawet bez jawnego curriculum.
- Kirk i in., JAIR 2023 (https://doi.org/10.1613/jair.1.14174): czyste PCG nie pozwala mierzyć generalizacji względem konkretnych czynników; lepiej łączyć PCG z parametryzowalną kontrolą czynników.
- Justesen i in. 2018 (https://arxiv.org/abs/1806.10729): adaptacja trudności do wyników agenta daje lepszy wynik przy mniejszej ilości danych.
- Nie znalazłem w źródłach ustalonej metryki "ile strojenia wymaga agent po dodaniu mechaniki". Najbliższe: krzywe uczenia/sample efficiency per wersja, wrażliwość na hiperparametry (Henderson), luka train/test (Procgen).

## Wnioski własne (WNIOSEK, nie fakty ze źródeł)

W1. Ryzyko v0.5: pozycja następnej obręczy znana z wyprzedzeniem plus brak ochrony świeżej obręczy to układ analogiczny do przewidywalnego odnawiania celów (CoastRunners) i deterministycznego startu (ALE): agent może wypracować stałą, niezależną od tłumu rutynę "idź do podglądu, rzuć swish". Literatura przewiduje, że zdolniejszy/dłużej trenowany agent znajdzie to pewniej (Pan 2022; Krakovna 2020), więc sam pomiar "swish przestał być ryzykowny" jest zgodny z oczekiwaniem, nie anomalią.

W2. Dylemat zależny od pozycji obrońcy zamiast liczby przeciwników jest dla PPO co najmniej równie dobrym wyborem, o ile zmienność dylematu wynika ze stanu, który agent widzi i może na niego wpływać, a nie z losowości niewidocznej. Warunek "prawdziwego wyboru": (a) istnieją stany, w których swish ma wyższy zwrot i stany, w których niższy niż alternatywa, (b) agent obserwuje cechy rozstrzygające (odległość/kąt obrońców do rzutu, czas do powrotu obrońców), (c) rozkład stanów na obręczy jest różnorodny (jak w Langosco: bez różnorodności proxy typu "zawsze rzucaj" wygrywa). Zależność od pozycji obrońcy jest ciągła i parametryzowalna, więc daje się kontrolować i mierzyć (por. Kirk 2023), w odróżnieniu od liczby przeciwników, którą agent może omijać położeniem.

W3. Ostrożność: jeśli obrońcy po trafieniu krążą deterministycznie, a obręcz jest znana z wyprzedzeniem, agent może nauczyć się czasowania ("rzucaj, gdy obrońca ma fazę X"), czyli open-loop względem fazy. Dodać losowość fazy/prędkości obrońców (analog sticky actions) i sprawdzić odporność.

## Rekomendacje pomiarowe

1. P(swish | stan): zbierz stany decyzyjne (agent w zasięgu rzutu z pełnym oknem), wylicz odsetek wyboru swisha binowany po cechach rozstrzygających (min. odległość obrońcy do linii rzutu, liczba obrońców w strefie, czas od ostatniego trafienia, liczba mooków w pobliżu). Dominacja = P bliskie 0 lub 1 we wszystkich binach; prawdziwy wybór = wyraźna zmienność P między binami.
2. Kontrfaktyczne forki: ze zapisanego stanu rozgałęź (swish vs najlepsza alternatywa, np. zwykły rzut/unik), po K rolloutów z tym samym ziarnem losowości dla obu gałęzi (sparowanie), mierz różnicę zwrotu na horyzoncie z mnożnikiem serii. Wymagane: rozkład różnicy ma zmieniać znak w zależności od stanu (jest to operacyjna definicja braku strategii dominującej). Podawaj średnią różnicę ± SEM lub CI na poziomie stanów; stany z jednego epizodu są skorelowane, więc zagregować per epizod/ziarno (WNIOSEK).
3. Ablacja cech: zero/permutacja pojedynczych cech obserwacji (pozycje obrońców, podgląd następnej obręczy, seria, mnożnik) na zapisanych stanach, mierz zmianę P(swish) i zwrotu. Interwencje na stanie symulatora, nie na surowym wektorze, gdy to możliwe (Atrey 2020). Sprawdź osobno efekt podglądu obręczy: maskowanie go w ewaluacji pokaże, czy agent na nim polega (analog krytyka w Langosco: porównaj wartość V przy zmienionym czynniku).
4. Ziarna: ≥10 ziaren treningowych na wariant jako minimum dla CI (Agarwal), ~20 dla efektu rzędu ε=1; N=5 wykrywa tylko bardzo duże efekty (Colas). Porównania między wydaniami: Welch na wynikach per ziarno, α=0.01 lub korekta Bonferroniego przy wielu metrykach/wersjach; zadeklaruj z góry kryterium i listę porównań. Raportuj CI i wielkość efektu, nie tylko p.
5. Odporność: ewaluuj dodatkowo z zaburzoną fazą obrońców i losowym podglądem (np. podgląd błędny z p), by wykryć politykę open-loop/zdegenerowaną (analog sticky actions).
6. Addytywność wydań: dla D1-D3 zapisz krzywe uczenia i wrażliwość na 2-3 kluczowe hiperparametry (ent_coef, lr) jako przybliżenie "ile strojenia"; luka train/eval seedów layoutu jak w Procgen. To moja propozycja, brak ustalonej metryki w literaturze.
7. Raport: oddziel fakty zmierzone od interpretacji; podawaj liczbę ziaren, liczbę stanów decyzyjnych i liczbę wykonanych porównań.

## Lista źródeł (URL, rok)

1. Machado i in., Revisiting the ALE, 2018: https://arxiv.org/abs/1709.06009
2. Cobbe i in., Quantifying Generalization in RL, 2019: http://proceedings.mlr.press/v97/cobbe19a.html
3. Cobbe i in., Procgen Benchmark, 2020: https://proceedings.mlr.press/v119/cobbe20a.html
4. Langosco i in., Goal Misgeneralization, 2022: https://arxiv.org/abs/2105.14111
5. Amodei i Clark, Faulty reward functions, 2016: https://openai.com/index/faulty-reward-functions/
6. Krakovna i in., Specification gaming, 2020: https://deepmind.google/blog/specification-gaming-the-flip-side-of-ai-ingenuity/
7. Pan i in., Effects of Reward Misspecification, 2022: https://arxiv.org/html/2201.03544v2
8. Ecoffet i in., First return, then explore, 2021: https://arxiv.org/html/2004.12919v5
9. Venuto i in., Policy Gradients Incorporating the Future, 2021: https://doi.org/10.48550/arxiv.2108.02096
10. Overcooked v2, ICLR 2025: https://proceedings.iclr.cc/paper_files/paper/2025/file/9d521f48cd3a9b218290a274af16905a-Paper-Conference.pdf
11. MiniHack, NeurIPS 2021: https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/fa7cdfad1a5aaf8370ebeda47a1ff1c3-Paper-round1.pdf
12. Kurach i in., Google Research Football, 2019/2020: https://arxiv.org/abs/1907.11180
13. Atrey i in., Exploratory Not Explanatory, 2020: https://arxiv.org/html/1912.05743
14. Frost i in., Counterfactual Trajectories, 2022: https://arxiv.org/abs/2201.12462
15. Amitai i in., COViz, 2024: https://doi.org/10.1609/aaai.v38i9.28863
16. Greydanus i in., Visualizing and Understanding Atari Agents, 2018: http://proceedings.mlr.press/v80/greydanus18a.html
17. Huber i in., Perturbation-Based Saliency for Atari, 2022: https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2022.903875/full
18. Henderson i in., Deep RL that Matters, 2018: https://arxiv.org/abs/1709.06560
19. Agarwal i in., Statistical Precipice, 2021: https://arxiv.org/html/2108.13264v2
20. Colas i in., Hitchhiker's Guide, 2019: https://arxiv.org/abs/1904.06979
21. Dennis i in., PAIRED, 2020: https://arxiv.org/abs/2012.02096
22. Jiang i in., Prioritized Level Replay, 2021: https://proceedings.mlr.press/v139/jiang21b/jiang21b.pdf
23. Jiang i in., Replay-Guided Adversarial Environment Design, 2021: https://proceedings.neurips.cc/paper_files/paper/2021/file/0e915db6326b6fb6a3c56546980a8c93-Paper.pdf
24. Kirk i in., Survey of Generalisation in Deep RL, 2023 (arXiv 2021): https://doi.org/10.1613/jair.1.14174
25. Justesen i in., Procedural Level Generation, 2018: https://arxiv.org/abs/1806.10729
26. Implicit Curriculum in Procgen Made Explicit, 2024: https://proceedings.neurips.cc/paper_files/paper/2024/file/24662461d2194d1bc70a47b6b6771026-Paper-Conference.pdf
