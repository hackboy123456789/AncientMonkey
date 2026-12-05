#!/bin/bash
# usage: ./render_shots.sh shot1 shot2 ...   -> clips/<shot>.mp4 (1280x720, 24 fps, near-lossless)
# env: BLENDER (path), RES (default 0.6667), SAMPLES (default 8)
cd "$(dirname "$0")"
B=${BLENDER:-/opt/blender-dl/blender-4.2.23-linux-x64/blender}
mkdir -p clips logs
for s in "$@"; do
  if [ -f clips/$s.mp4 ]; then echo "skip $s"; continue; fi
  echo "render $s $(date +%T)"
  $B -b --factory-startup -P blender/run.py -- $s --res ${RES:-0.6667} --samples ${SAMPLES:-8} > logs/$s.log 2>&1
  n=$(python3 -c "import json;d=json.load(open('timeline.json'));s=[x for x in d['shots'] if x['id']=='$s'][0];print(round(s['end']*24)-round(s['start']*24))")
  have=$(ls frames/$s/*.png 2>/dev/null | wc -l)
  if [ "$have" -lt "$n" ]; then echo "FAILED $s ($have/$n frames)"; tail -5 logs/$s.log; continue; fi
  ffmpeg -loglevel error -y -framerate 24 -i frames/$s/%04d.png -frames:v $n -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p clips/$s.mp4 && rm -rf frames/$s
  echo "done $s $(date +%T)"
done
