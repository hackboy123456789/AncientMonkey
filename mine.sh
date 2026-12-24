#!/bin/bash
# mine.sh <clip> ... : draft clips on this machine only, straight into prev/
cd /home/user/turtle1; printf '%s\n' "$@" | xargs -P2 -I{} bash -c 'rm -rf frames_draft2/{}; mkdir -p frames_draft2/{}; cd blender; /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} .28 2 /home/user/turtle1/frames_draft2/{} --step 2 --draft > ../logs/h_{}.log 2>&1; grep -q "DONE {}" ../logs/h_{}.log && cp ../frames_draft2/{}/*.png ../prev/ && echo OK {} || echo FAIL {}'
