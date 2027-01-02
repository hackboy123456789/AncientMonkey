"""blender -b -P crun.py -- <clip> <res> <samples> <outdir> [--step n] [--frames a,b,c (scene frames)]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, clips, anim, jungle2, pas
from rcore import *
a = sys.argv[sys.argv.index('--') + 1:]; cid, res, smp, out = a[0], float(a[1]), int(a[2]), a[3]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
_, shot, f0, f1 = next(c for c in clips.CL if c[0] == cid); sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = round(1080 * res / 2) * 2, round(1920 * res / 2) * 2; sc.render.use_persistent_data = True
anim.ARC[:] = [clips.ARCS.get(cid, 0.0), (f0 + f1) / 2]; anim.ZOOM[:] = list(clips.ZOOMS.get(cid, (1.0, 1.0, 0.0, 0.0))) + [f0, f1]; step = getattr(clips, cid)(); N = f1 - f0; ps = pas.Pas(cid, f0, f1)
if ps.on:
    bpy.data.objects['cam'].data.clip_start = .02; anim.PASS[0] = ps
    step(f1 - 1 if ps.out else f0); ps.place(f1 - 1 if ps.out else f0, anim.CAMNOW)                        # fixes the covering spot
import look5; LK = cid == 'tB' and not os.environ.get('OLDLOOK')
if LK: look5.blur(); anim.EXTRA.extend((bpy.data.objects['cam'].data.dof, q) for q in ('focus_distance', 'aperture_fstop'))
def full(f):
    step(f); ps.place(f, anim.CAMNOW)
    if LK: bpy.context.view_layer.update(); look5.auto()
    if LK and 62 < f < 152:                                                                     # opening: the crocodile's teeth in front stay sharp too
        k = max(0, min(1, (f - 62) / 8, (152 - f) / 7)); q = bpy.data.objects['cam'].data.dof; q.aperture_fstop *= 1 + 4.0 * k; q.focus_distance *= 1 - .18 * k
anim.bake(N, lambda f: full(f + f0)); 
if LK: look5.before()
jungle2.fogify(); EX = sc.view_settings.exposure
if LK: look5.after()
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
    bpy.data.objects['cam'].data.dof.use_dof = False
    if '--nocomp' in a: sc.use_nodes = False
    if '--wb' in a: sc.use_nodes = False; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX' if '--vc' in a else 'MATERIAL'
sc.frame_start, sc.frame_end = 0, N - 1
os.makedirs(out, exist_ok=True); fr = [int(x) - f0 for x in opt('--frames', '').split(',') if x] or [f - f0 for f in range(f0, f1) if f % int(opt('--step', 1)) == 0]
if '--onlyblur' in a: fr = [f for f in fr if ps.on and abs(f + f0 - ps.fc) < ps.n]                       # just the frames of a scene change
for f in fr:
    p = os.path.join(out, f'{shot}_{f + f0:04d}.png')
    if os.path.exists(p) and os.path.getsize(p) > 0: continue
    mb = '--blur' in a and ps.on and abs(f + f0 - ps.fc) < ps.n; sc.render.use_motion_blur = mb or ('--mb' in a and f + f0 > 0); sc.render.motion_blur_shutter = (.07 if any(a <= f + f0 <= b for a, b in ((218, 219), (230, 231), (318, 325), (445, 449), (455, 459), (513, 513), (518, 527), (534, 543), (557, 569), (622,622),(660,661),(709,709),(719,719),(659, 664), (697, 715), (769, 774), (822, 836), (867, 873), (907, 911), (1036, 1042), (1051, 1065), (1078, 1081), (1106, 1137), (1138, 1149), (1173, 1182), (1202, 1209), (1217, 1240), (1247, 1255), (1258, 1265), (1280, 1284), (1313, 1326))) else .15 if 1003 <= f + f0 <= 1028 else 0) or (.12 if __import__('tempo').warp(f + f0) < 11.5 or 841 <= __import__('tempo').warp(f + f0) <= 858 else .30); sc.eevee.motion_blur_steps = 8 if mb else 1
    sc.frame_set(f); clips.PRE(f + f0); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print('DONE', cid)
