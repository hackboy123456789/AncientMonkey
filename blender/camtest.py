"""QUICK=1 FROM=a blender -b --factory-startup -P camtest.py -- cands.json outdir : draws several camera places for the same film frame, to choose from"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, clips, jungle2, foxfilm; from rcore import *
a = sys.argv[sys.argv.index('--') + 1:]; C = json.load(open(a[0])); out = a[1]; os.makedirs(out, exist_ok=True)
sc = reset(1, 1); sc.render.resolution_x, sc.render.resolution_y = 216, 384; step = clips.tB(); jungle2.fogify(); O_ = bpy.data.objects
for l in bpy.data.lights: l.use_shadow = False
for o in O_:
    if o.name.startswith('ground_'): o.hide_render = True
sc.eevee.use_raytracing = False
for f in range(int(os.environ.get('FROM', 0)), max(c[0] for c in C) + 1):
    step(f)
    for n, (fr, kind, p, l, lens) in enumerate(C):
        if fr != f: continue
        if kind == 'rel': o = foxfilm.DBG['O']; P, L = (o + Vector((-q[0], -q[1], q[2])) for q in (p, l))
        else: o = foxfilm.DBG['q']; P, L = (o + Vector(q) for q in (p, l))
        O_['cam_rig'].location, O_['cam_tgt'].location, O_['cam'].data.lens = P, L, lens; bpy.context.view_layer.update(); sc.render.filepath = os.path.join(out, f'{n:03d}_{f}.png'); bpy.ops.render.render(write_still=True)
