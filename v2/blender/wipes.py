"""Foreground wipes, real 3D with alpha + motion blur: a fern bush and a mossy trunk sweep past the lens right to left.
blender -b -P wipes.py -- <fern|trunk> [res] -> wipes/<kind>/%02d.png (14 frames; the picture is fully covered in the middle)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, random, numpy as np
from mathutils import Vector, noise
A = sys.argv[sys.argv.index('--') + 1:]; kind = A[0]; res = float(A[1]) if len(A) > 1 else .6667
import rcore
from rcore import *
from look2 import vmat, raw, C3, mix, ss
import jungle2
N = 14
rcore.reset(res, 12); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin('#cfe0c4'); w.node_tree.nodes['Background'].inputs[1].default_value = .8
rcore.sun(-60, 45, 5.5, '#ffe9c4', 3)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.sensor_fit = 'VERTICAL'; cam.type = 'PERSP'; cam.lens = 30; co.location = (0, -2.2, 0); co.rotation_euler = (R(90), 0, 0)
VH = 2.2 * 24 / 30 if False else 2 * 2.2 * math.tan(cam.angle_y / 2); VW = VH * 9 / 16
if kind == 'log': VH, VW = VW, VH                                           # a fallen log: same trunk, lying down, rolls past from above
g = empty('g'); rng = random.Random(5); G, T_ = C3('#5fae48'), C3('#b9e070')
if kind == 'fern':
    m = jungle2.M(); half = .92 * VW
    for i in range(270):                                                   # many fronds fanned from a line below, dense in the middle, loose at the rims
        u = rng.gauss(0, .50); u = max(-1, min(1, u)); x = u * half; back = i < 140
        z0 = rng.uniform(-.75, .42) * VH; a = rng.uniform(-1.0, 1.0) + u * .9
        m.frond(Vector((x * .8, (.25 if back else -.05) + rng.uniform(-.08, .08), z0)), Vector((math.sin(a), rng.uniform(-.25, .05), max(.15, math.cos(a)))), rng.uniform(.75, 1.15), .32, rng, mix(G, C3('#3f8a3c'), .5 if back else rng.random() * .3), mix(T_, G, .7 if back else rng.random() * .3), pairs=20, arch=.35, lw=.30)
    o = m.obj('f', vmat('wl', rough=.6, spec=.25, trans=.1)); o.parent = g
    V_ = [(half * .74 * (1 + .10 * math.sin(k * 2.3)) * s_, .42, (k / 20 - .5) * VH * 1.5) for s_ in (-1, 1) for k in range(21)]        # dark leafy core: nothing shows through
    c = raw('core', V_, [(k, k + 1, k + 22, k + 21) for k in range(20)], [C3('#4a8a3c')] * 42, vmat('wc', rough=.9), None); c.parent = g
    ext = 1.36 * VW
else:
    Rr = .92 * VW; V_, F_, C_ = [], [], []; nz, na = (110, 330) if kind == 'log' else (150, 220); B1, B2, MO = C3('#b07a55'), C3('#6a4530'), C3('#7ea645')
    for k in range(nz + 1):
        z = (k / nz - .5) * VH * 1.6
        for j in range(na + 1):
            a = math.pi * j / na; q = Vector((a * (11 if kind == 'log' else 7), z * .55, 2.0)); r1 = noise.noise(q); r2 = noise.noise(Vector((a * 22, z * 1.3, 7)))
            gr = abs(r1 + .5 * r2); rib = ss(.0, .30, gr); r_ = Rr * (1 + .035 * rib + .010 * r2); mo = ss(.12, .34, noise.noise(Vector((a * 3.2, z * 1.4, 11))))
            V_.append((-math.cos(a) * r_, Rr * .93 - math.sin(a) * r_, z)); C_.append(mix(mix(B2, B1, rib * (.8 + .35 * r2)), MO * (.8 + .5 * abs(r2)), mo * .8))
    F_ = [(k * (na + 1) + j, k * (na + 1) + j + 1, (k + 1) * (na + 1) + j + 1, (k + 1) * (na + 1) + j) for k in range(nz) for j in range(na)]
    t = raw('t', V_, F_, C_, vmat('wb', rough=.85, spec=.15, fine=.4, fscale=60), None); t.parent = g
    m = jungle2.M()
    for i in range(16):
        a = rng.uniform(.25, 2.9); z = rng.uniform(-.55, .55) * VH; d = Vector((-math.cos(a), -math.sin(a), .5))
        m.frond(Vector((-math.cos(a) * Rr, Rr * .93 - math.sin(a) * Rr, z)), d, rng.uniform(.3, .5), .14, rng, G, T_, pairs=15, arch=.7, lw=.3)
    o = m.obj('f', vmat('wl', rough=.6, spec=.25, trans=.1)); o.parent = g
    ext = 1.0 * VW
sc.frame_start, sc.frame_end = 0, N - 1
for o in bpy.data.objects: o.hide_render = o.hide_viewport = False
X = ext + VW * .55
for f in (-1, N): key(g, 'location', f, (X * (1 - 2 * (f + .5) / N), 0, 0), 'LINEAR')
if kind == 'log':
    up = empty('up', (0, 0, 0)); g.parent = up; up.rotation_euler = (0, R(-90), 0)                         # sweep axis x -> up
key(g, 'rotation_euler', -1, (0, 0, R(9 if kind == 'trunk' else 0)), 'LINEAR'); key(g, 'rotation_euler', N, (0, R(-6 if kind == 'fern' else 0), R(-9 if kind == 'trunk' else 0)), 'LINEAR')
os.makedirs(f'{HERE}/../wipes/{kind}', exist_ok=True); sc.render.filepath = f'{HERE}/../wipes/{kind}/'; sc.render.use_overwrite = True
sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(animation=True)
