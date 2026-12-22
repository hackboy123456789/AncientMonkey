#!/bin/bash
# go.sh <res> <samples> shots...
cd /home/user/duck1/blender; r=$1; n=$2; shift 2
printf '%s\n' "$@" | xargs -P2 -I{} bash -c "/opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P look.py -- {} $r $n > ../logs/{}.log 2>&1; grep -h 'Error\|line [0-9]' ../logs/{}.log | grep -v EGL | tail -4"
cd ../look; python3 - <<'P'
from PIL import Image; import os
f=[f's{i}.png' for i in range(1,8) if os.path.exists(f's{i}.png')]; o=Image.new('RGB',(300*len(f),533))
for k,x in enumerate(f): o.paste(Image.open(x).convert('RGB').resize((300,533)),(300*k,0))
o.save('all.jpg',quality=90); print(f)
P
