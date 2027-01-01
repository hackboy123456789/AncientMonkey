"""QUICK=1 FROM=a TO=b EVERY=n blender -b --factory-startup -P hits.py : which bodies go INTO each other, how deep (in fox-size metres), on every n-th film frame -> ../look/hits_<a>.json"""
import sys, os, json, time; TIME = 0; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, clips, numpy as np
from mathutils.bvhtree import BVHTree
from rcore import *; from foxfilm import upd
sc = reset(1, 1); sc.render.resolution_x, sc.render.resolution_y = 270, 480; step = clips.tB(); A0, A1, EV = int(os.environ.get('FROM', 0)), int(os.environ.get('TO', 1198)), int(os.environ.get('EVERY', 3)); O = list(bpy.data.objects); upd()
def kids(n): r = bpy.data.objects[n]; return [o for o in r.children_recursive if o.type == 'MESH'] + [o for o in O if o.type == 'MESH' and o.name.startswith(n + '_') and o.name in (n + '_skin', n + '_sc')]
kids_ = lambda n: [o for o in O if o.type == 'MESH' and o.name.startswith(n)]
def pick(root, *no): return [o for o in dict.fromkeys(kids(root)) if not any(x in o.name for x in no)]
FX = {n: pick(n, '_fur', '_beard', '_bd', '_ob', '_to', '_c0', '_c1', '_c2', '_c3', '_b', '_brow') for n in ('fx', 'mi')}; ALLC = pick('cr'); TEE = [o for o in ALLC if '_t1' in o.name or '_t-1' in o.name or '_ft' in o.name]; CB = [o for o in ALLC if o not in TEE and not any(x in o.name for x in ('_eye', '_tg', '_thr', '_nos'))]
TR = [o for o in O if o.type == 'MESH' and o.name in ('oakA_trunk', 'oakA_branch', 'oakC_trunk')]
if os.environ.get('LIST'): print('FX', [o.name for o in FX['fx']], 'CB', [o.name for o in CB], 'TEE', len(TEE), 'TR', [(o.name, len(o.data.vertices)) for o in TR]); print('OTHER', sorted({o.name.split('.')[0][:12] for o in O if o.type == 'MESH' and max(o.dimensions) > 1.5})[:80]); sys.exit()
def grab(obs, dg):
    P, T, n = [], [], 0
    for o in obs:
        e = o.evaluated_get(dg); m = e.data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); M = np.array(e.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; P.append(v); T += [tuple(i + n for i in p.vertices) for p in m.polygons]; n += len(v)
    return np.concatenate(P), T
DIR = [Vector(d).normalized() for d in ((.31, .87, .38), (-.72, .19, .66), (.11, -.55, .83))]
def inside(p, bvh):
    n = 0
    for d in DIR:
        o, c = p.copy(), 0
        while c < 40:
            r = bvh.ray_cast(o, d)
            if r[0] is None: break
            c += 1; o = r[0] + d * 1e-4
        n += c % 2
    return n >= 2
def deep(P, bvh, box, lim=.4):
    """deepest point of P inside a closed body"""
    lo, hi = box; q = P[((P > lo) & (P < hi)).all(1)]; best, at, n = 0., None, 0
    for p in q[::1 if len(q) < 1500 else 2 if len(q) < 4000 else 5]:
        p = Vector(p.tolist()); r = bvh.find_nearest(p, lim)
        if r[0] is not None and r[3] > .006 and (p - r[0]).dot(r[1]) < 0 and inside(p, bvh): n += 1; best, at = (r[3], p.copy()) if r[3] > best else (best, at)
    return best, at, n
def tree(P, b):
    """inside the trunk or the branch, from their exact shape"""
    q = P[(np.hypot(P[:, 0], P[:, 1]) < .95) & (P[:, 2] < 5) & (P[:, 2] > .1)][::3]; best, at, n = 0., None, 0
    for p in q:
        d = forest.rad(p[2]) + forest.bark(math.atan2(p[1], p[0]), p[2]) - math.hypot(p[0], p[1])
        if d > .008: n += 1; best, at = (d, p) if d > best else (best, at)
    xs = np.linspace(.6, 5.3, 160); C = np.array([forest.Branch.c(x, b) for x in xs]); rb = np.array([forest.Branch.rb(x) for x in xs]); q = P[(P[:, 0] > .55) & (P[:, 2] > .3) & (np.abs(P[:, 1]) < .45)][::2]
    if len(q):
        dd = np.linalg.norm(q[:, None] - C[None], axis=2); d = (rb[None] - dd).max(1); i = int(d.argmax()); m = int((d > .008).sum())
        if d[i] > .008: n += m; best, at = (float(d[i]), q[i]) if d[i] > best else (best, at)
    return best, at, n
OUT = {}; import forest; SKB = bpy.data.objects['oakA_branch'].data.shape_keys.key_blocks[-1]; BUG = [o for o in kids_('mv_lunch')]
print('KEYS', [k.name for k in bpy.data.objects['oakA_branch'].data.shape_keys.key_blocks])
for f in range(A0, A1):
    step(f)
    if f % EV or (os.environ.get('ONLY') and str(f) not in os.environ['ONLY'].split(',')): continue
    if TIME: t_ = time.time()
    upd(); dg = bpy.context.evaluated_depsgraph_get(); me = 'mi' if bpy.data.objects['mi'].matrix_world.translation.z > -5 and not bpy.data.objects['mi_skin'].hide_render else 'fx'; row = {}
    F, _ = grab(FX[me], dg); fs, TF = grab([bpy.data.objects[me + '_skin']], dg); K, _ = grab(CB, dg); js, TJ = grab([bpy.data.objects['cr_jawm']], dg); ks, TK = grab([bpy.data.objects['cr_skin']], dg); E_, _ = grab(TEE, dg); BU, _ = grab(BUG, dg)
    bf, bk, bj = (BVHTree.FromPolygons(p.tolist(), t) for p, t in ((fs, TF), (ks, TK), (js, TJ))); box = lambda P: (P.min(0), P.max(0)); b = SKB.value
    for nm, r in (('fox in croc', max(deep(F, bk, box(ks)), deep(F, bj, box(js)), key=lambda t: t[0])), ('croc in fox', deep(K, bf, box(fs))), ('teeth in fox', deep(E_, bf, box(fs))), ('croc in tree', tree(np.concatenate([K, E_]), b)), ('fox in tree', tree(F, b)), ('beetle in fox', deep(BU, bf, box(fs)))):
        d, at, n = r
        if d > .008: row[nm] = [round(float(d), 3), n, [round(float(x), 2) for x in at]]
    OUT[f] = row
    if os.environ.get('DETAIL'):
        for o in FX[me]:
            P1, _ = grab([o], dg); r1 = tree(P1, b); r2 = deep(P1, bk, box(ks)); r3 = deep(P1, bj, box(js))
            if max(r1[0], r2[0], r3[0]) > .02: print('DET', f, o.name, 'tree', round(float(r1[0]), 3), r1[2], r1[1], 'croc', round(float(max(r2[0], r3[0])), 3), flush=True)
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'../look/hits_{os.environ.get("TAG", "")}{A0}.json'), 'w'))
print('DONE', A0, A1)
