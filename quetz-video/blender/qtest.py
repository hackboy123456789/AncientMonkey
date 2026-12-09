import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, rcore
from rcore import *
from rcast import *
from qcast import *
from tri_shots import env_day, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
mode = argv[0]
rcore.reset(0.5, 8)
sc = bpy.context.scene
ter = env_day(az=40, el=30, seed=3, clear=[(0, 0, 14)])
q = Quetz('q', place_on(ter, 0, 0), 0)
q.stand(0)
q.wing(10, spread=1); q.fly_pose(10)
q.wing(20, up=1)
q.wing(30, down=1)
q.wing(40, push=1)
q.wing(50, flop=1)
giraffe('g', place_on(ter, 0, 6), 0)
human('h', place_on(ter, 2.5, 3), 200, hat=True)
cam = Cam(35)
views = {'side': ((2, -16, 3), (0.5, 0, 2.6)), 'front': ((12, -6, 4), (0, 0, 2.8)), 'top': ((0, -9, 12), (0, 0, 2)),
         'face': ((4.2, -2.5, 4.3), (2.4, 0, 3.8)), 'below': ((3, -8, 0.5), (0, 0, 3.5))}
outs = []
for f in (0, 10, 20, 30, 40, 50):
    for v in argv[1].split(','):
        p, l = views[v]
        cam.at(f, p, l)
for f in [int(x) for x in argv[2].split(',')]:
    for v in argv[1].split(','):
        p, l = views[v]
        cam.at(f, p, l); sc.frame_set(f)
        sc.render.filepath = f'/home/user/quetz-video/stills/t_{mode}_{v}_{f}.png'
        bpy.ops.render.render(write_still=True)
