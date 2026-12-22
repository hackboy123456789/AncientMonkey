#!/bin/bash
# Usage (from repo root): v2/rough.sh <shot> <shot> ...
# Small 12 fps draft of each shot (2 Blenders at once) -> v2/rough/<shot>.mp4, pushed to origin/pigeon-render. Safe to run again: finished frames are kept.
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender
if [ ! -x $B ]; then mkdir -p /opt/blender-dl; curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.23-linux-x64.tar.xz | tar xJ -C /opt/blender-dl; fi
[ -x $B ] || { echo "FAILED: Blender did not download"; exit 1; }
need=""; ldconfig -p | grep -q libEGL.so.1 || need="libegl1 libegl-mesa0 libgl1-mesa-dri libgles2"; which ffmpeg >/dev/null || need="$need ffmpeg"
[ -z "$need" ] || apt-get install -y -q $need >/dev/null 2>&1 || { apt-get update -q >/dev/null 2>&1; apt-get install -y -q $need >/dev/null 2>&1; }
cd "$(dirname "$0")"; mkdir -p logs rough; export B
one() {
  S=$1; O=$PWD/frames_rough/$S; mkdir -p $O
  for i in $(seq 1 14); do
    find $O -size 0 -name '*.png' -delete
    $B -b --factory-startup -P blender/run.py -- $S --res 0.4 --samples 4 --step 2 --chunk 30 --out $O > logs/rough_$S.log 2>&1
    grep -q ^DONE logs/rough_$S.log && break
  done
  grep -q ^DONE logs/rough_$S.log || { echo "FAILED $S"; tail -15 logs/rough_$S.log; return; }
  ffmpeg -loglevel error -y -framerate 12 -pattern_type glob -i "$O/*.png" -c:v libx264 -preset slow -crf 8 -pix_fmt yuv444p rough/$S.mp4
  ( flock 9
    git add rough/$S.mp4
    git commit -q -m "Render pigeon new-script draft $S

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TpUM27udPYaXkLyEqrb9Qt"
    for i in 1 2 3 4 5 6; do git pull -q --rebase origin pigeon-render && git push -q origin HEAD:pigeon-render && break; sleep $((i*3)); done
  ) 9>.gitlock
  git fetch -q origin pigeon-render; git cat-file -e origin/pigeon-render:v2/rough/$S.mp4 2>/dev/null && echo "PUSHED $S $(ls $O | wc -l) frames" || echo "NOT-ON-ORIGIN $S"
}
export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
echo ALL-FINISHED
