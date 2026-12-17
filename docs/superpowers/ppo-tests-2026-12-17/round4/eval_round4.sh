#!/bin/bash
# Pelna ewaluacja rundy 4 (po zakonczeniu 8 runow w runsD/). Wynik: evD/report_T20.txt, evD/report_T30.txt
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new
PY=/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python
for W in T20 T30; do for k in scratch bcrl; do for s in 0 1; do
  HD_P=P1 HD_M=M2 HD_W=$W REPO=$PWD/repo_D $PY eval_all.py v0_5 evD/${k}_${W}_s$s.csv runsD/${k}_${W}_s$s/model.zip=${k}_${W}_s$s > logs/eD_${k}_${W}_s$s.log 2>&1 &
done; done; done; wait
for W in T20 T30; do
  A="$W=evD/base_$W.csv $W=evD/bc_$W.csv"
  for k in scratch bcrl; do for s in 0 1; do A="$A $W=evD/${k}_${W}_s$s.csv"; done; done
  $PY analyze_gen.py $A 2>/dev/null | tee evD/report_$W.txt
done
