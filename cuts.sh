#!/bin/bash
# cuts.sh <out.jpg> : 5 pictures before and 5 after each scene change, from prev/ ; one row per change
cd "$(dirname "$(readlink -f "$0")")"; python3 - "$1" <<'P'
import re,sys,os; from PIL import Image, ImageDraw
s=open('blender/clips.py').read(); c=eval(re.search(r'CL = (\[.*?\)\])',s,re.S)[1]); sc=[]
for n,sh,a,b in c:
    if not sc or sc[-1][0]!=sh: sc.append([sh,a,b])
    sc[-1][2]=b
R=[(sc[i],sc[(i+1)%len(sc)]) for i in range(len(sc))]; w,h=189,336; I=Image.new('RGB',(w*12,h*len(R))); D=ImageDraw.Draw(I)
for y,(p,q) in enumerate(R):
    e=p[2]-1; e-=e%2
    for x,(k,f) in enumerate([(p[0],e-2*j) for j in range(5,-1,-1)]+[(q[0],q[1]+2*j) for j in range(6)]):
        g=f'{os.environ.get("D","prev")}/{k}_{f:04d}.png'
        if os.path.exists(g): I.paste(Image.open(g).convert('RGB').resize((w,h)),(x*w,y*h))
        D.text((x*w+4,y*h+4),f'{k} {f}',fill=(255,0,0))
    D.line((w*6,y*h,w*6,y*h+h),fill=(255,255,0),width=4)
I.save(sys.argv[1],quality=88)
P
