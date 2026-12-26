#!/bin/bash
# growclip.sh <out>: the growing moments from the draft pictures, cut together with their sound
cd /home/user/ham1; mkdir -p out/gr; rm -f out/gr/*.mkv out/grw_*; R="166:304 422:484 600:676 1012:1104"
printf '%s\n' $R | xargs -P4 -I{} bash -c 'IFS=: read a b <<< {}; python3 compose.py --prev prev --range $(python3 -c "print(f\"{($a+.5)/24:.5f},{($b+.5)/24:.5f},grw_$(printf %04d $a)\")") >/dev/null 2>logs/c_$a.txt || tail -3 logs/c_$a.txt'
for p in $R; do IFS=: read a b <<< $p; n=$(printf %04d $a); read s d e <<< $(python3 -c "print($a/24,($b-$a)/24,($b-$a)/24-.05)"); ffmpeg -v error -y -i out/grw_$n.mp4 -ss $s -t $d -i audio/mix.wav -map 0:v -map 1:a -t $d -vf scale=720:-2 -c:v libx264 -preset veryfast -crf 22 -af "afade=t=in:d=0.03,afade=t=out:st=$e:d=0.05" -ar 48000 -c:a pcm_s16le out/gr/$n.mkv; done
ls out/gr/*.mkv | sed "s#.*#file '/home/user/ham1/&'#" > out/gr/l.txt; ffmpeg -v error -y -f concat -safe 0 -i out/gr/l.txt -c:v copy -c:a aac -b:a 192k -movflags +faststart $1; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 $1
