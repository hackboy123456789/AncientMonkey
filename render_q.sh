#!/bin/bash
# Usage (from repo root): ./render_q.sh <shot> [<shot> ...]
# Renders frames/<shot>/ at 720x1280, 8 samples, encodes clips/<shot>.mp4 and pushes it to origin/pigeon-render.
set -e
B=/opt/blender-dl/blender-4.2.23-linux-x64/blender
if [ ! -x $B ]; then
  mkdir -p /opt/blender-dl && cd /opt/blender-dl
  [ -x $B ] || (curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.23-linux-x64.tar.xz | tar xJ)
  cd - >/dev/null
fi
if ! ldconfig -p | grep -q libEGL.so.1; then apt-get install -y -q libegl1 libegl-mesa0 libgl1-mesa-dri libgles2 >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1; apt-get install -y -q libegl1 libegl-mesa0 libgl1-mesa-dri libgles2 >/dev/null 2>&1); fi
which ffmpeg >/dev/null || (apt-get install -y -q ffmpeg >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1; apt-get install -y -q ffmpeg >/dev/null 2>&1))
mkdir -p logs clips
MSG_TAIL="
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TpUM27udPYaXkLyEqrb9Qt"
push_clip() {   # serialized across lanes with flock on fd 9
  (
    flock 9
    git add "clips/$1.mp4"
    git commit -q -m "Render pigeon clip $1
$MSG_TAIL"
    for i in 1 2 3 4 5; do
      if git pull -q --rebase origin pigeon-render; then git push -q origin HEAD:pigeon-render && break
      else git rebase --abort 2>/dev/null; git reset -q --hard origin/pigeon-render; git pull -q origin pigeon-render; [ -f "clips/$1.mp4" ] && { echo "SKIP-PUSH $1 (already on origin)"; break; }; fi
      sleep $((i*4)); done
  ) 9>.gitlock
}
for S in "$@"; do
  ( flock 9; git pull -q --rebase origin pigeon-render ) 9>.gitlock 2>/dev/null || true
  if [ -f clips/$S.mp4 ]; then echo "SKIP $S (already rendered)"; continue; fi
  find frames/$S -size 0 -delete 2>/dev/null || true
  for try in $(seq 1 200); do
    find frames/$S -size 0 -delete 2>/dev/null || true
    $B -b --factory-startup -P blender/run.py -- $S --res 0.6667 --samples 8 --chunk 24 > logs/$S.log 2>&1
    grep -q "DONE $S" logs/$S.log && break
    grep -q "CHUNK $S" logs/$S.log || sleep 5   # killed (OOM) or crashed: retry, finished frames are kept
  done
  grep -q "DONE $S" logs/$S.log || { echo "FAILED $S (see logs/$S.log)"; tail -20 logs/$S.log; exit 1; }
  ffmpeg -loglevel error -y -framerate 24 -i frames/$S/%04d.png -c:v libx264 -preset slow -crf 12 -pix_fmt yuv444p clips/$S.mp4
  push_clip $S
  git cat-file -e origin/pigeon-render:clips/$S.mp4 2>/dev/null && echo "PUSHED $S" || echo "NOT-ON-ORIGIN $S"
done
