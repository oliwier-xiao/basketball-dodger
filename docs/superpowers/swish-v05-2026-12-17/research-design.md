# Research (projektowanie gier): swish, podglad, risk-reward

## Pytania (z zadania)
1. Jak gry koszykarskie arcade i sportowe (NBA 2K shot meter/green release, NBA Jam, Last Man Hooping, Hoop Land, inne) projektuja rzut "idealny"/swish: okno timingu, kara w ruchu/pod presja (shot contest), premie; jak utrzymuja ryzyko w tlumie lub pod obrona.
2. Jak informacja z wyprzedzeniem (podglad nastepnego celu, telegraphing spawnow, "next piece" w Tetrisie, preview w rytmowkach/roguelike) wplywa na napiecie decyzji i jak projektanci przywracaja ryzyko (losowosc w chwili pojawienia, opozniony podglad, kontrola strefy przez przeciwnika).
3. Risk-reward i "interesting decisions" (Sid Meier, GDC, Game Maker's Toolkit, blogi): kryteria, ze opcja nie jest dominujaca; techniki: koszt alternatywny, okno czasowe, kontestowanie, malejace przychody.
4. Konkretne, lekkie zmiany mechaniki pasujace do tej gry (min. 4), kazda z uzasadnieniem ze zrodel i ocena, czy jest "wlasna mechanika v0.5" (podglad/seria) czy zmienia starsze.

Kontekst (brief): swish w v0.5 przestal byc ryzykowny w tlumie, bo swieza obreczy bywa niepilnowana, a gracz zna jej polozenie z wyprzedzeniem; zasada autora: brak strategii dominujacej, wydania addytywne.

## 1. Zrodla (uzyte)
Koszykowka / sport:
- S1 https://www.nba2klab.com/how-to-shoot (okno "green", czynniki przesuwajace/zwezajace okno; serwis fanowski, czesc liczb to "placeholder" wg samej strony)
- S2 https://nba.2k.com/2k27/features/gameplay/ (oficjalnie: rhythm shooting, kontestowanie, wskaznik kontry)
- S3 https://newsroom-anz.2k.com/news/nbar-2k22-unveils-new-gameplay-innovations (oficjalnie: okno dynamicznie zmienia rozmiar)
- S4 https://www.sbnation.com/nba/1126349/nba-2k27-review-re-learning-the-game (recenzja: wezsze okno przy kontestowanych rzutach)
- S5 https://www.nba2klab.com/nba-2k26-mike-wang-faqs (cytaty deweloperow z Discorda/Twittera: czyste okno bez RNG)
- S6 https://arstechnica.com/gaming/2020/06/boomshakalaka-how-the-original-nba-jam-caught-fire-through-chaos/ oraz transkrypt https://cdn.arstechnica.net/wp-content/uploads/2020/06/nba_jam_script.txt (Turmell: "on fire", CPU assistance)
- S7 https://gameindustrylibrary.com/documents/classic-game-postmortem-nba-jam (postmortem GDC NBA Jam; tabela modyfikatorow od roznicy punktow)
Decyzje / balans:
- S8 https://www.gamedeveloper.com/design/gdc-2012-sid-meier-on-how-to-see-games-as-sets-of-interesting-decisions (GDC 2012, Sid Meier)
- S9 https://flylib.com/books/en/4.479.1.17/1/ (wywiad Sid Meier, "Game Design: Theory and Practice")
- S10 https://www.gamedeveloper.com/design/designing-interesting-decisions-in-games-and-when-not-to- (Caleb Compton, 3 kryteria + przyklad zdominowanej opcji)
- S11 https://gamedesignconcepts.wordpress.com/2009/08/20/level-16-game-balance/ (strategie dominujace = falszywe decyzje, koszt alternatywny)
- S12 https://www.gamedeveloper.com/design/understanding-balance-in-video-games (Keith Burgun, dominant strategy, opportunity cost)
- S13 https://gamedesignskills.com/game-design/game-balance/ (Brazie: koszt, cooldown jako metody)
- S14 https://gamebalanceconcepts.wordpress.com/2010/07/14/level-2-numeric-relationships/ (Schreiber: malejace/rosnace przychody)
- S15 https://www.youtube.com/watch?v=7L8vAGGitr8 (GMTK "How Game Designers Protect Players From Themselves": Spelunky duch, limity tur XCOM 2; transkrypt w wynikach wyszukiwania)
- S16 https://gamedev.stackexchange.com/questions/1012/designing-score-system-combos-chains-multipliers-and-bonuses (odpowiedz Bena Zeiglera: mnoznik trudniejszy z kazdym stopniem; zrodlo spolecznosciowe)
- S17 https://retroarcadehub.xyz/guides/how-arcade-games-use-score-systems/ (blog, niska wiarygodnosc; "risk premium", asymetria serii)
Informacja z wyprzedzeniem / telegraphing / tempo presji:
- S18 https://www.journalofexpertise.org/articles/volume6_issue2/JoE_6_2_Berry.pdf (Tetris, Classic Tetris World Championship: bez "Next Box" zaden ekspert nie zrobil tetrisa)
- S19 https://iccm-conference.neocities.org/2019/proceedings/papers/ICCM2019_paper_40.pdf (Sibert i in.: wiecej lookahead nie poprawilo modelu; podglad sluzy do przesuniecia czasu decyzji)
- S20 https://api.pageplace.de/preview/DT0400.9781466554214_A24456030/preview-9781466554214_A24456030.pdf (Keith Burgun, "Game Design Theory": wiele next-boxow + 7-bag usuwa niepewnosc, decyzje trywialne)
- S21 https://jeremiahgames.com/2019/03/04/perfect-information-the-killer-feature-of-slay-the-spire-and-into-the-breach/ (blog: perfect information jako cecha)
- S22 https://www.gamedeveloper.com/game-platforms/road-to-the-igf-subset-games-i-into-the-breach-i- oraz https://www.shacknews.com/article/99108/into-the-breach-preview-ftls-creators-pit-mechs-against-aliens-in-post-apocalyptic-warfare oraz https://cliqist.com/2018/03/06/into-the-breach-building-a-better-mech-with-subset-games-justin-ma/ (Justin Ma, Subset Games)
- S23 https://www.gamedeveloper.com/design/the-pac-man-dossier (Pittman) oraz https://webretrogames.com/ghosts.php i https://pickscribe.com/v/S4RHbnBkyh0 (cytaty Iwatani; GMTK)
- S24 https://www.gamedeveloper.com/design/enemy-attacks-and-telegraphing (Mike Stout)
- S25 https://www.gridsagegames.com/blog/2015/08/traps/ (Cogmind: opoznienie 360 ms jako napiecie)
- S26 https://ghassenj.itch.io/one-more-move/devlog/1582799/two-deaths-that-were-the-games-fault (devlog: spawn jako "duch" przez jedna ture, regula "nigdy ostatniego wyjscia")
- S27 https://www.jasondeheras.com/gamedesign (Hollow Knight: czas startu ataku, zasadzki vs z gory rozstawieni wrogowie)
- S28 https://www.moddb.com/news/devblog-9-the-constant (Doom 3: Phobos: zbyt dlugie ostrzezenie przed spawnem zabija zagrozenie)

Nie znaleziono: opisu mechanik "Last Man Hooping" ani "Hoop Land" (wyszukiwanie zwrocilo szum). Brak zrodel = brak ustalen o tych tytulach; nie ekstrapoluje.

## 2. Ustalenia (fakty ze zrodel)
### 2.1 Swish / okno timingu / presja
- NBA 2K: okno "green" to prog, nie prawdopodobienstwo; w srodku okna rzut wchodzi zawsze, a okno przesuwa sie i zwraza zaleznie od stanu (zmeczenie, dystans, lapanie pilki, kontest, ruch vs ustawione nogi) [S1]. Oficjalnie od 2K22 okno ma "dynamicznie zmieniajacy sie rozmiar": rosnie dla dobrych rzutow dobrych strzelcow, kurczy sie przy silnym kontestowaniu, slabszym strzelcu lub zmeczeniu; nacisk na "Shot IQ", czyli branie dobrych rzutow, nie samo timing [S3]. 2K27 jeszcze zwęzilo okno przy kontestach; recenzent pisze, ze wczesniejsza latwosc (80% z trojki po kilku meczach) psula gre [S4]. Lista czynnikow rozmiaru okna: kontest (wysokosc obroncy, skok vs rece), ustawione nogi, miejsce na boisku, sekwencja przed rzutem, zmeczenie [S4].
- 2K26: deweloperzy deklaruja "w pelni czyste okno" bez RNG na krawedziach (poprzednio krawedzie byly lerpowane 100 do 0% z losowoscia) [S5]. Kontest ma 8-stopniowa skale i wskaznik "Defensive Impact" [S2].
- NBA Jam: "on fire" po 3 trafieniach z rzedu (po 2 "heating up"): ~99% skutecznosci, gonienie przeciwnika zmienia jego strategie (nie rzucaj z dystansu, wejdz pod kosz i zgas ogien) [S6]. "CPU assistance" (rubber-banding) modyfikuje skutecznosc zaleznie od roznicy punktow, ok. 40 miejsc w kodzie, wprost dla utrzymania wyrownanych meczow z powodow monetarnych [S6][S7].
### 2.2 Informacja z wyprzedzeniem
- Tetris: bez Next Box zaden ekspert na CTWC nie zrobil tetrisa [S18]; podglad sluzy do przesuniecia czasu decyzji i amortyzacji ruchu, a nie do wyboru "idealnego" miejsca na 2 klocki naprzod [S19]. Burgun: 3-6 next-boxow, hold i 7-bag usuwaja niepewnosc i redukuja decyzje do wykonania [S20].
- Into the Breach: wszystkie ataki telegrafowane; to zamienia kazda ture w lamiglowke; twórcy dodaja dodatkowe cele (budynki), limit tur i ograniczenie przejrzystosci, by perfect information dalej stawialo trudne wybory [S21][S22]. Ma: bez "Resist" gracz ktory wie, ze przegra, nie mial powodu konczyc tury [S22].
- Opoznienie przed efektem buduje napiecie, ale zbyt dlugie ostrzezenie zabija zagrozenie: Cogmind 360 ms "moment napiecia" [S25]; Doom 3 Phobos: 1.6-3.6 s ostrzezenia przed spawnem czyni potwora bezuzytecznym [S28]. Z drugiej strony spawn bez zapowiedzi odbierany jest jako niesprawiedliwy [S26][S24]; jedno z rozwiazan: duch spawnu przez jedna ture + regula "nigdy nie zabieraj ostatniego wyjscia" [S26].
- Pac-Man: fale chase/scatter (w poziomie 1: scatter 7 s, chase 20 s itd.), Iwatani: stala presja jest zbyt stresujaca, wiec ataki przychodza falami; z kolejnymi poziomami przerwy sie skracaja [S23]. Hollow Knight: czas startu ataku (zero startu = wiedza zamiast reakcji) jako suwak napiecia [S27].
### 2.3 Interesting decisions / dominacja
- Meier: decyzje sa ciekawe, gdy zawieraja kompromis i "dzialaja w interakcji z sytuacja" (situational); nieciekawa to taka, gdzie zawsze wybierasz to samo albo losujesz [S8][S9]. W roznych sytuacjach powinny wygrywac A, B lub C [S9]. Suwaki: wplyw wyboru, ilosc informacji, okno czasowe, liczba wyborow [S8].
- Compton: decyzja musi miec konsekwencje, byc przewidywalna i nieoczywista; opcja strictly lepsza i tansza ("Big Burn") jest nieinteresujaca [S10]. Dominujaca strategia zamienia reszte w "falszywe decyzje" [S11][S12]. Typowa dominacja: koszty znacznie nizsze niz korzysci [slideshare Miquel, https://www.slideshare.net/slideshow/game-balance-3-interesting-strategies/139329794].
- Techniki: koszt/cooldown [S13], malejace przychody i konkretne krzywe kosztow [S14], koszt alternatywny [S11][S12], "strategia mocno pozadana przez gre trzeba nagradzac, nie karac" i wymuszanie ryzyka limitem czasu/duchem Spelunky [S15]. Mnoznik: trudniej dobijac kolejne stopnie, skonczony cap, zdarzenia zerujace [S16]; blog S17 (niska wiarygodnosc) opisuje "risk premium" i asymetrie (co lamie, a co tylko nie przedluza serii).

## 3. Propozycje (wlasne wnioski, nie fakty ze zrodel)
Diagnoza: w v0.5 swish (kara za odejscie od kosza + ladowanie) przegral z "znam nastepna obrecz": podglad zamienia niepewnosc w plan, a swieza obreczy jest bez obroncow (czas powrotu). Wg S8/S10/S11 to staje sie strategia dominujaca "swish przy swiezej obreczy". Wedlug S19-S22 podglad nie jest problemem sam w sobie; problemem jest brak zastepczego zrodla niepewnosci.

P1. Rozmiar okna swisha zalezny od presji (jak 2K22/2K27) [S3][S4][S1].
Okno sily = baza * f(odleglosc do najblizszego mooka, liczba w promieniu, ruch gracza); przy czystej pozycji szerokie, w tlumie wezsze (nie niemozliwe). Zamiast binarnego "ryzykowny/nie", ryzyko jest ciagle i wynika ze stanu (Meier: situational [S8]). Okno ma byc czyste, bez RNG (S5), by blad byl informacja. Ocena: zmienia SWISH (starsza mechanika), nie podglad/serie; najmniejsza ingerencja w v0.5, bo nie rusza obroncow. Ryzyko: slabszy agent PPO moze uznac swish za zbyt trudny i nigdy go nie uzywac (sprawdzic rozklad wyborow).

P2. Straz swiezej obreczy: obroncy "przyjezdzaja" do nowej obreczy zamiast respawnowac po powrocie, ze skrocona fala powrotu (chase/scatter) [S23][S28][S25].
Powrot obroncow do obreczy po pogoni odbywa sie z predkoscia/opoznieniem tak, ze okno bez straznikow jest krotkie i zalezy od tego, jak daleko gracza zlapala pogon; krotkie okno jest czytelne dzieki telegrafowi (znacznik "straznik w drodze"). Wniosek z S28/S23: ostrzezenie krotkie, ale zawsze obecne; fale skracaja sie wraz z postepem (Iwatani). Ocena: zmienia STARE zachowanie obroncow (v0.x), wiec wymaga przemyslenia addytywnosci; mozna wlaczyc jako parametr poziomu D3 (trudniejszy zawsze).

P3. Podglad "wygasa" lub jest czesciowy: pokazuj strefe/kierunek zamiast dokladnego punktu, albo pokaz dokladny punkt dopiero na N sekund przed pojawieniem, a "next+1" ukryj [S19][S20][S18].
Zrodla mowia, ze 1 klocek podgladu to tradycyjne optimum, 3-6 + hold niszczy dylemat [S20]. Podglad na 1 cel jest wiec zgodny z tradycja, ale tu jest gorzej: gracz zna lokalizacje z wyprzedzeniem I swieza obreczy jest pusta. Rozwiazanie bez usuwania podgladu: pokaz 2 kandydatow, a prawdziwy wybierany jest w momencie trafienia (losowosc w chwili pojawienia, reguly: nigdy w odleglosci mniejszej niz X od gracza, zeby zachowac uczciwosc wg S26). Ocena: modyfikuje WLASNA mechanike v0.5 (podglad), nie ruszajac starszych; najbezpieczniejsza addytywnie. Ryzyko: obserwacja agenta musi zawierac oba kandydaty (zmiana przestrzeni obserwacji).

P4. Seria jako "risk premium" z asymetria: swish daje wiekszy krok mnoznika niz zwykle trafienie, a mnoznik spada tylko po trafieniu przez mooka lub po czasie bez trafienia (nie po spudlowanym swishu) [S16][S17][S14][S6].
Z NBA Jam: seria zmienia strategie obu stron (S6). Dodatkowo: krok mnoznika rosnacy (1 -> 2 -> 3 trafienia na stopien, cap x2 juz istnieje) wg S16, a bonus za swisha skalowany liczba mooków w promieniu (gracz placi ryzykiem, dostaje wiecej; koszt-korzysc w proporcji [S11]). Ocena: WLASNA mechanika v0.5 (seria); nie dotyka starszych. Uwaga: S17 to slabe zrodlo, wniosek opieram glownie na S16 i logice S8.

P5. Swish ma koszt alternatywny w czasie: krotki cooldown lub malejaca nagroda za kolejny swish pod rzad (diminishing) [S13][S14][S11].
Jesli swish jest zawsze dostepny i opłacalny, to "falszywa decyzja" [S11]. Cooldown dopuszcza czasami "zwykly rzut", wiec decyzja zalezy od tego, czy cooldown gotowy i gdzie sa mooki. Ocena: zmienia SWISH (starsza mechanika); lekka, ale ogranicza gracza globalnie, nie zalezy od stanu; stad slabsza niz P1 wg zasady autora (decyzje zalezne od stanu).

P6 (opcjonalna). Zasada "nie zabieraj ostatniego wyjscia" jako gwarancja uczciwosci nowych elementow: swieza obreczy / straznik nigdy nie pojawia sie tak, ze gracz otoczony nie ma ruchu [S26]. To nie przywraca ryzyka, ale chroni przed niesprawiedliwym ryzykiem po P2/P3.

Sugerowana kolejnosc (wlasna ocena): P1 (zalezne od stanu, czysty swish) + P3 (przywraca niepewnosc bez ruszania obroncow) jako zestaw; P4 jako uzupelnienie serii; P2 tylko jesli P1+P3 nie wystarcza (ruszamy starsze zachowanie).

## 4. Ryzyka i luki
- Brak zrodel o Last Man Hooping i Hoop Land; ustalenia o koszykowce pochodza glownie z NBA 2K i NBA Jam, ktore sa grami innego typu (sterowanie, tempo).
- S1 (nba2klab) to serwis fanowski, czesc wartosci to "placeholder"; S17 to blog niskiej wiarygodnosci; S16 to odpowiedz spolecznosciowa. Fakty z nich traktowac ostroznie.
- S19 dotyczy modeli, nie ludzi; wniosek "podglad przesuwa czas decyzji" to interpretacja autorow.
- Wnioski P1-P6 to moje rozumowanie: wymagaja pomiaru (udzial swish w decyzjach, wynik agenta, dominacja jednej polityki) przed wlaczeniem.
- Agent RL moze znalezc nowa dominujaca strategie (np. ignorowanie swisha przy P1, albo exploit cooldownu w P5); zasada autora wymaga weryfikacji po kazdej zmianie.
- Zmiany P1/P5 zmieniaja swisha (stare), wiec trzeba sprawdzic zgodnosc z zasada addytywnych wydan (D1-D3).
