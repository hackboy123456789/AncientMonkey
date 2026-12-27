#!/bin/bash
# ./checkall.sh <video.mp4>: size, length, black, freeze, loudness, stillness, all at once
cd /home/user/fox1; V=$1; T=/tmp/claude-0/s/066324154002/scratchpad/chk; mkdir -p $T; rm -f $T/[1-5]*
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 $V > $T/1_probe &
ffmpeg -hide_banner -nostats -i $V -vf "blackdetect=d=0.04:pix_th=0.08" -an -f null - 2>&1 | grep black_start > $T/2_black &
ffmpeg -hide_banner -nostats -i $V -vf "fps=12,freezedetect=n=0.0008:d=0.4" -an -f null - 2>&1 | grep freeze_ > $T/3_freeze &
ffmpeg -hide_banner -nostats -i $V -vn -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|LRA:|Peak:" > $T/4_loud &
python3 motioncheck.py $V > $T/5_still 2>&1 &
wait; for f in $T/[1-5]*; do echo "== $(basename $f)"; cat $f; done
W=$(python3 -c "import json;t=json.load(open('timeline.json'));print(max(int(l.split(',')[2]) for l in open('parts.txt').read().split()))"); N=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $V | tr -d ,)
[ "$N" = "$W" ] && echo "LENGTH ok $N" || echo "!!! LENGTH WRONG: $N pictures, should be $W"
