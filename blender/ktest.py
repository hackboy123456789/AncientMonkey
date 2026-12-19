import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, rcore
from rcore import *
from rcast import *
from kcast import *
from tri_shots import env_day, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
rcore.reset(0.4, 8)
sc = bpy.context.scene
ter = env_day(az=40, el=30, seed=3, clear=[(0, 0, 30)])
a = Ankylo('a', place_on(ter, 0, 0), 0)
a.stand(0)
Ankylo('n', place_on(ter, -4, 7), 30, kind='nodo')
Ankylo('b', place_on(ter, 3.5, -4.5), 200, scale=0.35, baby=True)
helmet_miner('m', place_on(ter, 5, 3), 200)
cam = Cam(30)
views = {'side': ((0, -16, 2.5), (0, 0, 1.2)), 'front': ((9, -8, 3), (0.5, 0, 1.2)), 'top': ((-6, -8, 8), (0, 0, 1)), 'face': ((5.5, -2.2, 1.6), (2.6, 0, 1.1))}
for v in argv[0].split(','):
    p, l = views[v]
    cam.at(0, p, l); sc.frame_set(0)
    sc.render.filepath = f'/home/user/ankylo-video/stills/t_{v}.png'
    bpy.ops.render.render(write_still=True)
