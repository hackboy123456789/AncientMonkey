#!/bin/bash
# third.sh <outdir>: one more draft worker, shortest clips first; stops when it meets a clip someone else has begun
cd /home/user/turtle1/blender; O=$1
for c in $(python3 -c "
import re; s=open('clips.py').read(); c=eval(re.search(r'CL = (\[.*?\)\])',s,re.S)[1]); print(' '.join(x[0] for x in sorted(c,key=lambda x:x[3]-x[2])))"); do
  [ -e ../logs/r_$c.log ] && [ ../logs/r_$c.log -nt ../logs/rough_start ] && continue
  /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- $c .35 5 $O --step 2 --draft > ../logs/r3_$c.log 2>&1; echo third $c >> ../logs/third.log
done
