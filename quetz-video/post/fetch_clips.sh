#!/bin/bash
# pull worker clips from origin/quetz-render; unpack into frames/<shot>/ unless a local lane already took that shot
cd /home/user/ancientmonkey && git pull -q origin quetz-render 2>/dev/null
cd /home/user/quetz-video
mkdir -p locks
for c in /home/user/ancientmonkey/clips/*.mp4; do
  [ -e "$c" ] || continue
  s=$(basename $c .mp4)
  [ -f frames/$s/.from_clip ] && continue
  if mkdir locks/$s 2>/dev/null; then
    touch locks/$s/.sync
  elif [ ! -f locks/$s/.sync ]; then
    continue   # a local lane is rendering / rendered it
  fi
  mkdir -p frames/$s
  ffmpeg -loglevel error -y -i $c -start_number 0 frames/$s/%04d.png && touch frames/$s/.from_clip && echo "$(date +%T) unpacked $s $(ls frames/$s | wc -l)" >> logs/render.log
done
