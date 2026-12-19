import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, rcore
from rcore import *
from rcast import *
from tcast import *
from qcast import human
from tri_shots import env_day, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
rcore.reset(0.4, 8)
sc = bpy.context.scene
ter = env_day(az=40, el=30, seed=3, clear=[(0, 0, 30)])
a = Theri('a', place_on(ter, 0, 0), 0, fluff=float(argv[1]) if len(argv) > 1 else 0.35)
a.stand(0); a.arms_rest(0)
if 'up' in argv: a.arms_up(0)
human('h', place_on(ter, 3.2, -2.5), 120)
tarbosaurus('tb', place_on(ter, -6, 10), -60)
cam = Cam(30)
views = {'side': ((1, -18, 3.5), (1, 0, 2.6)), 'front': ((10, -9, 4), (1.5, 0, 2.8)), 'face': ((6.5, -3.5, 4.8), (2.4, 0, 4.2)),
         'claw': ((4.0, -3.2, 2.2), (2.2, -0.5, 1.6)), 'wide': ((8, -22, 6), (0, 3, 3))}
os.makedirs('/home/user/theri-video/stills', exist_ok=True)
for v in argv[0].split(','):
    p, l = views[v]
    cam.at(0, p, l); sc.frame_set(0)
    sc.render.filepath = f'/home/user/theri-video/stills/t_{v}.png'
    bpy.ops.render.render(write_still=True)
