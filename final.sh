# final pictures, full size, best light. Stops itself after ~118 min; run again to go on (finished pictures are skipped)
cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; mkdir -p ../F ../logs; T=${T:-7080}
( timeout $T $B -b --factory-startup -P crun.py -- tB 1.0 16 ../F --mb --frames $(seq -s, 0 575) > ../logs/F_a.log 2>&1 ) &
( timeout $T $B -b --factory-startup -P crun.py -- tB 1.0 16 ../F --mb --frames $(seq -s, 576 1150) > ../logs/F_b.log 2>&1 ) &
wait; cd ..; python3 - <<'P'
import glob,os
from PIL import Image
bad=[]
F=sorted(glob.glob('F/v_*.png'))
for p in sorted(F,key=os.path.getmtime)[-4:]:                                             # a picture cut off by the stop is thrown away and drawn again
    try: Image.open(p).convert('RGB').load()
    except Exception: bad.append(p); os.remove(p)
n=len(glob.glob('F/v_*.png')); print('pictures',n,'of 1151','removed',bad)
P
grep -h "Error:" logs/F_[ab].log | grep -v EGL | head -3; df -h . | tail -1 | awk '{print "free",$4}'
