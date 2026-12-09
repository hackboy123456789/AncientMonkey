#!/bin/bash
# usage: ./sheet.sh shot "f1,f2,..." -> stills/<shot>_sheet.jpg (quarter res, 1 sample)
cd /home/user/spinosaurus-video
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender
rm -f stills/${1}_*.png
$B -b --factory-startup -P blender/run.py -- $1 --still "$2" --res ${3:-0.25} --samples ${4:-1} 2>&1 | grep -E "Error|Traceback|line [0-9]|DONE" | grep -v EGL
n=$(ls stills/${1}_*.png | wc -l)
ffmpeg -loglevel error -y -pattern_type glob -i "stills/${1}_*.png" -vf "tile=${5:-3}x$(( (n+${5:-3}-1)/${5:-3} )):padding=4" -frames:v 1 stills/${1}_sheet.jpg
