# Basketball Dodger

Małe środowisko do uczenia ze wzmocnieniem, zbudowane na motywach gry *Last Man Hooping*. Agent porusza się po arenie 640×400, rzuca do pojawiających się obręczy i ucieka przed przeciwnikami, którzy chcą mu zabrać trzy serca. Na epizod ma 120 sekund.

Projekt powstaje na zajęciach z uczenia ze wzmocnieniem (WEiI PRz, rok akademicki 2026/2027). Autor: Oliwier Data, nr albumu 179473.

![Basketball Dodger v0.5](v0_5/docs/screenshot.png)

## Pytanie badawcze

Ile strojenia potrzebuje agent uczący się, gdy do gry dochodzą kolejne mechaniki?

Gra ma pięć wydań i każde dopisuje do poprzedniego jedną rzecz: ładowany rzut, obrońców kosza, koronę, planowanie trasy. Na każdym wydaniu trenuję agenta tym samym algorytmem i patrzę, ile pracy (hiperparametry, kształt nagrody, zakres obserwacji) trzeba włożyć, żeby pobił agenta bazowego. Przy okazji sprawdzam, czy agent w ogóle korzysta z nowej mechaniki, na przykład zerując odpowiadające jej cechy obserwacji.

## Wydania gry

Każdy folder jest samodzielnym wydaniem z własną symulacją, testami i README.

| wydanie | co dochodzi | cechy obserwacji | pytanie o zachowanie agenta |
|---|---|---|---|
| [v0.1](v0_1/README.md) | obręcz, rzut z bliska, goniący przeciwnicy | 19 | Czy agent podchodzi do obręczy, rzuca i ucieka? |
| [v0.2](v0_2/README.md) | ładowany rzut, trójki | 20 | Czy dobiera ładunek do odległości i kiedy opłaca się trójka? |
| [v0.3](v0_3/README.md) | obrońcy kosza, przerwa po trafieniu | 30 | Czy omija blokadę i ucieka w przerwie? |
| [v0.4](v0_4/README.md) | korona i tryb KING | 35 | Czy wybiera między koroną a obręczą? |
| [v0.5](v0_5/README.md) | podgląd następnej obręczy, seria trafień | 39 | Czy planuje trasę na dwie obręcze do przodu? |

Różnicę między dwoma wydaniami pokazuje `diff -ru v0_2/basketball_dodger v0_3/basketball_dodger`. Listę zmian z numerami wersji ma [CHANGELOG.md](CHANGELOG.md).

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

Interfejs jest taki jak w Gymnasium: `reset(seed)` zwraca obserwację, `step((ruch, przycisk))` zwraca `(obs, nagroda, terminated, truncated, info)`. Symulacja robi na jednym rdzeniu kilkanaście tysięcy kroków agenta na sekundę (pomiar: 98 tys. kroków w 6,7 s dla agentów bazowych).

## Struktura repozytorium

```
basketball-dodger/
├── v0_1 ... v0_5/   wydania gry: basketball_dodger/, tests/, play.py, evaluate.py
├── rl/              wrapper Gymnasium, trening i konfiguracje agenta (etapy E2 i E3)
├── results/         logi, CSV i wykresy z eksperymentów
├── Raport/          sprawozdanie w LaTeX
├── CHANGELOG.md
└── README.md
```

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
