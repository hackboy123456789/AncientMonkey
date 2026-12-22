#!/bin/bash
# Usage (from repo root): v2/draftpart.sh <shot>:<first>:<end> ...   (first even; end not included)
# Draws those frames of a 12 fps draft from scratch (2 halves at once) and pushes v2/part/<shot>_<first>.mp4. Needs nothing from earlier runs.
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; cd "$(dirname "$0")"; mkdir -p logs part
half() { S=$1; O=$PWD/frames_part/$S; L=logs/dp_${S}_$2.log
  for i in $(seq 1 14); do find $O -size 0 -name '*.png' -delete; $B -b --factory-startup -P blender/run.py -- $S --range $2,$3 --res 0.4 --samples 4 --step 2 --chunk 30 --out $O > $L 2>&1; grep -q ^DONE $L && return; done; echo "FAILED $S $2"; tail -8 $L; }
for j in "$@"; do IFS=: read S A E <<< "$j"; O=$PWD/frames_part/$S; mkdir -p $O; for f in $(seq $A 2 $((E-1))); do rm -f $O/$(printf %04d $f).png; done
  M=$(( (A+E)/4*2 )); half $S $A $M & half $S $M $E & wait
  T=$(mktemp -d); k=0; for f in $(seq $A 2 $((E-1))); do p=$O/$(printf %04d $f).png; [ -s $p ] && cp $p $T/$(printf %04d $k).png && k=$((k+1)); done
  w=$(seq $A 2 $((E-1)) | wc -l); [ $k = $w ] || { echo "FAILED $S:$A $k of $w frames"; continue; }
  V=part/${S}_$A.mp4; ffmpeg -loglevel error -y -framerate 12 -i $T/%04d.png -c:v libx264 -preset slow -crf 8 -pix_fmt yuv444p $V; rm -r $T
  git add $V; git commit -q -m "Render pigeon draft part $S $A-$E

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TpUM27udPYaXkLyEqrb9Qt"
  for i in 1 2 3 4 5 6; do git pull -q --rebase origin pigeon-render && git push -q origin HEAD:pigeon-render && break; sleep $((i*3)); done
  git fetch -q origin pigeon-render; [ "$(git rev-parse HEAD:v2/$V)" = "$(git rev-parse origin/pigeon-render:v2/$V)" ] && echo "PUSHED $V $k frames" || echo "NOT-ON-ORIGIN $V"
done; echo ALL-FINISHED
