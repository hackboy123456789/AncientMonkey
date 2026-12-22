#!/bin/bash
# rough.sh [res] [samples] [step] [out]: all clips, 2 Blenders at once, longest first; finished frames are kept
cd /home/user/duck1/blender; R=${1:-.35}; S=${2:-6}; T=${3:-2}; O=${4:-/home/user/duck1/prev}; mkdir -p $O
python3 -c "
import re; s=open('clips.py').read(); c=eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])',s,re.S)[1]); print('\n'.join(x[0] for x in sorted(c,key=lambda x:x[2]-x[3])))" | xargs -P2 -I{} bash -c "/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} $R $S $O --step $T --draft > ../logs/r_{}.log 2>&1; grep -q 'DONE {}' ../logs/r_{}.log && echo OK {} || echo FAIL {}"
echo ALLDONE $(ls $O/*.png | wc -l)
