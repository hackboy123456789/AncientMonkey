"""Shots for 'Could a Pigeon Become a Velociraptor?' — one set, one morphing hero. Vertical 9:16.
Each shot rebuilds the set, sets the morph state reached so far, animates this beat's change, and covers it with
camera beats (cut at each beat; anything over SEG frames is split into a punch-in)."""
import bpy, math, random
import numpy as np
from mathutils import Vector
import rcore
from rcore import *
from rcast import TRex, Trike, rock
from tri_shots import env_day, place_on
from look3 import Pigeon3 as PigeonRaptor
from look3 import Proto3 as PlushProto
from look3 import Rex3 as PlushRex
import jungle2

SEG = 60
RAPTOR_S = 3.4
ORDER = ['b1_drop', 'b2_snack', 'b3_size', 'b4_movie', 'b5_teeth', 'b6_tail', 'b7_arms', 'b8_quill', 'b9_claw', 'b10_fight', 'b11_end']


def V(*a):
    return Vector(a)


def W(C, word, occ=1, frac=0.5):
    return C.wt(word, occ, int(C.N * frac))


def ground_detail(ter, r=3.2, seed=11):
    """Close-up floor: pebbles, grass tufts, fallen leaves, little sprouts around the hero (reference-style lively floor)."""
    from rcore import lin
    rnd = random.Random(seed)
    peb = [pbr(f'pebble{k}', c, rough=0.75) for k, c in enumerate(('#b9a58a', '#8f7d66', '#cdbb9c', '#a08770'))]
    grass = leaf_mat('tuftm', '#6f9a34', '#a7c24a')
    leafm = [pbr(f'litter{k}', c, rough=0.8) for k, c in enumerate(('#b07a3a', '#8a6a2a', '#c8a050', '#6f7a30'))]
    for i in range(160):
        a, d = rnd.uniform(0, math.tau), r * math.sqrt(rnd.random())
        x, y = d * math.cos(a), d * math.sin(a)
        if math.hypot(x, y) < 0.35:
            continue
        z = place_on(ter, x, y)[2]
        k = rnd.random()
        if k < 0.35:
            s_ = rnd.uniform(0.012, 0.05)
            o = sphere(f'pebble_{i}', (x, y, z + s_ * 0.3), (s_ * rnd.uniform(0.8, 1.4), s_, s_ * 0.6), peb[i % 4], None, 10)
            displace_mesh(o, s_ * 0.2, 30, i)
        elif k < 0.65:
            for j in range(7):
                cone(f'tuft_{i}_{j}', 0.006, 0.0, rnd.uniform(0.08, 0.18), (x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), z),
                     grass, None, 4, rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0))
        else:
            sphere(f'leaf_{i}', (x, y, z + 0.004), (rnd.uniform(0.03, 0.06), rnd.uniform(0.015, 0.03), 0.003), leafm[i % 4], None, 8,
                   rot=(0, 0, rnd.uniform(0, math.tau)))


def world():
    """Misty forest set (jungle2); plants are scaled up once he has had his growth spurt."""
    import sys
    a = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'b1_drop'
    return jungle2.make(1.0 if a in ('b1_drop', 'b2_snack', 'b3_size') else 1.9)


def world_v1():
    """Lush, bright Cretaceous jungle clearing (reference look): sandy path, dense palms/ferns, warm sun, haze."""
    from rcore import world as sky, sun, sun_vec, grade, ground_mat
    from rcast import terrain, forest
    az, el = 40, 38
    sky(top='#8cc4f0', horizon='#fbecd0', strength=1.25, sun_dir=sun_vec(az, el), sun_col='#ffe6b8')
    sun(az, el, 6.5, '#ffe4b8', 2.5)
    rcore.fill(az + 180, 25, 2.5, '#eef4de')
    ter = terrain(seed=6, mat=ground_mat('ground', dirt='#b8946a', grass='#7f9c3e', dry='#d4b886', scale=2.0), flat_r=12, amp=2.0)
    forest(ter, n_trees=60, n_ferns=600, n_cycads=40, n_palms=70, n_rocks=14, keep_clear=[(0, 0, 2.4)],
           fern_r=(2.6, 22), radius=(6.0, 45), seed=8, fern_scale=1.35)
    ground_detail(ter)
    from rcast import mountains
    mountains(dist=180, n=11, h=(45, 95), seed=9, color='#6f8f7a')
    grade('#f0e2c0', 8, 70, 0.45, lift=(1.03, 1.02, 0.98), gain=(1.08, 1.03, 0.94), sat=1.2)
    return ter


def hero(ter, shot, x=0.0, y=0.0, hd=-30):
    """Build the hero with every upgrade from earlier beats already applied."""
    p = PigeonRaptor('pr', place_on(ter, x, y), hd)
    k = ORDER.index(shot)
    s = RAPTOR_S if k > ORDER.index('b3_size') else 1.0
    p.size.scale = (s, s, s)
    if k > ORDER.index('b5_teeth'):
        p.snout.scale = (1, 1, 1); p.beak.scale = (0.001,) * 3
    if k > ORDER.index('b6_tail'):
        p.tail.scale = (1, 1, 1); p.fan.scale = (0.001,) * 3
    if k > ORDER.index('b7_arms'):
        for a in p.arms: a.scale = (1, 1, 1)
        for w_ in p.wings: w_.scale = (0.001,) * 3
    if k > ORDER.index('b9_claw'):
        for c in p.sickles: c.scale = (1, 1, 1)
    return p


def hpos(p, f=0):
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    return p.head.matrix_world.translation.copy(), p.body.matrix_world.translation.copy(), p.size.scale.x


def fr(p, f=0, kind='mid', side=1, lens=32, dz=0.0):
    """Framing relative to the hero: 'face', 'mid', 'wide', 'low', 'feet', 'arm', 'tail'."""
    H, B, s = hpos(p, f)
    yaw = p.root.matrix_world.to_euler().z
    F = V(math.cos(yaw), math.sin(yaw), 0)
    L = V(-F.y, F.x, 0)
    if kind == 'face':
        pos, look = H + F * 0.42 * s + L * side * 0.36 * s + V(0, 0, 0.03 * s), H + F * 0.05 * s
    elif kind == 'mid':
        pos, look = B + F * 0.45 * s + L * side * 0.6 * s + V(0, 0, 0.12 * s + dz), (H + B) / 2
    elif kind == 'wide':
        pos, look = B + F * 0.9 * s + L * side * 1.4 * s + V(0, 0, 0.3 * s + dz), (H + B) / 2
    elif kind == 'low':
        pos, look = B + F * 0.35 * s + L * side * 0.45 * s + V(0, 0, -0.14 * s), H
    elif kind == 'feet':
        g = V(B.x, B.y, B.z - 0.17 * s)
        pos, look = g + F * 0.18 * s + L * side * 0.22 * s + V(0, 0, 0.02 * s), g + V(0, 0, 0.01 * s)
    elif kind == 'arm':
        a = B + F * 0.12 * s + L * side * 0.07 * s
        pos, look = a + F * 0.38 * s + L * side * 0.7 * s + V(0, 0, 0.14 * s), a + V(0, 0, 0.0)
    elif kind == 'tail':
        t = B - F * 0.35 * s
        pos, look = t + L * side * 0.8 * s + V(0, 0, 0.15 * s), t
    return (tuple(pos), tuple(look), lens)


def mv(f, push=0.12, drift=(0, 0, 0)):
    p, l, z = Vector(f[0]), Vector(f[1]), f[2]
    return (tuple(p), tuple(l), z, tuple(p + (l - p) * push + Vector(drift)), tuple(l), z)


def run(C, beats, min_gap=14):
    """Reference-style camera: ONE continuous move per shot. Beats are glided to (no hard cuts); between them the
    camera keeps breathing - alternating push-in / pull-out every ~36 frames plus a slow orbit drift."""
    cam = Cam(32, 2.0)
    N = C.N
    bs = sorted([(max(0, min(int(f), N - 1)), s) for f, s in beats], key=lambda x: x[0])
    clean = []
    for f, s in bs:
        if clean and f - clean[-1][0] < min_gap:
            clean[-1] = (clean[-1][0], s)
        else:
            clean.append((f, s))
    clean[0] = (0, clean[0][1])
    bounds = [f for f, _ in clean] + [N]
    glide = 10                                   # frames to glide from one framing to the next
    for i, (f0, s) in enumerate(clean):
        f1 = bounds[i + 1]
        p0, l0, z0 = Vector(s[0]), Vector(s[1]), s[2]
        span = max(1, f1 - f0)
        k = max(1, round(span / 36))
        for j in range(k + 1):
            f = f0 + (glide if (i > 0 and j == 0) else 0) + (span - (glide if i > 0 else 0)) * j // k
            f = min(f, N - 1)
            push = 0.10 if j % 2 else -0.04          # breathe: in, out, in...
            orbit = Vector((-(p0 - l0).y, (p0 - l0).x, 0)).normalized() * 0.04 * (p0 - l0).length * (j - k / 2) / max(k, 1)
            pos = p0 + (l0 - p0) * push + orbit
            cam.at(f, tuple(pos), tuple(l0), z0 * (1.0 + 0.06 * (j % 2)), 'BEZIER')
    return cam


# ====================================================================== shots
# ---------------------------------------------------------------------- ground impact kit
def crater(ter, x, y, r=0.18, f=0, seed=5, name='crater'):
    """Torn-open patch of darker soil with a lumpy raised rim, draped on the terrain; pops open at frame f and stays."""
    import bmesh
    rng = random.Random(seed)
    ph = [rng.uniform(0, math.tau) for _ in range(4)]
    z0 = place_on(ter, x, y)[2]
    bm = bmesh.new()
    na, nr = 110, 22
    lay = bm.loops.layers.color.new('Col')
    rows = []
    for i in range(nr + 1):
        u = i / nr
        row = []
        for a_ in range(na):
            a = math.tau * a_ / na
            R_ = r * (1 + 0.10 * math.sin(3 * a + ph[0]) + 0.07 * math.sin(7 * a + ph[1]) + 0.05 * math.sin(13 * a + ph[2])) * 1.45
            rr = R_ * u
            px, py = rr * math.cos(a), rr * math.sin(a) * 0.86
            g = place_on(ter, x + px, y + py)[2] - z0
            lump = 1 + 0.35 * math.sin(9 * a + ph[3]) * math.sin(4 * a + ph[1]) + 0.12 * math.sin(23 * a + ph[0])
            rim = 0.034 * lump * math.exp(-((u - 0.60) / (0.12 if u < 0.6 else 0.19)) ** 2) * (r / 0.18)
            h = 0.006 + rim - 0.022 * max(0, (u - 0.62) / 0.38) ** 1.5
            h += 0.002 * math.sin(31 * a + 17 * u) * (1 if 0.3 < u < 0.9 else 0)
            row.append(bm.verts.new((px, py, g + h + rng.uniform(-0.003, 0.003))))
        rows.append(row)
    for i in range(nr):
        for a_ in range(na):
            b_ = (a_ + 1) % na
            q = [rows[i][a_], rows[i][b_], rows[i + 1][b_], rows[i + 1][a_]]
            if i == 0:
                continue
            fc = bm.faces.new(q)
            fc.smooth = True
            fc.material_index = 0 if i < nr * 0.34 else 1
    bm.faces.new(rows[1]).material_index = 0
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    from rcore import ground_mat
    me.materials.append(pbr(name + '_deep', '#1c120c', rough=1.0, spec=0.05))
    me.materials.append(ground_mat(name + '_soil', dirt='#46301f', grass='#3a281c', dry='#5c412b', scale=14.0))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z0)
    for ff, v in ((f - 1, 0.001), (f, 0.45), (f + 2, 1.12), (f + 5, 1.0)):
        key(o, 'scale', ff, (v, v, v), 'LINEAR')
    return o


