"""strip.py <out.jpg> <every> <clip> ... : contact sheet of draft frames in prev/"""
import re,os,sys; from PIL import Image,ImageDraw
s=open('blender/clips.py').read(); c=eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])',s,re.S)[1]); L=[]; st=int(sys.argv[2])
for n in sys.argv[3:]:
    _,sh,a,b=next(x for x in c if x[0]==n); L+=[(sh,f) for f in range(a+a%2,b,st)]
w,h=162,288; N=11; I=Image.new('RGB',(w*N,h*((len(L)+N-1)//N))); D=ImageDraw.Draw(I)
for i,(k,f) in enumerate(L):
    p=f'prev/{k}_{f:04d}.png'
    if os.path.exists(p): I.paste(Image.open(p).convert('RGB').resize((w,h)),(i%N*w,i//N*h))
    D.text((i%N*w+3,i//N*h+3),f'{k[:2]} {f}',fill=(255,0,0))
I.save(sys.argv[1],quality=88)
