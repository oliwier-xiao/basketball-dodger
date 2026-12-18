# Porównanie agentów v0.5, ziarna 5000 do 5029

Agenci bazowi czytają stan gry, modele (BC i PPO) widzą tylko obserwację. Wszyscy grają te same ziarna.

## Zwrot / przeżycie [s] na poziomach D1, D2, D3

| agent | widzi | D1 | D2 | D3 | epizody na poziom |
|---|---|---|---|---|---|
| random | stan gry | -4,0 / 10 | -4,0 / 10 | -4,0 / 10 | 30 |
| evader | stan gry | -3,3 / 30 | -3,3 / 28 | -3,3 / 25 | 30 |
| heuristic | stan gry | 19,1 / 67 | 15,4 / 57 | 8,1 / 34 | 30 |
| plan | stan gry | 33,3 / 90 | 23,6 / 76 | 11,1 / 41 | 30 |
| crown3 | stan gry | 41,4 / 107 | 28,8 / 96 | 15,1 / 56 | 30 |
| BC heuristic | obserwacja | 8,2 / 38 | 6,2 / 31 | 1,4 / 15 | 30 |
| BC plan | obserwacja | 3,1 / 27 | 2,1 / 28 | 1,0 / 17 | 30 |
| BC crown3 | obserwacja | 1,2 / 29 | 1,3 / 34 | -2,4 / 19 | 30 |
| PPO 2 mln kroków | obserwacja | 16,3 / 35 | 13,1 / 30 | 8,9 / 23 | 150 |

## D2, średnie z epizodu

| agent | zwrot | punkty | przeżycie [s] | trafienia | swishe | korony | utracone serca |
|---|---|---|---|---|---|---|---|
| random | -4,0 | 0,0 | 9,9 | 0,0 | 0,0 | 0,0 | 3,0 |
| evader | -3,3 | 0,0 | 27,7 | 0,0 | 0,0 | 0,1 | 3,0 |
| heuristic | 15,4 | 29,6 | 56,7 | 9,7 | 5,3 | 1,1 | 3,0 |
| plan | 23,6 | 43,0 | 76,1 | 13,8 | 9,1 | 1,6 | 2,8 |
| crown3 | 28,8 | 49,2 | 95,5 | 15,5 | 10,1 | 5,0 | 2,4 |
| BC heuristic | 6,2 | 16,3 | 31,2 | 5,2 | 1,4 | 0,4 | 3,0 |
| BC plan | 2,1 | 9,4 | 28,1 | 3,0 | 1,2 | 0,1 | 3,0 |
| BC crown3 | 1,3 | 7,3 | 34,2 | 2,3 | 0,8 | 0,9 | 3,0 |
| PPO 2 mln kroków | 13,1 | 27,5 | 29,7 | 8,3 | 5,8 | 0,0 | 3,0 |
