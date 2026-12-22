#!/bin/bash
# Usage (from repo root): v2/full.sh <shot>:<first>:<end> ...   (end is not included)
# Final-quality frames of part of a shot (2 Blenders at once) -> v2/full/<shot>_<first>.mp4, pushed to origin/pigeon-render. Safe to run again: finished frames are kept.
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender
if [ ! -x $B ]; then mkdir -p /opt/blender-dl; curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.23-linux-x64.tar.xz | tar xJ -C /opt/blender-dl; fi
[ -x $B ] || { echo "FAILED: Blender did not download"; exit 1; }
need=""; ldconfig -p | grep -q libEGL.so.1 || need="libegl1 libegl-mesa0 libgl1-mesa-dri libgles2"; which ffmpeg >/dev/null || need="$need ffmpeg"
[ -z "$need" ] || apt-get install -y -q $need >/dev/null 2>&1 || { apt-get update -q >/dev/null 2>&1; apt-get install -y -q $need >/dev/null 2>&1; }
cd "$(dirname "$0")"; mkdir -p logs full; export B
one() {
  IFS=: read S A E <<< "$1"; J=${S}_$(printf %04d $A); O=$PWD/frames_final9/$J; mkdir -p $O; n=$((E-A))
  for i in $(seq 1 20); do
    find $O -size 0 -name '*.png' -delete
    $B -b --factory-startup -P blender/run.py -- $S --range $A,$E --res 0.6667 --samples 8 --chunk 24 --out $O > logs/full_$J.log 2>&1
    [ $(find $O -name '*.png' -size +0 | wc -l) -eq $n ] && grep -q ^DONE logs/full_$J.log && break
    grep -q ^CHUNK logs/full_$J.log || sleep 5
  done
  [ $(find $O -name '*.png' -size +0 | wc -l) -eq $n ] || { echo "FAILED $J"; tail -15 logs/full_$J.log; return; }
  ffmpeg -loglevel error -y -framerate 24 -start_number $A -i $O/%04d.png -c:v libx264 -preset slow -crf 10 -pix_fmt yuv444p full/$J.mp4
  ( flock 9
    git add full/$J.mp4
    git commit -q -m "Render pigeon new-script final part $J

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TpUM27udPYaXkLyEqrb9Qt"
    for i in 1 2 3 4 5 6; do git pull -q --rebase origin pigeon-render && git push -q origin HEAD:pigeon-render && break; sleep $((i*3)); done
  ) 9>.gitlock
  git fetch -q origin pigeon-render; git cat-file -e origin/pigeon-render:v2/full/$J.mp4 2>/dev/null && echo "PUSHED $J $n frames" || echo "NOT-ON-ORIGIN $J"
}
export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
echo ALL-FINISHED
