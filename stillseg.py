"""stillseg.py <folder>: still share of a half-speed test in pieces (every 2nd picture), and a picture sheet -> look/<folder>.jpg"""
import sys,os,re,json; e=os.dup(2); os.dup2(os.open(os.devnull,1),2)
import cv2,numpy as np,motioncheck as m
from PIL import Image,ImageDraw
d=sys.argv[1]; fs=sorted(int(x[2:6]) for x in os.listdir(d)); g=[]; n=bad=0; W=json.load(open('story3_tl.json'))['words']
for f in fs:
    if g and f-g[-1][-1]==2: g[-1].append(f)
    else: g.append([f])
for q in g:
    R=m.flow(cv2.imread(f'{d}/v_{f:04d}.png') for f in q); s=[(q[k+1],round(float(R[k]),1)) for k in np.where(R<5)[0]]; n+=len(R); bad+=len(s); print(q[0],q[-1],f'{len(s)}/{len(R)}',s)
print('slow',bad,'of',n)
c=16; S=Image.new('RGB',(c*120,-(-len(fs)//c)*226)); D=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    x,y=i%c*120,i//c*226; S.paste(Image.open(f'{d}/v_{f:04d}.png').convert('RGB').resize((120,213)),(x,y)); w=[a[0] for a in W if a[1]*24<=f]; D.text((x+2,y+213),f'{f} {w[-1] if w else ""}',fill='white')
S.save(f'look/{d}.jpg',quality=90)
