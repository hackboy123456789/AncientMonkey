#!/bin/bash
# nightB.sh <0|1> : one of two workers. Even pictures first, then the odd ones. Finished pictures are skipped, so it can be started again.
cd /home/user/fox1/blender_t; F=$(python3 -c "
w=$1; e=list(range(0,1151,2)); o=list(range(1,1151,2)); h=lambda l:l[w::2]
print(','.join(map(str,h(e)+h(o))))")
exec /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- tB .45 4 ../sB --draft --mb --frames $F > ../logs/nightB$1.log 2>&1
