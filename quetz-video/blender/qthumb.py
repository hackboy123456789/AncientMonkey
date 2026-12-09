"""Thumbnail: shocked Quetzalcoatlus looming over a smug crowned pigeon.
blender -b --factory-startup -P blender/qthumb.py -- out.png [res] [samples]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, rcore
from mathutils import Vector
from rcore import *
from rcast import *
from qcast import *
from tri_shots import env_golden, place_on
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
res = float(argv[1]) if len(argv) > 1 else 0.6667
samples = int(argv[2]) if len(argv) > 2 else 16
rcore.reset(res, samples)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 0, 2
ter = env_golden(az=150, el=14, seed=8, clear=[(0, 0, 12)], sun_s=6.0)
fill(-40, 25, 2.4, '#ffe2c0')
q = Quetz('q', place_on(ter, 0, 0), -20)
q.stand(0)
q.neck_rot(0, 18, -10)
q.head_rot(0, 52, 0, -12)
q.jawk(0, 22)
q.wing(0, flare=0.8)
sc.frame_set(0)
bpy.context.view_layer.update()
tip = q.head.matrix_world @ Vector((2.25, 0, -0.13))
gz = ground_z(ter, tip.x + 0.4, tip.y - 0.6)
rk = rock('perch', (tip.x + 0.4, tip.y - 0.6, gz - 0.2), 0.45, 3)
bpy.context.view_layer.update()
top = bbox([rk])[1].z
root, body, neck, head = pigeon('pg', (tip.x + 0.4, tip.y - 0.6, top - 0.03), -60, 1.4)
gold = pbr('gold', '#e8b830', rough=0.25, metal=1.0)
cr = empty('crown', (-0.005, 0, 0.03), head)
cone('crown_b', 0.034, 0.038, 0.03, (0, 0, 0), gold, cr, 16)
for k in range(5):
    a = k / 5 * math.tau
    cone(f'crown_p{k}', 0.012, 0.0, 0.03, (0.034 * math.cos(a), 0.034 * math.sin(a), 0.03), gold, cr, 8)
    sphere(f'crown_j{k}', (0.036 * math.cos(a), 0.036 * math.sin(a), 0.015), (0.006, 0.006, 0.006), pbr('ruby', '#c01030', rough=0.1, spec=1.0), cr, 8)
key(head, 'rotation_euler', 0, (math.radians(-8), math.radians(-14), math.radians(-25)))
for sd in (1, -1):
    e = D.objects[f'q_eye{sd}']
    e.scale = (0.07, 0.06, 0.07)
    sphere(f'q_sclera{sd}', (-0.055, 0.115 * sd, 0.065), (0.1, 0.035, 0.095), pbr('sclera', '#f4f0e8', rough=0.2, spec=0.6), q.head, 16)
    e.location = (-0.03, 0.15 * sd, 0.07)
    e.scale = (0.045, 0.02, 0.045)
    D.objects[f'q_lid{sd}'].hide_render = True
sc.frame_set(0)
bpy.context.view_layer.update()
pg = wpos(head)
hp = wpos(q.head)
cam = Cam(22, 4.0, focus=None)
cpos = pg + Vector((-0.75, -1.75, 0.05))
cam.at(0, tuple(cpos), tuple(pg.lerp(hp, 0.4) + Vector((-0.3, 0, 0))))
cam.cam.data.dof.focus_distance = (pg - cpos).length * 1.4
sc.frame_set(0)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE thumb', tuple(pg), tuple(hp))
