cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; S=/tmp/claude-0/s/066324154002/scratchpad; export QUICK=1; rm -rf $S/ct; mkdir $S/ct
FROM=0 $B -b --factory-startup -P camtest.py -- $S/cA.json $S/ct/a > ../logs/ctA.log 2>&1 &
FROM=${FB:-310} $B -b --factory-startup -P camtest.py -- $S/cB.json $S/ct/b > ../logs/ctB.log 2>&1 &
wait; grep -h "Error" ../logs/ct[AB].log | grep -v EGL | head; python3 - <<'P'
import glob
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/066324154002/scratchpad/ct/'
for k in 'ab':
    F=sorted(glob.glob(S+k+'/*.png'));c=10
    if not F: continue
    I=Image.new('RGB',(c*184,-(-len(F)//c)*340));D=ImageDraw.Draw(I)
    for i,p in enumerate(F): x,y=i%c*184,i//c*340;I.paste(Image.open(p).convert('RGB').resize((180,320)),(x,y));D.text((x,y+322),p.split('/')[-1][:-4],fill='white')
    I.save(f'/home/user/fox1/look/ct_{k}.jpg');print(k,len(F))
P
