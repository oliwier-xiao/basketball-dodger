#!/bin/bash
# Pelna ewaluacja rundy 5 (po zakonczeniu 4 runow w runsE/: FT_T20_s{0,1} 5M, CR_T20_s{0,1} 10M).
# (a) od t=0, ziarna 5000-5029: evE/report_a_t0.txt ; (b) od tlumu t0=70 s: evE/report_b_crowd70.txt
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new
PY=/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python
export HD_P=P1 HD_M=M2 HD_W=T20 REPO=$PWD/repo_E
mkdir -p evE
for s in 0 1; do for k in FT CR; do
  CROWD_T0=0  $PY eval_all.py v0_5 evE/a_${k}_T20_s$s.csv runsE/${k}_T20_s$s/model.zip=${k}_T20_s$s > logs/eE_a_${k}_$s.log 2>&1 &
  CROWD_T0=70 $PY eval_all.py v0_5 evE/b_${k}_T20_s$s.csv runsE/${k}_T20_s$s/model.zip=${k}_T20_s$s > logs/eE_b_${k}_$s.log 2>&1 &
done
  CROWD_T0=70 $PY eval_all.py v0_5 evE/b_bcrl_T20_s$s.csv runsD/bcrl_T20_s$s/model.zip=bcrl_T20_s$s > logs/eE_b_bcrl_$s.log 2>&1 &
done
CROWD_T0=70 $PY eval_all.py v0_5 evE/b_base.csv --base=heuristic,plan,heur_crown3 > logs/eE_b_base.log 2>&1 &
CROWD_T0=70 $PY eval_all.py v0_5 evE/b_bc.csv bc_T20/bc_model.zip=BC_T20_s0 > logs/eE_b_bc.log 2>&1 &
wait
A="T20=evD/base_T20.csv T20=evD/bc_T20.csv T20=evD/bcrl_T20_s0.csv T20=evD/bcrl_T20_s1.csv"
for k in FT CR; do for s in 0 1; do A="$A T20=evE/a_${k}_T20_s$s.csv"; done; done
$PY analyze_gen.py $A 2>/dev/null | tee evE/report_a_t0.txt
B="T20=evE/b_base.csv T20=evE/b_bc.csv T20=evE/b_bcrl_T20_s0.csv T20=evE/b_bcrl_T20_s1.csv"
for k in FT CR; do for s in 0 1; do B="$B T20=evE/b_${k}_T20_s$s.csv"; done; done
$PY analyze_gen.py $B 2>/dev/null | tee evE/report_b_crowd70.txt
