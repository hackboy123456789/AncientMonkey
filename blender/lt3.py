"""Look test: blender -b -P lt3.py -- <old|new> <pigeon|raptor|face|front|proto|rex|pface> [res]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, rcore
from rcore import *
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; gen, res = A[0], float(A[2]) if len(A) > 2 else .5
import pshots, look2, look3
rcore.reset(res, 12); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1350 * res)
sys.argv = ['x', '--', 'b9_claw']; ter = pshots.world(); from tri_shots import place_on
for st in A[1].split(','):
    for o in list(bpy.data.objects):
        if o.name.startswith(('zz', 'cam')): bpy.data.objects.remove(o, do_unlink=True)
    b0 = set(bpy.data.objects)
    if st in ('proto', 'rex'):
        P = (look3.Proto3 if gen == 'new' else pshots.PlushProto)('zzp', place_on(ter, 0, 0), -35, 1.9) if st == 'proto' else (look3.Rex3 if gen == 'new' else look2.Rex2)('zzr', place_on(ter, 0, 0), -35, .55)
        c, d, yaw, h, lens = Vector(place_on(ter, 0, 0)) + Vector((.15, 0, .62)), 2.6, 0, .25, 32
        if st == 'rex': c.z += .5; d = 4
        tgt = c; pos = c + Vector((d * math.cos(R(-35 + 42)), d * math.sin(R(-35 - 38)), h))
        pos = c + Vector((math.cos(R(-70)), math.sin(R(-70)), 0)) * d + Vector((0, 0, h))
    else:
        p = (look3.Pigeon3 if gen == 'new' else look2.Pigeon2)('zz', place_on(ter, 0, 0), -35); s = 3.4; p.size.scale = (s,) * 3
        if st in ('raptor', 'face', 'front'):
            p.snout.scale = (1, 1, 1); p.beak.scale = (.001,) * 3; p.tail.scale = (1, 1, 1); p.fan.scale = (.001,) * 3
            for a in p.arms: a.scale = (1, 1, 1); a.rotation_euler = (0, R(-12), 0)
            for w in p.wings: w.scale = (.001,) * 3
            for k in p.sickles: k.scale = (1, 1, 1)
            p.jaw.rotation_euler = (0, .32, 0); p.body.rotation_euler = (0, R(4), 0)
        for l in p.lids: l.rotation_euler = (0, R(-30), 0)
        bpy.context.view_layer.update(); H, B = p.head.matrix_world.translation.copy(), p.body.matrix_world.translation.copy()
        az, d, tgt = {'pigeon': (-80, 1.05, (H + B) / 2), 'raptor': (-92, 1.25, (H + B) / 2), 'face': (-72, .46, H), 'pface': (-72, .40, H), 'front': (-45, 1.0, (H + B) / 2)}[st]
        tgt = tgt - Vector((0, 0, .06 * s if d > .9 else 0)) ; pos = tgt + Vector((math.cos(R(az)), math.sin(R(az)), .10)) * d * s
        if st == 'raptor': tgt = tgt + Vector((-.05, 0, 0)) * s
    for o in bpy.data.objects:
        if o.parent is None and o not in (sc.camera,) and o.name[:4] in ('tree', 'palm', 'cyc_', 'fern', 'shru', 'rock') and (o.location - pos).length < 1.3: o.hide_render = True
    if 'fog' in sc and not sc.get('fg'): pshots.jungle2.fogify(); sc['fg'] = 1
    cam = Cam(40, 4.0); cam.at(0, tuple(pos), tuple(tgt), 38); sc.frame_set(0)
    sc.render.filepath = f'{HERE}/../stills/lt_{gen}_{st}.png'; bpy.ops.render.render(write_still=True)
