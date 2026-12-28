#!/bin/bash
# live.sh <res> <samples> <name> <cols> <take:f1,f2,..> ... : quick stills -> look/<name>.jpg   (split one take in two args to use two programs)
cd /home/user/fox1/${BD:-blender}; r=$1; n=$2; nm=$3; c=$4; shift 4; O=../look/$nm; mkdir -p $O; rm -f $O/v_*.png
printf '%s\n' "$@" | xargs -P${P:-3} -I{} bash -c 'x={}; /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P live.py -- ${x%%:*} '$r' '$n' '$O' ${x#*:} > ../logs/live_${x%%:*}_$$.log 2>&1; grep -h "Error\|line [0-9]" ../logs/live_${x%%:*}_$$.log | grep -v EGL | tail -5'
python3 - $O $c <<'P2'
from PIL import Image, ImageDraw; import sys, glob, os
O, c = sys.argv[1], int(sys.argv[2]); f = sorted(glob.glob(O + '/v_*.png')); w, h = Image.open(f[0]).size; r = -(-len(f) // c); s = Image.new('RGB', (w * c, h * r))
for i, p in enumerate(f): im = Image.open(p).convert('RGB'); ImageDraw.Draw(im).text((4, 4), p[-8:-4], fill=(255, 0, 0)); s.paste(im, (w * (i % c), h * (i // c)))
s.save(O + '.jpg', quality=88); print(len(f), s.size)
P2
