#!/bin/bash
# concat clips in timeline order, upscale to 1080p, mux mix.wav -> out/spinosaurus.mp4
cd "$(dirname "$0")"
mkdir -p out
: > out/list.txt
for s in $(cat shots.txt); do
  [ -f clips/$s.mp4 ] || { echo "missing clips/$s.mp4"; exit 1; }
  echo "file '$PWD/clips/$s.mp4'" >> out/list.txt
done
ffmpeg -loglevel error -y -f concat -safe 0 -i out/list.txt -i audio/mix.wav \
  -map 0:v:0 -map 1:a:0 -vf "scale=1920:1080:flags=lanczos,fade=t=in:st=0:d=0.4" \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -r 24 -c:a aac -b:a 256k -shortest -movflags +faststart out/spinosaurus.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact out/spinosaurus.mp4
