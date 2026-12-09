"""Thumbnail scene: Triceratops charging at camera, horns forward, T. rex roaring behind at sunset.
blender -b --factory-startup -P blender/thumb.py -- out.png [res] [samples]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import rcore
from rcore import *
from rcast import *
from rshots import env_golden, place_on

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
res = float(argv[1]) if len(argv) > 1 else 0.6667
samples = int(argv[2]) if len(argv) > 2 else 16
rcore.reset(res, samples)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 0, 2

ter = env_golden(az=200, el=6, seed=41, clear=[(0, 0, 10), (8, -4.5, 9)], red=True, sun_s=6.0)
t = Trike('trike', place_on(ter, 0, 0), 180)        # facing -X toward camera
t.stand(0)
t.head_rot(0, -10, -8)
t.body_rot(0, pitch=3)
t.jawk(0, 10)
rex = TRex('rex', place_on(ter, 8.0, -4.5), 150)
rex.stand(0)
rex.head_rot(0, -18, 10)
rex.jawk(0, 42)
rex.body_rot(0, -6, 0)
fill(0, 20, 2.2, '#ffd2a0')                          # warm front fill so the face reads
rim = sun(200, 14, 6.0, '#ff7a3a', 2.0)
sc.frame_set(0)
hd = wpos('trike_skull')
cam = Cam(18, 2.0)
cam.at(0, (hd.x - 5.2, hd.y - 1.6, max(0.35, hd.z - 1.6)), (hd.x + 4.0, hd.y + 2.2, hd.z + 0.6))
sc.frame_set(0)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE thumb', tuple(hd))
