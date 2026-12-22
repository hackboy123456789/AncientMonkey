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
ORDER = ['c1_early', 'c2_locals', 'c3_size', 'c4_teeth', 'c5_tail', 'c6_arms', 'c7_feathers', 'c8_claw', 'c9_fight', 'c10_fossil']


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
    a = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'c1_early'
    return jungle2.make(1.0 if a in ('c1_early', 'c2_locals', 'c3_size') else 1.9)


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
    s = RAPTOR_S if k > ORDER.index('c3_size') else 1.0
    p.size.scale = (s, s, s)
    if k > ORDER.index('c4_teeth'):
        p.snout.scale = (1, 1, 1); p.beak.scale = (0.001,) * 3
    if k > ORDER.index('c5_tail'):
        p.tail.scale = (1, 1, 1); p.fan.scale = (0.001,) * 3
    if k > ORDER.index('c6_arms'):
        for a in p.arms: a.scale = (1, 1, 1)
        for w_ in p.wings: w_.scale = (0.001,) * 3
    if k > ORDER.index('c8_claw'):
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
    a = Act(p, N, seed, RAPTOR_S if ORDER.index(shot) > ORDER.index('c3_size') else 1.0)
    k = ORDER.index(shot)
    af = lambda s: k > ORDER.index(s)
    a.have(beak=not af('c4_teeth'), snout=af('c4_teeth'), fan=not af('c5_tail'), tail=af('c5_tail'), wings=not af('c6_arms'),
           arms=af('c6_arms'), sicklel=af('c8_claw'), sickler=af('c8_claw'))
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