_chunks = {}


def burst(ter, x, y, f, n=120, up=(1.5, 4.4), out=(0.2, 1.1), r0=0.12, green=0.25, seed=1, big=12, name='chunk', emit_z=0.03, k=1.0):
    """Angular soil/sod chunks on real ballistic arcs; they spin, land and STAY on the ground."""
    import bmesh
    rng = random.Random(seed)
    if not _chunks:
        mats = [pbr('chunk_soil', '#5d3b22', rough=1.0), pbr('chunk_soil2', '#7d5533', rough=1.0), pbr('chunk_sod', '#6f8a34', rough=0.9)]
        for mi, m in enumerate(mats):
            for v in range(4):
                bm = bmesh.new()
                bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
                for vert in bm.verts:
                    vert.co *= rng.uniform(0.6, 1.25)
                    vert.co.x *= 1.25; vert.co.z *= 0.75
                me = bpy.data.meshes.new(f'chunk_{mi}_{v}')
                bm.to_mesh(me); bm.free()
                me.materials.append(m)
                _chunks[(mi, v)] = me
    kr = k
    for k in range(n):
        r = rng.uniform(0.011, 0.019) if k < big else (rng.uniform(0.006, 0.010) if k < big + n * 0.35 else rng.uniform(0.002, 0.0045))
        mi = 2 if rng.random() < green else rng.randint(0, 1)
        r *= kr
        o = bpy.data.objects.new(f'{name}_{seed}_{k}', _chunks[(mi, rng.randint(0, 3))])
        bpy.context.scene.collection.objects.link(o)
        a = rng.uniform(0, math.tau)
        rs = r0 * rng.uniform(0.3, 1.0)
        x0, y0 = x + rs * math.cos(a), y + rs * math.sin(a)
        a += rng.uniform(-0.5, 0.5)
        vu, vo = rng.uniform(*up), rng.uniform(*out)
        zs = place_on(ter, x0, y0)[2] + emit_z
        T = 2 * vu / 9.8
        x1, y1 = x0 + math.cos(a) * vo * T, y0 + math.sin(a) * vo * T
        ze = place_on(ter, x1, y1)[2] + r * 0.45
        T += max(0, (zs - ze)) / max(vu, 0.5)
        nf = max(3, int(T * 24))
        key(o, 'scale', f - 1, (0.0001,) * 3, 'CONSTANT'); key(o, 'scale', f, (r, r, r))
        o.rotation_mode = 'XYZ'
        key(o, 'rotation_euler', f, tuple(rng.uniform(0, 6) for _ in range(3)), 'LINEAR')
        key(o, 'rotation_euler', f + nf, tuple(rng.uniform(-14, 14) for _ in range(3)), 'LINEAR')
        for t in list(range(0, nf, 2)) + [nf]:
            tt = t / 24.0
            z = ze if t == nf else max(ze, zs + vu * tt - 4.9 * tt * tt)
            u = t / nf
            key(o, 'location', f + t, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z), 'LINEAR')


def dust(ter, x, y, f, n=60, spread=0.3, seed=2):
    """Low skirt of fine sand kicked outward along the ground."""
    burst(ter, x, y, f, n=n, up=(0.35, 1.1), out=(spread * 1.5, spread * 5.0), r0=0.08, green=0.05, seed=seed, big=0, name='dust', emit_z=0.01)


def path_cam(C, tab, look, fstop=4.0, lens=32, smooth=2.4, shakes=()):
    """Hand-directed continuous camera. tab: (frame, azimuth from hero front in deg [+ = his left], distance, camera height
    above the look point). look(f) -> world look point. Interpolated per frame, then low-passed so it has inertia."""
    import numpy as np
    cam = Cam(lens, fstop)
    F = np.arange(-12, C.N + 12)
    k = [t[0] for t in tab]
    w = np.exp(-0.5 * (np.arange(-8, 9) / smooth) ** 2); w /= w.sum()
    sm = lambda v: np.convolve(np.pad(v, 8, mode='edge'), w, 'valid')
    az, d, h = (sm(np.interp(F, k, [t[i] for t in tab])) for i in (1, 2, 3))
    L = np.array([look(max(0, min(C.N - 1, f))) for f in F])
    L = np.stack([sm(L[:, i]) for i in range(3)], 1)
    for i, f in enumerate(F):
        if 0 <= f < C.N:
            a = math.radians(az[i]); l_ = L[i]
            cam.at(int(f), (l_[0] + d[i] * math.cos(a), l_[1] + d[i] * math.sin(a), l_[2] + h[i]), tuple(l_), None, 'LINEAR')
    for (f, amp, n) in shakes:
        cam.shake(f, amp, n)
    return cam


def S_b1_drop(C):
    """The hook is animated on its original 208 frames, then every key is moved onto the current voice (b1warp.py)."""
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import b1warp
    real, C.N = C.N, b1warp.OLD_N
    _b1_drop(C)
    C.N = real
    assert b1warp.B[-1] == real - 1, ('b1warp.py must end on the last frame', real)
    for a in bpy.data.actions:
        for fc in a.fcurves:
            K = fc.keyframe_points
            co = [0.0] * (2 * len(K)); K.foreach_get('co', co)
            for i in range(0, len(co), 2):
                co[i] = b1warp.g(co[i])
            K.foreach_set('co', co); K.handles_recalc() if hasattr(K, 'handles_recalc') else None
            fc.update()


