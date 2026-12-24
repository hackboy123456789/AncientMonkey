#!/bin/bash
# go.sh <res> <samples> shots... : test pictures side by side in look/all.jpg
cd /home/user/turtle1/blender; r=$1; n=$2; shift 2; L="$*"; for x in $L; do rm -f ../look/$x.png; done
printf '%s\n' $L | xargs -P3 -I{} bash -c "/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P look.py -- {} $r $n > ../logs/{}.log 2>&1; grep -h 'Error\|line [0-9]' ../logs/{}.log | grep -v EGL | tail -5"
cd ../look; python3 - $L <<'P'
from PIL import Image; import os, sys
f=[f'{i}.png' for i in sys.argv[1:] if os.path.exists(f'{i}.png')]; w,h=Image.open(f[0]).size; o=Image.new('RGB',(w*len(f),h))
for k,x in enumerate(f): o.paste(Image.open(x).convert('RGB'),(w*k,0))
o.save('all.jpg',quality=90); print(f)
P
