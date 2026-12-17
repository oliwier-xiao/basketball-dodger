#!/bin/bash
# kopiuje skrypty i wyniki (bez modeli .zip i tensorboard) do archiwum projektu
S=/tmp/claude-1000/s/245051813575/scratchpad/ppo_new
A=/home/odata/PRZ/Uczenie_Wzmocnienie/PROJ/hoop-dodger-python/hoop-dodger/docs/superpowers/ppo-tests-2026-12-17
mkdir -p $A/round1 $A/round2
cd $S
cp *.py *.sh jobs.txt $A/ 2>/dev/null
mkdir -p $A/code/rl $A/code/repo_B_v0_5 $A/code/spikeB
cp repo/rl/env.py repo/rl/train.py repo/rl/evaluate.py $A/code/rl/
cp repo_B/v0_5/basketball_dodger/game.py repo_B/v0_5/basketball_dodger/config.py $A/code/repo_B_v0_5/
cp spikeB/swfork_B.py spikeB/forks5.py spikeB/tl.py $A/code/spikeB/
mkdir -p $A/code/spikeB/v0_5_hoopdodger $A/code/spikeB/v0_2_hoopdodger
cp spikeB/v0_5/hoopdodger/game.py spikeB/v0_5/hoopdodger/config.py $A/code/spikeB/v0_5_hoopdodger/
cp spikeB/v0_2/hoopdodger/game.py spikeB/v0_2/hoopdodger/config.py $A/code/spikeB/v0_2_hoopdodger/
rm -rf $A/round1/* ; cp -r ev logs $A/round1/ 2>/dev/null; rm -rf $A/round1/logs
copyruns() { for d in $1/*/; do n=$(basename $d); mkdir -p $2/$n; cp $d/validation.csv $d/config.json $d/curve.csv $2/$n/ 2>/dev/null; done; }
copyruns runs $A/round1/runs
for x in A B; do mkdir -p $A/round2/runs$x; copyruns runs$x $A/round2/runs$x; done
mkdir -p $A/round2/evA $A/round2/evB $A/round2/resB $A/round2/logs
cp -r evA/* $A/round2/evA/ 2>/dev/null; cp -r evB/* $A/round2/evB/ 2>/dev/null; cp -r resB/* $A/round2/resB/ 2>/dev/null; cp logs/A_* logs/B_* $A/round2/logs/ 2>/dev/null
cp REPORT*.md $A/ 2>/dev/null
echo archived
