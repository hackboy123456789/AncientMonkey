#!/bin/bash
# grey.sh: grey test of the whole film (simple shapes, real camera, real voice), every 2nd frame -> grey/, then out/grey.mp4 with sound
cd /home/user/ham1/blender; rm -f ../grey/*.png; mkdir -p ../grey; export QUICK=1
python3 -c "
import os
for t,n in (('tA',4),('tB',12)): [print(f'{t}{k:02d}') for k in range(n)]" | xargs -P${P:-3} -I{} bash -c "/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} .3 1 ../grey --step 2 --draft --wb --vc > ../logs/g_{}.log 2>&1; grep -q 'DONE {}' ../logs/g_{}.log && echo OK {} || { echo FAIL {}; grep -h Error ../logs/g_{}.log | tail -2; }"
echo GREY $(ls ../grey | wc -l)