def _b1_drop(C):
    """Hook: hangs in the air, looks down, tips over, dives head first, STUCK in the ground with his legs kicking,
    yanks himself out, lands beside the crater, shakes it off."""
    N = C.N
    ter = world()
    sc = bpy.context.scene
    sc.render.use_motion_blur = True             # the dive and the debris need it
    sc.render.motion_blur_shutter = 0.35
    HD = -30
    p = hero(ter, 'b1_drop', hd=HD)
    p.stance.parent = p.body; p.stance.location = (0, 0, 0)
    x0, y0, g0 = place_on(ter, 0, 0)
    fw = Vector((math.cos(R(HD)), math.sin(R(HD)), 0))
    FI, FP, FL = 27, 60, 70                      # impact, pull-out, landing
    BK = 0.30                                    # he hops back this far, so the crater stays in frame
    gl = place_on(ter, x0 - fw.x * BK, y0 - fw.y * BK)[2]

    # ---- root path
    zs = {0: 1.70, 5: 1.72, 10: 1.70, 13: 1.70}
    for f in range(14, FI):
        zs[f] = 1.70 - 4.9 * ((f - 13) / 24.0) ** 2
    zs.update({FI: 0.015, 28: -0.02, 31: 0.015, 50: 0.015, 53: 0.03, 56: 0.0, 59: -0.015, 60: 0.08, 62: 0.17, 65: 0.22, 68: 0.12, FL: 0.0})
    def back(f):
        return BK * max(0.0, min(1.0, (f - 59) / 11.0))
    for f, z in zs.items():
        b = back(f)
        g = g0 + (gl - g0) * b / BK
        key(p.root, 'location', f, (x0 - fw.x * b, y0 - fw.y * b, g + z), 'LINEAR' if 13 <= f < 31 or f >= 59 else 'BEZIER')

    # ---- body pitch, neck, head (yaw), all in degrees; + pitch = nose down. Overlap: head/neck a little late.
    B = p.body
    body = [(0, -5), (5, 0), (10, -15), (13, -8), (17, 12), (21, 50), (24, 80), (26, 96), (27, 100), (28, 104), (31, 94), (35, 101),
            (38, 97), (41, 103), (44, 99), (50, 100), (53, 91), (56, 97), (59, 105), (60, 70), (62, 25), (65, -8), (70, 5), (72, 15),
            (76, -6), (80, 0), (109, 0), (114, -4), (124, -4), (134, 2), (139, 35), (142, 24), (146, 37), (151, 18), (160, 0), (172, 0),
            (179, 12), (192, 11), (200, 6), (207, 5)]
    roll = {28: 0, 34: 5, 38: -6, 42: 6, 46: 0, 53: -4, 57: 3, 60: 0, 88: 0, 94: 5, 103: 4, 110: 0, 128: 3, 150: 0, 176: -3, 200: 0}
    fr_ = sorted(set([f for f, _ in body]) | set(roll))
    import numpy as np
    bf, bv = [f for f, _ in body], [v for _, v in body]
    rf, rv = sorted(roll), [roll[k] for k in sorted(roll)]
    for f in fr_:
        key(B, 'rotation_euler', f, (R(float(np.interp(f, rf, rv))), R(float(np.interp(f, bf, bv))), 0),
            'LINEAR' if 17 <= f < 28 else 'BEZIER')
    for f, a in ((0, 0), (3, 4), (6, 16), (10, -15), (14, -10), (18, 10), (22, 32), (25, 52), (27, 60), (58, 60), (61, 45), (63, 20),
                 (67, -10), (70, 0), (74, 25), (78, -15), (83, 0), (110, 0), (137, 10), (140, 42), (143, 28), (147, 44), (152, 15), (161, -6),
                 (170, 0), (180, 15), (200, 15), (207, 17)):
        key(p.neck, 'rotation_euler', f, (0, R(a), 0))
    for f, pit, yaw, rl in ((0, 0, 0, 0), (2, 5, 0, 0), (6, 38, 0, 0), (8, 40, 0, 0), (11, -10, 26, 0), (14, 0, 22, 0), (18, 8, 10, 0), (24, 0, 0, 0),
                            (59, 0, 0, 0), (63, 20, 0, 0), (67, -15, 0, 0), (70, 10, 0, 0), (74, 25, 0, 0),
                            (76, 0, -28, 20), (78, 0, 30, -20), (80, 0, -22, 14), (82, 0, 16, -8), (85, 0, 22, 0),
                            (93, -2, 24, 12), (106, -2, 22, 10), (110, 0, 20, 0), (114, -3, -56, 0), (116, -2, -50, 0), (120, -2, -48, 0),
                            (125, -3, 34, 0), (127, -2, 28, 0), (133, 0, 26, 0), (138, 20, 0, 0), (140, 34, 0, 0), (143, 15, 0, 0), (147, 34, 0, 0),
                            (152, 6, 10, 0), (161, -12, 20, 0), (165, 0, 28, 0), (167, 0, 22, 0), (177, -8, 22, 0), (180, -8, -20, 0),
                            (183, -8, -20, 0), (187, -10, 26, 8), (196, -8, 24, 6), (202, 14, 22, 4), (207, 15, 22, 4)):
        p.look(f, pit, yaw, rl)

    # ---- wings: panicked flapping, thrown open, slammed on impact, push, balance
    for f in range(0, 9, 2):
        p.wing(f, 48 if (f // 2) % 2 == 0 else -42, 80)
    for f, fl, sp in ((10, 62, 85), (14, 60, 82), (18, 72, 78), (22, 42, 60), (25, 20, 36), (27, 15, 25), (29, 0, 85), (32, 42, 80), (36, 5, 70),
                      (39, 20, 74), (43, 4, 70), (47, -20, 80), (50, -20, 80), (53, -36, 78), (56, -18, 80), (59, -8, 82), (61, -50, 85),
                      (64, 50, 85), (67, 66, 85), (70, 70, 82), (74, -10, 42), (76, 22, 30), (78, 4, 34), (80, 14, 18), (84, 0, 0), (92, 0, 0),
                      (96, 24, 34), (101, 20, 30), (107, 0, 0), (136, 0, 0), (140, 26, 26), (150, 16, 20), (158, 0, 0)):
        p.wing(f, fl, sp)
    p.wing(176, 0, 0); p.wing(182, 26, 36, sd=-1); p.wing(194, 22, 32, sd=-1); p.wing(202, -4, 6, sd=-1); p.wing(202, -4, 6, sd=1)

    # ---- legs: paddle in the air, trail behind, kick while stuck, plant on landing
    for f, a, b in ((0, 18, -18), (3, -16, 18), (6, 16, -14), (10, 0, 0), (13, -15, -8), (17, 18, 26), (21, 46, 56), (24, 74, 80), (27, 82, 74),
                    (29, 58, 66), (32, 108, 98), (35, 88, 94), (37, 52, 110), (39, 110, 54), (41, 54, 108), (43, 108, 56), (46, 82, 86),
                    (48, 82, 70), (50, 82, 88), (54, 38, 44), (59, 25, 20), (62, -10, 6), (65, 18, 10), (69, -10, -14)):
        p.leg(f, a, b)
    for sd, (piv, ft) in p.legs.items():         # upside down: hips slide to the rump, legs stretch so the kicks read
        for f, x, z in ((0, 0.0, 1.0), (13, 0.0, 1.0), (24, -0.07, 1.35), (30, -0.09, 1.6), (56, -0.09, 1.6), (61, -0.03, 1.2), (67, 0.0, 1.0)):
            key(piv, 'location', f, (x, 0.04 * sd, -0.06)); key(piv, 'scale', f, (1, 1, z))
    for f, v in body:                            # on the ground: legs cancel the body pitch so the feet stay planted
        if f >= 72:
            p.leg(f, -v)

    # ---- tail fan drags behind the body
    for f, a in ((0, 0), (10, -12), (16, 6), (22, -24), (27, -30), (30, 26), (34, -14), (38, 12), (42, -10), (46, 8), (50, -4), (55, 14), (59, -10),
                 (62, 30), (67, -18), (72, 24), (77, -12), (82, 4), (90, 0), (141, -20), (148, -22), (160, 0), (207, 0)):
        key(p.fan, 'rotation_euler', f, (0, R(a), 0))

    # ---- squash and stretch (feet pivot)
    for f, z in ((0, 1.0), (10, 1.0), (17, 1.02), (21, 1.08), (26, 1.15), (27, 1.0), (28, 0.80), (31, 1.06), (35, 1.0), (50, 1.0), (53, 1.06), (59, 0.84),
                 (61, 1.18), (66, 1.0), (70, 0.96), (72, 0.74), (76, 1.09), (80, 0.985), (84, 1.0), (207, 1.0)):
        q = 1 / math.sqrt(z)
        key(p.size, 'scale', f, (q, q, z), 'LINEAR' if 26 <= f < 28 else 'BEZIER')

    # ---- eyes
    for f, v in ((0, 0.45), (6, 0.35), (8, 0.35), (10, 0.0), (24, 0.0), (26, 1.0), (84, 1.0), (86, 0.05), (95, 0.1), (97, 1.0), (98, 1.0), (100, 0.4),
                 (112, 0.4), (114, 0.1), (118, 0.2), (120, 1.0), (122, 0.15), (134, 0.4), (140, 0.65), (150, 0.6), (158, 0.4), (160, 1.0), (163, 0.2),
                 (175, 0.35), (180, 0.6), (194, 0.62), (199, 1.0), (201, 1.0), (205, 0.6)):
        p.lid(f, v)
    for f, k in ((0, 1), (8, 1), (11, 1.24), (24, 1.24), (27, 1.0), (84, 1.0), (86, 1.24), (91, 1.1), (100, 1.0), (207, 1.0)):
        p.eye_size(f, k)

    # ---- the ground reacts
    crater(ter, x0, y0, 0.18, FI)
    burst(ter, x0, y0, FI, n=170, seed=1, big=24)
    dust(ter, x0, y0, FI, seed=2)
    burst(ter, x0, y0, FP, n=70, up=(1.0, 2.4), out=(0.05, 0.4), r0=0.07, seed=3, big=6)
    lx, ly = x0 - fw.x * BK, y0 - fw.y * BK
    dust(ter, lx, ly, FL + 1, n=30, spread=0.16, seed=4)

    # ---- a sod clod with a sprout rides out on his head, then slides off
    soil, grs = pbr('clod_soil', '#5d3b22', rough=1.0), pbr('clod_green', '#7fae3a', rough=0.8)
    def clod(nm, par):
        e = empty(nm, (0, 0, 0), par)
        m = sphere(nm + '_m', (0, 0, 0), (0.034, 0.03, 0.017), soil, e, 14)
        displace_mesh(m, 0.008, 40, 3)
        for k, (a, l) in enumerate(((-0.45, 0.05), (0.1, 0.065), (0.5, 0.045))):
            cone(f'{nm}_g{k}', 0.006, 0.0, l, (0.006 * (k - 1), 0, 0.01), grs, e, 5, rot=(a, a * 0.5, 0))
        return e
    c1 = clod('clod_a', p.head)
    c1.location = (-0.004, 0, 0.066)
    key(c1, 'scale', FP - 1, (0.001,) * 3, 'CONSTANT'); key(c1, 'scale', FP, (1, 1, 1), 'CONSTANT')
    key(c1, 'location', 92, (-0.004, 0, 0.066)); key(c1, 'location', 97, (0.012, 0.03, 0.058)); key(c1, 'rotation_euler', 92, (0, 0, 0))
    key(c1, 'rotation_euler', 97, (R(-35), R(15), 0)); key(c1, 'scale', 98, (0.001,) * 3, 'CONSTANT')
    bpy.context.scene.frame_set(97); bpy.context.view_layer.update()
    P0 = c1.matrix_world.translation.copy()
    c2 = clod('clod_b', None)
    lf = Vector((-fw.y, fw.x, 0))
    P1 = Vector(P0) + lf * 0.07 + fw * 0.03
    zg = place_on(ter, P1.x, P1.y)[2] + 0.012
    key(c2, 'scale', 97, (0.001,) * 3, 'CONSTANT'); key(c2, 'scale', 98, (1, 1, 1))
    for i in range(0, 8):
        t = i / 24.0
        z = max(zg, P0.z - 4.9 * t * t)
        key(c2, 'location', 97 + i, (P0.x + (P1.x - P0.x) * i / 7, P0.y + (P1.y - P0.y) * i / 7, z), 'LINEAR')
    key(c2, 'location', 106, (P1.x, P1.y, zg + 0.02)); key(c2, 'location', 108, (P1.x, P1.y, zg))
    key(c2, 'rotation_euler', 97, (R(-35), 0, 0)); key(c2, 'rotation_euler', 104, (R(-75), 0, R(20))); key(c2, 'rotation_euler', 108, (R(-60), 0, R(20)))
    dust(ter, P1.x, P1.y, 104, n=14, spread=0.07, seed=6)

    # ---- camera
    zf, zv = sorted(zs), [zs[k] for k in sorted(zs)]
    def look(f):
        fall = float(np.interp(f - 1.5, zf, zv)) + 0.25
        u = max(0.0, min(1.0, (f - 20) / 7.0))
        z = fall * (1 - u) + 0.29 * u if f < 60 else float(np.interp(f, (60, 65, 70, 74, 85, 100, 112, 150, 170, 207), (0.29, 0.42, 0.30, 0.24, 0.27, 0.31, 0.29, 0.21, 0.30, 0.335)))
        b = float(np.interp(f, (0, 12, 21, 27, 58, 70, 84, 100, 112, 150, 170, 185, 207), (-0.03, -0.04, -0.10, -0.01, 0, 0.12, 0.14, 0.17, 0.17, 0.13, 0.17, 0.12, 0.10)))
        return (x0 - fw.x * b, y0 - fw.y * b, g0 + z)
    A = HD
    path_cam(C, [(0, A + 34, 0.72, 0.02), (10, A + 42, 0.66, 0.04), (16, A + 58, 0.85, 0.05), (27, A + 84, 1.02, 0.0), (42, A + 80, 0.96, -0.02),
                 (59, A + 74, 0.86, -0.04), (66, A + 62, 1.02, 0.0), (76, A + 50, 0.92, 0.02), (86, A + 46, 0.80, 0.04), (100, A + 40, 0.60, 0.05),
                 (112, A + 44, 0.70, 0.05), (130, A + 62, 0.92, 0.12), (150, A + 74, 0.94, 0.16), (163, A + 58, 0.80, 0.08), (180, A + 48, 0.60, 0.04),
                 (207, A + 44, 0.50, 0.03)], look, shakes=((FI, 0.022, 8), (FL + 1, 0.006, 5)))


# ====================================================================== acting shots (act.py)
from act import Act, hero_cam, fcurves, gauss


def T(N, *pts):
    """Eased per-frame track through (frame, value) points."""
    import numpy as np
    F = np.arange(N, dtype=float)
    v = np.full(N, float(pts[0][1]))
    for (f0, a), (f1, b) in zip(pts, pts[1:]):
        u = np.clip((F - f0) / max(f1 - f0, 1e-6), 0, 1); u = u * u * (3 - 2 * u)
        m = F >= f0
        v[m] = a + (b - a) * u[m]
    return v


def NZ(N, amp, per, seed=0):
    import numpy as np
    F = np.arange(N, dtype=float)
    return amp * (0.65 * np.sin(2 * np.pi * F / per + seed) + 0.35 * np.sin(2 * np.pi * F / (per * 0.47) + 2.1 * seed + 1))


def act(p, shot, N, seed, **kw):
    a = Act(p, N, seed, RAPTOR_S if ORDER.index(shot) > ORDER.index('b3_size') else 1.0)
    k = ORDER.index(shot)
    af = lambda s: k > ORDER.index(s)
    a.have(beak=not af('b5_teeth'), snout=af('b5_teeth'), fan=not af('b6_tail'), tail=af('b6_tail'), wings=not af('b7_arms'),
           arms=af('b7_arms'), sicklel=af('b9_claw'), sickler=af('b9_claw'))
    return a


def at(a, f, fwd=0.0, left=0.0, up=0.0):
    """World point relative to the hero at frame f (hero units, along his heading)."""
    f = int(max(0, min(a.N - 1, f))); s = a.sz[f]; h = R(a.HD[f])
    return (a.X[f] + (math.cos(h) * fwd - math.sin(h) * left) * s, a.Y[f] + (math.sin(h) * fwd + math.cos(h) * left) * s, a.G[f] + up * s)


def clear_path(a, r=0.55):
    """No plants or rocks in the hero's way."""
    pts = [(a.X[f], a.Y[f], a.sz[f]) for f in range(0, a.N, 6)]
    for o in bpy.data.objects:
        if o.parent is None and o.name.startswith(('fern', 'cyc', 'tree', 'palm', 'rock', 'shrub')):
            q = o.location
            if any(math.hypot(q.x - x, q.y - y) < r * s + 0.5 for x, y, s in pts):
                for c in [o] + list(o.children_recursive):
                    c.hide_render = True


def gz(ter):
    return lambda x, y: place_on(ter, x, y)[2]


def blur():
    sc = bpy.context.scene
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.35


def kick(ter, a, f, n=40, fwd=0.0, big=4, seed=1, power=1.0):
    """Dirt kicked up at the hero's feet, scaled to him."""
    s = math.sqrt(a.sz[int(min(max(f, 0), a.N - 1))])
    x, y, _ = at(a, f, fwd)
    burst(ter, x, y, int(f), n=n, up=(0.5 * s * power, 1.5 * s * power), out=(0.3 * s, 1.3 * s), r0=0.05 * s * s, green=0.12, seed=seed, big=big, name='dust', emit_z=0.01, k=s)


def S_b2_snack(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b2_snack'); a = act(p, 'b2_snack', N, 2)
    t, lk, li, sn = W(C, 'teeth'), W(C, 'looking'), W(C, 'like'), W(C, 'snack')
    a.peck(4); a.peck(12, 0.9)
    a.pulse('hy', 14, 18, 4, 2, 4)
    a.tr('nz', [(t - 3, 0), (t, 0.022), (li, 0.022), (li + 6, 0)]); a.tr('lid', [(t - 4, 0), (t - 1, -0.42), (N, -0.42)])
    a.tr('es', [(t - 3, 0), (t, 0.14), (t + 8, 0.03), (sn - 2, 0.03), (sn + 1, 0.24), (sn + 9, 0.12)])
    a.look(t, 34, -4); a.look(lk + 2, 62, -16, 4); a.step('hd', lk + 3, 26, 5)
    a.step('hd', li, -26, 5); a.look(li + 2, 14, 2, 5)
    a.tr('np', [(sn - 3, 0), (sn, -16), (sn + 4, 14), (sn + 9, 0)]); a.tr('nz', [(sn, 0), (sn + 3, -0.018), (sn + 7, 0)])
    a.tremble(li + 6, N + 6, 0.9, 4); a.tr('bz', [(li, 0), (li + 6, -0.014)])
    a.idle(1.0); a.bake(gz(ter)); clear_path(a)
    # the rex looms up behind him, leans in, sniffs, licks his chops
    x, y, z = at(a, 0, -0.95, -0.42)
    rx = PlushRex('lurker', (x, y, z), a.HD[0] + 20, 1.15)
    adv = T(N, (0, 0.5), (t - 6, 0.36), (lk, 0.2), (li, 0.12), (sn, -0.02), (N, -0.05))
    up = T(N, (0, -1.0), (t - 8, -0.8), (t + 2, 0.05), (t + 7, 0.0))
    h = R(a.HD[0] + 20)
    fcurves(rx.root, 'location', [(x - math.cos(h) * d, y - math.sin(h) * d, z + u) for d, u in zip(adv, up)])
    fcurves(rx.body, 'rotation_euler', [(R(r_), R(q), 0) for r_, q in zip(NZ(N, 3, 26, 1), T(N, (0, -4), (lk, 4), (li, 13), (N, 17)) + NZ(N, 2, 21, 2))])
    fcurves(rx.neck, 'rotation_euler', [(0, R(q), R(y_)) for q, y_ in zip(T(N, (0, 0), (lk, 8), (N, 14)), NZ(N, 5, 33, 3))])
    fcurves(rx.head, 'rotation_euler', [(R(r_), R(q), R(y_)) for r_, q, y_ in zip(T(N, (lk, 0), (lk + 6, 13), (li, 13), (li + 6, -8)) + NZ(N, 3, 19, 4), T(N, (0, 0), (li, 2), (N, 8)) + NZ(N, 3, 17, 5), NZ(N, 6, 29, 6))])
    fcurves(rx.jaw, 'rotation_euler', [(0, R(max(0, q)), 0) for q in T(N, (t - 2, 2), (t + 3, 30), (t + 8, 12), (lk, 6), (li, 6), (li + 6, 24), (sn, 10), (sn + 4, 32), (N, 26)) + NZ(N, 3, 11, 2)])
    hz = lambda f: tuple(Vector(at(a, 0, -0.55 - adv[f] * 0.6, -0.27)) + V(0, 0, 0.62 + up[f]))
    hero_cam(a, [(0, 40, 0.60, 0.05, 0.2, 0.06, 32), (t - 5, 34, 0.55, 0.0, 0.24, 0.05, 32), (t + 5, 24, 1.2, -0.12, 0.34, 0.0, 30), (lk + 4, 20, 1.25, -0.08, 0.34, 0.0, 28),
                 (li + 4, 30, 1.0, -0.05, 0.34, 0.0, 30), (sn - 2, 34, 0.48, 0.0, 0.37, 0.09, 40), (N, 24, 0.27, 0.0, 0.38, 0.13, 46)],
             extra=[(hz, [(t - 5, 0), (t + 4, 0.62), (lk + 2, 0.4), (li + 4, 0.35), (sn - 2, 0.05), (sn + 6, 0)])])


def S_b3_size(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b3_size'); a = act(p, 'b3_size', N, 3)
    b, up, pg, to, tu, th = W(C, 'bulks'), W(C, 'up'), W(C, 'pigeon'), W(C, 'to'), W(C, 'turkey'), W(C, "that's")
    a.tr('lid', [(0, 0), (3, 0.5), (b - 1, 0.5), (b + 2, -0.4), (b + 12, 0)])
    a.tremble(1, b, 1.2, 3); a.tr('bz', [(0, 0), (4, -0.03), (b - 1, -0.035), (b + 2, 0)]); a.tr('sq', [(0, 0), (b - 1, -0.16), (b + 2, 0.22), (b + 6, -0.07), (b + 10, 0)])
    a.grow(b, 1.5, 3, 1.18, 7); a.pulse('wf', b, 40, 2, 3, 6); a.pulse('ws', b, 70, 2, 4, 6)
    a.look(up, -10, 32, 4); a.look(up + 9, 24, 26, 4)
    a.pulse('wsl', pg, 80, 3, 9, 4); a.pulse('wfl', pg, 38, 3, 9, 4); a.look(pg - 1, 40, 0, 4); a.osc('wfl', pg + 3, pg + 14, 14, 5)
    a.look(to - 9, 0, 6, 4)
    a.tr('lid', [(to - 7, 0), (to - 4, 0.55), (tu - 1, 0.6), (tu + 3, -0.42), (tu + 12, -0.2)])
    a.tremble(to - 8, tu, 2.0, 3); a.tr('bz', [(to - 8, 0), (to - 3, -0.04), (tu - 1, -0.05), (tu + 1, 0)])
    a.tr('sq', [(to - 8, 0), (tu - 1, -0.24), (tu + 2, 0.26), (tu + 7, -0.1), (tu + 12, 0.03), (tu + 16, 0)])
    a.grow(tu, RAPTOR_S, 5, 1.14, 8)
    a.pulse('ws', tu, 85, 2, 6, 8); a.pulse('wf', tu, 60, 2, 4, 5); a.pulse('hp', tu, -24, 2, 4, 6)
    a.pulse('ll', tu + 9, -38, 2, 1, 2); a.pulse('llz', tu + 9, -0.3, 2, 1, 2)
    a.look(tu + 14, 22, 12, 4); a.look(th, 26, 2, 3); a.tr('lid', [(th - 2, 0), (th + 2, 0.32), (N, 0.3)]); a.blink(th + 8)
    a.tr('hr', [(th + 2, 0), (th + 8, 13), (N, 13)])
    a.idle(1.1); a.bake(gz(ter)); clear_path(a, 0.5)
    kick(ter, a, b + 1, 26, seed=31); kick(ter, a, tu + 4, 90, seed=32, big=14, power=1.3); kick(ter, a, tu + 13, 30, 0.05, seed=33)
    hero_cam(a, [(0, 30, 0.58, 0.02, 0.21, 0.04, 34), (b - 1, 36, 0.50, 0.0, 0.22, 0.05, 34), (b + 5, 26, 0.72, -0.06, 0.22, 0.03, 30), (up + 8, 44, 0.60, 0.1, 0.2, 0.05, 32), (pg + 4, 58, 0.72, -0.08, 0.22, 0.02, 28),
                 (tu - 3, 40, 0.46, -0.04, 0.26, 0.08, 34), (tu + 4, 34, 0.95, -0.14, 0.24, 0.02, 24), (tu + 13, 42, 0.74, -0.12, 0.24, 0.04, 26), (th - 1, 36, 0.60, -0.02, 0.28, 0.06, 32), (th + 6, 27, 0.36, 0.0, 0.37, 0.09, 42), (N, 20, 0.27, 0.0, 0.38, 0.11, 46)],
             shakes=((b + 1, 0.008, 5), (tu + 4, 0.04, 9), (tu + 13, 0.02, 5)))


def standee(name, loc, hd, s):
    """Life-size cardboard movie raptor (our own silhouette) on a wooden foot; pivot at the ground."""
    import bmesh
    P = [(-1.25, .92), (-.75, .78), (-.35, .80), (0, .98), (.28, 1.28), (.36, 1.52), (.52, 1.64), (.72, 1.60), (1.02, 1.46), (1.0, 1.38), (.80, 1.38), (.98, 1.28), (.94, 1.22), (.66, 1.26), (.52, 1.16), (.44, .92),
         (.58, .84), (.72, .92), (.74, .84), (.60, .72), (.42, .74), (.30, .60), (.34, .40), (.22, .22), (.26, .05), (.44, .0), (.06, .0), (.08, .22), (.14, .40), (.0, .52), (-.14, .40), (-.20, .22), (-.12, .05), (.02, .0), (-.30, .0), (-.32, .22), (-.28, .46), (-.34, .62), (-.75, .70), (-1.25, .86)]
    root = empty(name, loc, rot=(0, 0, R(hd))); e = empty(name + '_p', (0, 0, 0), root)
    for k, (y0, y1, col, sc_) in enumerate(((-.012, .012, '#b58a55', 1.0), (-.016, -.0125, '#5d6b3c', .955))):
        bm = bmesh.new(); c = (0.05, .8)
        A = [bm.verts.new(((c[0] + (x - c[0]) * sc_) * s, y0 * s, (c[1] + (z - c[1]) * sc_) * s)) for x, z in P]
        fc = bm.faces.new(A); g = bmesh.ops.extrude_face_region(bm, geom=[fc])
        for v in g['geom']:
            if isinstance(v, bmesh.types.BMVert): v.co.y = y1 * s
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
        mesh_obj(f'{name}_b{k}', bm, pbr(f'{name}_m{k}', col, rough=0.9), e, smooth=False)
    sphere(name + '_eye', (.66 * s, -.017 * s, 1.52 * s), (.05 * s, .008 * s, .04 * s), pbr(name + '_ey', '#f3d13a', rough=.6), e, 12)
    for k in range(5):
        cone(f'{name}_t{k}', .018 * s, 0, .05 * s, ((.80 +   .035 * k) * s, -.016 * s, 1.40 * s), pbr(name + '_to', '#f6f2e6', rough=.6), e, 5, rot=(R(180), 0, 0))
    box(name + '_foot', (.9 * s, .3 * s, .04 * s), (0, 0, .02 * s), pbr(name + '_w', '#8a6237', rough=.9), e)
    return root, e


def S_b4_movie(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b4_movie', -1.0, 0.55); a = act(p, 'b4_movie', N, 4)
    v, wa, mo, li = W(C, 'velociraptor'), W(C, 'was'), W(C, 'movies'), W(C, 'lied')
    a.walk(0, v + 2, 12, 27); a.tr('bp', [(0, -5), (v, -5), (v + 4, 7), (v + 9, 0)])
    a.look(10, 22, -4); a.look(24, -4, -4); a.tr('lid', [(0, 0.12), (v, 0.12), (v + 4, -0.42), (mo, -0.3), (li, 0.1)])
    a.look(v + 4, 4, -30, 5); a.tr('nz', [(v + 3, 0), (v + 8, 0.02), (wa, 0)]); a.tr('es', [(v + 3, 0), (v + 6, 0.2), (v + 16, 0.04)])
    a.look(wa, 30, 4, 4); a.look(wa + 9, 0, -12, 4)
    a.step('rx', mo - 6, 0.05, 4); a.step('hr', mo - 3, 16, 3); a.step('hr', mo + 3, -16, 3)
    a.peck(li - 5, 0.55, 3, 5); a.hop(li + 5, 0.035, 5, -0.05); a.look(li + 9, 34, 0, 4)
    a.idle(1.0); a.bake(gz(ter)); clear_path(a, 0.6)
    x, y, z = at(a, li - 8, 0.62, -0.02)
    _, e = standee('dream', (x, y, z), a.HD[-1] + 180, 1.55)
    fcurves(e, 'rotation_euler', [(R(q), 0, 0) for q in T(N, (v - 5, 0), (li - 2, 0), (li, -3), (li + 1, 5), (li + 8, 86), (li + 10, 80), (li + 12, 87)) * -1 + NZ(N, 0.8, 13, 1)])
    kick(ter, a, li + 8, 60, 0.7, seed=41, big=8)
    hero_cam(a, [(0, 62, 0.60, 0.0, 0.21, 0.04, 32), (14, 50, 0.62, -0.10, 0.18, 0.05, 28), (26, 34, 0.62, -0.02, 0.24, 0.08, 32), (v, 58, 0.72, -0.02, 0.26, 0.12, 30), (v + 9, 84, 1.12, -0.12, 0.36, 0.30, 26), (wa, 74, 1.0, -0.12, 0.34, 0.26, 28),
                 (mo - 2, 66, 0.86, -0.1, 0.33, 0.24, 28), (li, 74, 0.98, -0.02, 0.28, 0.30, 28), (li + 9, 58, 0.72, 0.02, 0.28, 0.16, 32), (N, 40, 0.42, 0.0, 0.36, 0.1, 40)], shakes=((li + 8, 0.03, 7),))


def S_b5_teeth(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b5_teeth'); a = act(p, 'b5_teeth', N, 5)
    bk, us, fi, so, sw, fu, te, se, tn, kn, da, ish = (W(C, w) for w in ('beak', 'useless', 'fight', 'so', 'swaps', 'full', 'teeth', 'serrated', 'tiny', 'knives', 'dangerous', 'ish'))
    a.peck(bk - 3, 0.95, 3, 3); a.peck(bk + 6, 1.0, 3, 3)
    a.shake_off(us + 1, 20, 5); a.pulse('bp', us, -10, 2, 2, 6)
    for k, l in enumerate('lrl'):                       # shadow boxing with his wings
        a.pulse('ws' + l, fi - 3 + 5 * k, 88, 2, 0, 4); a.pulse('hd', fi - 3 + 5 * k, 14 if l == 'l' else -14, 2, 0, 4); a.pulse('rx', fi - 3 + 5 * k, 0.03, 2, 0, 4)
    a.tremble(so - 2, sw + 1, 2.0, 3); a.tr('lid', [(so - 3, 0), (so, 0.6), (sw, 0.6), (sw + 3, -0.42), (sw + 14, 0)]); a.tr('bz', [(so - 3, 0), (sw - 1, -0.03), (sw + 2, 0)])
    a.pop('beak', sw, 0.001, 2); a.pop('snout', sw + 1, 1.0, 3, 1.4, 9); a.pulse('jw', sw + 1, 48, 2, 4, 4); a.pulse('bp', sw + 1, -13, 2, 1, 7); a.pulse('hp', sw + 1, -18, 2, 3, 6)
    a.look(sw + 11, 30, 14, 4); a.look(fu, -8, 4, 4)
    for f in (fu + 2, fu + 8, te + 2):
        a.pulse('jw', f, 34, 3, 0, 2); a.pulse('hp', f, -10, 3, 0, 3)
    a.look(se, 50, -6, 4, 0, False); a.tr('jw', [(se - 2, 0), (se + 2, 26), (tn - 3, 22), (tn, 0)]); a.osc('hr', se + 3, tn, 7, 9)
    a.look(tn - 1, 0, 0, 4)
    a.tr('jw', [(tn, 0), (tn + 4, 40), (tn + 8, 40), (tn + 10, 8), (kn + 2, 10), (kn + 4, 30), (kn + 8, 0)])   # bites the rock, shakes, spits
    a.tr('bp', [(tn, 0), (tn + 3, -6), (tn + 9, 34), (kn - 1, 30), (kn + 3, -8), (kn + 8, 0)]); a.tr('np', [(tn, 0), (tn + 9, 40), (kn - 1, 34), (kn + 3, -10), (kn + 8, 0)]); a.tr('hp', [(tn, 0), (tn + 9, 20), (kn - 1, 20), (kn + 3, 0)])
    a.osc('hy', tn + 10, kn, 18, 6); a.osc('br', tn + 10, kn, 7, 6, 0.2)
    a.pulse('ll', da - 5, -42, 3, 1, 2); a.pulse('llz', da - 5, -0.35, 3, 1, 2)
    a.tr('bp', [(da - 3, 0), (da + 1, -12), (ish - 4, -12), (ish, 0)]); a.tr('jw', [(da - 2, 0), (da + 2, 44), (ish - 5, 40), (ish - 2, 0)]); a.tr('ws', [(da - 2, 0), (da + 2, 85), (ish - 5, 85), (ish, 0)]); a.tr('wf', [(da - 2, 0), (da + 2, 45), (ish - 5, 40), (ish, 0)])
    a.tremble(da + 2, ish - 4, 1.0, 3); a.tr('lid', [(da - 2, 0), (da + 1, 0.2), (ish - 5, 0.2), (ish - 2, 0.6), (ish + 4, 0.6), (ish + 7, -0.35)])
    a.tr('np', [(ish - 5, 0), (ish, -20), (ish + 2, 30), (ish + 8, 0)]); a.pulse('jw', ish + 1, 26, 1, 1, 4); a.hop(ish + 3, 0.03, 4, -0.05)     # sneeze
    a.look(ish + 8, 34, 4, 3)
    a.idle(1.1); a.bake(gz(ter)); clear_path(a, 0.6)
    x, y, z = at(a, 0, 0.31)
    rk = rock('slab', (x, y, z + 0.03), 0.3, 4, pbr('slab_m', '#6f675a', rough=0.9))
    kick(ter, a, bk, 14, 0.33, seed=51); kick(ter, a, tn + 10, 46, 0.34, seed=52, power=1.2); kick(ter, a, kn + 3, 50, 0.32, seed=53, big=10, power=1.4); kick(ter, a, da, 34, 0.04, seed=54)
    hero_cam(a, [(0, 58, 0.62, 0.0, 0.2, 0.12, 32), (us - 1, 66, 0.42, 0.02, 0.24, 0.24, 40), (us + 6, 40, 0.46, 0.0, 0.34, 0.1, 40), (fi, 26, 0.70, -0.06, 0.24, 0.05, 30), (so, 40, 0.52, -0.04, 0.3, 0.1, 34), (sw - 1, 48, 0.34, 0.0, 0.36, 0.14, 42), (sw + 5, 40, 0.40, -0.03, 0.36, 0.14, 38),
                 (fu, 20, 0.42, -0.02, 0.36, 0.13, 38), (te + 4, 6, 0.30, -0.04, 0.36, 0.16, 42), (se + 1, 40, 0.25, -0.02, 0.36, 0.21, 50), (tn - 1, 72, 0.40, 0.0, 0.3, 0.2, 40), (tn + 10, 80, 0.56, -0.02, 0.17, 0.26, 32), (kn, 62, 0.44, 0.02, 0.18, 0.28, 36), (kn + 8, 44, 0.60, -0.06, 0.26, 0.12, 30),
                 (da, 26, 0.74, -0.18, 0.28, 0.04, 24), (ish - 5, 34, 0.60, -0.18, 0.31, 0.06, 24), (ish + 2, 40, 0.80, 0.0, 0.24, 0.04, 30), (N, 30, 0.42, 0.0, 0.34, 0.08, 38)], shakes=((bk, 0.01, 4), (sw + 1, 0.012, 5), (da, 0.03, 6)))


def S_b6_tail(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b6_tail', -1.6, 0.9); a = act(p, 'b6_tail', N, 6)
    fa, fc, ru, so, sp, lo, tl, wi, bo, no, tu, di = (W(C, w) for w in ('falling', 'face', 'runs', 'so', 'sprouts', 'long', 'tail', 'braced', 'bony', 'now', 'turn', 'dime'))
    a.walk(0, fa + 3, 8, 34, 1.2, True); a.tr('bp', [(0, 14), (fa, 14), (fa + 3, 20), (fa + 8, 57), (ru - 2, 53), (ru + 5, -10), (ru + 12, 0)])
    a.osc('wf', 0, fa + 6, 40, 6); a.tr('ws', [(0, 50), (fa, 60), (fa + 4, 88), (ru - 2, 70), (ru + 4, 0)])
    a.tr('np', [(fa, 0), (fa + 8, 28), (ru - 2, 24), (ru + 4, 0)]); a.tr('hp', [(fa, 0), (fa + 8, -14), (ru - 2, -8), (ru + 4, 0)]); a.tr('bz', [(fa + 2, 0), (fa + 8, -0.055), (ru - 3, -0.055), (ru + 4, 0)])
    a.tr('lid', [(0, -0.2), (fa + 2, -0.42), (fa + 7, 0.6), (fc + 3, 0.6), (fc + 6, -0.1), (ru, 0.1)]); a.tr('sq', [(fa + 6, 0), (fa + 8, -0.2), (fa + 12, 0.04), (fa + 16, 0)])
    a.osc('ll', fa + 9, ru - 2, 26, 7); a.osc('lr', fa + 9, ru - 2, 26, 7, 0.5); a.osc('hy', fc, ru - 2, 12, 8); a.osc('br', fa + 10, ru, 7, 9)
    a.shake_off(ru + 5, 20, 5); a.look(so - 4, 40, 20, 4)
    a.tremble(so - 2, sp + 1, 1.8, 3); a.tr('bp', [(so - 3, 0), (sp - 1, 22), (sp + 2, -16), (sp + 8, 6), (sp + 13, 0)]); a.tr('lid', [(so - 3, 0), (sp - 1, 0.6), (sp + 2, -0.42), (sp + 14, 0)])
    a.pop('fan', sp, 0.001, 2); a.pop('tail', sp + 1, 1.0, 4, 1.3, 9)
    a.look(sp + 7, 74, 0, 5); a.step('hd', sp + 7, 28, 6)
    a.osc('ty', lo, wi, 34, 14); a.pulse('hy', lo + 6, 8, 3, 3, 4); a.step('hd', tl + 2, -28, 5); a.look(tl + 2, 10, 0, 5)
    a.osc('fp', wi, bo + 16, 30, 11); a.hop(bo + 2, 0.03, 5); a.look(bo - 4, 64, 6, 4); a.look(bo + 12, 0, 0, 4)
    # sprint and a hard turn on one foot
    a.tr('bp', [(no - 4, 0), (no, 12), (tu, 12), (tu + 3, -8), (di + 2, 4), (N, 0)]); a.walk(no - 2, tu + 1, 7, 34, 1.2, True)
    a.tr('path', [(tu - 2, 0), (di + 1, 105)]); a.tr('br', [(tu - 3, 0), (tu + 1, -20), (di, -20), (di + 5, 5), (di + 9, 0)]); a.tr('ty', [(tu - 3, 0), (tu + 2, 38), (di, 30), (di + 5, -14), (di + 10, 0)])
    a.tr('rx', [(tu, 0), (di + 2, 0.18)]); a.tr('ws', [(tu - 3, 0), (tu, 70), (di + 2, 60), (di + 7, 0)]); a.tr('wf', [(tu - 3, 0), (tu, 35), (di + 2, 25), (di + 7, 0)]); a.pulse('ll', tu + 1, -34, 3, 6, 4); a.look(di + 5, 22, 0, 3); a.tr('lid', [(di + 3, 0), (di + 7, 0.22)])
    a.idle(1.0); a.bake(gz(ter)); clear_path(a, 0.7)
    kick(ter, a, fa + 8, 110, 0.36, seed=61, big=14, power=1.5); kick(ter, a, sp + 1, 30, -0.1, seed=62); kick(ter, a, tu + 1, 60, 0.0, seed=63, big=8, power=1.2); kick(ter, a, di, 50, 0.0, seed=64)
    hero_cam(a, [(0, 48, 0.72, -0.02, 0.2, 0.06, 28), (fa, 62, 0.74, -0.06, 0.18, 0.1, 28), (fa + 8, 74, 0.72, -0.04, 0.13, 0.1, 28), (fc + 2, 58, 0.5, 0.02, 0.12, 0.14, 34), (ru - 2, 62, 0.56, 0.0, 0.14, 0.12, 34), (ru + 7, 40, 0.58, 0.0, 0.26, 0.06, 34), (so, 78, 0.66, 0.02, 0.22, 0.0, 32),
                 (sp - 1, 112, 0.60, 0.0, 0.2, -0.12, 30), (sp + 6, 134, 1.2, -0.02, 0.2, -0.14, 26), (lo + 5, 116, 1.42, 0.06, 0.2, -0.17, 28), (tl + 4, 128, 1.2, 0.02, 0.2, -0.16, 30), (bo - 2, 140, 0.92, 0.10, 0.2, -0.28, 32), (bo + 8, 118, 1.3, 0.05, 0.2, -0.14, 30), (no, 50, 0.76, -0.06, 0.2, 0.05, 28),
                 (tu, 34, 0.80, -0.12, 0.19, 0.02, 25), (di, -30, 0.78, -0.12, 0.2, 0.0, 25), (di + 8, -26, 0.60, -0.02, 0.26, 0.04, 32), (N, -20, 0.48, 0.0, 0.3, 0.06, 36)], shakes=((fa + 8, 0.05, 8), (tu + 2, 0.015, 5)))


def S_b7_arms(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b7_arms'); a = act(p, 'b7_arms', N, 7)
    wi, fl, an, th, tu, ar, thr, ho, cl, bu, ke, fe = (W(C, w) for w in ('wings', 'fly', 'anymore', 'they', 'turn', 'arms', 'three', 'hooked', 'claws', 'but', 'keeps', 'feathers'))
    a.flap(1, fl - 1, 5, 56, 88); a.tr('rz', [(4, 0), (9, 0.05), (12, 0.02), (16, 0.075), (fl - 2, 0.06), (fl + 2, 0)]); a.tr('lid', [(2, 0), (5, 0.45), (fl - 3, 0.4), (fl, -0.42), (fl + 10, 0)]); a.tr('hp', [(2, 0), (6, -16), (fl - 2, -16), (fl + 3, 0)])
    a.osc('ll', 6, fl, 24, 6); a.osc('lr', 6, fl, 24, 6, 0.5)
    a.tr('sq', [(fl + 1, 0), (fl + 3, -0.26), (fl + 7, 0.08), (fl + 11, 0)]); a.osc('sq', fl + 10, th, 0.05, 7); a.tr('np', [(fl + 4, 0), (fl + 10, 20), (th - 3, 18), (th, 0)]); a.osc('jw', fl + 8, th, 14, 7); a.look(an, 58, 16, 4)
    a.look(th - 3, 0, 6, 4); a.tremble(th - 2, tu + 1, 2.2, 3); a.tr('bz', [(th - 3, 0), (tu - 1, -0.035), (tu + 2, 0)]); a.tr('lid', [(th - 3, 0), (tu - 1, 0.6), (tu + 2, -0.42), (tu + 16, 0)])
    a.pop('wings', tu, 0.001, 2); a.pop('arms', tu + 1, 1.0, 3, 1.35, 9); a.pulse('bp', tu + 1, -14, 2, 1, 8)
    a.look(ar - 1, 40, 22, 4); a.look(ar + 8, -40, 22, 4); a.look(thr - 3, 26, 14, 4)
    a.tr('ap', [(tu + 3, 0), (tu + 7, -48), (cl + 14, -48), (bu, 0)])
    for k, f in enumerate((thr, ho, cl)):
        a.pulse('apl', f, -34, 2, 1, 3); a.pulse('apr', f + 2, -34, 2, 1, 3); a.pulse('hp', f, -8, 2, 0, 4)
    for k in range(3):                                  # air slashes
        l = 'lrl'[k]; a.tr('ap' + l, [(cl + 6 + 4 * k, 0), (cl + 8 + 4 * k, -50), (cl + 11 + 4 * k, 55), (cl + 15 + 4 * k, 0)]); a.pulse('hd', cl + 8 + 4 * k, -16 if l == 'l' else 16, 2, 0, 4); a.pulse('bp', cl + 8 + 4 * k, 8, 2, 0, 4)
    a.tr('jw', [(cl + 4, 0), (cl + 7, 30), (cl + 18, 26), (bu, 0)])
    a.look(ke - 2, 66, 30, 4); a.tr('np', [(ke - 2, 0), (ke + 3, 18), (fe - 1, 18), (fe + 3, -8), (N, -8)]); a.osc('hp', ke + 2, fe, 11, 6); a.tr('arl', [(ke - 3, 0), (ke + 2, 26), (fe, 26), (fe + 3, 0)])
    a.look(fe, 24, -8, 4); a.osc('hd', fe + 1, N + 4, 9, 6); a.osc('br', fe + 1, N + 4, 6, 6, 0.25); a.tr('ap', [(fe, 0), (fe + 4, -55), (N, -45)]); a.tr('ar', [(fe, 0), (fe + 4, 45), (N, 38)]); a.tr('lid', [(fe, 0), (fe + 4, 0.28)])
    a.idle(1.0); a.bake(gz(ter)); clear_path(a, 0.6)
    kick(ter, a, fl + 2, 56, seed=71, big=6); kick(ter, a, tu + 1, 26, seed=72)
    hero_cam(a, [(0, 30, 0.86, -0.02, 0.25, 0.02, 28), (fl - 2, 40, 0.72, -0.12, 0.27, 0.02, 28), (fl + 4, 46, 0.66, -0.02, 0.2, 0.05, 32), (an, 32, 0.46, 0.0, 0.3, 0.08, 38), (tu - 1, 22, 0.52, -0.04, 0.26, 0.08, 34), (tu + 6, 16, 0.66, -0.06, 0.24, 0.06, 30), (ar + 6, 38, 0.52, 0.02, 0.24, 0.1, 34),
                 (thr, 38, 0.47, 0.0, 0.265, 0.13, 38), (cl, 26, 0.45, -0.02, 0.265, 0.13, 38), (cl + 8, 14, 0.62, -0.08, 0.24, 0.08, 28), (bu - 2, 34, 0.60, -0.04, 0.26, 0.05, 30), (ke + 3, 58, 0.44, 0.03, 0.24, 0.1, 38), (fe, 48, 0.40, 0.03, 0.26, 0.1, 38), (N, 26, 0.64, -0.03, 0.25, 0.04, 30)], shakes=((fl + 2, 0.03, 6), (tu + 1, 0.012, 5)))


def S_b8_quill(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b8_quill', -0.8, 0.45); a = act(p, 'b8_quill', N, 8)
    re, ha, sc_, li, bu, wh, fe, pl, bo, he, st, fl, bt, lo, fa = (W(C, w) for w in ('really', 'had', 'scientists', 'little', 'bumps', 'where', 'feathers', 'plugged', 'bone', 'he', 'still', 'fly', 'but', 'looks', 'fabulous'))
    a.walk(0, re + 2, 13, 22); a.look(4, 30, -4); a.tr('lid', [(0, 0.2), (re, 0.2), (ha, 0)])
    a.tr('apl', [(re, 0), (re + 6, -78), (sc_ - 2, -70), (sc_ + 4, -42), (bo + 6, -42), (he, 0)]); a.tr('arl', [(re, 0), (re + 6, 38), (sc_, 40), (sc_ + 5, 30), (bo + 6, 30), (he, 0)]); a.osc('ayl', re + 7, sc_, 22, 12); a.look(re + 4, 48, 8, 5); a.look(ha + 6, 18, 0, 4)
    a.look(sc_, 46, 24, 5); a.tr('np', [(sc_, 0), (sc_ + 6, 14), (bo, 14), (bo + 6, 0)])
    a.osc('hr', sc_ + 6, bu, 12, 16); a.osc('ayl', sc_ + 6, bo, 9, 21); a.tr('lid', [(sc_ + 4, 0), (sc_ + 8, 0.2), (li - 1, 0.2), (li + 2, -0.42), (bu + 8, -0.3), (wh, 0)])
    for k in range(5):
        a.pulse('hp', fe + 4 * k, -7, 1, 0, 3); a.pulse('br', fe + 4 * k, 5 if k % 2 else -5, 1, 0, 3); a.pulse('lid', fe + 4 * k, 0.5, 1, 0, 2)
    a.look(bo + 1, 14, -2, 4)
    # one more try at flying: run-up, jump, flail, flop, then the pose
    a.tr('bp', [(he, 0), (he + 4, 14), (fl - 3, 14), (fl + 1, -14), (fl + 9, 26), (fl + 14, 34), (bt - 1, 30), (bt + 4, 0)]); a.walk(he + 1, fl - 2, 8, 30, 1.2, True)
    a.hop(fl, 0.13, 11, 0.16, sq=0.72); a.osc('ap', fl - 6, fl + 11, 60, 4); a.tr('lid', [(fl, 0), (fl + 2, -0.42), (fl + 9, -0.42), (fl + 11, 0.6), (bt - 2, 0.6), (bt + 2, 0)]); a.tr('bz', [(fl + 10, 0), (fl + 12, -0.05), (bt - 1, -0.05), (bt + 4, 0)]); a.osc('br', fl + 12, bt, 6, 8)
    a.shake_off(bt, 16, 4); a.look(lo, 26, -6, 4)
    a.tr('bp', [(fa - 5, 0), (fa - 2, 10), (fa + 3, -15), (N, -14)]); a.tr('ap', [(fa - 4, 0), (fa + 3, -72), (N, -66)]); a.tr('ar', [(fa - 4, 0), (fa + 3, 56), (N, 50)]); a.tr('fp', [(fa - 4, 0), (fa + 4, 30), (N, 26)]); a.step('hd', fa - 1, 20, 5); a.osc('ty', fa + 2, N + 4, 20, 10)
    a.look(fa, 14, 8, 4, 10); a.tr('lid', [(fa, 0), (fa + 4, 0.2), (fa + 7, 0.6), (fa + 10, 0.6), (fa + 13, 0.2)])
    a.idle(1.0); a.bake(gz(ter)); clear_path(a, 0.6)
    kn = pbr('knob', '#f4ead0', rough=0.5)
    ar = p.arms[0]
    for k in range(5):                                   # arm feathers pop off, quill knobs show, feathers plug back in one by one
        q = bpy.data.objects[f'{ar.name}_q{k}']; s0 = tuple(q.scale); l0 = tuple(q.location)
        off, on = li + 1 + k, fe + 4 * k
        v = T(N, (off, 1), (off + 2, 0.001), (on, 0.001), (on + 2, 1.35), (on + 6, 1)); d = T(N, (off, 0), (off + 3, 0.05), (on - 1, 0.05), (on + 2, 0))
        fcurves(q, 'scale', [[max(w, 0.001) * c for c in s0] for w in v]); fcurves(q, 'location', [(l0[0], l0[1] + w, l0[2] - w * 0.4) for w in d])
        b_ = sphere(f'{ar.name}_kn{k}', (lambda x: (x, 0.2 * x + 0.80 * np.interp(x, (0, .05, .105), (.027, .0185, .0125)), np.interp(x, (0, .05, .105), (0, -.04, -.05)) - 0.45 * np.interp(x, (0, .05, .105), (.027, .0185, .0125))))(0.018 + 0.0205 * k), (0.0054,) * 3, kn, ar, 12)
        u = T(N, (bu + 2 * k, 0.001), (bu + 2 * k + 2, 1.6), (bu + 2 * k + 6, 1), (on, 1), (on + 5, 0.001)); fcurves(b_, 'scale', [[max(w, 0.001)] * 3 for w in u])
    kick(ter, a, fl, 40, seed=81); kick(ter, a, fl + 11, 90, 0.05, seed=82, big=10, power=1.2)
    mac = (0.105, 0.075)
    hero_cam(a, [(0, 40, 0.72, 0.0, 0.22, 0.04, 30), (re, 52, 0.54, 0.0, 0.26, 0.07, 34), (ha + 4, 36, 0.50, -0.02, 0.28, 0.1, 36), (sc_, 44, 0.56, 0.02, 0.26, 0.1, 34), (sc_ + 12, 62, 0.38, 0.05, 0.25, 0.14, 42), (li, 70, 0.29, 0.06, 0.215, 0.12, 48), (bu + 6, 60, 0.24, 0.05, 0.205, 0.108, 50), (wh, 74, 0.25, 0.06, 0.205, 0.108, 50),
                 (pl, 58, 0.27, 0.05, 0.21, 0.108, 48), (bo + 2, 46, 0.42, 0.0, 0.29, 0.1, 38), (he + 2, 62, 0.70, -0.04, 0.22, 0.04, 28), (fl - 2, 72, 0.80, -0.1, 0.22, 0.06, 26), (fl + 6, 64, 0.84, -0.14, 0.22, 0.04, 26), (fl + 13, 50, 0.56, 0.0, 0.16, 0.12, 32), (bt + 4, 38, 0.48, 0.0, 0.28, 0.08, 36), (fa - 2, 46, 0.62, -0.08, 0.24, 0.04, 30), (fa + 7, 20, 0.70, -0.12, 0.26, 0.02, 28), (N, 2, 0.50, -0.06, 0.32, 0.05, 32)],
             shakes=((fl + 11, 0.035, 7),))


def S_b9_claw(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b9_claw'); a = act(p, 'b9_claw', N, 9)
    up, on, gi, cu, cl, ea, ft, he, gr, so, ne, bl, no, ra, nt, eg, kd = (W(C, w) for w in ('upgrade', 'one', 'giant', 'curved', 'claw', 'each', 'foot', 'held', 'ground', 'so', 'never', 'blunt', 'now', 'raptor', 'not', 'eagle', 'kind'))
    a.osc('hr', 2, on, 10, 12); a.pulse('ap', 4, -40, 4, 6, 4); a.look(up, 34, 10, 4); a.look(on - 4, 20, 44, 5); a.tr('np', [(on - 4, 0), (on + 2, 26), (cl, 26), (cl + 5, 0)]); a.tr('bp', [(on - 4, 0), (on + 2, 10), (cl, 10), (cl + 5, 0)])
    a.tr('ll', [(on - 2, 0), (on + 4, -46), (cl + 3, -46), (cl + 8, 0)]); a.tr('llz', [(on - 2, 0), (on + 4, -0.2), (cl + 3, -0.2), (cl + 8, 0)]); a.osc('ll', gi - 2, cu, 6, 3)
    a.pop('sicklel', cu, 1.7, 3, 1.4, 9); a.tr('lid', [(gi, 0), (cu - 1, 0.5), (cu + 2, -0.42), (cl + 6, 0)]); a.pulse('hp', cu, -30, 2, 2, 6); a.pulse('bp', cu, -10, 2, 2, 6); a.osc('skl', cu + 4, cl + 4, 22, 5)
    a.look(ea - 4, -30, 30, 4); a.hop(ea, 0.03, 5); a.pop('sickler', ea + 5, 1.7, 3, 1.4, 9); a.look(ft, 14, 4, 4); a.pulse('jw', ft, 26, 3, 3, 4)
    a.tr('skl', [(he - 2, 0), (he + 3, -34), (gr, -34), (gr + 3, 26), (gr + 6, -30), (gr + 9, 26), (gr + 12, -20), (bl + 6, -20), (no, 0)]); a.osc('skr', gr, ne, 26, 7); a.look(he, 40, 36, 4)
    a.look(so - 2, -6, 0, 4); a.walk(so, bl + 4, 11, 24, 1.3); a.tr('ap', [(so, 0), (so + 4, -50), (bl, -50), (bl + 5, 0)]); a.osc('ap', so + 4, bl, 16, 11)
    a.shake_off(bl + 5, 10, 3)
    a.tr('bz', [(no - 2, 0), (ra - 3, -0.045), (ra, 0)]); a.tr('sq', [(no - 2, 0), (ra - 3, -0.18), (ra + 1, 0.16), (ra + 5, 0)]); a.tr('bp', [(no - 2, 0), (ra - 3, 16), (ra + 1, -13), (nt - 2, -12), (nt + 3, 0)]); a.tr('jw', [(ra - 2, 0), (ra + 1, 46), (nt - 5, 40), (nt - 1, 0)])
    a.tr('ap', [(ra - 3, 0), (ra + 1, -62), (nt - 3, -58), (nt + 2, 0)]); a.tr('ar', [(ra - 3, 0), (ra + 1, 48), (nt - 3, 44), (nt + 2, 0)]); a.tr('fp', [(ra - 2, 0), (ra + 3, 28), (nt, 0)]); a.tremble(ra + 2, nt - 3, 1.4, 3); a.pulse('lr', ra - 4, -44, 3, 0, 2); a.pulse('lrz', ra - 4, -0.35, 3, 0, 2)
    a.look(nt, 30, -26, 4); a.look(nt + 7, -30, -28, 5)
    a.tr('bz', [(eg - 2, 0), (eg + 1, -0.05), (kd + 1, -0.05), (kd + 7, 0)]); a.tr('np', [(eg - 2, 0), (eg + 1, 30), (kd + 1, 24), (kd + 7, 0)]); a.tr('lid', [(eg - 3, -0.3), (eg, 0.6), (eg + 5, 0.6), (kd, -0.42), (kd + 8, 0.2)]); a.look(kd, 26, 0, 4); a.tremble(eg, kd + 3, 1.4, 3)
    a.idle(1.0); a.bake(gz(ter)); clear_path(a, 0.6)
    # something with wings zooms over
    x, y, z = at(a, eg, 0.0); bird = empty('dream_bird', (x, y, z + 2.3)); bm_ = pbr('bird_m', '#4a3a2c', rough=0.9)
    sphere('dream_bird_b', (0, 0, 0), (0.32, 0.1, 0.09), bm_, bird, 14)
    ws = []
    for sd in (1, -1):
        e = empty(f'dream_bird_w{sd}', (0, 0.05 * sd, 0), bird); sphere(f'dream_bird_wm{sd}', (0, 0.35 * sd, 0), (0.16, 0.38, 0.02), bm_, e, 14); ws.append((sd, e))
    h = R(a.HD[int(eg)] + 78); u = T(N, (eg - 9, -6.0), (kd + 6, 6.0))
    fcurves(bird, 'location', [(x + math.cos(h) * d - 0.35 * math.sin(h), y + math.sin(h) * d, z + 1.75 + 0.05 * d * d) for d in u]); bird.rotation_euler = (0, 0, h)
    for sd, e in ws: fcurves(e, 'rotation_euler', [(R(sd * 32 * math.sin(f * 1.05)), 0, 0) for f in range(N)])
    kick(ter, a, cu, 20, 0.05, seed=91); kick(ter, a, ea + 5, 40, seed=92); kick(ter, a, gr + 3, 20, 0.05, seed=93); kick(ter, a, ra, 90, 0.03, seed=94, big=12, power=1.3)
    hero_cam(a, [(0, 40, 0.62, 0.0, 0.24, 0.05, 32), (up, 28, 0.50, 0.0, 0.3, 0.08, 36), (on, 44, 0.62, 0.0, 0.2, 0.06, 32), (gi, 50, 0.42, 0.02, 0.1, 0.06, 38), (cu - 1, 46, 0.26, 0.03, 0.07, 0.07, 46), (cl, 58, 0.24, 0.03, 0.06, 0.07, 46), (ea, 34, 0.70, -0.06, 0.2, 0.03, 28), (ft + 3, 24, 0.54, -0.04, 0.27, 0.06, 32),
                 (he + 2, 40, 0.34, 0.03, 0.08, 0.05, 40), (gr + 6, 54, 0.28, 0.02, 0.05, 0.04, 42), (so + 3, 60, 0.62, -0.08, 0.19, 0.04, 28), (ne + 4, 44, 0.60, -0.08, 0.19, 0.05, 28), (bl + 4, 32, 0.60, -0.02, 0.24, 0.05, 32), (no + 2, 26, 0.50, -0.06, 0.27, 0.07, 32), (ra + 1, 30, 0.80, -0.19, 0.27, 0.02, 23), (nt - 3, 20, 0.66, -0.19, 0.3, 0.04, 23),
                 (nt + 5, 38, 0.58, -0.06, 0.33, 0.04, 30), (eg, 46, 0.92, -0.16, 0.36, 0.0, 24), (kd, 34, 0.54, 0.0, 0.26, 0.06, 34), (N, 24, 0.30, 0.0, 0.36, 0.1, 44)], shakes=((cu, 0.008, 4), (ea + 5, 0.015, 5), (ra, 0.045, 8)))


def S_b10_fight(C):
    N = C.N; ter = world(); blur()
    import numpy as np
    p = hero(ter, 'b10_fight', -1.5, 0.0, 0); a = act(p, 'b10_fight', N, 10)
    pk, fi, pr, bad, idea, we, fo, ex, th, bo, stk, ev = (W(C, w) for w in ('picks', 'fight', 'protoceratops', 'bad', 'idea', 'we', 'fossil', 'exactly', 'that', 'both', 'stuck', 'forever'))
    a.walk(0, fi, 12, 26); a.tr('bp', [(0, 10), (fi, 10), (fi + 5, 0)]); a.osc('hy', 2, fi, 14, 14); a.tr('lid', [(0, 0.2), (fi, 0.2), (fi + 4, -0.2), (bad - 3, -0.2), (bad, -0.42), (we, -0.3)])
    a.pulse('ap', fi + 2, -50, 3, 8, 4); a.osc('ap', fi + 4, fi + 14, 22, 4); a.pulse('jw', fi + 3, 34, 3, 6, 4); a.osc('rz', fi + 6, bad - 6, 0.012, 7)
    a.osc('hd', fi + 8, bad - 4, 8, 12)
    a.look(bad, 34, 0, 4); a.pulse('np', bad + 5, 22, 3, 1, 5); a.pulse('nz', bad + 5, -0.018, 3, 1, 5); a.tremble(bad, we, 1.4, 4); a.look(idea + 4, 0, -4, 4)
    J = fo - 3
    a.tr('bz', [(we - 2, 0), (J - 2, -0.045), (J, 0)]); a.tr('bp', [(we - 2, 0), (J - 2, 16), (J + 2, -24), (ex, -20), (th, -30), (N, -30)]); a.hop(J, 0.12, 9, 0.2, sq=0.74)
    a.tr('ap', [(J - 2, 0), (J + 2, -70), (ex, -30), (N, -30)]); a.tr('jw', [(J - 2, 0), (J + 1, 42), (ex + 2, 42), (ex + 5, 14), (N, 14)]); a.tr('ll', [(J, 0), (J + 4, -66), (N, -66)]); a.osc('skl', ex, stk, 26, 6)
    a.osc('br', ex, stk, 11, 9); a.osc('hd', ex, stk, 9, 12); a.osc('hy', ex, stk, 16, 8); a.osc('ap', ex, stk, 24, 7); a.osc('rx', ex, stk, 0.02, 10); a.tr('np', [(J, 0), (J + 4, -10), (ex + 4, 24), (N, 24)])
    a.idle(1.0)
    for k_, v in a.ch.items(): v[stk:] = v[stk]                     # turned to stone, mid-tangle
    a.bake(gz(ter)); clear_path(a, 0.8)
    sP = 1.9
    hx, hy, _ = at(a, ex + 4, 0.0); D = 1.02
    px = T(N, (0, 1.9), (pr - 2, 1.35), (pr + 6, 0.22), (we, 0.2), (J, 0.2), (J + 9, 0.0), (stk, 0.05)) + (NZ(N, 0.05, 9, 1) * (np.arange(N) > ex) * (np.arange(N) < stk))
    pro = PlushProto('proto', (hx + D, hy, 0), 180, sP)
    frz = lambda v: np.concatenate([v[:stk], np.full(N - stk, v[stk])])
    F = np.arange(N); fight = (F > J + 8).astype(float)
    mvx = np.abs(np.gradient(gauss(px, 1.5))) ; gait = np.clip(mvx / 0.03, 0, 1); ph = np.cumsum(mvx) / 0.36
    stomp = T(N, (pr + 9, 0), (pr + 12, 1), (pr + 14, 0), (pr + 18, 1), (pr + 20, 0), (pr + 24, 1), (pr + 26, 0))
    fcurves(pro.root, 'location', np.stack([frz(hx + D + px), np.full(N, hy + 0.0), np.array([place_on(ter, hx + D + q, hy)[2] for q in frz(px)])], 1))
    fcurves(pro.root, 'rotation_euler', np.stack([F * 0, F * 0, np.radians(180 + frz(NZ(N, 5, 24, 3) + fight * NZ(N, 9, 10, 2)))], 1))
    fcurves(pro.body, 'location', np.stack([F * 0, F * 0, 0.26 + frz(np.abs(np.sin(ph * np.pi * 2)) * 0.02 * gait + fight * NZ(N, 0.012, 8, 4))], 1))
    fcurves(pro.body, 'rotation_euler', np.radians(np.stack([frz(NZ(N, 2.5, 19, 5) + fight * NZ(N, 8, 9, 6)), frz(-6 * stomp + NZ(N, 2, 15, 7) + T(N, (J - 4, 0), (J, 9), (J + 9, -10), (ex + 6, -4))), F * 0], 1)))
    fcurves(pro.head, 'rotation_euler', np.radians(np.stack([frz(NZ(N, 6, 21, 8) + fight * NZ(N, 13, 8, 1)), frz(12 * stomp + NZ(N, 5, 17, 9) + T(N, (J - 4, 0), (J, 20), (J + 7, -14), (ex + 8, 6))), frz(NZ(N, 9, 27, 2) + fight * NZ(N, 12, 11, 5))], 1)))
    for (sd, fx), piv in pro.legs.items():
        o = (0.0 if sd == 1 else 0.5) + (0.25 if fx < 0 else 0)
        fcurves(piv, 'rotation_euler', np.radians(np.stack([F * 0, frz(-26 * np.sin((ph + o) * np.pi * 2) * gait + (-34 * stomp if (sd == 1 and fx > 0) else 0) + fight * NZ(N, 9, 7, sd + fx * 9)), F * 0], 1)))
    for k, f in enumerate((pr + 14, pr + 20, pr + 26, J + 9, ex + 6, bo - 4, stk)):
        x = hx + D + px[int(f)] - 0.3
        burst(ter, x if k < 3 else hx + D * 0.5, hy, int(f), n=30 if k < 3 else 70, up=(0.8, 2.4), out=(0.4, 1.8), r0=0.16, green=0.1, seed=100 + k, big=6, name='dust', k=1.8)
    mid = lambda f: tuple(Vector((a.X[f] * 0.5 + 0.5 * (hx + D + px[f]), hy, a.G[f] + 0.80)))
    hd = lambda f: (hx + D + px[f] - 0.55, hy, a.G[f] + 0.62)
    hero_cam(a, [(0, 48, 0.72, -0.04, 0.22, 0.05, 28), (fi, 34, 0.60, -0.06, 0.26, 0.07, 30), (pr, 66, 1.35, -0.02, 0.2, 0.0, 28), (pr + 14, 74, 1.4, -0.03, 0.2, 0.0, 28), (bad - 4, 66, 1.4, -0.02, 0.22, 0.0, 30), (bad + 2, 36, 0.36, 0.0, 0.36, 0.09, 42), (idea + 3, 28, 0.30, 0.0, 0.37, 0.1, 44), (we + 3, 72, 1.7, -0.03, 0.2, 0.0, 28), (J + 2, 84, 1.75, -0.08, 0.2, 0.0, 26),
                 (ex, 74, 1.5, -0.04, 0.2, 0.0, 28), (th, 98, 1.25, 0.04, 0.22, 0.0, 32), (bo, 110, 1.4, 0.1, 0.2, 0.0, 30), (stk - 2, 94, 1.45, 0.04, 0.2, 0.0, 30), (stk + 5, 84, 1.25, -0.02, 0.2, 0.0, 32), (ev, 70, 1.35, 0.06, 0.2, 0.0, 32), (N, 56, 1.75, 0.45, 0.16, 0.0, 30)],
             extra=[(mid, [(fi, 0), (pr + 3, 0.85), (bad - 4, 0.7), (bad + 2, 0), (idea + 4, 0), (we + 4, 0.85), (ex, 1), (N, 1)]), (hd, [(pr + 8, 0), (pr + 14, 0.25), (pr + 24, 0.25), (bad - 2, 0)])], shakes=((pr + 14, 0.02, 4), (pr + 20, 0.02, 4), (J + 9, 0.05, 8)))


def S_b11_end(C):
    N = C.N; ter = world(); blur()
    p = hero(ter, 'b11_end', -1.3, 0.75); a = act(p, 'b11_end', N, 11)
    pg, we, ra, ca, ou, an, st, wa, yo, fr_ = (W(C, w) for w in ('pigeon', 'went', 'raptor', 'came', 'out', 'and', 'still', 'wants', 'your', 'fries'))
    a.walk(0, ra - 3, 12, 27); a.look(pg - 2, 30, -4); a.look(we + 2, 0, -4); a.tr('lid', [(0, 0.2), (ra - 3, 0.2), (ra, 0)])
    a.tr('bz', [(ra - 6, 0), (ra - 2, -0.04), (ra + 1, 0)]); a.tr('bp', [(ra - 6, 0), (ra - 2, 14), (ra + 2, -13), (ca + 2, -12), (ou, 0)]); a.tr('jw', [(ra - 1, 0), (ra + 2, 46), (ca, 42), (ca + 4, 0)]); a.tr('ap', [(ra - 3, 0), (ra + 1, -62), (ca, -56), (ou, 0)]); a.tr('ar', [(ra - 3, 0), (ra + 1, 46), (ca, 40), (ou, 0)]); a.tremble(ra + 2, ca + 2, 1.4, 3); a.pulse('lr', ra - 3, -44, 3, 0, 2)
    a.look(ou - 1, 28, 0, 4); a.pulse('jw', ou + 3, 16, 3, 2, 4)
    for f in (an, an + 5, an + 10): a.pulse('hp', f, -11, 2, 0, 3)          # sniff sniff
    a.look(an, -26, 6, 4); a.look(st + 1, 8, 30, 3); a.tr('es', [(st, 0), (st + 3, 0.3), (N, 0.2)]); a.tr('lid', [(st, 0), (st + 2, -0.42), (N, -0.42)])
    a.tr('bz', [(wa - 2, 0), (yo, -0.05), (fr_ - 2, -0.05), (fr_ + 1, 0)]); a.osc('hd', wa, fr_ - 2, 9, 5); a.osc('ty', wa, fr_, 26, 6); a.tr('bp', [(wa - 2, 0), (yo, 18), (fr_ - 2, 20), (fr_ + 2, 40), (fr_ + 5, 42), (fr_ + 8, 0)]); a.tr('np', [(fr_ - 2, 0), (fr_ + 3, 40), (fr_ + 5, 36), (fr_ + 8, -8)])
    a.tr('rx', [(fr_ - 2, 0), (fr_ + 3, 0.2)]); a.tr('jw', [(fr_ - 3, 0), (fr_, 44), (fr_ + 3, 40), (fr_ + 5, 13), (N, 13)]); a.look(fr_ + 6, 30, 0, 3)
    a.idle(1.0); a.bake(gz(ter)); clear_path(a, 0.6)
    FC = fr_ + 4
    x, y, z = at(a, fr_ + 4, 0.31)
    m = pbr('fry', '#f2c14e', rough=0.6)
    fry = box('fry', (0.03, 0.03, 0.3), (x, y, z + 0.03), m, rot=(R(84), 0, R(20))); fry2 = box('fry2', (0.012, 0.012, 0.11), (0.082, 0, -0.016), m, p.snout, rot=(R(88), 0, R(8)))
    fcurves(fry, 'scale', [[1.0 if f < FC else 0.001] * 3 for f in range(N)]); fcurves(fry2, 'scale', [[0.001 if f < FC else 1.0] * 3 for f in range(N)])
    kick(ter, a, ra, 70, 0.03, seed=111, big=8, power=1.2); kick(ter, a, FC - 1, 50, 0.32, seed=112, big=4)
    hero_cam(a, [(0, 44, 0.74, -0.02, 0.22, 0.04, 28), (we, 58, 0.58, -0.08, 0.2, 0.05, 28), (ra - 3, 36, 0.60, -0.1, 0.25, 0.05, 28), (ra + 3, 26, 0.80, -0.19, 0.27, 0.02, 23), (ou, 40, 0.56, -0.02, 0.29, 0.06, 32), (an + 3, 28, 0.40, 0.0, 0.35, 0.1, 40), (st + 3, 46, 0.62, 0.05, 0.27, 0.2, 34), (yo, 64, 0.90, 0.02, 0.17, 0.32, 28), (fr_ + 1, 54, 0.80, 0.0, 0.17, 0.27, 28), (fr_ + 7, 34, 0.42, 0.0, 0.32, 0.12, 36), (N, 24, 0.32, 0.0, 0.36, 0.12, 42)],
             shakes=((ra, 0.04, 7), (FC, 0.02, 5)))
