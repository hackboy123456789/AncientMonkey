#!/bin/bash
# wait for lanes, repair short shots, compose final video
cd /home/user/quetz-video
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender
until [ $(grep -c finished logs/render.log) -ge 3 ] && ! pgrep -f "run.py --" >/dev/null; do sleep 60; done
echo "$(date +%T) lanes finished"
for pass in 1 2 3; do
  bad=0
  python3 -c "
import json;t=json.load(open('timeline.json'))
for s in t['shots']: print(s['id'], round(s['end']*24)-round(s['start']*24))" | while read s n; do
    find frames/$s -name '*.png' -size 0 -delete 2>/dev/null
    have=$(ls frames/$s 2>/dev/null | wc -l)
    if [ $have -lt $n ]; then
      echo "$(date +%T) repair $s $have/$n"
      $B -b --factory-startup -P blender/run.py -- $s --res 0.5 --samples 4 > logs/fix_$s.log 2>&1
    fi
  done
done
python3 -c "
import json,os;t=json.load(open('timeline.json'))
for s in t['shots']:
  n=round(s['end']*24)-round(s['start']*24); h=len(os.listdir('frames/'+s['id'])) if os.path.isdir('frames/'+s['id']) else 0
  print(s['id'],h,n,'OK' if h>=n else 'SHORT')"
echo "$(date +%T) composing"
python3 post/compose.py --out out/quetzalcoatlus.mp4 2>&1 | tail -2
ffprobe -v error -show_entries format=duration,size -of csv=p=0 out/quetzalcoatlus.mp4
echo "$(date +%T) ALLDONE"
