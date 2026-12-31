#!/bin/bash
# nightC.sh <list a-b,a-b> : draw these pictures again for the night version (new code)
cd /home/user/fox1/blender_t; F=$(python3 -c "
o=[]
for p in '$1'.split(','):
    a,b=(p.split('-')+[p])[:2]; o+=range(int(a),int(b)+1)
o+=list(range(1,1151,2))[1::2] if len('$3') else []
print(','.join(map(str,o)))")
exec /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- tB .45 4 ../sB --draft --mb --frames $F > ../logs/nightC_$2.log 2>&1
