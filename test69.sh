cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; export QUICK=1
$B -b --factory-startup -P crun.py -- tB .16 1 ../s69 --draft --nograss --frames 0,2,12,16,20,$(seq -s, 24 2 56),$(seq -s, 296 4 340),$(seq -s, 342 3 396) > ../logs/s69_a.log 2>&1 &
FROM=786 $B -b --factory-startup -P crun.py -- tB .16 1 ../s69 --draft --nograss --frames $(seq -s, 810 2 846),1148,1150 > ../logs/s69_b.log 2>&1 &
FROM=814 TO=850 EVERY=1 TAG=n $B -b --factory-startup -P hits.py > ../logs/hN.log 2>&1
wait; cd ..; grep -h "Error" logs/s69_[ab].log logs/hN.log | grep -v EGL | head; python3 look_hits.py n; python3 - <<'P'
from PIL import Image,ImageDraw
import glob
fs=sorted(int(p[-8:-4]) for p in glob.glob('s69/v_*.png')); print(len(fs)); c=12
S=Image.new('RGB',(c*160,-(-len(fs)//c)*298));D=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    x,y=i%c*160,i//c*298;S.paste(Image.open(f's69/v_{f:04d}.png').convert('RGB').resize((160,284)),(x,y));D.text((x,y+285),str(f),fill='white')
S.save('look/s69.jpg')
P
