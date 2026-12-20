"""Shots for 'Could a Pigeon Become a Velociraptor?' — one set, one morphing hero. Vertical 9:16.
Each shot rebuilds the set, sets the morph state reached so far, animates this beat's change, and covers it with
camera beats (cut at each beat; anything over SEG frames is split into a punch-in)."""
import bpy, math, random
from mathutils import Vector
import rcore
from rcore import *
from rcast import TRex, Trike, rock
from tri_shots import env_day, place_on
from pcast import PigeonRaptor, tufts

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
    """Lush, bright Cretaceous jungle clearing (reference look): sandy path, dense palms/ferns, warm sun, haze."""
    from rcore import world as sky, sun, sun_vec, grade, ground_mat
    from rcast import terrain, forest
    az, el = 40, 38
    sky(top='#8cc4f0', horizon='#fbecd0', strength=1.25, sun_dir=sun_vec(az, el), sun_col='#ffe6b8')
    sun(az, el, 6.5, '#ffe4b8', 2.5)
    rcore.fill(az + 180, 25, 1.6, '#e8f2d8')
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
    tufts(p)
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
        pos, look = a + F * 0.12 * s + L * side * 0.22 * s + V(0, 0, 0.02 * s), a + V(0, 0, -0.04 * s)
    elif kind == 'tail':
        t = B - F * 0.35 * s
        pos, look = t + L * side * 0.8 * s + V(0, 0, 0.15 * s), t
    return (tuple(pos), tuple(look), lens)


def mv(f, push=0.12, drift=(0, 0, 0)):
    p, l, z = Vector(f[0]), Vector(f[1]), f[2]
    return (tuple(p), tuple(l), z, tuple(p + (l - p) * push + Vector(drift)), tuple(l), z)


