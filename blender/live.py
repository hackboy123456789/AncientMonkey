"""Fast look: blender -b -P live.py -- <take> <res> <samples> <outdir> f1,f2,... (scene frames). Poses straight, nothing is baked."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, clips, anim, jungle2
from rcore import *
cid, res, smp, out, fs = sys.argv[sys.argv.index('--') + 1:][:5]; res = float(res); sc = reset(1, int(smp)); sc.render.resolution_x, sc.render.resolution_y = round(1080 * res / 2) * 2, round(1920 * res / 2) * 2; sc.render.use_persistent_data = False
_, shot, f0, f1 = next(c for c in clips.CL if c[0] == cid); anim.ARC[:] = [0, 0]; anim.ZOOM[:] = [1, 1, 0, 0, f0, f1]; step = getattr(clips, cid)(); jungle2.fogify(); os.makedirs(out, exist_ok=True)
for o in bpy.data.objects:
    if o.name.startswith(('ground_', 'terrain')) or (o.name.startswith(('pal', 'con', 'far', 'tf', 'fr')) and o.location.y > 14): o.visible_shadow = False
if os.environ.get('QUICK'): sc.eevee.use_raytracing = False
for f in map(int, fs.split(',')):
    if not f0 <= f < f1: continue
    for g in range(max(f0, f - 6), f + 1): step(g)
    clips.PRE(f); sc.render.filepath = os.path.join(out, f'v_{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('DONE', cid)
