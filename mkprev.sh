#!/bin/bash
# ./mkprev.sh <out.mp4> [extra pcompose args]: compose the whole video in 4 parts at once, join, add the one whole mix
cd /home/user/turtle1; O=$1; shift; X="$*"; read N D <<< $(python3 -c "import json;d=json.load(open('timeline.json'))['duration'];print(round(d*24),d)"); Q=$(( (N+3)/4 )); rm -f out/seg_*.mp4
for a in 0 $Q $((2*Q)) $((3*Q)); do b=$((a+Q)); [ $b -gt $N ] && b=$N; printf '%s:%s\n' $a $b; done | X="$X" xargs -P 4 -I{} bash -c 'IFS=: read a b <<< {}; python3 compose.py $X --range $(python3 -c "print(f\"{($a+.5)/24:.5f},{($b+.5)/24:.5f},seg_$(printf %04d $a)\")")'
ls out/seg_*.mp4 | sed "s#.*/#file '#;s#\$#'#" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af alimiter=limit=0.66:attack=2:release=40:level=false:latency=true -c:a aac -b:a 256k -t $D -movflags +faststart $O; ls -la $O; ffprobe -v error -select_streams v -show_entries stream=nb_frames,duration -of csv=p=0 $O
