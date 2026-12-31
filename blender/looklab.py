"""looklab.py -- <out> <frame,frame,...> <res> <samples> <variant,...> : draws the same film frames in several looks (one load). A variant is letters: a soft shade, l lights, r light edge, b bark, g ground, d far blur, c colour, n nothing."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, clips, jungle2, look5, anim, foxfilm; from rcore import *
a = sys.argv[sys.argv.index('--') + 1:]; out, FR, res, smp, VA = a[0], [int(x) for x in a[1].split(',')], float(a[2]), int(a[3]), a[4].split(','); os.makedirs(out, exist_ok=True)
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = round(1080 * res / 2) * 2, round(1920 * res / 2) * 2; sc.render.use_persistent_data = True; step = clips.tB()
bpy.data.objects['keysun'].data.shadow_maximum_resolution = .008
for o in bpy.data.objects:
    if o.name.startswith(('ground_', 'terrain')) or o.name.startswith(('pal', 'con', 'far', 'tf', 'fr')): o.visible_shadow = False
FN = dict(a=look5.ao, l=look5.lights, r=look5.rim, b=look5.bark, g=look5.ground, d=look5.blur, c=look5.colour); done = set()
fog = False
for v in VA:                                                                                             # variants must grow: each one keeps the letters before it
    pass
for k in 'rbg':
    if any(k in v for v in VA) and not any(v == 'n' for v in VA): FN[k](); done.add(k)
if 'h' in ''.join(VA): look5.haze(); done.add('h')
if 's' in ''.join(VA): look5.stone(); done.add('s')
look5.branch()
jungle2.fogify()
for f in range(int(os.environ.get('FROM', 0)), max(FR) + 1):
    step(f)
    if f not in FR: continue
    foxfilm.upd(); look5.auto()
    for v in VA:
        st = (sc.eevee.use_raytracing, [(bpy.data.objects[q].data, bpy.data.objects[q].data.energy, tuple(bpy.data.objects[q].data.color)) for q in ('keysun', 'fillsun')], sc.view_settings.exposure, sc.view_settings.look, next(n for n in sc.node_tree.nodes if n.type == 'HUE_SAT').inputs['Saturation'].default_value)
        for k in v:
            if k in FN and k not in done: FN[k]()
        sc.render.filepath = os.path.join(out, f'{f:04d}_{v}.png'); t = time.time(); bpy.ops.render.render(write_still=True); print('LAB', f, v, round(time.time() - t, 1), flush=True)
        sc.eevee.use_raytracing = st[0]; bpy.data.objects['cam'].data.dof.use_dof = False; sc.view_settings.exposure, sc.view_settings.look = st[2], st[3]; next(n for n in sc.node_tree.nodes if n.type == 'HUE_SAT').inputs['Saturation'].default_value = st[4]
        for q, e, c in st[1]: q.energy = e; q.color = c
