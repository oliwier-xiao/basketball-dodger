#!/bin/bash
# usage: run_E.sh NAME SEED STEPS INIT [extra]   (v0_5 D2, P1/M2/T20, gamma 0.999, repo_E, crowd-p 0.5)
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo_E
export HD_P=P1 HD_M=M2 HD_W=T20 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
NAME=$1; SEED=$2; STEPS=$3; INIT=$4; shift 4
/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python -m rl.train --release v0_5 --difficulty 2 --steps $STEPS --seed $SEED --threads 1 --eval-every 1000000 --gamma 0.999 --learning-rate 1e-4 --ent-coef 0.0 --crowd-p 0.5 --init-model $INIT --out ../runsE --name ${NAME}_s$SEED "$@" > ../logs/E_${NAME}_s$SEED.log 2>&1
