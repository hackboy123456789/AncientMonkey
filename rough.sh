#!/bin/bash
# rough.sh [res] [samples] [step] [out]: all clips, 2 Blenders at once, longest first; finished frames are kept
cd /home/user/ham1/blender; R=${1:-.35}; S=${2:-6}; T=${3:-2}; O=${4:-/home/user/ham1/prev}; mkdir -p $O
L=${PARTS:-$(python3 -c "[print(f'tA{k:02d}') for k in range(4)]; [print(f'tB{k:02d}') for k in range(12)]")}
printf '%s\n' $L | xargs -P2 -I{} bash -c "/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} $R $S $O --step $T --draft > ../logs/r_{}.log 2>&1; grep -q 'DONE {}' ../logs/r_{}.log && echo OK {} || echo FAIL {}"
echo ALLDONE $(ls $O/*.png | wc -l)
