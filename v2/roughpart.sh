#!/bin/bash
# Usage (from repo root): v2/roughpart.sh <shot>:<first>:<end> ...   (first is even; end not included)
# Redraws only those frames of drafts this machine already made with v2/rough.sh, each part in 2 halves at once, then pushes v2/rough/<shot>.mp4 again.
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; cd "$(dirname "$0")"; mkdir -p logs rough
half() { S=$1; O=$PWD/frames_rough/$S; L=logs/part_${S}_$2.log
  for i in $(seq 1 14); do find $O -size 0 -name '*.png' -delete; $B -b --factory-startup -P blender/run.py -- $S --range $2,$3 --res 0.4 --samples 4 --step 2 --chunk 30 --out $O > $L 2>&1; grep -q ^DONE $L && return; done; echo "FAILED $S $2"; tail -8 $L; }
for j in "$@"; do IFS=: read S A E <<< "$j"; O=$PWD/frames_rough/$S; n0=$(ls $O/*.png | wc -l)
  for f in $(seq $A 2 $((E-1))); do rm -f $O/$(printf %04d $f).png; done
  M=$(( (A+E)/4*2 )); half $S $A $M & half $S $M $E & wait
  n=$(find $O -name '*.png' -size +0 | wc -l); [ $n -ge $n0 ] || { echo "FAILED $S $n of $n0 frames"; continue; }
  ffmpeg -loglevel error -y -framerate 12 -pattern_type glob -i "$O/*.png" -c:v libx264 -preset slow -crf 8 -pix_fmt yuv444p rough/$S.mp4
  git add rough/$S.mp4; git commit -q -m "Render pigeon new-script draft $S, part $A-$E again

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TpUM27udPYaXkLyEqrb9Qt"
  for i in 1 2 3 4 5 6; do git pull -q --rebase origin pigeon-render && git push -q origin HEAD:pigeon-render && break; sleep $((i*3)); done
  git fetch -q origin pigeon-render; [ "$(git rev-parse HEAD:v2/rough/$S.mp4)" = "$(git rev-parse origin/pigeon-render:v2/rough/$S.mp4)" ] && echo "PUSHED $S $n frames" || echo "NOT-ON-ORIGIN $S"
done; echo ALL-FINISHED
