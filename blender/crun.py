"""blender -b -P crun.py -- <clip> <res> <samples> <outdir> [--step n] [--frames a,b,c (scene frames)]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, clips, anim, jungle2
from rcore import *
a = sys.argv[sys.argv.index('--') + 1:]; cid, res, smp, out = a[0], float(a[1]), int(a[2]), a[3]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
_, shot, f0, f1 = next(c for c in clips.CL if c[0] == cid); sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = round(1080 * res / 2) * 2, round(1920 * res / 2) * 2; sc.render.use_persistent_data = True
anim.ARC[:] = [clips.ARCS.get(cid, 0.0), (f0 + f1) / 2]; step = getattr(clips, cid)(); N = f1 - f0; anim.bake(N, lambda f: step(f + f0)); jungle2.fogify()
if '--draft' in a: bpy.data.objects['keysun'].data.shadow_maximum_resolution = .008                       # same look, faster
sc.frame_start, sc.frame_end = 0, N - 1
os.makedirs(out, exist_ok=True); fr = [int(x) - f0 for x in opt('--frames', '').split(',') if x] or [f - f0 for f in range(f0, f1) if f % int(opt('--step', 1)) == 0]
for f in fr:
    p = os.path.join(out, f'{shot}_{f + f0:04d}.png')
    if os.path.exists(p) and os.path.getsize(p) > 0: continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print('DONE', cid)
