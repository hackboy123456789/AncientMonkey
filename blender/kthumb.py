"""Thumbnail: Ankylosaurus flipped belly-up, a T. rex leaning in for the soft belly.
blender -b --factory-startup -P blender/kthumb.py -- out.png [res] [samples]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, rcore
from mathutils import Vector
from rcore import *
from rcast import *
from kcast import *
from tri_shots import env_day, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
res = float(argv[1]) if len(argv) > 1 else 0.6667
samples = int(argv[2]) if len(argv) > 2 else 16
rcore.reset(res, samples)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 0, 2
ter = env_day(az=40, el=28, seed=21, clear=[(0, 0, 25)], trees=40, ferns=60, fern_r=(12, 70))
fill(-60, 25, 1.5, '#ffe2c0')
hz = ground_z(ter, 0, 0)
a = Ankylo('a', place_on(ter, 0, 0), float(os.environ.get('AH', '-20')))
a.on_back(0)
for (front, side), (piv, knee) in a.legs.items():
    key(piv, 'rotation_euler', 0, (R(14 * side), R(-25 if front else 25), 0))
a.head_rot(0, -30, 25, -10)
a.tail_pose(0, 30, 0)
for sd in (1, -1):
    e = D.objects[f'a_eye{sd}']
    sphere(f'scl{sd}', tuple(e.location), (0.09, 0.06, 0.09), pbr('sclera', '#f4f0e8', rough=0.2, spec=0.6), a.head, 16)
    e.location = (e.location.x + 0.05, e.location.y * 1.12, e.location.z - 0.02)
    e.scale = (0.45, 0.6, 0.45)
RX, RY, RH = [float(v) for v in os.environ.get('AREX', '2.5,4.2,-120').split(',')]
r = TRex('rex', place_on(ter, RX, RY), RH)
r.stand(0)
r.body_rot(0, 24, 0, 0)
r.head_rot(0, 22, 0, -8)
r.jawk(0, 42)
sc.frame_set(0)
bpy.context.view_layer.update()
CX, CY, CZ, LX, LY, LZ = [float(v) for v in os.environ.get('ACAM', '4.3,-5.6,1.7,-0.4,1.3,1.55').split(',')]
cam = Cam(float(os.environ.get('ALENS', '22')), 8, focus=None)
cam.at(0, (CX, CY, hz + CZ), (LX, LY, hz + LZ))
sc.frame_set(0)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE thumb')
