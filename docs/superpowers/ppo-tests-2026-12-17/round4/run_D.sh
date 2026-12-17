#!/bin/bash
# usage: run_C.sh NAME P M SEED [extra train.py args...]    (v0_5 D2, 10M, gamma 0.999, repo_D)
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo_D
W=$5; NAME=$1; export HD_P=$2; export HD_M=$3; export HD_W=$W; SEED=$4; shift 5
/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python -m rl.train --release v0_5 --difficulty 2 --steps 10000000 --seed $SEED --threads 1 --eval-every 1000000 --gamma 0.999 --out ../runsD --name ${NAME}_s$SEED "$@" > ../logs/C_${NAME}_s$SEED.log 2>&1