def run(C, beats):
    """Reference-style camera: ONE continuous move per shot. Beats are glided to (no hard cuts); between them the
    camera keeps breathing - alternating push-in / pull-out every ~36 frames plus a slow orbit drift."""
    cam = Cam(32, 2.0)
    N = C.N
    bs = sorted([(max(0, min(int(f), N - 1)), s) for f, s in beats], key=lambda x: x[0])
    clean = []
    for f, s in bs:
        if clean and f - clean[-1][0] < 14:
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
def S_b1_drop(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b1_drop')
    z0 = place_on(ter, 0, 0)
    key(p.root, 'location', 0, (z0[0], z0[1], z0[2] + 1.2))
    key(p.root, 'location', 10, z0)
    for w_ in p.wings:
        for f in range(0, 10, 2):
            key(w_, 'rotation_euler', f, (R(70 if f % 4 == 0 else 10), 0, 0))
        key(w_, 'rotation_euler', 12, (0, 0, 0))
    fpb = W(C, 'people', 1, 0.45)
    p.look(fpb - 2, 0, 0); p.look(fpb + 4, 0, 40); p.look(fpb + 20, 0, -40)
    p.bob(int(N * 0.6), N, 8)
    p.blink(int(N * 0.3))
    run(C, [(0, mv(fr(p, 12, 'wide', 1, 28), 0.1)),
            (W(C, 'pigeon', 1, 0.2) - 3, mv(fr(p, 20, 'face', 1, 34), 0.12)),
            (fpb - 3, mv(fr(p, fpb, 'mid', -1, 30), 0.08)),
            (W(C, 'nobody', 1, 0.75) - 3, mv(fr(p, N - 1, 'face', -1, 40), 0.1))])


def S_b2_snack(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b2_snack')
    lurk = TRex('lurker', place_on(ter, 1.6, 1.3), 220, 0.14)
    lurk.stand(0)
    lurk.jawk(int(N * 0.4), 0); lurk.jawk(int(N * 0.5), 25); lurk.jawk(int(N * 0.7), 0)
    p.look(0, 0, 30); p.look(int(N * 0.6), 0, 60)
    for e in p.eyes:
        key(e, 'scale', int(N * 0.7), (1, 1, 1)); key(e, 'scale', int(N * 0.75), (1.25, 1.25, 1.25))
    LH = lurk.head.matrix_world.translation.copy()
    bpy.context.view_layer.update()
    LH = lurk.head.matrix_world.translation.copy()
    run(C, [(0, mv(fr(p, 0, 'mid', 1, 30), 0.08)),
            (W(C, 'teeth', 1, 0.3) - 3, mv((tuple(LH + V(-0.9, -0.9, 0.1)), tuple(LH), 40), 0.15)),
            (W(C, 'snack', 1, 0.8) - 4, mv(fr(p, N - 1, 'face', 1, 42), 0.12))])


def S_b3_size(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b3_size')
    fg = W(C, 'bulks', 1, 0.2)
    ft = W(C, 'turkey', 1, 0.6)
    p.set_size(fg - 1, 1.0); p.set_size(fg + 6, 1.5)
    p.set_size(ft - 2, 1.5); p.set_size(ft + 8, RAPTOR_S * 1.12); p.set_size(ft + 14, RAPTOR_S)
    fi = W(C, "that's", 2, 0.85)
    p.look(fi, 0, 0); p.look(fi + 6, -5, 0)
    run(C, [(0, mv(fr(p, 0, 'wide', 1, 28), 0.0)),
            (ft - 4, ('pos', ) and mv(fr(p, ft + 14, 'wide', 1, 26), -0.05)),
            (fi - 3, mv(fr(p, N - 1, 'face', 1, 36), 0.06))])


def S_b4_movie(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b4_movie')
    p.walk(0, N, 14, 24)
    p.place(0, place_on(ter, 0, 0), -30); p.place(N - 1, place_on(ter, 0.9, -0.5), -30)
    run(C, [(0, mv(fr(p, 0, 'wide', -1, 28), 0.06)),
            (W(C, 'movies', 1, 0.6) - 3, mv(fr(p, int(N * 0.7), 'mid', 1, 30), 0.1))])


def S_b5_teeth(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b5_teeth')
    fs = W(C, 'swaps', 1, 0.3)
    p.shrink(fs, p.beak)
    p.grow(fs + 2, p.snout, 1.0, 8)
    fe = W(C, 'serrated', 1, 0.5)
    p.jaw_open(fe - 2, 0); p.jaw_open(fe + 4, 24); p.jaw_open(fe + 30, 24); p.jaw_open(fe + 36, 0)
    fd = W(C, 'dangerous', 1, 0.75)
    p.look(fd, -8, 0)
    run(C, [(0, mv(fr(p, 0, 'mid', 1, 30), 0.06)),
            (fs - 3, mv(fr(p, fs + 12, 'face', 1, 34), 0.1)),
            (fe - 3, mv(fr(p, fe + 6, 'face', -1, 44), 0.12)),
            (fd - 3, mv(fr(p, fd, 'low', 1, 26), 0.08))])


def S_b6_tail(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b6_tail')
    ff = W(C, 'falling', 1, 0.12)
    p.walk(0, ff + 8, 10, 30)
    key(p.body, 'rotation_euler', ff - 2, (0, 0, 0))
    key(p.body, 'rotation_euler', ff + 6, (0, R(55), 0))
    key(p.body, 'rotation_euler', ff + 26, (0, R(55), 0))
    key(p.body, 'rotation_euler', ff + 34, (0, 0, 0))
    fs = W(C, 'sprouts', 1, 0.45)
    p.shrink(fs, p.fan)
    p.grow(fs + 2, p.tail, 1.0, 10, axes=(0,))
    fd = W(C, 'turn', 1, 0.8)
    P0 = place_on(ter, 0, 0)
    p.place(fd - 10, P0, -30)
    p.place(fd + 6, place_on(ter, 0.8, -0.4), -30)
    p.place(fd + 14, place_on(ter, 1.1, -0.2), 70)
    p.walk(fd - 10, N, 8, 34)
    run(C, [(0, mv(fr(p, 0, 'mid', 1, 30), 0.06)),
            (ff + 2, mv(fr(p, ff + 10, 'face', 1, 30), 0.0)),
            (fs - 3, mv(fr(p, fs + 12, 'tail', 1, 28), 0.08)),
            (fd - 6, mv(fr(p, fd + 10, 'wide', -1, 26), 0.04))])


def S_b7_arms(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b7_arms')
    ft = W(C, 'turn', 1, 0.4)
    for w_ in p.wings:
        p.shrink(ft, w_)
    for a in p.arms:
        p.grow(ft + 2, a, 1.0, 10)
    fc = W(C, 'claws', 1, 0.65)
    for a in p.arms:
        key(a, 'rotation_euler', fc - 2, (0, 0, 0)); key(a, 'rotation_euler', fc + 6, (0, R(-35), 0))
    run(C, [(0, mv(fr(p, 0, 'mid', 1, 30), 0.06)),
            (ft - 3, mv(fr(p, ft + 12, 'arm', 1, 30), 0.1)),
            (W(C, 'feathers', 1, 0.85) - 4, mv(fr(p, N - 1, 'mid', -1, 30), 0.08))])


def S_b8_quill(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b8_quill')
    fl = W(C, 'fabulous', 1, 0.85)
    for a in p.arms:
        key(a, 'rotation_euler', fl - 4, (0, 0, 0)); key(a, 'rotation_euler', fl + 6, (R(25), R(-70), 0))
    p.look(fl, -10, 25)
    p.blink(fl + 8)
    run(C, [(0, mv(fr(p, 0, 'arm', 1, 34), 0.12)),
            (W(C, 'bumps', 1, 0.4) - 3, mv(fr(p, int(N * 0.5), 'arm', -1, 40), 0.1)),
            (W(C, 'still', 1, 0.7) - 3, mv(fr(p, fl, 'mid', 1, 30), 0.06)),
            (fl - 3, mv(fr(p, fl + 6, 'face', 1, 36), 0.1))])


def S_b9_claw(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b9_claw')
    fc = W(C, 'curved', 1, 0.3)
    for c in p.sickles:
        p.grow(fc, c, 1.0, 10)
    fr_ = W(C, 'raptor', 1, 0.7)
    p.look(fr_, -12, 0)
    for a in p.arms:
        key(a, 'rotation_euler', fr_ - 2, (0, 0, 0)); key(a, 'rotation_euler', fr_ + 6, (0, R(-50), R(15)))
    fe = W(C, 'eagle', 1, 0.9)
    p.look(fe, 0, 30)
    run(C, [(0, mv(fr(p, 0, 'mid', -1, 30), 0.06)),
            (fc - 3, mv(fr(p, fc + 12, 'feet', 1, 30), 0.1)),
            (fr_ - 3, mv(fr(p, fr_ + 6, 'low', 1, 24), 0.12)),
            (fe - 3, mv(fr(p, N - 1, 'face', -1, 38), 0.08))])


def S_b10_fight(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b10_fight', -0.6, 0.0, 0)
    pro = Trike('proto', place_on(ter, 2.4, 0.2), 180, 0.28)
    for o in [pro.root] + list(pro.root.children_recursive):
        if o.type == 'MESH' and o.data.materials and 'horn' in o.data.materials[0].name:
            o.hide_render = True
    pro.stand(0)
    fb = W(C, 'bad', 1, 0.3)
    p.walk(0, fb, 12, 26)
    p.place(0, place_on(ter, -0.6, 0), 0); p.place(fb, place_on(ter, 0.4, 0), 0)
    pro.walk(0, fb, 30, 18) if hasattr(pro, 'walk') else None
    pro.place(0, place_on(ter, 3.2, 0.2), 180); pro.place(fb, place_on(ter, 2.0, 0.2), 180)
    fs = W(C, 'stuck', 1, 0.75)
    key(p.body, 'rotation_euler', fs - 12, (0, 0, 0)); key(p.body, 'rotation_euler', fs - 2, (R(-10), R(-20), 0))
    for a in p.arms:
        key(a, 'rotation_euler', fs - 12, (0, 0, 0)); key(a, 'rotation_euler', fs - 2, (0, R(-80), 0))
    mid = (Vector(place_on(ter, 0.4, 0)) + Vector(place_on(ter, 2.0, 0.2))) / 2
    run(C, [(0, mv(fr(p, 0, 'mid', 1, 30), 0.06)),
            (W(C, 'protoceratops', 1, 0.2) - 3, mv((tuple(mid + V(0.4, -3.0, 0.6)), tuple(mid + V(0.4, 0, 0.4)), 30), 0.08)),
            (fb - 3, mv(fr(p, fb, 'face', 1, 36), 0.1)),
            (W(C, 'fossil', 1, 0.5) - 3, mv((tuple(mid + V(-0.5, -2.4, 1.4)), tuple(mid + V(0, 0, 0.3)), 30), 0.0)),
            (fs - 3, mv((tuple(mid + V(0.2, -2.0, 0.5)), tuple(mid + V(0, 0, 0.4)), 34), 0.0))])


def S_b11_end(C):
    N = C.N
    ter = world()
    p = hero(ter, 'b11_end')
    fry = box('fry', (0.012 * 3, 0.012 * 3, 0.09 * 3), (0.5, -0.3, place_on(ter, 0.5, -0.3)[2] + 0.02), pbr('fry', '#f2c14e', rough=0.6), rot=(R(80), 0, R(30)))
    ff = W(C, 'fries', 1, 0.75)
    p.look(ff - 4, 0, 0); p.look(ff + 4, 25, -35)
    for e in p.eyes:
        key(e, 'scale', ff - 2, (1, 1, 1)); key(e, 'scale', ff + 4, (1.35, 1.35, 1.35))
    run(C, [(0, mv(fr(p, 0, 'wide', 1, 26), 0.06)),
            (W(C, 'raptor', 1, 0.45) - 3, mv(fr(p, int(N * 0.5), 'low', -1, 26), 0.08)),
            (ff - 3, mv(fr(p, ff + 4, 'face', 1, 40), 0.12))])
