#!/bin/bash
# fixr.sh <clip> ... : redraws only the scene-change frames of these clips in final quality into fix/<scene>_<frame>.png (finished ones are skipped)
cd "$(dirname "$(readlink -f "$0")")"; mkdir -p fix logs; export O=$PWD/fix
printf '%s\n' "$@" | xargs -P${J:-2} -I{} bash -c 'cd blender; for t in 1 2 3; do /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- {} .6667 16 $O --blur --onlyblur > ../logs/fix_{}.log 2>&1; grep -q "DONE {}" ../logs/fix_{}.log && { echo "OK {}"; exit; }; done; echo "FAILED {}"'
echo ALL-FINISHED $(ls fix | wc -l) files
