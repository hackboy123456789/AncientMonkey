import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, rcore
from rcore import *
from rcast import *
from acast import *
from tri_shots import env_day, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
rcore.reset(0.5, 8)
sc = bpy.context.scene
ter = env_day(az=40, el=30, seed=3, clear=[(0, 0, 30)])
a = Argento('a', place_on(ter, 0, 0), 0)
a.stand(0)
a.neck_pose(10, pitch=-20, yaw=30); a.tail_pose(10, yaw=40)
elephant('e', place_on(ter, 6, -9), 180)
grandma('g', place_on(ter, 2, -9), 90)
Mapu('m', place_on(ter, -14, -12), 30)
school_bus('b', place_on(ter, -2, 14), 0)
cam = Cam(30)
views = {'side': ((0, -60, 8), (0, 0, 8)), 'front': ((40, -30, 10), (2, 0, 8)), 'face': ((20, -8, 16), (13, 0, 14)), 'low': ((14, -16, 1.5), (0, 0, 7))}
for f in [int(x) for x in argv[1].split(',')]:
    for v in argv[0].split(','):
        p, l = views[v]
        cam.at(f, p, l); sc.frame_set(f)
        sc.render.filepath = f'/home/user/argento-video/stills/t_{v}_{f}.png'
        bpy.ops.render.render(write_still=True)
