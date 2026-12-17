# Transkrypty rozmów z AI

Spis rozmów z narzędziami AI użytych w projekcie. Każdy transkrypt leży w tym katalogu jako osobny plik markdown. Wiersz w tabeli „Wsparcie AI” w raporcie (`../raport.tex`, rozdział 9) odsyła do tego spisu.

| Data | Narzędzie/model | Zakres | Plik |
|---|---|---|---|
| 2026-10-25 | Claude Sonnet (poziom wysiłku: high), z wyszukiwaniem Exa MCP | konsultacja koncepcji: wykonalność projektu na bazie Last Man Hooping, propozycje A–E, wybór wariantu B, prośba o prototyp gry bez modelu uczącego | [skrót](2026-10-25_konsultacja-koncepcji.md), pełny transkrypt do dołączenia |
| 2026-12-15 do 2026-12-16 | Claude Code, Claude Opus 5.5 | wrapper Gymnasium (`rl/env.py`), `rl/evaluate.py`, zgodność z `evaluate.py` wydań, commity | [transkrypt](2026-12-15_wrapper-gymnasium-i-evaluate.md) |
| 2026-12-16 do 2026-12-17 | Claude Code, Claude Sonnet 5.5 | trening PPO i strojenie, krzywe uczenia, wykresy do raportu, analiza serc, commity i push, eksport transkryptów | [transkrypt](2026-12-16_trening-ppo-krzywe-wykresy-serca.md) |
| 2026-12-16 | Claude Code, Claude Sonnet 5.5 (podagenci) | humanizer komentarzy i cztery przeglądy `/simplify` z sesji powyżej | [transkrypt](2026-12-16_podagenci.md) |

## Zasady

- Nazwa pliku: `RRRR-MM-DD_krotki-opis.md`.
- Każdy plik zaczyna się datą i nazwą modelu, potem idzie rozmowa w kolejności.
- Przed dodaniem usuwam z tekstu dane prywatne (hasła, tokeny, adresy e-mail, ścieżki z nazwą użytkownika).
- Transkrypty z grudnia zawierają prompty użytkownika bez zmian, odpowiedzi Claude'a i jednowierszowe opisy wywołań narzędzi. Wyniki narzędzi (zawartość plików, wydruki poleceń) i bloki rozumowania są pominięte, żeby plik dało się przeczytać. Surowe pliki JSONL zostają lokalnie w `~/.claude/projects/`.
- Odpowiedzi końcowe podagentów dotarły do głównej sesji innym kanałem niż zwykła wiadomość i nie ma ich w pliku podagentów. Pierwszy prompt każdego podagenta napisał Claude.
- Druga sesja (od 2026-12-16) trwa w chwili eksportu. Transkrypt kończy się na prompcie o eksporcie.
- Rozmowa z 2026-10-25 ma tu tylko skrót. Sesje z generowaniem wydań v0.1 do v0.5 i z 2026-11-10 nie mają transkryptów w repo.
