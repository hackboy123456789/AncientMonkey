#!/bin/bash
# sheet.sh <shot> "<frames>" <res> <samples> -> stills/<shot>_sheet.jpg
S=$1; F=${2:-"5%,50%,95%"}; RES=${3:-0.25}; SM=${4:-2}
rm -f stills/${S}_0*.png
/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P blender/run.py -- $S --still "$F" --res $RES --samples $SM > logs/$S.log 2>&1
grep -E "Error|Traceback" -A3 logs/$S.log | grep -v EGL | head -8
ls stills/${S}_0*.png >/dev/null 2>&1 || { echo "FAIL $S"; exit 1; }
ffmpeg -loglevel error -y $(for f in stills/${S}_0*.png; do echo -i $f; done) -filter_complex "$(n=$(ls stills/${S}_0*.png | wc -l); for i in $(seq 0 $((n-1))); do printf "[$i]"; done; echo "hstack=inputs=$n")" stills/${S}_sheet.jpg 2>/dev/null || cp $(ls stills/${S}_0*.png | head -1) stills/${S}_sheet.jpg
echo "ok $S"
