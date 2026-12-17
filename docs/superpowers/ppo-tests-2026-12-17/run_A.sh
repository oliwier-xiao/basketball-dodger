#!/bin/bash
# usage: run_A.sh L SEED  (v0_5 D2, 10M kroków)
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo
case $1 in L0) X="";; L1) X="--frame-stack 4";; L2) X="--gamma 0.999";; esac
/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python -m rl.train --release v0_5 --difficulty 2 --steps 10000000 --seed $2 --threads 1 --eval-every 1000000 $X --out ../runsA --name A_$1_s$2 > ../logs/A_$1_s$2.log 2>&1
