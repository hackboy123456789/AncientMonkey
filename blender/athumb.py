"""Thumbnail: furious Argentinosaurus head looming over a farmer who is sitting on its leg bone like a log.
blender -b --factory-startup -P blender/athumb.py -- out.png [res] [samples]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, rcore
from mathutils import Vector
from rcore import *
from rcast import *
from acast import *
from qcast import human
from tri_shots import env_badlands, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
res = float(argv[1]) if len(argv) > 1 else 0.6667
samples = int(argv[2]) if len(argv) > 2 else 16
rcore.reset(res, samples)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 0, 2
ter = env_badlands(seed=31, clear=[(0, 0, 30)])
fill(-60, 25, 2.0, '#ffe2c0')
hz = ground_z(ter, 0, 0)
bb = big_bone('fib', (0, 0, hz + 0.12), 0, 1.9)
fr = human('farmer', place_on(ter, 1.3, 0.5), 200, shirt='#a83a2a', pants='#34507a', skin='#c08a62', hat=True)
AX,AY,AH=[float(v) for v in os.environ.get('ADINO','-10.2,10.6,-38').split(',')]
a = Argento('a', place_on(ter, AX, AY), AH)
a.stand(0)
NP=[float(v) for v in os.environ.get('ANECK','40,10,18').split(',')]
a.neck_pose(0, *NP)
a.head_rot(0, 18, 25, 0)
a.jawk(0, 24)
# angry brows over big white eyes
for sd in (1, -1):
    sphere(f'sclera{sd}', (0.2, 0.34 * sd, 0.2), (0.11, 0.05, 0.1), pbr('sclera', '#f4f0e8', rough=0.2, spec=0.6), a.head, 16)
    e = D.objects[f'a_eye{sd}']
    e.location = (0.24, 0.38 * sd, 0.18)
    e.scale = (0.04, 0.02, 0.04)
    D.objects[f'a_lid{sd}'].hide_render = True
    sphere(f'brow{sd}', (0.22, 0.33 * sd, 0.33), (0.16, 0.06, 0.04), a.skin, a.head, 12, rot=(R(-25 * sd), R(-20), 0))
sc.frame_set(0)
bpy.context.view_layer.update()
hp = wpos(a.head)
CL=float(os.environ.get('ALENS','20'))
cam = Cam(CL, 5.6, focus=None)
CX,CY,CZ,LT=[float(v) for v in os.environ.get('ACAM','4.2,-3.6,0.35,0.72').split(',')]
cpos = Vector((CX, CY, hz + CZ))
look = Vector((0, 0, hz + 0.5)).lerp(hp, LT)
cam.at(0, tuple(cpos), tuple(look))
cam.cam.data.dof.focus_distance = (Vector((0, 0, hz + 0.6)) - cpos).length
sc.frame_set(0)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE thumb', tuple(hp))
