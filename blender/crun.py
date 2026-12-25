"""blender -b -P crun.py -- <clip> <res> <samples> <outdir> [--step n] [--frames a,b,c (scene frames)]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, clips, anim, jungle2, pas
from rcore import *
a = sys.argv[sys.argv.index('--') + 1:]; cid, res, smp, out = a[0], float(a[1]), int(a[2]), a[3]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
_, shot, f0, f1 = next(c for c in clips.CL if c[0] == cid); sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = round(1080 * res / 2) * 2, round(1920 * res / 2) * 2; sc.render.use_persistent_data = True
anim.ARC[:] = [clips.ARCS.get(cid, 0.0), (f0 + f1) / 2]; anim.ZOOM[:] = list(clips.ZOOMS.get(cid, (1.0, 1.0, 0.0, 0.0))) + [f0, f1]; step = getattr(clips, cid)(); N = f1 - f0; ps = pas.Pas(cid, f0, f1)
if ps.on:
    bpy.data.objects['cam'].data.clip_start = .02; anim.PASS[0] = ps
    if ps.kind == 'mouth': bpy.data.objects['cam'].data.clip_start = .004; ps.eye = clips.EYE[0]; ps.ax = Vector((1, 0, .10)).normalized(); ps.r = .10
    if ps.kind == 'eye': bpy.data.objects['cam'].data.clip_start = .004; ps.eye = clips.EYE[0]; ps.ax = Vector((math.cos(R(50)), math.sin(R(50)) * clips.EYE[1], .03)).normalized(); ps.r = clips.EYE[2]
    step(f1 - 1 if ps.out else f0); ps.place(f1 - 1 if ps.out else f0, anim.CAMNOW)                        # fixes the covering spot
def full(f): step(f); ps.place(f, anim.CAMNOW)
anim.bake(N, lambda f: full(f + f0)); jungle2.fogify(); EX = sc.view_settings.exposure
for o in bpy.data.objects:                                                                              # grass and far trees throw no shadow: same look, a third faster
    if o.name.startswith(('ground_', 'terrain')) or (o.name.startswith(('pal', 'con', 'far', 'tf', 'fr')) and ('--draft' in a or o.location.y > 14)): o.visible_shadow = False
if '--draft' in a:
    sc.eevee.shadow_ray_count = 1; sc.eevee.shadow_step_count = 2
    for o in bpy.data.objects:
        if o.type == 'MESH' and len(o.data.polygons) > 3000 and any(m and m.name.startswith('furv') for m in o.data.materials): o.visible_shadow = False
if '--draft' in a: bpy.data.objects['keysun'].data.shadow_maximum_resolution = .008                       # same look, faster
if os.environ.get('QUICK'):                                                                               # sketch: no shadows, no grass
    for l in bpy.data.lights: l.use_shadow = l.name.startswith('keysun') and '--sh' in a
    if '--nograss' in a:
        for o in bpy.data.objects:
            if o.name.startswith('ground_') : o.hide_render = True
    sc.eevee.use_raytracing = False
    if '--nocomp' in a: sc.use_nodes = False
    if '--wb' in a: sc.use_nodes = False; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX' if '--vc' in a else 'MATERIAL'
sc.frame_start, sc.frame_end = 0, N - 1
os.makedirs(out, exist_ok=True); fr = [int(x) - f0 for x in opt('--frames', '').split(',') if x] or [f - f0 for f in range(f0, f1) if f % int(opt('--step', 1)) == 0]
if '--onlyblur' in a: fr = [f for f in fr if ps.on and abs(f + f0 - ps.fc) < ps.n]                       # just the frames of a scene change
for f in fr:
    p = os.path.join(out, f'{shot}_{f + f0:04d}.png')
    if os.path.exists(p) and os.path.getsize(p) > 0: continue
    sc.view_settings.exposure = EX + pas.expo(cid, f + f0); sc.render.use_motion_blur = '--blur' in a and ps.on and abs(f + f0 - ps.fc) < ps.n; sc.render.motion_blur_shutter = .5; sc.eevee.motion_blur_steps = 8 if sc.render.use_motion_blur else 1
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print('DONE', cid)
