#!/bin/bash
# clipstill.sh <sheet name> <clip:f1,f2,f3> ... : small check pictures, 2 Blenders at once
cd /home/user/turtle1/blender; S=$1; shift; O=/home/user/turtle1/look/chk_$S; mkdir -p $O; find $O -name '*.png' -delete
printf '%s\n' "$@" | xargs -P${J:-2} -I{} bash -c "IFS=: read c f <<< {}; /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- \$c .2 6 $O --frames \$f > ../logs/c_\$c.log 2>&1; grep -h 'Error\|line [0-9]*, in\|REX' ../logs/c_\$c.log | grep -v EGL | tail -5"
python3 - $O <<'P'
from PIL import Image, ImageDraw; import glob, sys
f=sorted(glob.glob(sys.argv[1]+'/*.png')); c=9; o=Image.new('RGB',(210*c,373*((len(f)+c-1)//c)))
for k,x in enumerate(f): i=Image.open(x).convert('RGB').resize((210,373)); ImageDraw.Draw(i).text((4,4),x.split('/')[-1][:-4],fill=(255,0,0)); o.paste(i,(210*(k%c),373*(k//c)))
o.save(sys.argv[1]+'.jpg',quality=88); print(len(f))
P
