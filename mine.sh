#!/bin/bash
# mine.sh <clip> ... : draft clips on this machine only, straight into prev/
cd /home/user/duck1; printf '%s\n' "$@" | xargs -P2 -I{} bash -c 'mkdir -p frames_draft/{}; cd blender; /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} .35 6 /home/user/duck1/frames_draft/{} --step 2 --draft > ../logs/h_{}.log 2>&1; grep -q "DONE {}" ../logs/h_{}.log && cp ../frames_draft/{}/*.png ../prev/ && echo OK {} || echo FAIL {}'
