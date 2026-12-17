#!/bin/bash
# usage: run_B.sh M SEED   (v0_5 D2, 10M, nagroda V0)
cd /tmp/claude-1000/s/245051813575/scratchpad/ppo_new/repo_B
export HD_M=$1
/tmp/claude-1000/s/245051813575/scratchpad/review_rl/.venv/bin/python -m rl.train --release v0_5 --difficulty 2 --steps 10000000 --seed $2 --threads 1 --eval-every 1000000 --out ../runsB --name B_$1_s$2 > ../logs/B_$1_s$2.log 2>&1
