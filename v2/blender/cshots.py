"""New script, new scenes (c1-c10). Same hero, set, acting layer and camera as before; every move sits on a spoken word."""
import sys, os
from pshots import *
import numpy as np
import jungle2
from pack import Raptor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def words(C, s):
    """Frames of the words, in order of appearance: 'grows grows:2 stops' -> [7, 24, 44]."""
    out = []
    for q in s.split():
        w, _, n = q.partition(':'); f = C.wt(w, int(n or 1), -999); assert f != -999, (C.id, q); out.append(f)
    return out


def begin(C, x=0.0, y=0.0, hd=-30, seed=1):
    ter = world(); blur(); p = hero(ter, C.id, x, y, hd)
    return C.N, ter, p, act(p, C.id, C.N, seed)


def finish(a, ter, r=0.6, idle=1.0):
    a.idle(idle); a.bake(gz(ter)); clear_path(a, r)


def text3d(name, txt, size, loc, mat, parent=None, rot=(0, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = size * .02
    cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Inter-Black.otf'), check_existing=True)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat)
    o.location, o.rotation_euler = loc, rot; o.parent = parent
    return o


def beg(a, f0, f1, amp=1.0):
    """Begging face: crouches, huge wet eyes, head tilts one way then the other, wings flutter low like a chick's."""
    a.tr('bz', [(f0, 0), (f0 + 5, -0.03 * amp)]); a.tr('bp', [(f0, 0), (f0 + 5, -10 * amp)]); a.tr('sq', [(f0, 0), (f0 + 5, -0.10)])
    a.tr('lid', [(f0, 0), (f0 + 4, -0.42)]); a.tr('es', [(f0, 0), (f0 + 4, 0.14 * amp)]); a.tr('cx', [(f0, 0), (f0 + 4, 24), (f1, 24), (f1 + 3, 0)]); a.tr('ws', [(f0, 0), (f0 + 4, 26)]); a.osc('wf', f0 + 2, f1, 13, 4); a.osc('sq', f0 + 3, f1, 0.05, 8)


# ====================================================================== 1 crash, then he begs
def S_c1_early(C):
    import warp1
    real, C.N = C.N, warp1.OLD_N
    _crash(C); C.N = real
    assert warp1.B[-1] == real - 1, ('warp1.py must end on the last frame', real)
    for a in bpy.data.actions:
        for fc in a.fcurves:
            K = fc.keyframe_points; co = [0.0] * (2 * len(K)); K.foreach_get('co', co)
            for i in range(0, len(co), 2): co[i] = warp1.g(co[i])
            K.foreach_set('co', co); fc.update()


def _crash(C):
    """Hangs in the air, looks down, dives head first, STUCK with his legs kicking, yanks out, lands on 'early', shakes it off,
    struts over like any pigeon in any park, begs into the lens."""
    N = C.N; ter = world(); blur()
    HD, TURN, FAR = -30, 58, 0.34
    p = hero(ter, 'c1_early', hd=HD); p.stance.parent = p.body; p.stance.location = (0, 0, 0)
    x0, y0, g0 = place_on(ter, 0, 0); fw = Vector((math.cos(R(HD)), math.sin(R(HD)), 0)); gd = Vector((math.cos(R(HD + TURN)), math.sin(R(HD + TURN)), 0))
    FI, FP, FL, BK = 27, 60, 70, 0.30
    gl = place_on(ter, x0 - fw.x * BK, y0 - fw.y * BK)[2]
    S0, S1 = 92, 123                                                       # the strut
    zs = {0: 1.70, 5: 1.72, 10: 1.70, 13: 1.70}
    for f in range(14, FI): zs[f] = 1.70 - 4.9 * ((f - 13) / 24.0) ** 2
    zs.update({FI: 0.015, 28: -0.02, 31: 0.015, 50: 0.015, 53: 0.03, 56: 0.0, 59: -0.015, 60: 0.08, 62: 0.17, 65: 0.22, 68: 0.12, FL: 0.0})
    back = lambda f: BK * max(0.0, min(1.0, (f - 59) / 11.0))
    gone = lambda f: FAR * max(0.0, min(1.0, (f - S0) / float(S1 - S0)))
    spot = lambda f: (x0 - fw.x * back(f) + gd.x * gone(f), y0 - fw.y * back(f) + gd.y * gone(f))
    for f, z in zs.items():
        b = back(f); key(p.root, 'location', f, (x0 - fw.x * b, y0 - fw.y * b, g0 + (gl - g0) * b / BK + z), 'LINEAR' if 13 <= f < 31 or f >= 59 else 'BEZIER')
    for f in range(S0, S1 + 1):
        x, y = spot(f); key(p.root, 'location', f, (x, y, place_on(ter, x, y)[2] + .006 * abs(math.sin((f - S0) / 5 * math.pi))), 'LINEAR')
    for f, h in ((0, HD), (87, HD), (96, HD + TURN + 5), (101, HD + TURN)): key(p.root, 'rotation_euler', f, (0, 0, R(h)))
    B = p.body
    body = [(0, -5), (5, 0), (10, -15), (13, -8), (17, 12), (21, 50), (24, 80), (26, 96), (27, 100), (28, 104), (31, 94), (35, 101), (38, 97), (41, 103), (44, 99), (50, 100), (53, 91), (56, 97),
            (59, 105), (60, 70), (62, 25), (65, -8), (70, 5), (72, 15), (76, -6), (80, 0), (92, 0), (96, 7), (106, 4), (116, 7), (123, 3), (128, -12), (134, -7), (140, -13), (148, -9)]
    roll = {28: 0, 34: 5, 38: -6, 42: 6, 46: 0, 53: -4, 57: 3, 60: 0, 88: 0, 97: 5, 102: -5, 107: 5, 112: -5, 117: 5, 123: 0, 131: 3, 140: -3, 148: -3}
    bf, bv = [f for f, _ in body], [v for _, v in body]; rf, rv = sorted(roll), [roll[k] for k in sorted(roll)]
    pitch = lambda f: float(np.interp(f, bf, bv))
    for f in sorted(set(bf) | set(roll)): key(B, 'rotation_euler', f, (R(float(np.interp(f, rf, rv))), R(pitch(f)), 0), 'LINEAR' if 17 <= f < 28 else 'BEZIER')
    neck = [(0, 0), (3, 4), (6, 16), (10, -15), (14, -10), (18, 10), (22, 32), (25, 52), (27, 60), (58, 60), (61, 45), (63, 20), (67, -10), (70, 0), (74, 25), (78, -15), (83, 0), (91, 0)]
    neck += [(S0 + 2 + 5 * k + d, v) for k in range(6) for d, v in ((0, 26), (3, -10))] + [(127, -8), (132, -16), (140, -12), (148, -17)]          # pigeon head-bob
    for f, a in neck: key(p.neck, 'rotation_euler', f, (0, R(a), 0))
    look = [(0, 0, 0, 0), (2, 5, 0, 0), (6, 38, 0, 0), (8, 40, 0, 0), (11, -10, 26, 0), (14, 0, 22, 0), (18, 8, 10, 0), (24, 0, 0, 0), (59, 0, 0, 0), (63, 20, 0, 0), (67, -15, 0, 0), (70, 10, 0, 0), (74, 25, 0, 0),
            (76, 0, -28, 20), (78, 0, 30, -20), (80, 0, -22, 14), (82, 0, 16, -8), (85, 0, 22, 0), (91, -2, 34, 0)]
    look += [(S0 + 2 + 5 * k + d, v, 6, 0) for k in range(6) for d, v in ((0, -24), (3, 8))] + [(126, 4, 8, 0), (130, 0, 10, 24), (137, 0, 8, 26), (141, 0, 8, -22), (148, -2, 8, -26)]
    for q in look: p.look(*q)
    for f in range(0, 9, 2): p.wing(f, 48 if (f // 2) % 2 == 0 else -42, 80)
    for f, fl, sp in ((10, 62, 85), (14, 60, 82), (18, 72, 78), (22, 42, 60), (25, 20, 36), (27, 15, 25), (29, 0, 85), (32, 42, 80), (36, 5, 70), (39, 20, 74), (43, 4, 70), (47, -20, 80), (50, -20, 80), (53, -36, 78), (56, -18, 80), (59, -8, 82), (61, -50, 85),
                      (64, 50, 85), (67, 66, 85), (70, 70, 82), (74, -10, 42), (76, 22, 30), (78, 4, 34), (80, 14, 18), (84, 0, 0), (123, 0, 0)): p.wing(f, fl, sp)
    for k, f in enumerate(range(127, 149, 2)): p.wing(f, 30 if k % 2 else 6, 34)
    for f, a, b in ((0, 18, -18), (3, -16, 18), (6, 16, -14), (10, 0, 0), (13, -15, -8), (17, 18, 26), (21, 46, 56), (24, 74, 80), (27, 82, 74), (29, 58, 66), (32, 108, 98), (35, 88, 94), (37, 52, 110), (39, 110, 54), (41, 54, 108), (43, 108, 56), (46, 82, 86),
                    (48, 82, 70), (50, 82, 88), (54, 38, 44), (59, 25, 20), (62, -10, 6), (65, 18, 10), (69, -10, -14)): p.leg(f, a, b)
    for sd, (piv, ft) in p.legs.items():
        for f, x, z in ((0, 0.0, 1.0), (13, 0.0, 1.0), (24, -0.07, 1.35), (30, -0.09, 1.6), (56, -0.09, 1.6), (61, -0.03, 1.2), (67, 0.0, 1.0)):
            key(piv, 'location', f, (x, 0.04 * sd, -0.06)); key(piv, 'scale', f, (1, 1, z))
    for f in [q for q in bf if q >= 72 and not S0 < q < S1] + list(range(S0, S1 + 1, 2)):
        s = 24 * math.sin((f - S0) / 10 * math.tau) if S0 <= f <= S1 else 0; p.leg(f, -pitch(f) + s, -pitch(f) - s)
    for f, a in ((0, 0), (10, -12), (16, 6), (22, -24), (27, -30), (30, 26), (34, -14), (38, 12), (42, -10), (46, 8), (50, -4), (55, 14), (59, -10), (62, 30), (67, -18), (72, 24), (77, -12), (82, 4), (92, 0), (98, 10), (104, -8), (110, 10), (116, -8), (124, 0), (130, -22), (136, -8), (142, -24), (148, -14)):
        key(p.fan, 'rotation_euler', f, (0, R(a), 0))
    for f, z in ((0, 1.0), (10, 1.0), (17, 1.02), (21, 1.08), (26, 1.15), (27, 1.0), (28, 0.80), (31, 1.06), (35, 1.0), (50, 1.0), (53, 1.06), (59, 0.84), (61, 1.18), (66, 1.0), (70, 0.96), (72, 0.74), (76, 1.09), (80, 0.985), (84, 1.0), (123, 1.0), (128, .84), (133, .93), (138, .85), (143, .93), (148, .86)):
        q = 1 / math.sqrt(z); key(p.size, 'scale', f, (q, q, z), 'LINEAR' if 26 <= f < 28 else 'BEZIER')
    for f, v in ((0, 0.45), (6, 0.35), (8, 0.35), (10, 0.0), (24, 0.0), (26, 1.0), (84, 1.0), (86, 0.05), (93, 0.1), (96, 0.4), (108, .4), (110, 1), (112, .4), (124, 0.4), (127, 0.0), (138, 0.0), (140, 1), (142, 0), (148, 0.0)): p.lid(f, v)
    for f, k in ((0, 1), (8, 1), (11, 1.24), (24, 1.24), (27, 1.0), (84, 1.0), (86, 1.24), (91, 1.1), (100, 1.0), (123, 1.0), (128, 1.16), (148, 1.16)): p.eye_size(f, k)
    for f, k in ((84, 0), (90, 14), (124, 14), (128, 24), (148, 24)):
        for g, sd in zip(p.gaze, (1, -1)): key(g, 'rotation_euler', f, (0, 0, R(-k * sd)))
    crater(ter, x0, y0, 0.18, FI); burst(ter, x0, y0, FI, n=170, seed=1, big=24); dust(ter, x0, y0, FI, seed=2)
    burst(ter, x0, y0, FP, n=70, up=(1.0, 2.4), out=(0.05, 0.4), r0=0.07, seed=3, big=6); dust(ter, x0 - fw.x * BK, y0 - fw.y * BK, FL + 1, n=30, spread=0.16, seed=4)
    # a sod clod with a sprout stays on his head like a hat
    soil, grs = pbr('clod_soil', '#5d3b22', rough=1.0), pbr('clod_green', '#7fae3a', rough=0.8); e = empty('clod_a', (-0.004, 0, 0.066), p.head)
    displace_mesh(sphere('clod_a_m', (0, 0, 0), (0.034, 0.03, 0.017), soil, e, 14), 0.008, 40, 3)
    for k, (a, l) in enumerate(((-0.45, 0.05), (0.1, 0.065), (0.5, 0.045))): cone(f'clod_a_g{k}', 0.006, 0.0, l, (0.006 * (k - 1), 0, 0.01), grs, e, 5, rot=(a, a * 0.5, 0))
    key(e, 'scale', FP - 1, (0.001,) * 3, 'CONSTANT'); key(e, 'scale', FP, (1, 1, 1), 'CONSTANT')
    zf, zv = sorted(zs), [zs[k] for k in sorted(zs)]
    def look_at(f):
        fall = float(np.interp(f - 1.5, zf, zv)) + 0.25; u = max(0.0, min(1.0, (f - 20) / 7.0))
        z = fall * (1 - u) + 0.29 * u if f < 60 else float(np.interp(f, (60, 65, 70, 74, 85, 92, 122, 130, 148), (0.29, 0.42, 0.30, 0.24, 0.27, 0.27, 0.25, 0.29, 0.31)))
        b = float(np.interp(f, (0, 12, 21, 27, 58, 70, 84, 92), (-0.03, -0.04, -0.10, -0.01, 0, 0.14, 0.22, 0.26))); k = gone(f) + .07 * max(0, min(1, (f - 88) / 12))
        return (x0 - fw.x * b + gd.x * k, y0 - fw.y * b + gd.y * k, g0 + z)
    A = HD
    path_cam(C, [(0, A + 34, 0.76, 0.02), (10, A + 42, 0.70, 0.04), (16, A + 58, 0.90, 0.05), (27, A + 84, 1.06, 0.0), (42, A + 80, 0.96, -0.02), (59, A + 74, 0.86, -0.04), (66, A + 62, 1.02, 0.0), (76, A + 54, 0.86, 0.02), (88, A + 60, 0.84, 0.0),
                 (100, A + 74, 0.98, -0.04), (112, A + 88, 0.92, -0.06), (122, A + 82, 0.78, 0.0), (130, A + 68, 0.62, 0.08), (148, A + 62, 0.54, 0.10)], look_at, shakes=((FI, 0.022, 8), (FL + 1, 0.010, 6)))


# ====================================================================== 2 two big heads slide in behind him
def rex(name, ter, xy, hd, s, pal='rust'):
    x, y = xy; z = place_on(ter, x, y)[2]; r = Raptor(name, (x, y, z), hd, s, pal); r.xyz = (x, y, z); r.hd = hd
    return r


def rex_move(r, N, fwd, up, roll=0, bp=0, npit=0, nyaw=0, hr=0, hp=0, hy=0, jaw=0, seed=0):
    h = R(r.hd); x, y, z = r.xyz; q = lambda v: np.broadcast_to(np.asarray(v, float), (N,)); fwd, up = q(fwd), q(up)
    v_ = np.gradient(gauss(fwd, 1.0)); ph = np.cumsum(np.abs(v_)) / (.62 * r.k * .17 * 2); gait = np.clip(np.abs(v_) / (.02 * r.k * .17 * 2), 0, 1)
    fcurves(r.root, 'location', np.stack([x + math.cos(h) * fwd, y + math.sin(h) * fwd, z + up + gait * np.abs(np.sin(ph * np.pi * 2)) * .012 * r.k], 1))
    for sd, (piv, ft) in r.legs.items():
        w = 30 * gait * np.sin((ph + (.5 if sd < 0 else 0)) * np.pi * 2); fcurves(piv, 'rotation_euler', np.radians(np.stack([w * 0, -w, w * 0], 1))); fcurves(ft, 'rotation_euler', np.radians(np.stack([w * 0, w * .8, w * 0], 1)))
    for i_, e_ in enumerate([r.tail] + r.tail_segs): fcurves(e_, 'rotation_euler', np.radians(np.stack([w * 0, NZ(N, 4, 23, seed + i_), NZ(N, 11, 27, seed + .6 * i_)], 1)))
    f3 = lambda o, a, b, c: fcurves(o, 'rotation_euler', np.radians(np.stack([q(a), q(b), q(c)], 1)))
    f3(r.body, q(roll) + NZ(N, 3, 26, seed + 1), q(bp) + NZ(N, 2, 21, seed + 2), 0); f3(r.neck, 0, npit, q(nyaw) + NZ(N, 5, 33, seed + 3)); f3(r.head, q(hr) + NZ(N, 3, 19, seed + 4), q(hp) + NZ(N, 3, 17, seed + 5), q(hy) + NZ(N, 5, 29, seed + 6))
    f3(r.jaw, 0, np.clip(q(jaw), 0, 50), 0)


def drool(r, N, f0, x=.092, y=.012, L=.075, sd=''):
    m = pbr('drool', '#dff2f4', rough=.08, spec=.8); e = empty(r.name + '_drool' + sd, (x, y, -.006), r.jaw)
    limb_ = cone(e.name + '_m', .0010, .0030, 1.0, (0, 0, -1.0), m, e, 10); d = sphere(e.name + '_d', (0, 0, -1.0), (.0042,) * 3, m, e, 12)
    v = T(N, (f0, .006), (f0 + 10, L * .5), (f0 + 26, L), (N, L * 1.15)) + NZ(N, .004, 9, 2)
    fcurves(limb_, 'scale', [[1, 1, -max(.001, q)] for q in v]); fcurves(limb_, 'location', [[0, 0, 0]] * N); fcurves(d, 'location', [[0, 0, -max(.001, q)] for q in v])
    return e


def S_c2_locals(C):
    N, ter, p, a = begin(C, seed=2)
    lo, lk, hi, li, br = words(C, 'locals look him like bread')
    beg(a, -6, hi - 1, .8); a.tr('bz', [(hi - 2, 0), (hi + 1, .024)]); a.tr('bp', [(hi - 2, 0), (hi + 1, 9)]); a.tr('ws', [(hi - 2, 0), (hi + 1, -26)]); a.tr('es', [(hi - 2, 0), (hi + 2, -.16)])
    a.look(0, 6, 0, 3, 16); a.look(lk - 2, 8, 0, 4, -14); a.look(hi, 20, -4, 3); a.look(li, 78, -20, 9, 6); a.step('hd', li + 1, 20, 8)                       # slow look back over the shoulder
    a.look(br + 1, 4, 6, 4); a.step('hd', br, -20, 5); a.tr('es', [(br, 0), (br + 3, .34), (N, .26)]); a.tr('lid', [(br, 0), (br + 2, -.42)]); a.tr('cx', [(br, 0), (br + 4, 20)]); a.tr('sq', [(br, 0), (br + 2, .20), (br + 5, -.12), (N, -.14)]); a.tr('nz', [(br + 3, 0), (br + 5, .022), (br + 8, -.020), (br + 11, 0)]); a.pulse('np', br + 4, 16, 2, 0, 3)                       # gulp
    a.tremble(li + 3, N + 6, .9, 4); finish(a, ter)
    K = 2.15; x, y, _ = at(a, 0, -1.12, -.42); r1 = rex('lurker', ter, (x, y), a.HD[0] + 20, K * 1.08, 'rust'); x, y, _ = at(a, 0, -1.12, .46); r2 = rex('lurker2', ter, (x, y), a.HD[0] - 22, K * .96, 'olive'); x, y, _ = at(a, 0, -1.72, .02); r3 = rex('lurker3', ter, (x, y), a.HD[0], K * 1.2, 'ash')
    rex_move(r1, N, T(N, (0, -.75), (lo + 8, .04), (li, .12), (N, .22)), 0, hr=T(N, (hi, 0), (li + 4, 15), (N, 11)), bp=T(N, (0, -4), (li, 8), (N, 15)), npit=T(N, (0, -8), (li, 6), (N, 16)), hp=T(N, (0, 8), (li, 14), (N, 10)), jaw=T(N, (lo + 6, 3), (lo + 11, 26), (li, 14), (br - 2, 12), (br + 2, 38), (N, 26)), seed=1)
    rex_move(r2, N, T(N, (6, -.85), (lk + 6, .02), (N, .18)), 0, hr=T(N, (hi, 0), (li + 6, -17), (N, -11)), bp=T(N, (0, -4), (li, 8), (N, 14)), npit=T(N, (0, -6), (li, 7), (N, 16)), hp=T(N, (0, 8), (li, 14), (N, 10)), jaw=T(N, (lk + 3, 3), (lk + 8, 24), (li + 4, 12), (br, 16), (br + 5, 36), (N, 24)), seed=7)
    rex_move(r3, N, T(N, (0, -.5), (hi, .0), (N, .16)), T(N, (0, -.2), (lk, .0)), hr=T(N, (li, 0), (br, 9), (N, -6)), npit=T(N, (0, -22), (N, -10)), hp=T(N, (0, 24), (N, 22)), jaw=T(N, (li, 4), (br + 1, 8), (br + 5, 30), (N, 22)), seed=4)
    drool(r1, N, lo + 9); drool(r2, N, lk + 8, L=.06)
    mid = lambda f: tuple(Vector(at(a, 0, -.55, 0)) + V(0, 0, .56))
    hero_cam(a, [(0, 10, .62, .06, .27, .06, 32), (lo + 8, 6, 1.24, -.06, .34, 0, 30), (hi, -2, 1.34, -.08, .34, 0, 30), (li + 8, -8, 1.26, -.08, .34, 0, 30), (br, -4, .98, -.02, .34, .05, 32), (N, 2, .62, .0, .34, .1, 37)],
             extra=[(mid, [(0, .15), (lo + 6, .55), (li + 4, .55), (br + 3, .22), (N, .05)])])


# ====================================================================== 3 grows, grows, stops at turkey; Hollywood zooms
def S_c3_size(C):
    N, ter, p, a = begin(C, seed=3)
    g1, g2, st, tu, th, vr, ho, zo, inn = words(C, "grows grows:2 stops turkey real velociraptor hollywood zoomed in")
    a.look(1, 10, 10, 3); a.tr('lid', [(0, 0), (g1 - 3, .55), (g1, .55), (g1 + 2, -.42), (g1 + 9, 0), (g2 - 3, .55), (g2, .55), (g2 + 2, -.42), (g2 + 12, -.1)])
    for f, to, q in ((g1, 1.85, .2), (g2, RAPTOR_S, .26)):
        a.tremble(f - 6, f, 1.4, 3); a.tr('sq', [(f - 6, 0), (f - 1, -.2), (f + 2, q), (f + 6, -.09), (f + 11, .02), (f + 15, 0)]); a.tr('bz', [(f - 6, 0), (f - 1, -.04), (f + 1, 0)]); a.grow(f, to, 4, 1.16, 7)
        a.pulse('ws', f, 82, 2, 3, 6); a.pulse('wf', f, 50, 2, 3, 5); a.pulse('hp', f, -20, 2, 3, 5)
    a.look(g1 + 8, 26, 22, 4); a.look(g2 + 7, -24, 20, 4)
    # third push: strains, shakes, one leg up ... nothing happens
    a.look(st - 6, 0, -4, 4); a.tr('sq', [(st - 7, 0), (st + 3, -.17), (tu - 7, -.19), (tu - 4, .05), (tu + 2, -.05), (tu + 6, 0)]); a.tr('bz', [(st - 7, 0), (st + 3, -.018), (tu - 7, -.022), (tu - 3, 0)]); a.tr('lid', [(st - 7, 0), (st - 3, .5), (tu - 8, .55), (tu - 5, -.3), (tu + 3, .22), (vr, .2)])
    a.tremble(st - 4, tu - 6, 2.6, 3); a.tr('ws', [(st - 5, 0), (st, 60), (tu - 8, 70), (tu - 3, 0)]); a.tr('wf', [(st - 5, 0), (st, -30), (tu - 8, -36), (tu - 3, 0)]); a.osc('wf', st, tu - 7, 10, 4)
    a.tr('np', [(tu - 5, 0), (tu + 3, 24), (th, 22), (th + 6, 0)]); a.tr('hp', [(tu - 5, 0), (tu + 3, -12), (th, -10), (th + 6, 0)]); a.look(tu - 3, 14, 20, 4); a.look(tu + 9, 30, 0, 4)                       # looks at himself, then at us
    a.look(th + 2, 22, 2, 4); a.tr('bp', [(th, 0), (th + 6, -11), (vr + 14, -11), (ho, 0)]); a.tr('ws', [(vr - 2, 0), (vr + 3, 46), (vr + 14, 44), (ho, 0)]); a.osc('wf', vr, ho, 14, 9); a.tr('hr', [(th, 0), (vr, 10), (ho - 3, 10), (ho + 1, 0)])
    a.look(ho + 1, -46, -6, 4); a.look(zo + 1, -44, -26, 3); a.look(inn + 2, -40, -44, 3); a.tr('lid', [(ho, 0), (ho + 3, -.2), (inn + 6, -.3), (N - 6, .24)]); a.tr('bp', [(zo, 0), (inn + 4, -12), (N, -10)]); a.tr('bx', [(zo, 0), (inn + 4, -.03)])
    a.look(N - 8, 26, 4, 4)
    finish(a, ter, .5, 1.1)
    kick(ter, a, g1 + 2, 30, seed=31); kick(ter, a, g2 + 4, 90, seed=32, big=14, power=1.3); kick(ter, a, tu - 5, 24, .02, seed=33)
    # cardboard film raptor: turkey size, then somebody zooms in, twice
    x, y, z = at(a, ho, -.42, -.48); root, e = standee('dream', (x, y, z), a.HD[0] + 106, 1.0)
    v = np.full(N, .001)
    for f, s in ((ho - 2, 1.10), (zo - 1, 1.95), (inn, 3.1)):
        for g in range(max(0, f), N):
            u = g - f; v0 = v[f - 1]; v[g] = v0 + (s - v0) * (min(1, u / 2) * 1.0 if u <= 2 else 1 + .14 * math.exp(-.5 * (u - 2)) * math.cos((u - 2) * 1.5))
    fcurves(root, 'scale', [[max(q, .001)] * 3 for q in v]); fcurves(e, 'rotation_euler', np.radians(np.stack([NZ(N, 1.5, 13, 1), T(N, (ho, 0), (inn, 4), (inn + 6, 9), (N, 7)), NZ(N, 1.5, 17, 2)], 1)))
    cu_ = R(a.HD[0] + 106); back = lambda q: .50 + .50 * (q - 1.10)                                              # its head stays above him while it grows
    fcurves(root, 'location', [[x - math.cos(cu_) * back(q), y - math.sin(cu_) * back(q), z] for q in v])
    top = lambda f: (x + math.cos(cu_) * .3, y + math.sin(cu_) * .3, z + .45 + .85 * v[f])
    hero_cam(a, [(0, 28, .56, .03, .24, .05, 34), (g1 - 1, 34, .60, 0, .24, .05, 34), (g1 + 6, 44, .80, -.08, .22, .03, 30), (g2 - 1, 52, .74, -.04, .22, .03, 32), (g2 + 6, 60, .98, -.14, .23, .02, 26), (st, 44, .80, -.10, .24, .03, 28), (tu - 8, 30, .62, -.02, .25, .05, 32), (tu + 3, 22, .74, .06, .23, .03, 30),
                 (th, 32, .66, 0, .25, .05, 32), (vr + 4, 46, .78, -.12, .24, .03, 28), (ho - 3, 36, .90, -.10, .24, .02, 28), (ho + 5, 22, 1.15, -.08, .26, 0, 28), (zo - 1, 20, 1.18, -.10, .27, 0, 27), (zo + 4, 18, 1.45, -.16, .28, 0, 25), (inn + 4, 14, 2.05, -.24, .30, 0, 23), (N + 2, 30, 1.45, -.24, .30, 0, 23)],
             extra=[(top, [(ho - 4, 0), (ho + 4, .40), (zo + 3, .46), (inn + 4, .52), (N + 2, .38)])], shakes=((g1 + 1, .010, 5), (g2 + 3, .035, 8), (inn + 1, .02, 5)))


# ====================================================================== 4 dinner snaps; beak -> bread knives
def S_c4_teeth(C):
    N, ter, p, a = begin(C, -.3, .2, seed=5)
    di, bk, be, sn, fu, te, ja, br, kn, sl, b2 = words(C, 'dinner beak becomes snout full teeth jagged bread knives still:2 bread:2')
    # stands proud, then a mouth closes where his tail was
    a.look(0, 26, 0, 3); a.tr('bp', [(0, -8), (di - 6, -8), (di - 3, 0)]); a.look(di - 8, -50, -4, 5); a.tr('es', [(di - 8, 0), (di - 5, .2), (di + 10, 0)]); a.tr('lid', [(di - 9, 0), (di - 6, -.42), (di + 16, -.1), (so := di + 13, 0)])
    a.hop(di, .10, 7, .34, crouch=4, sq=.74); a.pulse('fp', di, -36, 2, 4, 6); a.look(di + 9, 8, 0, 4); a.walk(di + 8, bk - 1, 7, 28, 1.2, True)
    a.tremble(bk - 5, be, 2.0, 3); a.tr('lid', [(bk - 5, 0), (bk - 1, .6), (be, .6), (be + 3, -.42), (be + 14, 0)]); a.tr('bz', [(bk - 5, 0), (be - 1, -.035), (be + 2, 0)])
    a.tr('es', [(be - 3, 0), (be + 1, .22), (sn + 6, .22), (sn + 12, 0)]); a.tr('cx', [(be - 2, 0), (be + 2, 26), (sn, 26), (sn + 4, 0)])                       # it grows in three pumps while he squints at his own nose
    MO = (be + 1, be + 6, sn - 1); a.pop('beak', MO[1], .001, 2)
    for f, v_, o_ in zip(MO, (.42, .68, 1.0), (1.25, 1.25, 1.35)): a.pop('snout', f, v_, 3, o_, 6 if v_ < 1 else 10); a.pulse('bp', f, -8 - 6 * v_, 2, 0, 3); a.pulse('hp', f, -9, 2, 0, 3); a.pulse('sq', f, .10, 2, 0, 3)
    a.pulse('jw', MO[2], 50, 2, 5, 4)
    a.look(sn + 1, 34, 6, 4); a.look(fu, -6, 2, 4); a.tr('jw', [(fu - 1, 0), (fu + 3, 13), (ja - 3, 13), (ja, 0)]); a.osc('hr', fu + 2, ja, 8, 10)                       # big grin, shows both sides
    for f in (te, te + 5): a.pulse('jw', f, 26, 2, 0, 2); a.pulse('hp', f, -8, 2, 0, 3)
    # saws the loaf-shaped rock
    a.look(ja, 0, 0, 4); a.tr('bp', [(ja, 0), (ja + 3, -8), (ja + 9, 30), (kn + 5, 28), (kn + 11, 0)]); a.tr('np', [(ja, 0), (ja + 9, 36), (kn + 5, 32), (kn + 11, 0)]); a.tr('hp', [(ja, 0), (ja + 9, 14), (kn + 5, 14), (kn + 11, 0)]); a.tr('jw', [(ja + 2, 0), (ja + 6, 34), (ja + 9, 34), (ja + 11, 9), (kn + 5, 9), (kn + 8, 0)])
    a.osc('rx', ja + 10, kn + 6, .035, 6); a.osc('bp', ja + 10, kn + 6, 4, 6, .2); a.osc('br', ja + 10, kn + 6, 6, 12); a.osc('ty', ja + 10, kn + 6, 16, 6); a.osc('hr', ja + 10, kn + 6, 6, 6, .1); a.tr('lid', [(ja + 8, 0), (ja + 11, .35), (kn + 5, .35), (kn + 9, 0)])
    # still no bread: long look at us
    a.look(kn + 9, 16, 22, 4); a.look(sl + 1, 34, 0, 5); a.tr('lid', [(sl, 0), (sl + 4, .16), (N, .18)]); a.tr('hp', [(b2, 0), (b2 + 5, -16), (N, -16)]); a.tr('bz', [(b2, 0), (b2 + 5, -.045), (N, -.05)]); a.tr('sq', [(b2 - 1, 0), (b2 + 4, -.12), (N, -.10)]); a.tr('ws', [(b2, 0), (b2 + 5, 30), (N, 26)]); a.tr('wf', [(b2, 0), (b2 + 5, -34), (N, -30)]); a.blink(b2 + 6); a.tr('hr', [(b2, 0), (b2 + 6, 9), (N, 9)]); a.tr('np', [(b2, 0), (b2 + 8, 9), (N, 10)])
    finish(a, ter)
    x, y, _ = at(a, 0, -1.10, .16); r = rex('lurker', ter, (x, y), a.HD[0] - 3, 5.7, 'rust')
    rex_move(r, N, T(N, (0, -1.0), (di - 13, -.10), (di - 5, .10), (di + 2, .62), (di + 9, .60), (di + 16, .1), (di + 36, -5.0)), T(N, (di - 6, 0), (di - 1, .12), (di + 2, 0)), bp=T(N, (0, 0), (di - 6, -8), (di + 2, 34), (di + 9, 28), (di + 16, 0)), npit=T(N, (0, 0), (di - 6, -20), (di + 2, 40), (di + 9, 34), (di + 15, 0)), hp=T(N, (0, 10), (di - 4, 14), (di + 2, -26), (di + 9, -20), (di + 14, 0)),
             jaw=T(N, (0, 4), (di - 6, 14), (di - 1, 50), (di + 1, 50), (di + 3, 0), (di + 7, 0), (di + 10, 20), (di + 14, 4)), seed=3)
    for nm, dx, dy, dh, k_, pal, sd_ in (('lurker2', -1.15, .86, -20, 4.6, 'olive', 5), ('lurker3', -1.15, -.60, 16, 4.8, 'ash', 9)):          # the rest of the pack closes in, then thinks again
        x, y, _ = at(a, 0, dx, dy); q_ = rex(nm, ter, (x, y), a.HD[0] + dh, k_, pal)
        rex_move(q_, N, T(N, (0, -.9), (di - 4 + sd_, .25), (di + 12, .35), (di + 18, .25), (di + 38, -4.8)), 0, bp=T(N, (0, 4), (di + 12, 9), (di + 18, -4)), npit=T(N, (0, 4), (di + 10, 16), (di + 18, -14)), hp=T(N, (0, 6), (di + 10, 2)), hr=NZ(N, 9, 17, sd_), jaw=T(N, (di - 8 + sd_, 4), (di - 2 + sd_, 30), (di + 6, 14), (di + 14, 26), (di + 20, 4)), seed=sd_)
    x, y, z = at(a, ja + 14, .30); m = pbr('slab_m', '#a98a63', rough=.9); lf = sphere('slab', (x, y, z + .10), (.19, .36, .20), m, None, 32, rot=(0, 0, R(a.HD[int(ja + 14)] + 12))); displace_mesh(lf, .02, 9, 2)
    for k in range(4): sphere(f'slab_c{k}', (0, -.20 + .135 * k, .185 - .012 * abs(k - 1.5)), (.13, .022, .018), pbr('slab_d', '#6b5236', rough=1), lf, 14, rot=(0, 0, .5))          # loaf slashes
    kick(ter, a, di + 1, 60, -.3, seed=50, big=8, power=1.2); kick(ter, a, di + 8, 30, seed=51)
    for k in range(4): kick(ter, a, ja + 12 + 6 * k, 22, .30, seed=52 + k, big=2, power=.9)
    tail = lambda f: at(a, min(f, di), -.34, 0, .36); print('W', dict(di=di, bk=bk, be=be))
    hero_cam(a, [(0, 10, 1.12, -.02, .29, .03, 28), (di - 14, 10, 1.40, -.08, .36, 0, 27), (di, 8, 1.56, -.02, .34, 0, 26), (di + 7, 10, 1.60, -.02, .32, 0, 26), (di + 13, 24, 1.40, -.02, .30, 0, 28), (bk - 2, 50, .72, 0, .26, .06, 32), (be, 46, .54, .02, .32, .10, 36), (sn, 40, .50, -.02, .34, .12, 38), (fu + 2, 22, .50, -.02, .35, .12, 38), (te + 6, 8, .44, -.03, .36, .13, 40),
                 (ja + 2, 56, .62, .04, .27, .14, 34), (ja + 14, 74, .66, .02, .19, .20, 32), (kn, 86, .62, .0, .18, .20, 34), (kn + 10, 64, .72, 0, .27, .10, 32), (sl + 4, 44, .60, 0, .34, .1, 35), (N, 34, .50, 0, .35, .1, 38)],
             extra=[(tail, [(0, .35), (di - 13, .55), (di - 1, .6), (di + 6, .45), (di + 15, 0)])], shakes=((di + 3, .03, 6), (be + 1, .012, 5)))


# ====================================================================== 5 runaway sofa -> go-kart
def bush(name, loc, s, seed=5):
    src = bpy.data.objects[f'src_fr{seed % 4}']
    o = bpy.data.objects.new(name, src.data); bpy.context.scene.collection.objects.link(o); o.location = loc; o.scale = (s,) * 3
    return o


def S_c5_tail(C):
    N, ter, p, a = begin(C, -1.9, 1.0, seed=6)
    tk, co, sf, so, gr, lo, tl, stf, bo, ro, no, he, ste, gk = words(C, 'takes corners sofa so:2 grows stiff tail with bony rods now he:3 steers go-kart')
    # sprints, turns his body, keeps going the old way, into the fern
    a.walk(0, co + 1, 7, 34, 1.2, True); a.tr('bp', [(0, 12), (co, 12), (co + 4, -14), (sf - 1, -10), (sf + 2, 20), (sf + 6, 6), (so, 0)]); a.osc('wf', 0, co, 26, 6)
    a.tr('hd', [(co - 1, 0), (co + 7, 84), (sf, 96), (gr - 5, 96), (gr + 1, 30)]); a.tr('rx', [(co, 0), (co + 8, .52), (sf - 1, 1.06), (sf + 2, 1.10)]); a.osc('br', co + 5, sf, 9, 8); a.tr('br', [(co, 0), (co + 6, 16), (sf - 1, 20), (sf + 3, -16), (sf + 8, 0)])
    a.tr('ws', [(co, 0), (co + 4, 84), (sf, 84), (sf + 6, 20), (so, 0)]); a.osc('wf', co + 3, sf + 2, 46, 5); a.tr('lid', [(co, 0), (co + 4, -.42), (sf, -.42), (sf + 2, .6), (sf + 9, .6), (sf + 12, -.2), (gr, 0)]); a.osc('ll', co + 4, sf, 30, 5); a.osc('lr', co + 4, sf, 30, 5, .5); a.tr('jw', [(co + 3, 0), (co + 6, 40), (sf, 44), (sf + 3, 0)])
    a.look(co + 2, -60, 0, 5); a.look(sf - 1, 0, 10, 3); a.tr('sq', [(sf - 1, 0), (sf + 1, -.24), (sf + 5, .08), (sf + 9, 0)]); a.hop(so - 1, .09, 8, -.62, crouch=4, sq=.76); G = gr + 2; PU = (G + 1, lo, tl)
    a.tremble(gr - 3, gr + 3, 1.8, 3)
    a.tr('bp', [(G - 5, 0), (G - 1, 20), (G + 2, -15), (G + 8, 6), (G + 13, 0)]); a.tr('lid', [(G - 5, 0), (G - 1, .6), (G + 2, -.42), (G + 14, 0)]); a.pop('fan', G, .001, 2); a.pop('tail', G + 1, 1.0, 3, 1.3, 8)                      # like a telescope: clack, clack, clack
    for f in PU[1:]: a.pulse('bp', f, -11, 2, 0, 4); a.pulse('rx', f, .03, 2, 0, 4); a.pulse('sq', f, .10, 2, 0, 4)
    a.tr('es', [(G, 0), (G + 3, .28), (tl + 6, .24), (tl + 12, 0)])
    a.look(G + 6, 74, 0, 5); a.step('hd', G + 6, 26, 6); a.osc('ty', tl, stf + 4, 32, 14); a.step('hd', stf - 2, -26, 5); a.look(stf - 2, 60, 4, 5); a.osc('fp', bo - 3, ro + 9, 26, 10); a.look(ro + 2, 0, 0, 4); a.tr('lid', [(ro + 4, 0), (ro + 8, .24), (gk + 8, .24)]); a.tr('hr', [(ste - 2, 0), (ste + 4, -16), (N, -14)]); a.tr('brow', [(ste - 2, 0), (ste + 3, 16)]); a.tr('jw', [(gk - 2, 0), (gk + 2, 24), (N, 18)])
    # go-kart: tight drift, tail as the counterweight
    a.tr('bp', [(no - 6, 0), (no - 2, 14), (ste - 2, 14), (gk, 4), (N, 0)]); a.walk(no - 4, N + 4, 7, 33, 1.0, True); a.tr('path', [(he - 1, 0), (N - 4, 178)]); a.tr('br', [(he - 4, 0), (he + 1, -24), (N - 7, -22), (N, -4)]); a.tr('hd', [(he - 3, 0), (he + 3, 20), (N - 8, 18), (N, 0)])
    a.tr('ty', [(he - 4, 0), (he + 2, 40), (N - 9, 34), (N - 2, -10)]); a.tr('ws', [(he - 4, 0), (he, 50), (N - 6, 40), (N, 10)]); a.tr('wf', [(he - 4, 0), (he, 30), (N - 6, 20), (N, 0)])
    finish(a, ter, .7)
    for e_, f in zip(p.tail_segs, PU[1:]): fcurves(e_, 'scale', [[max(.001, q)] * 3 for q in T(N, (f - 1, .001), (f + 2, 1.35), (f + 5, .92), (f + 8, 1))])
    q = at(a, sf + 1, 0, 0); h = R(a.HD[int(sf)]); bx, by = q[0] + math.cos(h) * .42, q[1] + math.sin(h) * .42; bz = place_on(ter, bx, by)[2]
    for k, (dx, dy, s) in enumerate(((0, .15, 2.0), (.45, 1.0, 1.6), (.7, -.7, 1.8))):
        X, Y = bx + math.cos(h) * dx - math.sin(h) * dy, by + math.sin(h) * dx + math.cos(h) * dy; o = bush('bush' + str(k), (X, Y, bz - .04), s, 5 + k)
        F = np.arange(N) - sf; w = np.where(F > 0, np.exp(-np.clip(F, 0, None) / 9.0), 0)
        fcurves(o, 'rotation_euler', np.stack([w * .42 * np.cos(F * .9 + k) * -math.sin(h) + NZ(N, .02, 31, k), w * .42 * np.cos(F * .9 + k) * math.cos(h) + NZ(N, .02, 27, k + 3), np.full(N, 1.1 * k)], 1))
    leaves(bx - math.cos(h) * .3, by - math.sin(h) * .3, bz + .9, sf, 34, N)
    hat = sphere('clod_leaf', (-.02, 0, .078), (.060, .026, .005), pbr('leafhat', '#7fb04a', rough=.7), p.head, 14, rot=(.2, -.25, .5)); fcurves(hat, 'scale', [[1.0 if sf + 2 <= f < G + 2 else .001] * 3 for f in range(N)])
    kick(ter, a, co + 3, 50, .05, seed=60, big=6); kick(ter, a, co + 10, 60, .05, seed=61, big=6); kick(ter, a, sf + 1, 80, .1, seed=62, big=10, power=1.3); kick(ter, a, G + 2, 30, -.1, seed=63)
    for k in range(5): kick(ter, a, he + 1 + 5 * k, 34, -.05, seed=64 + k, big=5, power=1.0)
    crash = lambda f: (bx, by, bz + .7)
    A = 0
    hero_cam(a, [(0, 40, .84, -.04, .22, .05, 28), (co, 34, .96, -.08, .22, .03, 27), (co + 10, 52, 1.08, -.06, .22, .02, 27), (sf, 72, 1.12, -.02, .22, .02, 28), (sf + 9, 84, .96, 0, .22, 0, 30), (so + 2, 104, 1.0, .02, .23, .02, 29), (G - 1, 128, 1.10, .04, .22, -.06, 28), (lo, 138, 1.40, .08, .21, -.20, 28), (tl + 3, 146, 1.58, .10, .21, -.26, 28), (stf + 4, 144, 1.52, .10, .21, -.26, 29), (bo + 4, 136, 1.42, .12, .21, -.26, 30),
                 (ro + 6, 112, 1.24, .02, .21, -.10, 29), (no - 2, 66, .98, -.08, .22, .02, 28), (he + 4, 40, 1.00, -.12, .22, 0, 26), (ste + 6, -10, 1.04, -.10, .22, 0, 26), (gk + 4, -60, 1.0, -.04, .23, .02, 27), (N, -110, .92, 0, .24, .04, 29)],
             extra=[(crash, [(sf - 6, 0), (sf + 2, .35), (sf + 9, .3), (so + 2, 0)])], shakes=((sf + 1, .05, 8), (he + 2, .012, 5)))


def leaves(x, y, z, f, n, N, seed=3, spread=1.4, cols=('#4f9040', '#7fb04a', '#a3c257')):
    """Bits of fern knocked loose: pop up, then flutter down and stay."""
    rng = random.Random(seed); ms = [pbr(f'leafbit{c}', c, rough=.7) for k, c in enumerate(cols)]
    for k in range(n):
        o = sphere(f'grain_leaf{seed}_{k}', (0, 0, 0), (rng.uniform(.05, .09), rng.uniform(.018, .03), .004), ms[k % 3], None, 8); a = rng.uniform(0, math.tau); v = rng.uniform(.3, 1) * spread; up = rng.uniform(.4, 1.3); T0 = rng.uniform(26, 46); ph = rng.uniform(0, 6)
        P, Q, S = [], [], []
        for g in range(N):
            t = g - f; u = min(max(t, 0) / T0, 1); e = 1 - (1 - u) ** 2.2; zz = z + up * math.sin(min(u * 3.2, math.pi)) * (1 if u < .98 else 0) - z * u ** 1.4 * .98
            P.append((x + math.cos(a) * v * e, y + math.sin(a) * v * e, max(.02, zz))); s_ = .9 * (1 - u); Q.append((ph + 5 * u + s_ * math.sin(t * .5 + ph), s_ * math.cos(t * .43 + ph), ph + 3 * u)); S.append([1.0 if t >= 0 else .001] * 3)
        fcurves(o, 'location', P); fcurves(o, 'rotation_euler', Q); fcurves(o, 'scale', S)


# ====================================================================== 6 belly-flop; fingers for bread bags
def S_c6_arms(C):
    N, ter, p, a = begin(C, seed=7)
    hv, fl, so, wi, gr, th, ho, fi, gt, op, br, bg = words(C, 'heavy fly so wings grow three hooked fingers great opening bread bags')
    a.flap(1, fl, 5, 56, 88); a.tr('rz', [(3, 0), (8, .045), (11, .012), (hv + 3, .06), (fl - 1, .055), (fl + 2, 0)]); a.tr('lid', [(2, 0), (5, .45), (fl - 3, .4), (fl, -.42), (fl + 3, .6), (so - 1, .6), (so + 3, 0)]); a.tr('hp', [(2, 0), (6, -16), (fl - 2, -16), (fl + 3, -18), (so, 0)])
    a.osc('ll', 6, fl, 24, 6); a.osc('lr', 6, fl, 24, 6, .5); a.tr('jw', [(fl - 1, 0), (fl + 2, 30), (fl + 6, 6), (so, 0)])
    a.tr('bp', [(fl - 2, 0), (fl + 2, 34), (so, 30), (so + 5, -8), (so + 9, 0)]); a.tr('bz', [(fl, 0), (fl + 2, -.062), (so, -.058), (so + 5, 0)]); a.tr('ws', [(fl, 0), (fl + 3, 86), (so, 80), (so + 5, 0)]); a.tr('wf', [(fl, 0), (fl + 2, 26), (fl + 5, -8), (so + 4, 0)]); a.tr('sq', [(fl, 0), (fl + 2, -.24), (fl + 5, .05), (fl + 9, 0)]); a.osc('br', fl + 4, so, 6, 8); a.osc('ty', fl + 2, so, 16, 8)
    a.look(so + 2, 30, 6, 4); a.look(wi, -30, 6, 4)
    a.look(gr - 3, 0, 8, 3); a.tremble(gr - 7, gr + 1, 2.2, 3); a.tr('sq', [(gr - 7, 0), (gr - 1, -.18), (gr + 2, .15), (gr + 6, 0)]); a.tr('lid', [(gr - 7, 0), (gr - 1, .6), (gr + 2, -.42), (fi + 12, -.1), (gt, 0)])
    a.pop('wings', gr, .001, 2); a.pop('arms', gr + 1, .55, 3, 1.3, 3); a.pop('arms', gr + 5, 1.0, 3, 1.35, 9); a.tr('es', [(gr - 1, 0), (gr + 2, .30), (fi + 6, .24), (fi + 14, 0)]); a.pulse('bp', gr + 1, -13, 2, 1, 7)
    a.tr('ap', [(gr + 2, 0), (gr + 6, -52), (fi + 14, -52), (gt - 3, -20), (gt + 2, -44), (br - 2, -46), (br + 2, -36), (N, -30)]); a.look(th - 2, 22, 16, 3); a.look(ho - 1, 10, 16, 3); a.look(fi + 5, 30, 6, 4); a.osc('ay', fi + 3, gt - 4, 12, 6)
    for f in (th, ho, fi): a.pulse('ap', f, -16, 2, 0, 4); a.pulse('hp', f, -8, 2, 0, 4)
    a.look(gt + 2, 0, 14, 4); a.tr('jw', [(gt, 0), (gt + 4, 18), (br - 2, 16), (br + 3, 34), (bg + 2, 26), (bg + 7, 0)]); a.osc('ar', op, br, 7, 5); a.tremble(op, br, 1.4, 3); a.tr('ar', [(br - 3, 0), (br + 1, 44), (N, 36)]); a.tr('lid', [(op, 0), (op + 4, .3), (br, .3), (br + 3, -.42), (bg + 4, -.42), (bg + 9, .26)]); a.tr('es', [(br, 0), (br + 3, .28), (bg + 5, .24), (bg + 10, 0)]); a.tr('sq', [(bg + 4, 0), (bg + 9, -.10)])
    a.look(br + 4, 0, 26, 3); a.look(bg + 6, 26, 0, 4); a.tr('hr', [(bg + 6, 0), (bg + 11, 10)])
    finish(a, ter)
    HAND = Vector((.112, 0, -.052)); D = bpy.data.objects
    for arm, sd in zip(p.arms, (1, -1)):                                                                    # the fingers arrive one by one, on the words
        for k, f in enumerate((th, ho, fi)):
            v = T(N, (f - 1, .001), (f + 2, 1.7), (f + 5, .9), (f + 8, 1.0)); P = HAND + Vector((0, .015 * sd, 0))
            for nm in (f'{arm.name}_fg{k}', f'{arm.name}_c{k}'): fcurves(D[nm], 'scale', [[max(q, .001)] * 3 for q in v]); fcurves(D[nm], 'location', [tuple(P * (1 - max(q, .001))) for q in v])
    pap = pbr('bag_m', '#dcb77a', rough=.85); ink = pbr('bag_ink', '#8a2f22', rough=.8); hold = empty('bag_hold', (.235, 0, .005), p.body)
    on = T(N, (gt - 1, .001), (gt + 2, 1.2), (gt + 6, 1)); up = T(N, (gt - 1, -.10), (gt + 4, 0)); fcurves(hold, 'scale', [[max(.001, q)] * 3 for q in on]); fcurves(hold, 'location', [(.235, 0, .005 + q) for q in up])
    for sd in (1, -1):
        h_ = empty(f'bag_half{sd}', (0, 0, 0), hold); b_ = box(f'bag_b{sd}', (.055, .080, .150), (0, .0395 * sd, 0), pap, h_)
        box(f'bag_i{sd}', (.047, .003, .138), (0, .0002 * sd, 0), pbr('bag_in', '#4a3320', rough=1), h_)
        for k in range(4): cone(f'bag_z{sd}{k}', .0125, 0, .024, (0, (.010 + .0195 * k) * sd, .074), pap, h_, 4, rot=(0, 0, R(45)))
        t = T(N, (br - 1, 0), (br + 2, 1.15), (br + 6, 1)); fcurves(h_, 'location', [(-.02 * q, .062 * sd * q, -.012 * q) for q in t]); fcurves(h_, 'rotation_euler', [(R(-34 * sd * q), 0, R(24 * sd * q)) for q in t])
    tx = text3d('bag_txt', 'BREAD', .058, (.0285, 0, .012), ink, hold, (R(90), 0, R(90))); fcurves(tx, 'scale', [[1.0 if f < br else .001] * 3 for f in range(N)])
    crumb = sphere('grain_crumb', (0, 0, 0), (.028, .024, .02), pbr('crumb', '#e8c27a', rough=.9), None, 12); cx, cy, cz = at(a, br, .30, 0, .15); g0 = place_on(ter, cx, cy)[2] + .02
    fcurves(crumb, 'location', [(cx, cy, max(g0, cz - 4.9 * (max(0, f - br - 2) / 24) ** 2) + (.05 * abs(math.sin((f - br - 9) * .7)) * math.exp(-(f - br - 9) * .35) if f > br + 9 else 0)) for f in range(N)]); fcurves(crumb, 'scale', [[1.0 if f > br else .001] * 3 for f in range(N)])
    kick(ter, a, fl + 2, 80, .1, seed=71, big=10, power=1.3); kick(ter, a, gr + 1, 26, seed=72)
    hero_cam(a, [(0, 34, .92, -.02, .25, .02, 28), (fl - 2, 44, .90, -.10, .24, .02, 28), (fl + 4, 56, .84, -.02, .16, .06, 30), (so, 50, .70, .02, .20, .06, 32), (wi, 36, .62, .0, .27, .06, 34), (gr + 4, 24, .74, -.05, .25, .05, 30), (th, 34, .54, .02, .27, .12, 36), (fi, 26, .52, .0, .27, .13, 37), (fi + 9, 18, .60, -.02, .28, .08, 34),
                 (gt + 3, 22, .66, .02, .25, .09, 34), (op + 2, 14, .58, .02, .25, .11, 36), (br + 2, 8, .74, .02, .24, .08, 31), (bg + 6, 20, .62, .02, .27, .08, 33), (N, 24, .48, .0, .33, .08, 38)], shakes=((fl + 2, .035, 7), (gr + 1, .012, 5), (br, .010, 4)))


# ====================================================================== 7 quill knobs; angry feather duster
def fluff(p, v):
    """Feathers stand up: the coats swell around the body, neck, thighs and arms. v: 0..1 per frame."""
    D = bpy.data.objects
    for nm, k, c in (('pr_coat_body', (.32, .52, .40), (-.03, 0, .05)), ('pr_coat_neck', (.26, .55, -.20), (.0, 0, .0)), ('pr_leg1_thc', (.35, .40, .15), (0, 0, 0)), ('pr_leg-1_thc', (.35, .40, .15), (0, 0, 0)), ('pr_arm1_c', (.2, .5, .5), (.03, 0, 0)), ('pr_arm-1_c', (.2, .5, .5), (.03, 0, 0)), ('pr_coat_head', (.10, .16, .20), (0, 0, 0))):
        o = D[nm]; s = np.stack([1 + np.asarray(v) * q for q in k], 1); fcurves(o, 'scale', s); fcurves(o, 'location', (1 - s) * np.array(c))
    for nm, k in (('pr_torso', (.22, .38, .36)), ('pr_neckm', (.2, .40, -.15))):
        fcurves(D[nm], 'scale', np.stack([1 + np.asarray(v) * q for q in k], 1))


def S_c7_feathers(C):
    N, ter, p, a = begin(C, -.5, .3, seed=8)
    sty, re, ha, ar, st, bu, wh, pl, no, an, du = words(C, 'stay real had arm have bumps like charger now angry duster')
    a.osc('hr', 2, sty, 9, 12); a.look(1, 40, 14, 3); a.osc('ap', 1, sty, 40, 7); a.tr('ap', [(0, -40), (sty, -30), (re, 0)]); a.tr('ar', [(0, 36), (sty, 30), (re, 0)]); a.osc('hd', 1, re, 9, 9)                  # admires his feathers
    a.walk(re - 2, ha, 13, 22); a.look(re, 22, 0, 4)
    a.tr('apl', [(ha, 0), (ha + 7, -70), (ar + 6, -46), (no - 4, -42), (no + 2, 0)]); a.tr('arl', [(ha, 0), (ha + 7, 40), (ar + 6, 30), (no - 4, 30), (no + 2, 0)]); a.osc('ayl', ha + 6, ar + 4, 20, 10); a.osc('ayl', ar + 6, no - 4, 9, 21); a.look(ha + 3, 44, 20, 5); a.osc('hr', ar, bu, 10, 16)
    a.tr('lid', [(st - 2, 0), (st + 2, -.42), (bu + 8, -.3), (wh, 0)]); a.tr('np', [(ar, 0), (ar + 6, 13), (pl + 6, 13), (no, 0)])
    on = [wh + 1 + 3 * k for k in range(5)]
    for k, f in enumerate(on): a.pulse('hp', f, -7, 1, 0, 2); a.pulse('br', f, 5 if k % 2 else -5, 1, 0, 2); a.pulse('lid', f, .5, 1, 0, 2)
    # poof: every feather stands up
    P = an - 1; a.look(no + 1, 10, 0, 4); a.tremble(no + 2, P, 1.6, 3); a.tr('sq', [(no + 1, 0), (P - 1, -.16), (P + 2, .12), (P + 6, -.04), (P + 10, 0)]); a.tr('bz', [(no + 1, 0), (P - 1, -.035), (P + 1, 0), (P + 8, -.03), (N, -.035)]); a.tr('lid', [(no + 1, 0), (P - 2, .6), (P + 1, -.42), (P + 6, .02), (du, .24), (N, .26)]); a.tr('brow', [(P, 0), (P + 5, 24), (N, 26)])
    a.tr('np', [(P, 0), (P + 6, 16), (N, 20)]); a.tr('nf', [(P, 0), (P + 6, .022)]); a.tr('nz', [(P, 0), (P + 4, .026)]); a.tr('es', [(P, 0), (P + 3, .22), (P + 9, .12)]); a.tr('cx', [(P, 0), (P + 4, 16)]); a.tr('hp', [(P, 0), (P + 6, -8), (N, -8)]); a.look(P + 2, 4, 0, 4); a.osc('hd', P + 3, N + 4, 12, 7); a.osc('br', P + 3, N + 4, 5, 7, .25); a.tr('ap', [(P, 0), (P + 4, -20)]); a.tr('ar', [(P, 0), (P + 4, 48), (N, 44)]); a.tr('fp', [(P, 0), (P + 5, 26), (N, 22)]); a.osc('ty', P + 3, N + 4, 18, 9)
    finish(a, ter)
    fluff(p, T(N, (P - 1, 0), (P + 2, 1.25), (P + 6, .92), (P + 10, 1.0)) + (np.arange(N) > P + 8) * NZ(N, .07, 6, 2))
    kn = pbr('knob', '#f4ead0', rough=.5); ar_ = p.arms[0]
    for k in range(5):
        q = bpy.data.objects[f'{ar_.name}_q{k}']; s0 = tuple(q.scale); l0 = tuple(q.location); off = st - 2 + k
        v = T(N, (off, 1), (off + 2, .001), (on[k], .001), (on[k] + 2, 1.35), (on[k] + 6, 1)); d = T(N, (off, 0), (off + 3, .05), (on[k] - 1, .05), (on[k] + 2, 0))
        fcurves(q, 'scale', [[max(w, .001) * c for c in s0] for w in v]); fcurves(q, 'location', [(l0[0], l0[1] + w, l0[2] - w * .4) for w in d])
        x = .018 + .0205 * k; r_ = np.interp(x, (0, .05, .105), (.027, .0185, .0125)); b_ = sphere(f'{ar_.name}_kn{k}', (x, .2 * x + .80 * r_, np.interp(x, (0, .05, .105), (0, -.04, -.05)) - .45 * r_), (.0054,) * 3, kn, ar_, 12)
        u = T(N, (bu - 9 + 2 * k, .001), (bu - 7 + 2 * k, 1.6), (bu - 3 + 2 * k, 1), (on[k], 1), (on[k] + 4, .001)); fcurves(b_, 'scale', [[max(w, .001)] * 3 for w in u])
    kick(ter, a, P + 1, 50, seed=81, big=6)
    hero_cam(a, [(0, 32, .78, 0, .24, .04, 30), (sty, 44, .70, -.02, .25, .05, 32), (re + 4, 34, .78, -.05, .24, .03, 30), (ha + 2, 46, .60, 0, .27, .08, 34), (ar, 60, .44, .04, .25, .12, 40), (st, 70, .30, .06, .215, .12, 48), (bu + 4, 60, .245, .05, .205, .108, 50), (wh, 74, .26, .06, .205, .108, 50), (pl + 1, 60, .30, .05, .21, .108, 46),
                 (no, 40, .60, 0, .28, .08, 34), (P - 1, 24, .62, -.02, .26, .05, 33), (P + 4, 14, .86, -.05, .24, .03, 28), (du, 4, .74, -.03, .26, .03, 30), (N, -6, .54, 0, .30, .04, 34)], shakes=((P + 1, .016, 6),))


# ====================================================================== 8 one giant claw, held like a pinky
def S_c8_claw(C):
    N, ter, p, a = begin(C, -.4, .2, seed=9)
    du, wo, fi, so, ea, gr, gi, cu, cl, he, gd, pk, te = words(C, 'duster won fight so each grows giant curved claw held ground pinky tea')
    # the duster fights air, badly
    a.tr('lid', [(0, .24), (fi, .2), (so, 0)]); a.tr('brow', [(0, 24), (fi, 20), (so + 2, 0)])
    for k, f in enumerate((du - 9, du - 1, du + 7, wo + 1)):
        l = 'lr'[k % 2]; a.tr('ap' + l, [(f - 3, 0), (f, -64), (f + 4, 48), (f + 9, 0)]); a.tr('ar' + l, [(f - 3, 0), (f, 30), (f + 9, 0)]); a.pulse('hd', f + 1, 24 if l == 'l' else -24, 3, 0, 5); a.pulse('bp', f + 1, 10, 3, 0, 5); a.pulse('rx', f, .04, 3, 0, 4)
    a.step('hd', fi - 6, 40, 6); a.look(fi, 24, 4, 4); a.tr('hd', [(so, 0), (so + 8, -40)]); a.pulse('np', fi, 14, 4, 5, 6)                                         # turns to us: well?
    a.look(ea - 1, 0, 34, 4); a.tr('np', [(ea - 2, 0), (ea + 4, 24), (cl + 4, 24), (cl + 9, 0)]); a.tr('bp', [(ea - 2, 0), (ea + 4, 9), (cl + 4, 9), (cl + 9, 0)])
    a.tremble(gr - 5, gr, 1.4, 3); a.tr('ll', [(ea, 0), (ea + 5, -44), (cu + 2, -44), (cu + 6, 0)]); a.tr('llz', [(ea, 0), (ea + 5, -.2), (cu + 2, -.2), (cu + 6, 0)]); a.pop('sicklel', gr, .8, 3, 1.4, 6); a.pop('sicklel', gi, 1.7, 3, 1.35, 9); a.osc('skl', gi + 4, cu + 4, 20, 5)
    a.tr('lid', [(gr - 3, 0), (gr - 1, .5), (gr + 2, -.3), (gi + 1, -.42), (cl + 8, -.1), (he, 0)]); a.pulse('hp', gi, -24, 2, 2, 5); a.look(cl - 3, -30, 32, 3); a.hop(cl, .03, 5); a.pop('sickler', cl + 1, 1.7, 3, 1.4, 9); a.pulse('jw', cl + 4, 26, 3, 3, 4)
    a.look(he - 1, 10, 26, 4); a.tr('skl', [(he - 2, 0), (he + 3, -34), (gd, -34), (gd + 3, 24), (gd + 6, -30), (N, -30)]); a.osc('skr', he, gd, 24, 7); a.tr('skr', [(gd, 0), (gd + 5, -28), (N, -28)])
    # tea party: chin up, eyes half shut, tiny steps on tiptoe, cup in hand
    TP = gd + 8; a.tr('ap', [(ea - 3, 0), (ea + 5, -84), (gd + 2, -84), (TP + 2, 0)]); a.tr('ar', [(ea - 3, 0), (ea + 5, 46), (gd + 2, 46), (TP + 2, 0)]); a.osc('ap', ea + 6, gd + 2, 7, 9)      # arms up, out of the way of the feet
    a.look(TP - 2, 30, 16, 5); a.tr('np', [(TP - 2, 0), (TP + 4, -3), (N, -3)]); a.tr('lid', [(TP - 2, 0), (TP + 4, .30), (N, .30)]); a.tr('bp', [(TP - 2, 0), (TP + 4, -6), (N, -6)]); a.tr('sq', [(TP - 2, 0), (TP + 4, .10), (N, .10)])
    a.walk(TP + 1, N + 4, 14, 15, 1.4); a.tr('apr', [(TP - 2, 0), (TP + 5, -66), (N, -66)]); a.tr('arr', [(TP - 2, 0), (TP + 5, 10)]); a.pulse('apr', te + 1, -22, 4, 6, 6); a.pulse('hp', te + 1, -9, 4, 6, 6); a.tr('apl', [(TP - 2, 0), (TP + 5, -20)]); a.tr('arl', [(TP - 2, 0), (TP + 5, 50)]); a.osc('arl', TP + 5, N + 4, 9, 14); a.look(te + 14, 36, 12, 4)
    finish(a, ter)
    cm = pbr('cup_m', '#f7f3ea', rough=.18, spec=.7); gm = pbr('cup_g', '#d9a441', rough=.3, spec=.6); cup = empty('cup', (.150, -.020, -.030), p.arms[1])
    cone('cup_b', .013, .024, .030, (0, 0, -.012), cm, cup, 24); cone('cup_t', .0205, .0205, .003, (0, 0, .0165), pbr('cup_tea', '#7a3f18', rough=.1), cup, 20); cone('cup_r', .0242, .0242, .0022, (0, 0, .0175), gm, cup, 24)
    for k in range(9):
        q = k / 8 * math.pi; sphere(f'cup_h{k}', (0, -.021 - .012 * math.sin(q), .012 - .017 * k / 8), (.0028,) * 3, gm, cup, 8)
    fcurves(cup, 'scale', [[max(.001, q)] * 3 for q in T(N, (pk - 1, .001), (pk + 2, 1.5), (pk + 6, 1.15))]); fcurves(cup, 'rotation_euler', [(0, R(66 + (-26 if te + 3 < f < te + 13 else 0)), 0) for f in range(N)])
    for k, f in enumerate((du - 7, du + 1, du + 9, wo + 3)):                                                                    # all he does is lose feathers
        x, y, z = at(a, f, .26, .08 if k % 2 == 0 else -.08, .24); leaves(x, y, z, f, 7, N, 20 + k, .9, ('#8a93a3', '#7f5590', '#1d7f8c'))
    kick(ter, a, gr, 20, .05, seed=91); kick(ter, a, gi + 1, 40, .05, seed=92); kick(ter, a, cl + 5, 40, seed=93); kick(ter, a, gd + 3, 20, .05, seed=94)
    hero_cam(a, [(0, 26, .80, -.03, .24, .06, 30), (du + 2, 40, .86, -.08, .23, .06, 28), (wo + 4, 28, .78, -.04, .24, .06, 30), (fi + 3, 36, .58, 0, .29, .07, 34), (so + 2, 44, .70, -.02, .22, .06, 31), (ea + 4, 50, .42, .02, .10, .03, 36), (gr, 54, .31, .02, .078, .02, 44), (gi + 3, 48, .27, .01, .082, .015, 45), (cu + 2, 58, .245, .01, .080, .01, 44), (cl + 3, 42, .36, .02, .078, -.01, 40),
                 (he + 2, 34, .32, .02, .074, -.02, 40), (gd + 3, 52, .27, .01, .068, -.012, 41), (TP + 4, 34, .74, .02, .22, .04, 27), (pk + 6, 14, .70, .06, .25, .05, 28), (te + 5, 2, .60, .08, .29, .07, 31), (N, -6, .56, .08, .30, .07, 33)], shakes=((gi + 1, .010, 5), (cl + 5, .008, 5)))


# ====================================================================== 9 + 10 the neighbour, the dune, the stone
GAP, SP = 1.02, 1.9


def golden(expo=.42, e=5.6):
    """Late sun and dust in the air: the forest turns to sand before the dune arrives."""
    jungle2.SKY[:] = [(-.10, '#b58a52'), (.04, '#d9ab66'), (.20, '#e8bf7c'), (.36, '#edcb92'), (.55, '#d9c9a6'), (.85, '#a9b9bb')]
    jungle2.SUN.update(az=40, el=27, e=e, col='#ffc27a', fe=1.3, fcol='#ffd9a8', shaft='#ffd998', expo=expo)


HOLD = dict(bp=-26, np=22, hp=4, hy=14, jw=26, ll=-70, lr=8, apl=-58, arl=6, ayl=-10, apr=-30, arr=24, skl=-12, hr=8)        # his last pose: claw at the neck, left arm in the beak
PRO = dict(br=-7, bp=-9, hr=-10, hp=-2, hy=12, fr=(-14, 10, 12, -8))


def dune_mesh(name, r, h, seed=4, n=90):
    """Lumpy wind-rippled mound of pale sand; origin at its foot."""
    from mathutils import noise
    V_, F_ = [], []
    for i in range(n + 1):
        for j in range(n):
            t = i / n; q = math.tau * j / n; x, y = math.cos(q) * r * t, math.sin(q) * r * t; b = (math.cos(math.pi * t) * .5 + .5) ** .85
            V_.append((x, y, h * b * (1 + .16 * noise.noise(Vector((x * .9 + seed, y * .9, 0)))) + .012 * h * math.sin(x * 9 / r * 2.4 + 2.2 * noise.noise(Vector((x, y, seed)))) * min(1, 3 * b)))
    for i in range(n):
        for j in range(n): k = (j + 1) % n; F_.append((i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k))
    me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(ground_mat('dune_sand', dirt='#b98f52', grass='#a67d43', dry='#cda766', scale=5.0)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def pour(x, y, z0, f0, f1, N, n, r=1.2, top=4.5, seed=1, s=1.0):
    """Sand grains and clods raining down; each lands and stays."""
    rng = random.Random(seed); burst_mats = [pbr('grain_a', '#c9a467', rough=1), pbr('grain_b', '#a9824a', rough=1)]
    for k in range(n):
        q = rng.uniform(.006, .015) * s if rng.random() < .88 else rng.uniform(.02, .034) * s; o = sphere(f'grain_{seed}_{k}', (0, 0, 0), (q, q * .9, q * .7), burst_mats[k % 2], None, 6)
        a = rng.uniform(0, math.tau); d = r * math.sqrt(rng.random()); px, py = x + d * math.cos(a), y + d * math.sin(a); f = rng.uniform(f0, f1); zt = top * rng.uniform(.8, 1.1); P = []; v0 = rng.uniform(1.5, 4)
        for g in range(N):
            t = max(0, g - f) / 24.0; P.append((px + .1 * t, py, z0 + max(.03, zt - v0 * t - 4.9 * t * t)))
        fcurves(o, 'location', P); fcurves(o, 'scale', [[1.0 if g >= f else .001] * 3 for g in range(N)])


def neighbour(a, ter, hx, hy, px, N, J, frz, stomp, fight, turn=0.0, hold=0.0):
    """Protoceratops facing him; px = extra distance along the line per frame."""
    pro = PlushProto('proto', (hx + GAP, hy, 0), 180, SP); F = np.arange(N); q = lambda v: np.broadcast_to(np.asarray(v, float), (N,)); H = q(hold)
    mvx = np.abs(np.gradient(gauss(px, 1.5))); gait = np.clip(mvx / .03, 0, 1); ph = np.cumsum(mvx) / .36
    fcurves(pro.root, 'location', np.stack([frz(hx + GAP + px), np.full(N, hy), np.array([place_on(ter, hx + GAP + v, hy)[2] for v in frz(px)])], 1))
    fcurves(pro.root, 'rotation_euler', np.stack([F * 0, F * 0, np.radians(180 + q(turn) + frz((1 - H) * NZ(N, 4, 24, 3) + fight * NZ(N, 7, 10, 2)))], 1))
    fcurves(pro.body, 'location', np.stack([F * 0, F * 0, .26 + frz(np.abs(np.sin(ph * np.pi * 2)) * .02 * gait + fight * NZ(N, .012, 8, 4))], 1))
    fcurves(pro.body, 'rotation_euler', np.radians(np.stack([frz((1 - H) * NZ(N, 2.5, 19, 5) + fight * NZ(N, 7, 9, 6)) + H * PRO['br'], frz(-6 * stomp + (1 - H) * NZ(N, 2, 15, 7)) + H * PRO['bp'], F * 0], 1)))
    for (sd, fx), piv in pro.legs.items():
        o = (0.0 if sd == 1 else .5) + (.25 if fx < 0 else 0); k = [(1, .12), (-1, .12), (1, -.15), (-1, -.15)].index((sd, fx))
        fcurves(piv, 'rotation_euler', np.radians(np.stack([F * 0, frz(-26 * np.sin((ph + o) * np.pi * 2) * gait + (-34 * stomp if (sd == 1 and fx > 0) else 0) + fight * NZ(N, 9, 7, sd + fx * 9)) + H * PRO['fr'][k], F * 0], 1)))
    return pro


def S_c9_fight(C):
    N = C.N; golden(); ter = world(); blur(); p = hero(ter, C.id, -1.7, 0.0, 0); a = act(p, C.id, N, 10)
    wd, nb, pr, go, nk, n2, bi, am, tn, pb, sa, du, fa, bo = words(C, 'fight neighbor protoceratops goes neck neighbor:2 bites arm then probably sand dune falls both'); pk = words(C, 'picks')[0]
    a.pulse('apl', 6, -70, 3, 3, 4); a.pulse('apr', 11, -70, 3, 3, 4); a.osc('hd', 3, wd, 9, 9); a.tr('brow', [(0, 0), (4, 22), (nb, 22), (nb + 8, 6)])                # shadow boxing
    a.walk(0, wd + 2, 12, 26); a.tr('bp', [(0, 9), (wd, 9), (wd + 5, 0)]); a.osc('hy', 2, wd, 10, 14); a.look(wd - 2, 30, 2, 4); a.look(nb, 0, 0, 4)
    for f in (nb + 2, nb + 9): a.pulse('apl', f, -58, 2, 1, 4); a.pulse('hp', f, -8, 2, 0, 4); a.pulse('jw', f, 22, 2, 1, 3)                    # ahem
    a.look(pr + 3, 34, 0, 4); a.pulse('hr', pr + 6, 10, 4, 8, 5); a.look(go - 6, 0, -2, 4); a.tr('lid', [(nb, 0), (pr, -.1), (go - 6, .25), (go, .1), (nk, -.2), (bi - 1, 0), (bi + 2, -.42), (N, -.42)])
    J = nk - 7; L = J + 8; S = sa + 6                                                                                                  # take-off, landing, sand arrives
    a.tr('bz', [(go - 2, 0), (J - 2, -.045), (J, 0)]); a.hop(J, .11, 8, .17, crouch=6, sq=.74); h_ = T(N, (J - 1, 0), (L + 1, 1)); a.tr('ap', [(J - 3, 0), (J + 2, -50), (L + 3, 0)])
    for k_, v in HOLD.items(): a.c(k_)[:] += v * (T(N, (bi - 3, 0), (bi + 2, 1)) if k_ in ('apl', 'arl', 'ayl', 'jw', 'hy') else h_)
    a.tr('jw', [(J - 2, 0), (J + 1, 36), (L + 3, 30), (bi - 1, 0)]); a.osc('skl', L, bi, 20, 6)
    fight = (T(N, (L - 1, 0), (L + 2, 1), (am + 6, 1), (tn - 1, .25), (sa, .12), (N, .10)))
    for ch, m, per, sd in (('br', 9, 9, 1), ('hd', 8, 12, 2), ('hy', 12, 8, 3), ('apr', 26, 7, 4), ('rx', .015, 10, 5), ('bp', 5, 8, 6)): a.c(ch)[:] += fight * NZ(N, m, per, sd)
    a.tr('es', [(bi, 0), (bi + 2, .42), (am + 8, .30), (tn, .12)]); a.pulse('hp', bi, -26, 2, 5, 6); a.pulse('sq', bi, .10, 2, 3, 5); a.osc('hy', bi + 1, am + 3, 16, 4)                                       # YOW
    a.tr('gx', [(tn, 0), (tn + 3, .8), (pb - 1, .8), (pb + 2, 0)]); a.tr('hp', [(pb - 2, 0), (pb + 5, -34), (N, -38)]); a.tr('np', [(pb - 2, 0), (pb + 5, -20), (N, -22)]); a.tr('gz', [(pb - 2, 0), (pb + 3, 1), (N, 1)]); a.tremble(sa, fa + 6, 1.2, 4)          # looks up
    finish(a, ter, .8, .8)
    hx, hy, _ = at(a, L + 4); px = T(N, (0, .28), (go, .26), (J, .22), (L - 1, .08), (L + 2, .02), (N, 0)); stomp = T(N, (pr + 5, 0), (pr + 8, 1), (pr + 10, 0), (pr + 14, 1), (pr + 16, 0))
    pro = neighbour(a, ter, hx, hy, px, N, J, lambda v: v, stomp, fight, turn=T(N, (0, 62), (nb + 4, 62), (nb + 12, 0), (N, 0)), hold=T(N, (J, 0), (L + 1, .5), (bi - 2, .5), (bi + 2, 1)))
    chew = T(N, (0, 1), (nb + 6, 1), (nb + 10, 0)); hk = T(N, (bi - 3, 0), (bi + 1, 1)); upk = T(N, (pb, 0), (pb + 7, 1)); F = np.arange(N)
    fcurves(pro.head, 'rotation_euler', np.radians(np.stack([NZ(N, 4, 21, 8) + fight * NZ(N, 8, 8, 1) + hk * PRO['hr'], chew * (16 + 7 * np.sin(F * .9)) + 12 * stomp + NZ(N, 3, 17, 9) + T(N, (J - 4, 0), (J, 14), (L, -12), (bi - 4, -10), (bi - 1, -22), (bi + 2, 0)) + hk * PRO['hp'] - 16 * upk, NZ(N, 7, 27, 2) * (1 - hk) + fight * NZ(N, 6, 11, 5) + hk * PRO['hy']], 1)))
    bh = bush('bush', (hx + GAP + .62 - .35, hy - .95, place_on(ter, hx + GAP + .3, hy - .9)[2] - .05), .75, 6); fcurves(bh, 'rotation_euler', np.stack([chew * .10 * np.sin(F * .9), chew * .10 * np.cos(F * .7), F * 0], 1))
    # the dune: grows tall behind them, leans over, comes down
    cx, cy = hx + .52, hy; g = place_on(ter, cx, cy)[2]; d = dune_mesh('dune', 3.3, 2.6); back = Vector((.10, 1, 0)).normalized()
    slide = T(N, (tn, 5.6), (sa, 4.3), (du + 2, 3.5), (fa + 4, .55), (bo + 3, .10), (N, 0)); hgt = T(N, (tn - 2, .02), (sa + 2, 1.0), (du + 4, 1.45), (fa + 2, 1.05), (bo + 2, .46), (N, .44)); lean = T(N, (sa, 0), (du + 4, 16), (fa + 4, 10), (bo + 2, 0))
    fcurves(d, 'location', [(cx + back.x * q, cy + back.y * q, g - .05) for q in slide]); fcurves(d, 'scale', [(1, .9, q) for q in hgt]); fcurves(d, 'rotation_euler', [(R(q), 0, .4) for q in lean])
    pour(cx, cy + .3, g, sa - 4, sa + 14, N, 90, .8, 3.4, 11, 1.0); pour(cx, cy, g + .45, du + 2, bo + 6, N, 420, 1.5, 4.2, 12, 1.7)
    kick(ter, a, L, 90, .1, seed=95, big=10, power=1.5)
    for k in range(3): burst(ter, cx + .3 * (k - 1), cy, L + 7 * k, n=40, up=(.8, 2.2), out=(.4, 1.6), r0=.16, green=.1, seed=100 + k, big=5, name='dust', k=1.7)
    phd = lambda f: (hx + .44 + px[f], hy, a.G[f] + .58); bte = lambda f: (hx + .30, hy, g + .74)
    mid = lambda f: (a.X[f] * .5 + .5 * (hx + GAP + px[f]), hy, a.G[f] + .80); sky = lambda f: (cx + back.x * 1.2, cy + back.y * 1.2, g + 1.75)
    hero_cam(a, [(0, -44, .82, -.04, .23, .04, 28), (wd, -38, .76, -.06, .25, .05, 29), (nb, -62, 1.70, -.04, .20, 0, 28), (pr - 4, -72, 1.60, -.05, .20, 0, 28), (pr + 5, -108, .74, .02, .24, 0, 36), (go - 11, -114, .64, .02, .24, 0, 38), (go - 1, -72, 1.60, -.06, .21, 0, 28), (J + 2, -84, 1.78, -.08, .20, 0, 26), (nk + 2, -76, 1.44, -.04, .21, 0, 28), (n2 + 1, -66, 1.30, -.02, .22, 0, 29), (bi + 2, -58, .72, .03, .26, 0, 34), (am + 7, -78, .62, .05, .25, 0, 36), (pb + 5, -84, 1.60, -.06, .22, 0, 28),
                 (sa + 2, -88, 2.15, -.20, .22, 0, 25), (du + 4, -92, 2.45, -.22, .22, 0, 25), (fa + 3, -88, 2.10, -.05, .22, 0, 26), (bo + 3, -80, 1.80, .10, .20, 0, 28), (N, -74, 1.62, .14, .19, 0, 29)],
             extra=[(mid, [(0, .1), (wd, .1), (nb, .85), (N, .95)]), (phd, [(pr - 4, 0), (pr + 5, 1), (go - 10, 1), (go - 1, 0)]), (bte, [(n2 + 2, 0), (bi + 2, 1), (am + 7, 1), (pb + 5, 0)]), (sky, [(pb, 0), (sa + 2, .45), (du + 5, .5), (fa + 5, .15), (bo + 4, 0)])], shakes=((L, .045, 8), (bi + 1, .015, 5), (fa + 3, .05, 12)))


def S_c10_fossil(C):
    """Same knot of arms and beak, now stone, in the sand that fell on them. Only his eye has not given up."""
    N = C.N; golden(.16, 5.0); ter = world(); blur(); p = hero(ter, C.id, 0.0, 0.0, 0); a = act(p, C.id, N, 11)
    re, hp_, we, lk, tg, se, yr, no, br = words(C, 'really happened we locked together seventy years no bread')
    for k_, v in HOLD.items(): a.c(k_)[:] += v
    a.c('lid')[:] += T(N, (no - 3, .58), (no + 2, -.42), (br + 2, -.42), (br + 4, .58), (br + 6, .58), (br + 8, .10), (N, .10)); a.tr('gx', [(no + 1, 0), (no + 3, -.9), (br - 1, -.9), (br + 2, .5)]); a.tr('es', [(no - 2, 0), (no + 2, .18)])
    a.bake(gz(ter)); clear_path(a, .8)
    hx, hy, _ = at(a, 0); O = np.zeros(N); pro = neighbour(a, ter, hx, hy, O, N, 0, lambda v: v, O, O, hold=1.0); fcurves(pro.head, 'rotation_euler', np.radians(np.array([[PRO['hr'], PRO['hp'], PRO['hy']]] * N)))
    st = pbr('stone', '#b39a78', rough=.95, spec=.15); nt = st.node_tree; bsdf = nt.nodes['Principled BSDF']
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 9; ns.inputs['Detail'].default_value = 8; rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .3; rp.color_ramp.elements[1].position = .7; rp.color_ramp.elements[0].color = (*lin('#575049')[:3], 1); rp.color_ramp.elements[1].color = (*lin('#a39b8c')[:3], 1)
    ge = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(ge.outputs['Position'], ns.inputs['Vector']); nt.links.new(ns.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], bsdf.inputs['Base Color']); bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = .35; bm_.inputs['Distance'].default_value = .02; nt.links.new(ns.outputs['Fac'], bm_.inputs['Height']); nt.links.new(bm_.outputs[0], bsdf.inputs['Normal'])
    live = {o for g_ in p.gaze for o in [g_] + list(g_.children_recursive)}
    for root in (p.root, pro.root):
        for o in root.children_recursive:
            if o.type == 'MESH' and o not in live:
                if not o.data.materials: o.data.materials.append(st)
                for i in range(len(o.data.materials)): o.data.materials[i] = st
    cx, cy = hx + .52, hy; g = place_on(ter, cx, cy)[2]; d = dune_mesh('dune', 3.3, 2.6); fcurves(d, 'location', [(cx, cy, g - .05)] * N); fcurves(d, 'scale', [(1, .9, q) for q in T(N, (0, .44), (3, .42), (re + 3, .10), (we, .075), (N, .07))]); d.rotation_euler = (0, 0, .4)
    pour(cx, cy, g + .1, -8, re + 4, N, 130, 1.3, 2.6, 13, 1.3)
    # the diggers' kit: flag, brush, rope posts
    wd = pbr('dream_wood', '#8a6237', rough=.8); rd = pbr('dream_red', '#d2402f', rough=.6); wh = pbr('dream_white', '#f3eee2', rough=.7)
    on = lambda f0: [[max(.001, q)] * 3 for q in T(N, (f0, .001), (f0 + 3, 1.2), (f0 + 6, 1))]
    for k, (dx, dy, f0) in enumerate(((-.95, -.35, we), (1.75, -.30, we + 5), (1.70, 1.0, we + 8), (-.95, 1.0, we + 11))):
        q = empty(f'dream_post{k}', (cx + dx, cy + dy, place_on(ter, cx + dx, cy + dy)[2])); cone(q.name + '_p', .022, .018, .75, (0, 0, 0), wd, q, 12); box(q.name + '_f', (.20, .008, .13), (.11, 0, .66), rd, q); fcurves(q, 'scale', on(f0)); fcurves(q, 'rotation_euler', np.stack([NZ(N, .05, 17, k), NZ(N, .05, 13, k + 2), NZ(N, .25, 21, k)], 1))
    b = empty('dream_brush', (0, 0, 0)); cone('dream_brush_h', .016, .022, .42, (0, 0, .10), wd, b, 14); box('dream_brush_f', (.075, .03, .05), (0, 0, .085), pbr('dream_metal', '#b9b9b4', rough=.3, metal=.8), b); box('dream_brush_b', (.07, .026, .10), (0, 0, .015), wh, b)
    sw = lambda f: math.sin(f * .85); vis_ = T(N, (re, 0), (re + 5, 1), (yr - 4, 1), (yr + 4, 0))                          # an unseen hand keeps brushing his snout
    P0 = Vector(at(a, 0, .20, 0, .40)); fcurves(b, 'location', [(P0.x + .10 * sw(f), P0.y - .12, P0.z + .06 + 1.4 * (1 - vis_[f])) for f in range(N)]); fcurves(b, 'rotation_euler', [(R(-28), R(24 * sw(f + 1)), 0) for f in range(N)])
    bpy.context.view_layer.update(); q_ = pro.head.matrix_world.translation; bite = (q_.x - .16, q_.y, q_.z + .02); print('BITE', bite, 'mid', cx, cy, g, 'words', dict(re=re, we=we, lk=lk, tg=tg, se=se, yr=yr, no=no))
    mid = (cx - .02, cy, g + .74); eye = lambda f: at(a, 0, .16, -.02, .385)
    hero_cam(a, [(0, -78, 1.85, .10, .20, 0, 28), (re + 4, -68, 1.62, .02, .21, 0, 29), (we, -82, 1.70, -.02, .21, 0, 29), (lk - 5, -78, 1.55, .0, .21, 0, 30), (lk + 1, -56, .74, .05, .24, 0, 36), (tg + 7, -76, .60, .10, .24, 0, 38), (se + 8, -100, 1.95, .10, .21, 0, 28), (yr, -112, 2.3, .26, .20, 0, 27), (no - 5, -84, 1.7, .10, .24, 0, 29), (no + 3, -58, .52, .02, .30, .1, 36), (br + 3, -46, .34, .0, .33, .1, 42), (N, -42, .30, 0, .33, .1, 44)],
             extra=[(mid, [(0, 1), (no - 6, 1), (no + 3, .12), (N, 0)]), (bite, [(lk - 5, 0), (lk + 1, 1), (tg + 7, 1), (se + 8, 0)]), (eye, [(no - 5, 0), (no + 3, .8), (N, 1)])], shakes=((re + 2, .008, 5),))
