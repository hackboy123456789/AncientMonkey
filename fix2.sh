#!/bin/bash
# fix2.sh: last single frames in final quality into fix2/ (finished ones are skipped)
cd "$(dirname "$(readlink -f "$0")")"; mkdir -p fix2 logs; export O=$PWD/fix2
printf '%s\n' "d4a $(seq -s, 0 18)" "d4a $(seq -s, 19 37)" "d5c 78,79,81,82,83,84" "d3a 2,3" "d2d 147,148" | xargs -P2 -L1 bash -c 'cd blender; L=../logs/fix2_$0_${1%%,*}.log; for t in 1 2 3; do /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- $0 .6667 16 $O --frames $1 --blur > $L 2>&1; grep -q "DONE $0" $L && { echo "OK $0 $1"; exit; }; done; echo "FAILED $0 $1"'
echo ALL-FINISHED $(ls fix2 | wc -l) files
