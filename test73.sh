cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; export QUICK=1; mkdir -p ../s73
FROM=350 $B -b --factory-startup -P crun.py -- tB .16 1 ../s73 --draft --nograss --frames $(seq -s, 368 3 398) > ../logs/s73_a.log 2>&1 &
FROM=1118 $B -b --factory-startup -P crun.py -- tB .16 1 ../s73 --draft --nograss --frames $(seq -s, 1128 1 1150) > ../logs/s73_b.log 2>&1 &
wait; cd ..; grep -h "Error" logs/s73_[ab].log | grep -v EGL | head -3; python3 - <<'P'
from PIL import Image,ImageDraw
import glob
fs=sorted(int(p[-8:-4]) for p in glob.glob('s73/v_*.png')); print(len(fs)); c=12
S=Image.new('RGB',(c*160,-(-len(fs)//c)*298));D=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    x,y=i%c*160,i//c*298;S.paste(Image.open(f's73/v_{f:04d}.png').convert('RGB').resize((160,284)),(x,y));D.text((x,y+285),str(f),fill='white')
S.save('look/s73.jpg')
P
