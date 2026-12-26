#!/bin/bash
# queue2.sh: when one of the first two parts is done, draw tB08 then tB09 in the free slot (never more than 2 Blenders)
cd /home/user/ham1; until grep -q "LOCAL tA0[01]\|FAILED tA0[01]" logs/hd.txt; do sleep 10; done
until [ $(pgrep -fc "blender -b --factory-startup -P crun.py") -lt 2 ] || [ $(grep -c "LOCAL\|FAILED" logs/hd.txt) -ge 2 ]; do sleep 10; done
for c in tB08 tB09; do NOPUSH=1 ./helper.sh hd $c; done
