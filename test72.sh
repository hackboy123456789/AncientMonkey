cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; export QUICK=1; rm -rf ../s72; mkdir ../s72
$B -b --factory-startup -P crun.py -- tB .16 1 ../s72 --draft --nograss --frames 0,2,4,6,8,10,12,$(seq -s, 50 2 96) > ../logs/s72_a.log 2>&1 &
FROM=316 $B -b --factory-startup -P crun.py -- tB .16 1 ../s72 --draft --nograss --frames $(seq -s, 326 3 432),$(seq -s, 564 3 602),592,593,594,595,$(seq -s, 1132 3 1147),1148,1149,1150 > ../logs/s72_b.log 2>&1 &
wait; cd ..; grep -h "Error" logs/s72_[ab].log | grep -v EGL | head -3; python3 - <<'P'
from PIL import Image,ImageDraw
import glob
fs=sorted(int(p[-8:-4]) for p in glob.glob('s72/v_*.png')); print(len(fs)); c=12
S=Image.new('RGB',(c*160,-(-len(fs)//c)*298));D=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    x,y=i%c*160,i//c*298;S.paste(Image.open(f's72/v_{f:04d}.png').convert('RGB').resize((160,284)),(x,y));D.text((x,y+285),str(f),fill='white')
S.save('look/s72.jpg')
P
