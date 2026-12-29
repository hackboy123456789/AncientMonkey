"""blender -b -P block.py : which plants stand between the camera and the fox, on every frame, in the FULL forest (never QUICK: that one has half the plants)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, clips, anim, collections
from rcore import *
sc = reset(1, 1); sc.render.resolution_x, sc.render.resolution_y = 486, 864; CL_ = os.environ.get('CLIP', 'tA'); step = getattr(clips, CL_)(); NF_ = next(c[3] for c in clips.CL if c[0] == CL_); STEP = int(os.environ.get('EVERY', 1))
PL = ('conA', 'conB', 'conC', 'conS', 'conT', 'palA', 'tfA', 'frA', 'frB', 'frC', 'oak', 'ground_'); tot = collections.defaultdict(dict); VIS = collections.defaultdict(list); HID = ('tfA29_2', 'tfA38_2', 'tfA14_2', 'tfA28_2')
near = {}
for f in range(NF_):
    step(f)
    if f % STEP: continue
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera; mw = cam.matrix_world; o = mw.translation; D = (anim.CAMNOW[1] - anim.CAMNOW[0]).length
    fr = [Vector(c) for c in cam.data.view_frame(scene=sc)]; x0, x1 = min(c.x for c in fr), max(c.x for c in fr); y0, y1 = min(c.y for c in fr), max(c.y for c in fr); z = fr[0].z
    near[f] = round((o - bpy.data.objects['fx'].matrix_world @ Vector((.45, 0, .75))).length, 2)
    for n in HID:
        q = mw.inverted() @ (bpy.data.objects[n].location + Vector((0, 0, 1)))
        if q.z < 0 and abs(q.x / q.z / (x1 / z)) < 1.5 and abs(q.y / q.z / (y1 / z)) < 1.4: VIS[n].append(f)
    for i in range(12):
        for j in range(20):
            d = (mw.to_3x3() @ Vector((x0 + (x1 - x0) * (i + .5) / 12, y0 + (y1 - y0) * (j + .5) / 20, z))).normalized()
            ok, p, n, k, ob, m = sc.ray_cast(dg, o, d, distance=D * .8)
            if ok and ob.name.startswith(PL): tot[ob.name][f] = tot[ob.name].get(f, 0) + 1 / 2.4
for n, d in sorted(tot.items(), key=lambda t: -max(t[1].values())): print('BLOCK', n, 'max %.0f%%' % max(d.values()), 'frames', min(d), max(d), len(d))
for n, d in VIS.items(): print('SEEN', n, sorted(d))
print('CAMDIST', [(f, v) for f, v in near.items() if v < .75])
print('DONE')
