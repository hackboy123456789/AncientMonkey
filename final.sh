#!/bin/bash
# final.sh <out.mp4>: waits for the last parts, collects every final picture, builds the video, runs all checks
cd /home/user/ham1; O=$1; until [ -s parts/hd/tA02.mp4 ] && [ -s parts/hd/tB08.mp4 ] && ! pgrep -f "crun.py -- t[AB]0[28] " >/dev/null; do sleep 10; done
until git fetch -q origin pigeon-render && git cat-file -e origin/pigeon-render:hamhd2/tB09.mp4 2>/dev/null; do sleep 45; done
./collectfull.sh; cp half/tA02b/*.png half/tB08b/*.png full/          # first-hand pictures of the half parts
python3 - <<'P'
import os,json; from PIL import Image; from multiprocessing import Pool
N=round(24*json.load(open('timeline.json'))['duration'])
def ok(g):
    try: im=Image.open(f'full/v_{g:04d}.png').convert('RGB'); return None if im.size==(1080,1920) else g
    except Exception: return g
with Pool(4) as p: print('PICTURES',N,'BAD',[g for g in p.map(ok,range(N),16) if g is not None])
P
./mkprev.sh $O --frames full --step 1 && ./checkall.sh $O; python3 seam.py; echo FINALDONE
