#!/bin/bash
# usage: run_train.sh REL VAR SEED
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo
REL=$1; V=$2; SEED=$3
case $V in V0) ;; V1) G="--gamma 0.999";; V2) export HD_HEART_LOST=-2;; V3) export HD_DEATH_PENALTY=3;; esac
/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python -m rl.train --release $REL --difficulty 2 --steps 2000000 --seed $SEED --threads 1 --eval-every 500000 $G --out ../runs --name ${REL}_${V}_s${SEED} > ../logs/${REL}_${V}_s${SEED}.log 2>&1
