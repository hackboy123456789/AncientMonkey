#!/bin/bash
# merge2.sh: brings the two half parts from helper 1 into frames_hd, so this machine skips those pictures; the exact pictures go into full/ at the end
cd /home/user/ham1; until git fetch -q origin pigeon-render && git cat-file -e origin/pigeon-render:hamhd1/tA02b.mp4 2>/dev/null && git cat-file -e origin/pigeon-render:hamhd1/tB08b.mp4 2>/dev/null; do sleep 60; done
mkdir -p half; for x in tA02b:tA02:293:40 tB08b:tB08:1308:33; do IFS=: read s d a n <<<"$x"
  git show origin/pigeon-render:hamhd1/$s.mp4 > half/$s.mp4; rm -rf half/$s; mkdir half/$s; ffmpeg -v error -i half/$s.mp4 -fps_mode passthrough -start_number $a half/$s/v_%04d.png
  c=$(ls half/$s | wc -l); echo "$s $c of $n"; [ $c = $n ] && for p in half/$s/*.png; do [ -e frames_hd/$d/$(basename $p) ] || cp $p frames_hd/$d/; done; done; echo MERGED
