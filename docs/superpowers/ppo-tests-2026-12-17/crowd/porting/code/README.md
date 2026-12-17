# Kod odniesienia do portowania (v0_1 do v0_5)

Katalogi `v0_X/` zawierają `game.py`, `config.py`, `baselines.py`, `render.py` i `__init__.py` w stanie wzorca, czyli kodu, z którego liczyliśmy porównania i na którym powstał spike. Gra z wyników rund nie jest wzorcem sama w sobie: to wzorzec z nadpisaniami stałych, wstrzykiwanymi przez `tl.configure(ver, ovr)` w skryptach `porting/` i `difficulty/`.

Nadpisania użyte w wynikach (źródło: `../../difficulty/diff_lib.py`, funkcja `ovr_for`, oraz `../../difficulty/cand.py`):

- M2 od v0.2: `{CHARGE_SLOW: 0.75, W_SWISH_MOVE: 15}`.
- T20 od v0.4: `{KING_TIME: 2, R_WAVE: 70, WAVE_PER: 20, WAVE_N0: 2, WAVE_CAP: 350}`.
- Poziomy trudności C3 (wszystkie wydania), parametry z `cand.py`:

| poziom | chasers | spawn_every | fast_share | grow | ramp_min | ramp_t |
|---|---|---|---|---|---|---|
| 1 | 4 | 8,0 | 0,0 | 15 | 0,6 | 90 |
| 2 | 6 | 5,5 | 0,0 | 15 | 0,5 | 90 |
| 3 | 7 | 4,5 | 0,10 | 8 | 0,3 | 60 |

Odwzorowanie na stałe: `grow` na `CEIL_GROW_EVERY`, `ramp_min` na `SPAWN_RAMP_MIN`, `ramp_t` na `SPAWN_RAMP_T`, a `chasers`, `spawn_every` i `fast_share` trafiają do `DIFFICULTIES[d]`.
