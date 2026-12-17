# Basketball Dodger

Małe środowisko do uczenia ze wzmocnieniem, zbudowane na motywach gry *Last Man Hooping*. Agent porusza się po arenie 640×400, rzuca do pojawiających się obręczy i ucieka przed przeciwnikami, którzy chcą mu zabrać trzy serca. Na epizod ma 120 sekund, a tłum przeciwników rośnie z czasem.

Projekt powstaje na zajęciach z uczenia ze wzmocnieniem (WEiI PRz, rok akademicki 2026/2027). Autor: Oliwier Data, nr albumu 179473.

![Basketball Dodger v0.5](v0_5/docs/screenshot.png)

## Pytanie badawcze

Ile strojenia potrzebuje agent uczący się, gdy do gry dochodzą kolejne mechaniki?

Gra ma pięć wydań i każde dopisuje do poprzedniego jedną rzecz: ładowany rzut ze swishem, obrońców kosza, koronę, planowanie trasy. Na każdym wydaniu trenuję agenta tym samym algorytmem i patrzę, ile pracy (hiperparametry, kształt nagrody, zakres obserwacji) trzeba włożyć, żeby pobił agenta bazowego. Przy okazji sprawdzam, czy agent w ogóle korzysta z nowej mechaniki, na przykład zerując odpowiadające jej cechy obserwacji.

## Wydania gry

Każdy folder jest samodzielnym wydaniem z własną symulacją, testami i README.

| wydanie | co dochodzi | cechy obserwacji | pytanie o zachowanie agenta |
|---|---|---|---|
| [v0.1](v0_1/README.md) | obręcz, rzut z bliska, goniący przeciwnicy, rosnący tłum | 19 | Czy agent podchodzi do obręczy, rzuca i ucieka? |
| [v0.2](v0_2/README.md) | ładowany rzut, trójki, swish (bonk najbliższego mooka), rim out | 20 | Czy dobiera ładunek do odległości i kiedy opłaca się swish zamiast szybkiego rzutu? |
| [v0.3](v0_3/README.md) | obrońcy kosza, przerwa po trafieniu | 30 | Czy omija blokadę i ucieka w przerwie? |
| [v0.4](v0_4/README.md) | korona z falą na tłum i krótki tryb KING | 38 | Czy wybiera między koroną a obręczą zależnie od liczby mooków? |
| [v0.5](v0_5/README.md) | podgląd następnej obręczy, seria trafień | 42 | Czy planuje trasę na dwie obręcze do przodu? |

Wszystkie wydania mają wspólną część: brak kary za czas, rosnącą presję (sufit mooków i krótszy odstęp spawnu) oraz te same trzy poziomy trudności. Wydanie N+1 to wydanie N plus jego mechanika. Obserwacja v0.4 jest prefiksem obserwacji v0.5.

Poziomy trudności (`hoop_time` i obrońcy bez zmian):

| poziom | chasers | spawn_every [s] | fast_share | grow [s] | ramp_min | ramp_t [s] |
|---|---|---|---|---|---|---|
| D1 | 4 | 8,0 | 0 | 15 | 0,6 | 90 |
| D2 | 6 | 5,5 | 0 | 15 | 0,5 | 90 |
| D3 | 7 | 4,5 | 0,10 | 8 | 0,3 | 60 |

`chasers` to sufit mooków na starcie, rośnie o 1 co `grow` s (najwyżej 25). Odstęp spawnu maleje liniowo od `spawn_every` do `ramp_min` × `spawn_every` w `ramp_t` s.

Różnicę między dwoma wydaniami pokazuje `diff -ru v0_2/basketball_dodger v0_3/basketball_dodger`. Listę zmian ma [CHANGELOG.md](CHANGELOG.md). Założenia rewizji środowiska opisuje [spec](docs/superpowers/specs/2026-12-17-decyzje-korona-swish-design.md), drogę do nich [dokument ewolucji](docs/superpowers/ewolucja-srodowiska-2026-12-17.md), a kolejne kroki [plan wdrożenia](docs/superpowers/plans/2026-12-17-rewizja-srodowiska.md).

## Uruchomienie

Symulacja (`basketball_dodger/game.py`) to czysty Python bez zależności. Pygame jest potrzebny tylko do rysowania.

```bash
cd v0_5
pip install -r requirements.txt
python play.py                                    # gra człowiek
python play.py --autopilot heuristic --difficulty 3
python evaluate.py --episodes 30                  # tabela agentów bazowych
python tests/test_game.py                         # testy
```

Interfejs jest taki jak w Gymnasium: `reset(seed)` zwraca obserwację, `step((ruch, przycisk))` zwraca `(obs, nagroda, terminated, truncated, info)`. Symulacja robi na jednym rdzeniu kilkanaście tysięcy kroków agenta na sekundę (pomiar sprzed rewizji: 98 tys. kroków w 6,7 s dla agentów bazowych).

## Struktura repozytorium

```
basketball-dodger/
├── v0_1 ... v0_5/   wydania gry: basketball_dodger/, tests/, play.py, evaluate.py
├── rl/              wrapper Gymnasium, trening, start z tłumu i z demonstracji (etapy E2 i E3)
├── analysis/        pomiary środowiska: wzorzec, forki, degeneraty, akceptacja, rysunki
├── results/         logi, CSV i wykresy; wyniki starej gry w stara_gra/
├── docs/            spec, dokument ewolucji środowiska, plan
├── Raport/          sprawozdanie w LaTeX
├── CHANGELOG.md
└── README.md
```

Opis narzędzi pomiaru jest w [analysis/README.md](analysis/README.md), opis wyników w [results/README.md](results/README.md). Rewizję środowiska sprawdza `python -m analysis.acceptance`, jej wynik to [results/rewizja_2026-12-17/akceptacja.md](results/rewizja_2026-12-17/akceptacja.md) (7 z 11 kryteriów PASS na ziarnach 7000+, forki korony na 11000+; po zmianie fallbacku korony, który wybiera najlepszego z 60 kandydatów, gdy żaden nie spełnia obu warunków odległości, i po regule obręczy w v0.5, która odsuwa podgląd od gracza; v0.1 do v0.4 bez zmian). Wynik polityki pod podgląd przed i po regule: [polityka_podglad.md](results/rewizja_2026-12-17/polityka_podglad.md).

Raport kompiluje się poleceniem `make` w katalogu `Raport/` (wymaga `latexmk` i polskich pakietów TeX Live).

## Stan prac

| etap | zakres | stan |
|---|---|---|
| E1 | temat, repozytorium, opis problemu, formalizacja MDP | w toku |
| E2 | wrapper Gymnasium, agent bazowy, plan eksperymentów | agenci bazowi i wrapper gotowi, plan eksperymentów przed nami |
| E3 | agent RL, eksperymenty, raport | przed nami |
| E4 | poprawki po uwagach prowadzącego | przed nami |

## Źródła i licencje

Gra jest autorską, uproszczoną przeróbką pomysłu z *Last Man Hooping*. Nie zawiera jego grafik ani kodu. Czcionki Barlow w `basketball_dodger/assets/fonts/` mają licencję SIL OFL 1.1, której tekst leży obok plików.

Narzędzia AI użyte w pracy nad projektem są opisane w sekcji „Wsparcie AI” raportu.
