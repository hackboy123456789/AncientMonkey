#!/bin/bash
# helper.sh <mode: draft|full> <clip> ... : renders clips on any machine (2 Blenders at once) and pushes parts/<mode>/<clip>.mp4 to origin/goat-render
cd "$(dirname "$(readlink -f "$0")")"; M=$1; shift; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; BR=hamster-render
if [ ! -x $B ]; then mkdir -p /opt/blender-dl; curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.23-linux-x64.tar.xz | tar xJ -C /opt/blender-dl; fi
ldconfig -p | grep -q libEGL.so.1 && which ffmpeg >/dev/null || { apt-get update -q >/dev/null 2>&1; apt-get install -y -q libegl1 libegl-mesa0 libgl1-mesa-dri libgles2 ffmpeg >/dev/null 2>&1; }
[ ${M:0:5} = draft ] && A=".35 6" X="--step 2 --draft" R=12 || { A=".6667 16"; X="--blur"; R=24; }
[ ${M:0:2} = hd ] && A="1.0 24"                                   # full size 1080x1920
mkdir -p logs parts/$M frames_$M; export M B A X R BR; exec 9>.lock
one() { c=$1; O=$PWD/frames_$M/$c; mkdir -p $O
  for t in 1 2 3 4 5 6; do (cd blender; $B -b --factory-startup -P crun.py -- $c $A $O $X > ../logs/h_$c.log 2>&1); grep -q "DONE $c" logs/h_$c.log && break; sleep 3; done
  grep -q "DONE $c" logs/h_$c.log || { echo "FAILED $c"; tail -3 logs/h_$c.log; return; }
  ffmpeg -v error -y -framerate $R -pattern_type glob -i "$O/*.png" -c:v libx264 -preset medium -crf $([ ${M:0:2} = hd ] && echo 12 || echo 9) -pix_fmt yuv444p parts/$M/$c.mp4
  [ -n "$NOPUSH" ] && { echo "LOCAL $c"; return; }                  # helpers without push rights here: file stays in parts/<mode>/
  ( flock 9; git add -f parts/$M/$c.mp4; git commit -q -m "Render hamster clip $c ($M)

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TpUM27udPYaXkLyEqrb9Qt"; for i in 1 2 3 4 5 6; do git pull -q --rebase origin $BR && git push -q origin HEAD:$BR && break; sleep $((i*3)); done )
  git fetch -q origin $BR; git cat-file -e origin/$BR:parts/$M/$c.mp4 2>/dev/null && echo "PUSHED $c" || echo "NOT-ON-ORIGIN $c"; }
export -f one; printf '%s\n' "$@" | xargs -P2 -I{} bash -c 'one {}'
echo ALL-FINISHED
