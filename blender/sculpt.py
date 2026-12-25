"""Fourth-generation cast: every animal is ONE sculpted skin (parts melted together, soft joints), bent by a hidden bone rig that follows the
same pivot empties the acting code already uses. Plus real short fur / feathers, painted eyes with iris fibres and wet corners, fine mixed scales."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap

def upd(): bpy.context.view_layer.update()
def bez(p0, p1, p2, p3, t): u = 1 - t; return Vector(p0) * u ** 3 + Vector(p1) * 3 * u * u * t + Vector(p2) * 3 * u * t * t + Vector(p3) * t ** 3

# ------------------------------------------------------------------ one skin
def melt(name, parts, voxel, smooth=6, mat=None, parent=None, keep=False):
    """Joins closed meshes (all in the same space), remeshes them into one body and smooths the seams."""
    dg = bpy.context.evaluated_depsgraph_get(); V_, F_ = [], []
    for o in parts:
        me = o.evaluated_get(dg).data; m = o.matrix_local if o.parent else o.matrix_world; b = len(V_); V_ += [tuple(m @ v.co) for v in me.vertices]; F_ += [tuple(b + i for i in p.vertices) for p in me.polygons]
        if not keep: bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get(); n = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = n; o.name = name; n.materials.clear()
    if mat: n.materials.append(mat)
    n.polygons.foreach_set('use_smooth', [True] * len(n.polygons)); o.parent = parent; return o
def co(o): a = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def nor(o): a = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def setco(o, a): o.data.vertices.foreach_set('co', np.asarray(a, 'f').ravel()); o.data.update()
def sink(o, fn):
    """Moves every point along its normal by fn(point): wrinkles, muscles, sockets."""
    c, n = co(o), nor(o); setco(o, c + n * np.array([fn(Vector(p)) for p in c])[:, None])

class Rig:
    """Bones that copy pivot empties. add(empty, head, tail, radius, group) in root space, then bind(mesh)."""
    def __init__(s, name, root): s.name, s.root, s.b = name, root, []
    def add(s, e, a, b, r, only=None, pw=1.0): s.b.append((e, Vector(a), Vector(b), r, only, pw)); return s
    def build(s):
        ad = bpy.data.armatures.new(s.name + '_arm'); s.o = bpy.data.objects.new(s.name + '_arm', ad); bpy.context.scene.collection.objects.link(s.o); s.o.parent = s.root; upd(); bpy.context.view_layer.objects.active = s.o; bpy.ops.object.mode_set(mode='EDIT')
        for i, (e, a, b, *_) in enumerate(s.b): q = ad.edit_bones.new(f'b{i}'); q.head, q.tail = a, b
        bpy.ops.object.mode_set(mode='OBJECT'); upd()
        for i, (e, *_) in enumerate(s.b):
            f = empty(f'{s.name}_bt{i}'); f.parent = e; f.matrix_parent_inverse = Matrix(); f.matrix_local = e.matrix_world.inverted() @ s.o.matrix_world @ ad.bones[f'b{i}'].matrix_local
            c = s.o.pose.bones[f'b{i}'].constraints.new('COPY_TRANSFORMS'); c.target = f
        s.o.hide_render = True; return s
    def weights(s, P, soft=4.0, bones=None):
        W = []
        for i, (e, a, b, r, only, pw) in enumerate(s.b):
            if bones is not None and i not in bones: W.append(np.zeros(len(P))); continue
            d = b - a; t = np.clip(((P - np.array(a)) @ np.array(d)) / max(1e-9, d.length_squared), 0, 1); q = P - (np.array(a) + t[:, None] * np.array(d)); w = pw / (np.linalg.norm(q, axis=1) / r + .02) ** soft
            if only is not None: w = w * np.array([only(p) for p in P])
            W.append(w)
        W = np.array(W).T; k = np.sort(W, 1)[:, -4][:, None] if W.shape[1] > 4 else 0; W = np.where(W >= k, W, 0); return W / np.maximum(1e-12, W.sum(1, keepdims=True))
    def bind(s, o, soft=4.0, P=None, bones=None):
        W = s.weights(co(o) if P is None else P, soft, bones)
        for i in range(W.shape[1]):
            g = o.vertex_groups.new(name=f'b{i}'); w = W[:, i]
            for lv in np.unique(np.round(w[w > .008], 2)): g.add(np.nonzero(np.round(w, 2) == lv)[0].tolist(), float(lv), 'REPLACE')
        m = o.modifiers.new('arm', 'ARMATURE'); m.object = s.o; o.parent = s.root; return o

# ------------------------------------------------------------------ fur, down, short feathers
def fur(name, o, colfn, flow, n=40000, L=.02, W=.0016, lift=.45, keep=None, seed=1, mat=None, tip=.25, curl=.5, parent=None, clump=.0):
    """Many thin blades growing from mesh o, all vectorised. colfn(P Nx3)->Nx3, flow(P)->Nx3, L number or fn(P)->N. Returns object + root points per vertex."""
    rs = np.random.RandomState(seed); me = o.data; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); c, nn = co(o), nor(o)
    a, b, d = c[T[:, 0]], c[T[:, 1]], c[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, d - a), axis=1); cm = np.cumsum(ar); k = np.searchsorted(cm, (np.arange(n) + rs.rand(n)) / n * cm[-1]).clip(0, len(T) - 1); u, v = rs.rand(n, 1), rs.rand(n, 1); q = u + v > 1; u, v = np.where(q, 1 - u, u), np.where(q, 1 - v, v)
    P = a[k] + (b[k] - a[k]) * u + (d[k] - a[k]) * v; N = nn[T[k, 0]] * (1 - u - v) + nn[T[k, 1]] * u + nn[T[k, 2]] * v; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    if keep is not None: m = keep(P); P, N = P[m], N[m]; n = len(P)
    F = flow(P) + rs.normal(0, .22, (n, 3)); F -= N * (F * N).sum(1, keepdims=True); F /= np.linalg.norm(F, axis=1, keepdims=True) + 1e-9
    if clump:                                                                                                # tips lean to shared points
        cid = np.floor(P / clump); h = np.sin(cid @ np.array([12.9, 78.2, 37.7])) * 43758.5; h = h - np.floor(h); F = F + np.cross(N, F) * (h[:, None] - .5) * .9
    S = np.cross(N, F); l = ((L(P) if callable(L) else np.full(n, L)) * rs.uniform(.75, 1.2, n))[:, None]; w = W * rs.uniform(.8, 1.2, (n, 1)); lf = lift * rs.uniform(.6, 1.4, (n, 1))
    V = []; row = ((-.05, 1.0), (.35, .95), (.70, .62))
    for t, wd in row: p = P + F * l * t + N * l * (lf * t - curl * lf * t * t); V += [p - S * w * wd, p + S * w * wd]
    V.append(P + F * l + N * l * (lf - curl * lf)); V = np.stack(V, 1).reshape(-1, 3); i = np.arange(n)[:, None] * 7
    Q = np.concatenate([i + np.array([[0, 1, 3, 2]]), i + np.array([[2, 3, 5, 4]])]); T3 = i + np.array([[4, 5, 6]]); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel())
    lp = np.concatenate([Q.ravel(), T3.ravel()]); me.loops.add(len(lp)); me.loops.foreach_set('vertex_index', lp.astype('i')); st = np.concatenate([np.arange(len(Q)) * 4, len(Q) * 4 + np.arange(len(T3)) * 3]); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start', st.astype('i')); me.polygons.foreach_set('use_smooth', np.ones(len(st), bool)); me.update(calc_edges=True); me.validate()
    C = colfn(P) * rs.uniform(.86, 1.12, (n, 1)); sh = np.array([.62, .62, .86, .86, 1.0, 1.0, 1.06])[None, :, None]; C = C[:, None, :] * sh + (1 - C[:, None, :]) * (np.array([0, 0, 0, 0, .35, .35, 1.0])[None, :, None] * tip * .35); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1).reshape(-1, 3), np.ones((n * 7, 1))], 1).astype('f').ravel())
    me.normals_split_custom_set_from_vertices(np.repeat(N + F * .12, 7, 0).tolist()); me.materials.append(mat or furm()); q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); q.parent = parent; q['roots'] = 1; return q, np.repeat(P, 7, 0)
def furm(): return vmat('furv4', rough=.70, spec=.14)

# ------------------------------------------------------------------ skin with fine mixed scales
def scales(name, big=70, small=190, rough=.42, spec=.45, bump=.5, coat=.25, trans=.06, dark=.80):
    """Painted colour + round pebbles in two sizes that blend into each other, never a grid of paving stones. Alpha of nothing: size follows noise."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = vmat(name, rough=rough, spec=spec, trans=trans); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .18
    tc = N('ShaderNodeTexCoord'); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = big / 9; L(tc.outputs['Object'], nz.inputs['Vector']); H = []
    wp = N('ShaderNodeMix'); wp.data_type = 'VECTOR'; wp.inputs[0].default_value = .012; L(tc.outputs['Object'], wp.inputs[4]); L(nz.outputs['Color'], wp.inputs[5])
    for sc in (big, small):
        v = N('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Smoothness'].default_value = .25; v.inputs['Scale'].default_value = sc; v.inputs['Randomness'].default_value = .72; L(tc.outputs['Object'], v.inputs['Vector']); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = .62; r.inputs['From Max'].default_value = .18; L(v.outputs['Distance'], r.inputs['Value']); H.append(r)
    k = N('ShaderNodeMapRange'); k.inputs['From Min'].default_value = .42; k.inputs['From Max'].default_value = .60; L(nz.outputs['Fac'], k.inputs['Value']); mx = N('ShaderNodeMix'); L(k.outputs[0], mx.inputs[0]); L(H[1].outputs[0], mx.inputs[2]); L(H[0].outputs[0], mx.inputs[3])
    c = N('ShaderNodeMapRange'); c.inputs['To Min'].default_value = dark; c.inputs['To Max'].default_value = 1.06; L(mx.outputs[0], c.inputs['Value']); ml = N('ShaderNodeVectorMath'); ml.operation = 'SCALE'; L(at.outputs['Color'], ml.inputs[0]); L(c.outputs[0], ml.inputs['Scale']); L(ml.outputs[0], b.inputs['Base Color'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .35 / big; L(mx.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); L(bp.outputs[0], b.inputs['Coat Normal']) if 'Coat Normal' in b.inputs else None
    rr = N('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rough + .15; rr.inputs['To Max'].default_value = rough - .05; L(mx.outputs[0], rr.inputs['Value']); L(rr.outputs[0], b.inputs['Roughness']); return m

# ------------------------------------------------------------------ eyes
LX, LY = (-.6, 0, .5, 1), (-96, -62, -22, 62)
def eye(name, par, r, sd, iris=('#f2a71c', '#8a3f0c'), lid='#23262e', rim='#15161c', turn=46, pup=20, slit=0.0, iang=39):
    """Wet white ball, iris with fibres and a dark edge, two glints, upper and lower lid with a soft rim. Returns dict: root, gaze, up, lo."""
    e = empty(name, (0, 0, 0), par); W = vmat('sclera4', rough=.12, spec=.6, trans=.12); w = sphere(name + '_w', (0, 0, 0), (r,) * 3, W, e, 48); d = Vector((math.cos(R(turn)), math.sin(R(turn)) * sd, .03)).normalized(); g = empty(name + '_g', (0, 0, 0), e); WH, PK = C3('#fbfaf4'), C3('#e9b9a6')
    paint(w, lambda p: mix(WH, PK, ss(.62, -.1, p.normalized().dot(d)) * .55)); IR = vmat('iris4', rough=.10, spec=.75); A, B, K = C3(iris[0]), C3(iris[1]), C3('#0a0706'); seg, rg = 96, 26; h = Vector((0, 0, 1)).cross(d).normalized(); v = d.cross(h); V_, C_ = [], []
    for i in range(rg + 1):
        t = i / rg; a = R(iang) * t
        for j in range(seg):
            q = j / seg * math.tau; pr = R(pup) / R(iang) * (1 if not slit else 1 / math.sqrt((math.cos(q) / max(.12, 1 - slit)) ** 2 + (math.sin(q) / 1.25) ** 2)); p = (d * math.cos(a) + (h * math.cos(q) + v * math.sin(q)) * math.sin(a)) * r * (1.018 - .010 * (t < 1) * math.sin(math.pi * t)); V_.append(tuple(p)); u = (t - pr) / max(.05, 1 - pr); fb = noise.noise(Vector((math.cos(q) * 9, math.sin(q) * 9, t * 1.6 + sd))); f2 = noise.noise(Vector((math.cos(q) * 24, math.sin(q) * 24, t * 2.5)))
            c = mix(A * 1.15, B, ss(.35, .95, u + .28 * fb)); c = c * (1 + .5 * f2 * ss(0, .3, u)); c = mix(c, A * 1.5, .5 * ss(.30, .05, abs(u - .16)) * (.5 + fb)); c = mix(c, c * .12, ss(.80, .97, t)); C_.append(mix(K, c, ss(-.03, .05, u)))
    F_ = [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(rg) for j in range(seg)]; raw(name + '_i', V_, F_, C_, IR, g); HL = emission('eye_hl4', '#ffffff', 3.0)
    cap(name + '_h', r * 1.034, d - h * .20 * sd + v * .27, 8.5, HL, g, 20, 4); cap(name + '_h2', r * 1.032, d + h * .22 * sd - v * .22, 3.6, HL, g, 14, 3)
    LM = vmat('lid4' + lid, rough=.5, spec=.35, sheen=.1, fine=.25, fscale=260); L1, L2 = C3(lid), C3(rim); hinge = empty(name + '_hinge', (0, 0, 0), e, rot=(0, 0, R(turn * sd))); o = dict(root=e, gaze=g, sd=sd)
    for nm, up in (('up', 1), ('lo', -1)):                                                                   # a lid = shell with a thick rounded edge
        V_, C_ = [], []; n, m = 44, 16
        for i in range(m + 1):
            t = i / m; el = R(90 - 91 * min(1, t * 1.06)) if t < .945 else R(90 - 91); rr = r * (1.075 + .055 * ss(.70, .93, t) * (1 if t < .94 else 0) - .055 * ss(.93, 1.0, t))
            for j in range(n): az = j / n * math.tau; V_.append((math.cos(el) * math.cos(az) * rr, math.cos(el) * math.sin(az) * rr, math.sin(el) * rr * up)); C_.append(mix(L1, L2, ss(.72, .9, t)) * (1 + .10 * math.sin(t * 20)))
        p = empty(f'{name}_{nm}', (0, 0, 0), hinge); raw(f'{name}_{nm}m', V_, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m) for j in range(n)], C_, LM, p); o[nm] = p
    return o
def setlid(e, k, low=None, roll=0):
    """k: -.6 popped, 0 wide, .5 sleepy, 1 shut. low 0..1 lifts the lower lid (smile / squint). roll tilts the upper lid: + angry, - sad."""
    e['up'].rotation_euler = (R(-roll * e['sd']), R(float(np.interp(k, LX, LY))), 0); lw = .12 if low is None else low; e['lo'].rotation_euler = (0, R(float(np.interp(max(lw, (k - .55) * 1.6), (0, 1), (70, 10)))), 0)
