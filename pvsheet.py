import sys,glob
from PIL import Image,ImageDraw
f=sorted(glob.glob('/home/user/fox1/pv/v_*.png'));n=7
m=Image.new('RGB',(n*324,(len(f)+n-1)//n*576));d=ImageDraw.Draw(m)
for i,p in enumerate(f): m.paste(Image.open(p).convert('RGB').resize((324,576)),(i%n*324,i//n*576)); d.text((i%n*324+6,i//n*576+6),p[-8:-4],fill='red')
m.save(sys.argv[1])
