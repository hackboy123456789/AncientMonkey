#!/bin/bash
# sheet.sh <out.jpg> <clip> ... : one row per clip, 12 evenly spaced frames
cd /home/user/duck1; O=$1; shift; python3 - $O "$@" <<'P'
import sys,re,os
from PIL import Image, ImageDraw
s=open('blender/clips.py').read(); c={x[0]:x for x in eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])',s,re.S)[1])}; N=12; w,h=158,281; o=Image.new('RGB',(w*N,h*len(sys.argv[2:])))
for r,n in enumerate(sys.argv[2:]):
    _,sh,a,b=c[n]; F=[f for f in range(a,b) if f%2==0]
    for k in range(N): f=F[round(k*(len(F)-1)/(N-1))]; i=Image.open(f'prev/{sh}_{f:04d}.png').convert('RGB').resize((w,h)); ImageDraw.Draw(i).text((3,3),f'{n} {f}',fill=(255,0,0)); o.paste(i,(w*k,h*r))
o.save(sys.argv[1],quality=86)
P
