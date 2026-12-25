#!/bin/bash
# sketch.sh <outdir> [clips]: whole film without trees, tiny and fast, every second frame
export QUICK=1; O=$1; shift; mkdir -p $O; cd /home/user/turtle1/blender
if [ $# -gt 0 ]; then printf '%s\n' "$@"; else python3 -c "
import re; s=open('clips.py').read(); c=eval(re.search(r'CL = (\[.*?\)\])',s,re.S)[1]); print('\n'.join(x[0] for x in sorted(c,key=lambda x:x[2]-x[3])))"; fi | xargs -P4 -I{} bash -c "/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} .2 1 $O --step 2 --draft --wb --vc > ../logs/s_{}.log 2>&1; grep -q 'DONE {}' ../logs/s_{}.log && echo OK {} || echo FAIL {}"
echo ALLDONE $(ls $O/*.png | wc -l)
