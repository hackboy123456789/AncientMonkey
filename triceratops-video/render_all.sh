#!/bin/bash
# lane worker: grabs shots from shots.txt via mkdir locks, renders frames/<shot>/
cd /home/user/triceratops-video
mkdir -p locks logs
while true; do
  got=""
  for s in $(cat shots.txt); do
    if mkdir locks/$s 2>/dev/null; then got=$s; break; fi
  done
  [ -z "$got" ] && break
  echo "$(date +%T) lane$1 start $got" >> logs/render.log
  /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P blender/run.py -- $got --res 0.5 --samples 4 > logs/r_$got.log 2>&1
  echo "$(date +%T) lane$1 end $got $(grep -c . <(ls frames/$got)) frames" >> logs/render.log
done
echo "$(date +%T) lane$1 finished" >> logs/render.log
