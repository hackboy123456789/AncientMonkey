#!/bin/bash
# pull worker clips from origin/triceratops-render and unpack them into frames/<shot>/
cd /home/user/ancientmonkey && git pull -q origin triceratops-render
cd /home/user/triceratops-video
for c in /home/user/ancientmonkey/clips/*.mp4; do
  [ -e "$c" ] || continue
  s=$(basename $c .mp4)
  [ -f frames/$s/.from_clip ] && continue
  rm -rf frames/$s; mkdir -p frames/$s
  ffmpeg -loglevel error -i $c -start_number 0 frames/$s/%04d.png && touch frames/$s/.from_clip && echo "unpacked $s $(ls frames/$s | wc -l)"
done
