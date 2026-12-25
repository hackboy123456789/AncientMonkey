"""The same guy, grown up: Quetzalcoatlus with a tuxedo pattern, gold cheeks and the red bow tie. One sculpted furry skin, arm wings whose
skin hangs from one finger. Faces +x, on all fours, about 5.0 units high at scale 1 (1 unit = 1 m). small wings for the penguin: Wings(..., k=.16)."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap
from sculpt import *
import sculpt, penguin
from penguin import SS, bowtie
C = dict(penguin.PAL['hero'], mem='#24376e', mem2='#ff8f3c', crest='#e8442e', beak='#ff9430', beak2='#2a2430')
nrm = lambda *v: Vector(v).normalized()
SEG = dict(hum=.62, fore=.85, meta=1.40, fing=2.35); NS = dict(hum=6, fore=8, meta=10, fing=22); KEYS = ('hum', 'fore', 'meta', 'fing'); NV, AS, FS = 18, 16, 12
_t = sum(SEG.values()); U = [0.0]; _a = 0.0
for _k in KEYS:
    U += [(_a + SEG[_k] * i / NS[_k]) / _t for i in range(1, NS[_k] + 1)]; _a += SEG[_k]
IK = NS['hum'] + NS['fore'] + NS['meta']; UK = U[IK]; HIP = Vector((-1.02, .24, -.52)); S0 = Vector((.05, .30, 0))
def chain(E, W, K, T, bend):
    p = [S0]
    for a, b, k in ((S0, E, 'hum'), (E, W, 'fore'), (W, K, 'meta')): p += [a.lerp(b, i / NS[k]) for i in range(1, NS[k] + 1)]
    c = (K + T) / 2 + bend; return p + [((1 - t) ** 2) * K + 2 * (1 - t) * t * c + t * t * T for t in [i / NS['fing'] for i in range(1, NS['fing'] + 1)]]
def fold(dx=0.0, dz=0.0, fl=0.0, fing=1.0):
    K = Vector((.22 + dx, .84 + fl * .3, -2.42 + dz)); E = Vector((-.24 + dx * .25, .68 + fl, -.24 + dz * .2)); W = Vector((.10 + dx * .6, .78 + fl * .6, -1.06 + dz * .6)); T = K + Vector((-.62 - dx * .4, .10 + fl * .4, 2.32 - dz * .3)) * fing; ch = chain(E, W, K, T, Vector((-.16, .14, 0)) * fing); f = ch[IK:]; tr = []
    for i, u in enumerate(U):
        if i <= IK: j = (UK - u) / UK * (len(f) - 1); tr.append(f[int(j)].lerp(f[min(int(j) + 1, len(f) - 1)], j - int(j)) + Vector((-.12, .05, 0)) if fing > .5 else ch[i] + Vector((-.10, .02, -.04)))
        else: tr.append(ch[i] + Vector((-.07, .03, 0)))
    return ch, tr, nrm(1, 0, -.35), ('pleat', .035)
def push(lift=.35):
    E, W, K = Vector((.06, .42, -.60)), Vector((.12, .50, -1.44)), Vector((.16, .56, -2.42 - lift)); T = K + Vector((-.5, .14, 2.30)); ch = chain(E, W, K, T, Vector((-.14, .12, 0))); f = ch[IK:]; tr = []
    for i, u in enumerate(U):
        if i <= IK: j = (UK - u) / UK * (len(f) - 1); tr.append(f[int(j)].lerp(f[min(int(j) + 1, len(f) - 1)], j - int(j)) + Vector((-.12, .05, 0)))
        else: tr.append(ch[i] + Vector((-.07, .03, 0)))
    return ch, tr, nrm(1, 0, -.35), ('pleat', .035)
def spread(flap=0.0, sweep=0.0, curl=0.0, bil=.22, fing=1.0):
    E = S0 + nrm(-.22, .96, .10) * SEG['hum']; W = E + nrm(.20, .97, .05) * SEG['fore']; K = W + nrm(.06, 1.0, 0) * SEG['meta']; T = K + nrm(-.42 - sweep / 60, .90, -.02 - curl / 60) * SEG['fing'] * fing; ch = chain(E, W, K, T, Vector((.14, 0, .04)) * fing); tr = []
    for i, u in enumerate(U): sc = 1 + .055 * math.cos(u * 34) * ss(.05, .2, u) * ss(1, .9, u); o = (HIP - S0) * (1 - u) ** 1.2 + Vector((-1.02, 0, 0)) * (4 * u * (1 - u)) ** .8 * sc; tr.append(ch[i] + o * (1 if fing > .5 else ss(UK * 1.1, UK * .5, u) * .6 + .04))
    def bend(ps):
        out = []
        for u, p in zip(U, ps): a = R(flap) * min(1.0, u / .10) * (.8 + .35 * u) + R(curl) * max(0.0, (u - .5) / .5) ** 1.5; out.append(S0 + Matrix.Rotation(a, 3, 'X') @ (p - S0))
        return out
    return bend(ch), bend(tr), nrm(1, .3, 0), ('sail', bil)
AR = [.235, .218, .190, .170, .160, .162, .168] + [.160, .150, .142, .134, .127, .122, .122, .132] + [.126, .112, .104, .098, .093, .090, .088, .090, .098, .115]; FR = [.105] + [.092 * (1 - (i / 22)) ** .75 + .006 for i in range(1, 23)]
def frames(p, ref):
    T = [(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized() if (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).length > 1e-6 else Vector((0, 1, 0)) for i in range(len(p))]; n = (ref - T[0] * ref.dot(T[0])).normalized(); o = []
    for i, t in enumerate(T):
        if i: n = n - t * n.dot(t); n = n.normalized() if n.length > 1e-4 else t.orthogonal().normalized()
        o.append((t, n, t.cross(n)))
    return o
def verts(pose):
    ch, tr, fw, (kind, am) = pose; V = []; Zv = Vector((0, 0, 1))
    for i, ((t, n, b), p) in enumerate(zip(frames(ch[:IK + 1], Zv), ch[:IK + 1])): V += [p + (n * math.cos(k / AS * math.tau) + b * math.sin(k / AS * math.tau) * 1.12) * AR[i] for k in range(AS)]
    for i, ((t, n, b), p) in enumerate(zip(frames(ch[IK:], Zv), ch[IK:])): kn = 1 + (.35 * math.exp(-((i - 7) / .8) ** 2) + .3 * math.exp(-((i - 14) / .8) ** 2)); V += [p + (n * math.cos(k / FS * math.tau) + b * math.sin(k / FS * math.tau)) * FR[i] * kn for k in range(FS)]
    for i, u in enumerate(U):
        for j in range(NV):
            v = j / (NV - 1); p = ch[i].lerp(tr[i], v)
            if kind == 'sail': p = p + Vector((0, 0, am * math.sin(math.pi * v) * (1 - u) ** .5 * min(1, u * 8) + .014 * math.sin(u * 60 + v * 3) * v * ss(.1, .3, u)))
            else: p = p + Vector((am * math.sin(v * 9 + u * 6), am * 1.6 * math.sin(v * 14) * math.sin(math.pi * v), 0))
            V.append(p)
    K = ch[IK]
    for c in range(3):                                                                                       # three small clawed fingers
        d = (fw + Vector((0, (c - 1) * .42, 0))).normalized(); q0 = K + Vector((0, 0, .03))
        for s_, r_ in ((0, .050), (.09, .046), (.17, .044), (.23, .030), (.33, .006)):
            q = q0 + d * s_ - Vector((0, 0, .04 if s_ > .3 else 0)); V += [q + Vector((0, math.cos(k / 8 * math.tau) * r_, math.sin(k / 8 * math.tau) * r_)) for k in range(8)]
    return V
def faces():
    F = []; na = IK + 1; nf = len(U) - IK
    for i in range(na - 1): F += [(i * AS + k, i * AS + (k + 1) % AS, (i + 1) * AS + (k + 1) % AS, (i + 1) * AS + k) for k in range(AS)]
    o = na * AS
    for i in range(nf - 1): F += [(o + i * FS + k, o + i * FS + (k + 1) % FS, o + (i + 1) * FS + (k + 1) % FS, o + (i + 1) * FS + k) for k in range(FS)]
    m = o + nf * FS; m2 = m + len(U) * NV
    for i in range(len(U) - 1): F += [(m + i * NV + j, m + i * NV + j + 1, m + (i + 1) * NV + j + 1, m + (i + 1) * NV + j) for j in range(NV - 1)]
    for c in range(3):
        q = m2 + c * 40
        for r in range(4): F += [(q + r * 8 + k, q + r * 8 + (k + 1) % 8, q + r * 8 + 8 + (k + 1) % 8, q + r * 8 + 8 + k) for k in range(8)]
    return F, m, m2
def memmat():
    """Thin living skin: painted colour, fine stiff fibres, light shines through."""
    m = bpy.data.materials.get('wingskin')
    if m: return m
    m = vmat('wingskin', rough=.45, spec=.35); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); tr = N('ShaderNodeBsdfTranslucent'); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .42; hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.25; hs.inputs['Value'].default_value = 1.7; L(at.outputs['Color'], hs.inputs['Color']); L(hs.outputs[0], tr.inputs[0]); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.use_backface_culling = False; return m
POSE = dict(stepA=lambda: fold(.34), stepB=lambda: fold(-.34), lift=lambda: fold(.05, .32), flare=lambda: fold(0, 0, .38), push=push, spread=spread, up=lambda: spread(46, 0, -14, .14), down=lambda: spread(-34, -6, 16, .30), glide=lambda: spread(8, 6, -8, .24), brake=lambda: spread(58, -16, -22, .34), short=lambda: spread(-20, 0, 0, .05, .06), sfold=lambda: fold(0, 0, 0, .05))
def armfur(n, seed=3):
    """Feathers that ride on the arm: ring position + angle, so every pose can place them. Returns place(pose) -> verts, colour, faces, normals."""
    rs = np.random.RandomState(seed); q = (np.arange(n) + rs.rand(n)) / n; i = q ** 1.15 * (IK - 1.0); a = rs.rand(n) * math.tau; i0 = np.floor(i).astype(int); fr = (i - i0)[:, None]; L_ = (.105 - .050 * q) * rs.uniform(.75, 1.2, n); L_ = L_[:, None]; w = (.0085 if not penguin.FAST else .018) * rs.uniform(.8, 1.2, (n, 1)); lf = .42 * rs.uniform(.6, 1.4, (n, 1)); sw = rs.normal(0, .22, (n, 1)); rad = np.interp(i, range(len(AR)), AR)[:, None]
    def place(pose):
        ch = pose[0][:IK + 1]; fm = frames(ch, Vector((0, 0, 1))); T, Nn, B = [np.array([tuple(x[k]) for x in fm]) for k in range(3)]; p = np.array([tuple(x) for x in ch]); lp_ = lambda X: X[i0] * (1 - fr) + X[i0 + 1] * fr; c, s_ = np.cos(a)[:, None], np.sin(a)[:, None]; N = lp_(Nn) * c + lp_(B) * s_; F = lp_(T) + sw * np.cross(N, lp_(T)); F /= np.linalg.norm(F, axis=1, keepdims=True); P = lp_(p) + (lp_(Nn) * c + lp_(B) * s_ * 1.12) * rad * .97; S = np.cross(N, F); V = []
        for t, wd in ((-.05, 1.0), (.35, .95), (.70, .62)): x = P + F * L_ * t + N * L_ * (lf * t - .5 * lf * t * t); V += [x - S * w * wd, x + S * w * wd]
        V.append(P + F * L_ + N * L_ * lf * .5); return np.stack(V, 1).reshape(-1, 3), N + F * .12
    A, B2_ = np.array(C3(C['back'])), np.array(C3(C['back2'])); m = (.5 + .5 * np.sin(i * 1.3 + 2 * np.cos(a)))[:, None]; col = (A + (B2_ - A) * m * .9) * rs.uniform(.86, 1.15, (n, 1)); sh = np.array([.62, .62, .86, .86, 1., 1., 1.10])[None, :, None]; col = np.clip(col[:, None, :] * sh + np.array([0, 0, 0, 0, .02, .02, .05])[None, :, None], 0, 1).reshape(-1, 3)
    k = np.arange(n)[:, None] * 7; fc = [tuple(x) for x in np.concatenate([k + np.array([[0, 1, 3, 2]]), k + np.array([[2, 3, 5, 4]])]).tolist()] + [tuple(x) for x in (k + np.array([[4, 5, 6]])).tolist()]; return place, col, fc
class Wings:
    """Pair of wings under pivot par. set(f)(name=weight) blends shapes; base shape = folded."""
    def __init__(s, name, par, at=(0, 0, 0), k=1.0, keys=None, fur_n=7000):
        s.e = empty(name, at, par); s.e.scale = (k,) * 3; s.o = {}; s.kb = {}; F, m, m2 = faces(); V0 = verts(fold()); A, B, M1, M2, WH = C3(C['back']), C3(C['back2']), C3(C['mem']), C3(C['mem2']), C3(C['white']); col = []
        for i in range(m): col.append(mix(A, B, .5 + .5 * math.sin(i * 1.7)) if i < (IK + 1) * AS else mix(C3('#3a3140'), M2, .25 * ss((IK + 1) * AS, m, i)))
        for i, u in enumerate(U):
            for j in range(NV):
                v = j / (NV - 1); fb = .5 + .5 * math.sin((u * 1.0 + v * .10) * 210); vn = noise.noise(Vector((u * 14, v * 4, 1))); c = mix(M1, M2, ss(.35, 1.0, v + .35 * vn + .25 * (u - .5)) * .92); c = c * (.80 + .28 * fb) * (1 - .45 * math.exp(-((vn - .1) / .05) ** 2)); col.append(mix(c, M1 * .5, ss(.93, 1, v) * .7))
        col += [C3('#2c2630')] * 120; mf = memmat(); fm = vmat('armskin', rough=.7, spec=.2, fine=.3, fscale=60)
        for sd in (1, -1):
            me = bpy.data.meshes.new(f'{name}{sd}'); fl = lambda V_: [(v.x, v.y * sd, v.z) for v in V_]; me.from_pydata(fl(V0), [], [f if sd > 0 else f[::-1] for f in F]); me.materials.append(fm); me.materials.append(mf); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.polygons.foreach_set('material_index', [int(all(m <= v < m2 for v in p)) for p in F]); at_ = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at_.data.foreach_set('color', np.concatenate([np.clip(np.array(col), 0, 1), np.ones((len(col), 1))], 1).astype('f').ravel())
            o = bpy.data.objects.new(f'mv_{name}{sd}', me); bpy.context.scene.collection.objects.link(o); o.parent = s.e; o.shape_key_add(name='Basis', from_mix=False); s.o[sd] = o; s.kb[sd] = {}
            for k_ in keys or POSE: sk = o.shape_key_add(name=k_, from_mix=False); sk.slider_min = -1; sk.slider_max = 2; sk.data.foreach_set('co', np.array(fl(verts(POSE[k_]())), 'f').ravel()); s.kb[sd][k_] = [sk]; __import__('anim').EXTRA.append((sk, 'value'))
            vg = o.vertex_groups.new(name='skin'); vg.add([m + i * NV + j for i in range(len(U)) for j in range(1, NV)], 1.0, 'REPLACE'); sm = o.modifiers.new('thick', 'SOLIDIFY'); sm.thickness = .034; sm.offset = 0; sm.vertex_group = 'skin'; sm.thickness_vertex_group = 0.0; sm.use_even_offset = False
            pl, fcol, ff = armfur(fur_n if not penguin.FAST else fur_n // 6, 3 + sd); V1, N1 = pl(fold()); mir = np.array([1, sd, 1.]); me = bpy.data.meshes.new(f'{name}f{sd}'); me.from_pydata((V1 * mir).tolist(), [], [f if sd > 0 else f[::-1] for f in ff]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(sculpt.furm()); at_ = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at_.data.foreach_set('color', np.concatenate([fcol, np.ones((len(fcol), 1))], 1).astype('f').ravel()); me.normals_split_custom_set_from_vertices(np.repeat(N1 * mir, 7, 0).tolist())
            o = bpy.data.objects.new(f'mv_{name}f{sd}', me); bpy.context.scene.collection.objects.link(o); o.parent = s.e; o.shape_key_add(name='Basis', from_mix=False)
            for k_ in keys or POSE: sk = o.shape_key_add(name=k_, from_mix=False); sk.slider_min = -1; sk.slider_max = 2; sk.data.foreach_set('co', (pl(POSE[k_]())[0] * mir).astype('f').ravel()); s.kb[sd][k_].append(sk); __import__('anim').EXTRA.append((sk, 'value'))
    def set(s, l=None, r=None, **w):
        for sd, d in ((1, l if l is not None else w), (-1, r if r is not None else w)):
            for k, bs_ in s.kb[sd].items():
                for b in bs_: b.value = d.get(k, 0.0)

class Quetz:
    SH = 2.42; NL = 2.35
    def __init__(s, name='qz', tie=True, n=90000):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', (0, 0, s.SH), s.root); na = R(58); D = Vector((math.cos(na), 0, math.sin(na))); N0 = Vector((.42, 0, .14)); L3 = s.NL / 3; s.nk = [empty(name + '_n0', tuple(N0), s.body)]; Bz = Vector((0, 0, s.SH))
        for i in (1, 2): s.nk.append(empty(f'{name}_n{i}', tuple(D * L3), s.nk[-1]))
        s.neck = s.nk[0]; s.head = empty(name + '_head', tuple(D * L3 + Vector((.02, 0, .04))), s.nk[2]); q0 = Bz + N0; H = q0 + D * s.NL + Vector((.02, 0, .04)); s.H = H
        P = [limb('q', [tuple(Bz + Vector(v)) for v in ((.62, 0, .10), (.40, 0, .04), (.08, 0, .02), (-.40, 0, -.16), (-.92, 0, -.46), (-1.22, 0, -.62), (-1.45, 0, -.74))], [(.20, .22), (.37, .41), (.45, .51), (.41, .45), (.31, .33), (.17, .18), (.03, .03)], None, None, seg=36, n_per=6)]
        P.append(limb('q', [tuple(Bz + Vector((.20, 0, .0))), tuple(q0 + D * .12), tuple(q0 + D * .8), tuple(q0 + D * 1.6), tuple(q0 + D * s.NL), tuple(H + Vector((.10, 0, .02)))], [(.37, .41), (.285, .315), (.200, .215), (.165, .175), (.145, .160), (.11, .12)], None, None, seg=32, n_per=8, up=(1, 0, 0)))
        P += [sphere('q', tuple(H + Vector((.04, 0, .06))), (.27, .175, .20), None, None, 32), limb('q', [tuple(H + Vector(v)) for v in ((-.22, 0, .10), (.10, 0, .10), (.42, 0, .045), (.72, 0, .01))], [(.10, .10), (.155, .165), (.115, .125), (.070, .080)], None, None, seg=28)]
        for sd in (1, -1):
            P.append(sphere('q', tuple(Bz + Vector((.06, .28 * sd, .0))), (.27, .24, .28), None, None, 24)); P.append(sphere('q', tuple(H + Vector((.12, .115 * sd, .10))), (.10, .075, .085), None, None, 24)); h = Bz + Vector((-1.0, .20 * sd, -.50)); P.append(limb('q', [tuple(h + Vector(v)) for v in ((0, 0, .10), (.12, .02 * sd, -.34), (.24, .03 * sd, -.78), (.17, .03 * sd, -1.20), (.05, .03 * sd, -1.78))], [(.23, .26), (.200, .215), (.130, .134), (.085, .085), (.064, .064)], None, None, seg=20, up=(1, 0, 0)))
        for q in P: q.data.materials.clear()
        upd(); SK = vmat('pskin', rough=.85, spec=.08); o = s.skin = melt(name + '_skin', P, .034, 8, SK, s.root); s.legs = {}
        for sd in (1, -1):
            hp = empty(f'{name}_hip{sd}', (-1.0, .20 * sd, -.50), s.body); kn = empty(f'{name}_kn{sd}', (.24, .03 * sd, -.78), hp); an = empty(f'{name}_an{sd}', (-.19, 0, -1.0), kn); s.legs[sd] = (hp, kn, an); s._foot(f'{name}_ft{sd}', an)
        upd(); rg = s.rig = Rig(name, s.root); rg.add(s.body, tuple(Bz + Vector((.35, 0, 0))), tuple(Bz + Vector((-1.2, 0, -.6))), .36)
        for i in range(3): a = q0 + D * (L3 * i + .06); rg.add(s.nk[i], tuple(a), tuple(a + D * (L3 - .10)), (.20, .16, .14)[i])
        rg.add(s.head, tuple(H + Vector((-.06, 0, .06))), tuple(H + Vector((.6, 0, .04))), .17)
        for sd in (1, -1): h = Bz + Vector((-1.0, .20 * sd, -.50)); rg.add(s.legs[sd][0], tuple(h + Vector((.02, 0, -.12))), tuple(h + Vector((.22, .03 * sd, -.70))), .12).add(s.legs[sd][1], tuple(h + Vector((.23, .03 * sd, -.86))), tuple(h + Vector((.05, .03 * sd, -1.74))), .07)
        rg.build(); B1, B2, WH, CR, CH = [C3(C[k]) for k in ('back', 'back2', 'white', 'cream', 'cheek')]; Hn, qn, Dn = np.array(H), np.array(q0), np.array(D); Pp = np.array(Vector((-D.z, 0, D.x)))
        def cf(P):
            P = np.atleast_2d(P); t = ((P - qn) @ Dn); hd = (t > s.NL - .12); c = np.tile(B1, (len(P), 1)); bx = np.interp(P[:, 0], (-1.4, -.9, -.4, .1, .45), (-.72, -.46, -.16, .02, .06)) + s.SH; isn = (t > .12) & (P[:, 0] > .2) & ~hd; u = np.where(isn, -(((P - qn) @ Pp)) / .16, (bx - P[:, 2]) / .36); nn = np.sin(P[:, 0] * 21 + 3 * np.sin(P[:, 2] * 9)) * .06
            c = c + (B2 - B1) * SS(.1, -.8, u)[:, None] * .85; w = np.tile(WH, (len(P), 1)); w = w + (CR - WH) * np.where(isn, SS(.1, .7, t / s.NL), SS(.1, .5, P[:, 0]))[:, None] * .95; c = c + (w - c) * (SS(.02, .30, u + nn) * (P[:, 2] > s.SH - .95))[:, None]
            h = P - Hn; e = np.hypot((h[:, 0] + .10) / .15, (h[:, 2] - .0) / .16); ck = SS(1.1, .8, e) * SS(.08, .11, np.abs(P[:, 1])) * (hd | (t > s.NL - .35)); c = c + (np.tile(B1 * 1.1, (len(P), 1)) - c) * (hd & (h[:, 2] > -.13))[:, None]; c = c + (CH - c) * ck[:, None]; return c + (C3(C['foot']) - c) * SS(.80, .70, P[:, 2])[:, None]
        P_ = co(o); c = cf(P_); at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(c * .8, 0, 1), np.ones((len(c), 1))], 1).astype('f').ravel()); rg.bind(o, 5)
        def fl(P): t = (P - qn) @ Dn; f = np.where((t > .1)[:, None] & (P[:, 2] > q0.z)[:, None], -Dn, np.array([-1, 0, -.5])); hd = t > s.NL - .05; f = np.where(hd[:, None], np.array([-1, 0, .10]), f); return np.where((P[:, 2] < s.SH - .75)[:, None], np.array([0, 0, -1.]), f)
        ln = lambda P: .080 + .040 * SS(.15, .5, P[:, 0]) * SS(s.SH + .6, s.SH - .1, P[:, 2]) - .034 * ((P - qn) @ Dn > s.NL - .1) - .025 * (P[:, 2] < s.SH - 1.2); kp = lambda P: ~((P[:, 0] > H.x + .46)) & (P[:, 2] > .72)
        f, rp = fur(name + '_fur', o, cf, fl, n if not penguin.FAST else n // 7, ln, .0075 if not penguin.FAST else .018, .42, kp, clump=.055); rg.bind(f, 5, P=rp); s.fur = f; s.wings = Wings(name + '_w', s.body, (0, 0, 0), 1.0); s._head(); s.tie = bowtie(name + '_tie', s.nk[1], (.195, 0, -.10), .33, C['tie'], (0, R(-8), 0)) if tie else None
    def _foot(s, nm, par):
        SK = scales('foot4', big=150, small=320, rough=.42, bump=.45, coat=.15, dark=.72); O = C3(C['foot']); ps = [sphere('t', (0, 0, -.02), (.075, .062, .055), None, None, 18)]; tp = []
        for k in range(4): a = R((k - 1.5) * 19); d = Vector((math.cos(a), math.sin(a), 0)); ps.append(limb('t', [(-.02, 0, -.04), tuple(d * .16 + Vector((0, 0, -.075))), tuple(d * .30 + Vector((0, 0, -.10)))], [(.042, .036), (.034, .030), (.022, .018)], None, None, seg=14)); tp.append((d * .30 + Vector((0, 0, -.10)), d))
        for p in ps: p.data.materials.clear()
        upd(); o = melt(nm, ps, .013, 5, SK, par); paint(o, lambda p: O * (1 + .12 * noise.noise(p * 20)) * (.6 + .4 * ss(-.13, -.06, p.z)))
        for i, (q, d) in enumerate(tp): limb(f'{nm}c{i}', [tuple(q - d * .02), tuple(q + d * .04 + Vector((0, 0, .008))), tuple(q + d * .09 - Vector((0, 0, .022)))], [(.018, .018), (.014, .014), (.002, .002)], pbr('claw4', '#2c2630', rough=.3, spec=.5), par, seg=12)
    def _head(s):
        h = s.head; nm = s.name; BK = vmat('beak4', rough=.26, spec=.55, fine=.14, fscale=90, trans=.05); O, D_ = C3(C['beak']), C3(C['beak2']); hd = s.hd = {}; hd['bill'] = bl = empty(nm + '_bill', (0, 0, 0), h)
        u = limb(nm + '_u', [(.30, 0, .055), (.70, 0, .020), (1.15, 0, -.012), (1.60, 0, -.045), (1.95, 0, -.080)], [(.125, .130), (.090, .092), (.058, .062), (.030, .036), (.003, .006)], BK, bl, seg=44, n_per=12); lz = lambda x: float(np.interp(x, (.3, .7, 1.15, 1.6, 1.95), (-.045, -.045, -.055, -.070, -.086)))
        for v in u.data.vertices: v.co.z = max(v.co.z, lz(v.co.x))
        paint(u, lambda p: mix(O * (1 + .10 * noise.noise(p * 14)), D_, max(ss(.02, .10, p.z - .02 + .05 * (p.x - .3)) * .92, ss(1.62, 1.80, p.x))))
        for sd in (1, -1): sphere(f'{nm}_nos{sd}', (.66, .078 * sd, .045), (.045, .012, .014), pbr('nostril', '#2a1512', rough=.45), bl, 16, rot=(0, R(6), R(-5 * sd)))
        j = hd['jaw'] = empty(nm + '_jaw', (.10, 0, -.075), h); lo = limb(nm + '_lo', [(-.06, 0, .0), (.30, 0, .0), (.80, 0, .008), (1.35, 0, .002), (1.80, 0, -.004)], [(.125, .062), (.115, .055), (.075, .040), (.035, .024), (.005, .004)], BK, j, seg=36, n_per=12); MCo = C3('#a83348'); tz = lambda x: float(np.interp(x, (-.1, .3, .8, 1.35, 1.8), (.02, .030, .026, .014, -.002)))
        for v in lo.data.vertices: v.co.z = min(v.co.z, tz(v.co.x))
        paint(lo, lambda p: MCo if p.z > tz(p.x) - .003 and abs(p.y) < .8 * float(np.interp(p.x, (-.1, .3, .8, 1.35, 1.8), (.12, .11, .072, .033, .003))) else mix(O, D_, ss(1.45, 1.62, p.x))); t = hd['tongue'] = empty(nm + '_tg', (.0, 0, .035), j); limb(nm + '_tgm', [(0, 0, 0), (.35, 0, .008), (.75, 0, .0)], [(.065, .018), (.060, .020), (.008, .006)], pbr('tongue4', '#f28a98', rough=.3, spec=.55), t, seg=22)
        V_, F_, C_ = [], [], []; n, m = 40, 14; A, B = C3(C['crest']), C3(C['cream'])                          # sail crest on the head, thick rim
        for sd in (1, -1):
            for i in range(n + 1):
                t = i / n; bx = -.24 + .72 * t; bz_ = .215 - .16 * max(0, t - .35) ** 1.2 - .10 * max(0, .25 - t); H_ = .30 * math.sin(math.pi * min(1, t * .92 + .06)) ** .8 * (1 - .35 * t)
                for k in range(m + 1): w = k / m; V_.append((bx - .16 * w * (1 - t * .6), sd * (.034 * (1 - w) ** .7 + .007) * math.sin(math.pi * (.04 + .92 * t)) ** .5, bz_ - .03 + H_ * w)); C_.append(mix(mix(A, B, .5 + .5 * math.sin(t * 34 + w * 2)) if .5 < w < .9 else A, A * .35, ss(.88, 1, w)))
        q = (n + 1) * (m + 1); F_ = [(i * (m + 1) + k, (i + 1) * (m + 1) + k, (i + 1) * (m + 1) + k + 1, i * (m + 1) + k + 1) for i in range(n) for k in range(m)]; F_ = [f[::-1] for f in F_] + [tuple(q + v for v in f) for f in F_] + [(i * (m + 1) + m, (i + 1) * (m + 1) + m, q + (i + 1) * (m + 1) + m, q + i * (m + 1) + m) for i in range(n)]; s.crest = raw('mv_' + nm + '_crest', V_, F_, C_, vmat('crest4', rough=.42, spec=.4, trans=.12, fine=.2, fscale=30), h)
        hd['eyes'] = []; hd['brows'] = []
        for sd in (1, -1):
            e = eye(f'{nm}_eye{sd}', h, .088, sd, C['iris'], C['lid'], '#141a2c', turn=44); e['root'].location = (.155, .118 * sd, .135); hd['eyes'].append(e)
            w = empty(f'{nm}_brow{sd}', (.18, .118 * sd, .245), h); b = limb(w.name + '_m', [(-.05, .042 * sd, -.012), (-.005, .016 * sd, .008), (.032, -.032 * sd, .002)], [(.006, .006), (.014, .012), (.006, .006)], furm(), w, seg=14); paint(b, lambda p: C3(C['cream']) * .95); hd['brows'].append(w)

def Q(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, dz=0, dx=0, np_=0, ny=0, nc=0, hp=0, hy=0, hr=0, wing=None, wl=None, wr=None, hip=0, knee=0, ank=0, s=1.0, bs=1.0, hs=1.18, roll3=None, idle=1.0, seed=1, tie=0, **fc):
    """np_ whole neck pitch (+ down/forward), nc extra curl, ny neck yaw, spread over three joints; wing = dict of shape weights; hip/knee number or (left, right)."""
    from anim import nz; from pact import pface
    i = idle; two = lambda v: v if isinstance(v, tuple) else (v, v); d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)) if roll3 is None else tuple(R(v) for v in roll3); d.root.scale = (s,) * 3; d.body.location = (dx, 0, d.SH + dz + i * .012 * math.sin(f * .15)); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = (bs,) * 3
    for k, e in enumerate(d.nk): e.rotation_euler = (0, R(np_ / 3 + nc * (k - 1) + i * .8 * nz(f, .05, seed + k)), R(ny / 3 + i * .8 * nz(f, .045, seed + 3 + k)))
    d.head.scale = (hs,) * 3; d.head.rotation_euler = (R(hr + i * 1.5 * nz(f, .04, seed + 7)), R(hp + i * 1.5 * nz(f, .05, seed + 8)), R(hy + i * 2 * nz(f, .045, seed + 9))); d.wings.set(wl, wr, **(wing or {})); hi, kn, an = two(hip), two(knee), two(ank)
    for k, sd in enumerate((1, -1)): a, b, c = d.legs[sd]; a.rotation_euler = (0, R(hi[k]), 0); b.rotation_euler = (0, R(kn[k]), 0); c.rotation_euler = (0, R(an[k] - hi[k] - kn[k] - p), 0)
    if d.tie: d.tie[0].rotation_euler = (R(tie + 4 * i * nz(f, .1, seed + 11)), R(-8), 0)
    pface(d.hd, f, seed=seed, bz=(.18, .245), **{**dict(jaw=1), **fc})
