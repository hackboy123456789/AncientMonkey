"""Shot functions S_<id>(C) for 'Why It Sucked to Be a Stegosaurus' (6 Shorts)."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcast import *
from qcast import human
from acast import gas_puffs
from kcast import delivery_truck, stone, fern_bush
from scast import *
from tri_shots import env_day, env_golden, museum_room, place_on

STRIDE = 1.2   # metres per walk period (amp 18) at scale 0.8


def V(*a):
    return Vector(a)


def plains(seed=3, clear=30, golden=False, extra=(), **kw):
    cl = [(0, 0, clear)] + list(extra)
    if golden:
        return env_golden(seed=seed, clear=cl, **kw)
    return env_day(seed=seed, clear=cl, **kw)


def env_dusk(seed=33, clear=40, **kw):
    return env_golden(az=-20, el=8, seed=seed, clear=[(0, 0, clear)], red=True, sun_s=5.5, **kw)


def pop_in(o, f, s=1.0, dur=6):
    key(o, 'scale', f - 1, (0.001,) * 3)
    key(o, 'scale', f + dur, (s * 1.12,) * 3)
    key(o, 'scale', f + dur + 4, (s,) * 3)


def pop_out(o, f, s=1.0, dur=6):
    key(o, 'scale', f - 1, (s,) * 3)
    key(o, 'scale', f + dur, (0.001,) * 3)


def hologram(root, color='#5ad0ff', strength=2.5, skip=()):
    m = pbr('holo', color, rough=0.3, alpha=0.28, emit=color, emit_s=strength)
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH' and not any(o.name.startswith(s) for s in skip):
            o.data.materials.clear()
            o.data.materials.append(m)
    return m


def stego_walk(a, ter, f0, f1, p0, heading, period=28, **kw):
    d = STRIDE * a.S / 0.8 * (f1 - f0) / period
    h = math.radians(heading)
    p1 = (p0[0] + d * math.cos(h), p0[1] + d * math.sin(h))
    a.place(f0, place_on(ter, *p0), heading, 'LINEAR')
    a.place(f1, place_on(ter, *p1), heading, 'LINEAR')
    a.walk(f0, f1, period, **kw)
    return p1


def rex_walk(r, ter, f0, f1, p0, p1, heading, period=30, amp=22):
    r.place(f0, place_on(ter, *p0), heading, 'LINEAR')
    r.place(f1, place_on(ter, *p1), heading, 'LINEAR')
    r.walk(f0, f1, period, amp)


def hz_of(ter, x=0, y=0):
    return ground_z(ter, x, y)


def school_bus(name='bus', loc=(0, 0, 0), heading=0):
    root = empty(name, loc)
    root.rotation_euler = (0, 0, R(heading))
    yel = pbr(name + '_y', '#f2b81c', rough=0.4)
    dark = pbr(name + '_d', '#1c1c1e', rough=0.5)
    glass = pbr(name + '_g', '#202a33', rough=0.08, spec=0.9)
    box(name + '_box', (9.0, 2.5, 2.6), (0, 0, 1.75), yel, root)
    box(name + '_nose', (1.2, 2.4, 1.3), (5.1, 0, 1.1), yel, root)
    for k in range(7):
        box(f'{name}_win{k}', (0.9, 2.52, 0.8), (-3.6 + k * 1.15, 0, 2.35), glass, root)
    box(name + '_stripe', (9.02, 2.52, 0.12), (0, 0, 1.55), dark, root)
    for x in (-3.0, 3.3):
        for sd in (1, -1):
            cone(f'{name}_wh{x}{sd}', 0.5, 0.5, 0.34, (x, 1.12 * sd, 0.5), dark, root, 20, rot=(R(90), 0, 0))
    return root


def shark(name='shark', loc=(0, 0, 0), heading=0, s=1.0):
    root = empty(name, loc)
    root.rotation_euler = (0, 0, R(heading))
    root.scale = (s, s, s)
    m = pbr(name + '_m', '#6f7f8e', rough=0.4, spec=0.5)
    w = pbr(name + '_w', '#e6e6e0', rough=0.5)
    limb(name + '_b', [(-1.6, 0, 0.0), (-0.6, 0, 0.05), (0.6, 0, 0.05), (1.6, 0, -0.05)],
         [(0.08, 0.08), (0.42, 0.45), (0.38, 0.4), (0.12, 0.1)], m, root)
    cone(name + '_fin', 0.3, 0.02, 0.7, (0.1, 0, 0.4), m, root, 8, rot=(0, R(-25), 0))
    cone(name + '_tail', 0.22, 0.02, 0.8, (-1.6, 0, 0.3), m, root, 8, rot=(0, R(-40), 0))
    for sd in (1, -1):
        sphere(f'{name}_eye{sd}', (1.2, 0.22 * sd, 0.12), (0.05, 0.03, 0.05), pbr('eye_wet', '#0b0806', rough=0.05), root, 10)
    sphere(name + '_belly', (0.3, 0, -0.18), (1.1, 0.3, 0.18), w, root, 16)
    return root


def couch(name='couch', loc=(0, 0, 0), heading=0, s=1.0):
    root = empty(name, loc)
    root.rotation_euler = (0, 0, R(heading))
    root.scale = (s, s, s)
    c = pbr(name + '_m', '#4a6aa8', rough=0.45, spec=0.7)   # shiny = wet
    box(name + '_seat', (2.2, 0.9, 0.45), (0, 0, 0.45), c, root)
    box(name + '_back', (2.2, 0.25, 0.7), (0, -0.4, 0.95), c, root)
    for sd in (1, -1):
        box(f'{name}_arm{sd}', (0.25, 0.9, 0.55), (1.0 * sd, 0, 0.75), c, root)
        sphere(f'{name}_cush{sd}', (0.45 * sd, 0.05, 0.72), (0.44, 0.38, 0.12), pbr(name + '_cm', '#6a8ac8', rough=0.4, spec=0.7), root, 16)
        sphere(f'{name}_back{sd}', (0.45 * sd, -0.3, 1.05), (0.42, 0.12, 0.28), pbr(name + '_cm', '#6a8ac8', rough=0.4, spec=0.7), root, 16)
    for k in range(3):   # dripping water
        sphere(f'{name}_drip{k}', (-0.6 + 0.6 * k, 0.46, 0.22), (0.04, 0.04, 0.07), pbr('drip', '#bfe6ff', rough=0.05, spec=0.9), root, 8)
    return root


def water(name='sea', z=0.0, size=200):
    m = pbr(name + '_m', '#2a6f9a', rough=0.08, spec=0.8)
    return box(name, (size, size, 0.1), (0, 0, z), m)


def victorian(name, loc, heading, coat='#3a2e26'):
    """1800s scientist: dark coat, top hat."""
    h = human(name, loc, heading, shirt=coat, pants='#2a2420', skin='#d8a888')
    hm = pbr(name + '_top', '#161412', rough=0.6)
    cone(name + '_hat', 0.11, 0.115, 0.24, (0, 0, 1.74), hm, h, 24)
    cone(name + '_brim', 0.2, 0.2, 0.02, (0, 0, 1.73), hm, h, 24)
    return h


def frame_of(C, word, occ=1, frac=0.5):
    return C.wt(word, occ, int(C.N * frac))


# ================================================================== PART 1: tiny brain
def S_p1_hook(C):
    N = C.N
    ter = plains(seed=3, clear=34, az=35, el=24, trees=40, ferns=70, fern_r=(16, 80))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    a.head_rot(0, 0, 0)
    bus = school_bus('bus', place_on(ter, -0.6, 4.6), 0)
    fb = frame_of(C, 'bus', 1, 0.2)
    pop_in(bus, fb - 4, 1.0, 5)
    fl = frame_of(C, 'lime', 1, 0.75)
    hw = a.head_world(0)
    lm = lime('lime', (hw.x + 0.1, hw.y, hw.z + 0.85), 0.6)
    pop_in(lm, fl - 3, 0.6, 5)
    a.head_rot(fl, -8, 18, 0)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cam.at(0, (2.5, -15.5, hz + 2.2), (-0.5, 2.0, hz + 1.6))
    cam.at(fl - 6, (2.8, -14.0, hz + 2.0), (-0.2, 1.4, hz + 1.5))
    cam.at(N, (4.2, -5.0, hz + 1.2), (hw.x, hw.y, hw.z + 0.6))


def S_p1_title(C):
    N = C.N
    ter = plains(seed=5, clear=34, golden=True, az=40, el=12, trees=45, ferns=80, fern_r=(14, 80))
    a = Stego('a', place_on(ter, 0, 0), -20)
    stego_walk(a, ter, 0, N, (-1.0, 0.4), -20, 30)
    a.head_rot(0, 0, 0)
    a.head_rot(N, -6, 22, 0)
    hz = hz_of(ter)
    cam = Cam(28, 5)
    cam.at(0, (7.5, -7.5, hz + 1.0), (0, 0, hz + 1.6))
    cam.at(N, (6.0, -5.8, hz + 0.9), (0.4, 0, hz + 1.6))


def S_p1_brain(C):
    N = C.N
    museum_room()
    a = Stego('a', (0, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hologram(a.root, '#5ad0ff', 2.2)
    hw = a.head_world(0)
    br = brain('brain', (0.12, 0, 0.06), 0.2, a.head)
    hologram(br, '#ff6fa0', 6.0)
    fb = frame_of(C, 'brain', 1, 0.35)
    pop_in(br, fb, 0.2, 6)
    point('brainglow', (hw.x + 0.1, hw.y - 0.3, hw.z + 0.1), '#ff6fa0', 60, 0.1)
    point('bl', (hw.x, hw.y - 1.0, hw.z + 0.6), '#ff9ab0', 120, 0.3)
    point('key', (2, -6, 5), '#bfe8ff', 2000, 1.0)
    ft = frame_of(C, 'truck', 1, 0.85)
    tr = delivery_truck('truck', (-1.0, 5.5, 0), 0)
    pop_in(tr, ft - 4, 1.0, 6)
    cam = Cam(30, 5)
    cam.at(0, (1.5, -13.5, 2.4), (-0.5, 0, 1.6))
    cam.at(fb - 4, (3.3, -3.2, 1.2), (hw.x, hw.y, hw.z))
    cam.at(ft - 8, (3.6, -2.8, 1.1), (hw.x, hw.y, hw.z))
    cam.at(N, (4.0, -15.0, 3.0), (-0.5, 2.5, 1.6))


def S_p1_butt(C):
    N = C.N
    ter = plains(seed=8, clear=30, az=40, el=30, trees=35, ferns=60, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    s1 = victorian('sci1', place_on(ter, -2.2, -3.2), 90)
    s2 = victorian('sci2', place_on(ter, -0.6, -3.6), 110, coat='#2a3040')
    fh = frame_of(C, 'hips', 1, 0.4)
    fb = frame_of(C, 'butt', 1, 0.85)
    hp = a.hip_world(0)
    sp = sphere('space', (hp.x, 0, hp.z + 0.1), (0.5, 0.45, 0.4), pbr('void', '#120c0a', rough=0.9, alpha=0.55))
    pop_in(sp, fh, 1.0, 6)
    fsec = frame_of(C, 'second', 1, 0.7)
    pop_out(sp, fsec - 2, 1.0, 4)
    bb = brain('buttbrain', (hp.x, 0, hp.z + 0.15), 0.9)
    hologram(bb, '#ff6fa0', 3.0)
    pop_in(bb, fsec, 0.9, 6)
    wobble(bb, 'rotation_euler', 2, 0.15, 18)
    for s, f in ((s1, fh), (s2, fh + 6)):
        key(s, 'rotation_euler', f - 1, s.rotation_euler[:])
        key(s, 'location', fb, s.location[:])
        key(s, 'location', fb + 8, (s.location.x, s.location.y, s.location.z + 0.35))
        key(s, 'location', fb + 14, s.location[:])
    cam = Cam(26, 5)
    cam.at(0, (3.5, -11.0, hz + 1.8), (-0.6, 0, hz + 1.4))
    cam.at(fh, (1.5, -7.5, hz + 1.9), (hp.x, 0, hp.z))
    cam.at(N, (0.6, -6.0, hz + 2.0), (hp.x, 0, hp.z + 0.2))


def S_p1_myth(C):
    N = C.N
    museum_room()
    a = Stego('a', (0, 0, 0), 0)
    a.stand(0)
    hologram(a.root, '#5ad0ff', 2.0)
    hp = a.hip_world(0)
    bb = brain('buttbrain', (hp.x, 0, hp.z + 0.15), 0.9)
    fs = frame_of(C, 'spoiler', 1, 0.05)
    fd = frame_of(C, "didn't", 1, 0.15)
    pop_out(bb, fd, 0.9, 6)
    fbird = frame_of(C, 'birds', 1, 0.3)
    fe = frame_of(C, 'energy', 1, 0.55)
    glow = sphere('glyco', (hp.x, 0, hp.z + 0.1), (0.35, 0.3, 0.28), pbr('gly', '#ffd84a', rough=0.3, emit='#ffcf3a', emit_s=3.0))
    pop_in(glow, fe, 1.0, 6)
    fsn = frame_of(C, 'snack', 1, 0.9)
    ck = cone('cookie', 0.45, 0.45, 0.12, (hp.x, -0.2, hp.z + 1.4), pbr('cookie_m', '#b07a3a', rough=0.7), None, 24, rot=(R(80), 0, 0))
    for k in range(6):
        a_ = k / 6 * math.tau
        sphere(f'chip{k}', (0.22 * math.cos(a_), 0.22 * math.sin(a_), 0.07), (0.06, 0.06, 0.03), pbr('choc', '#3a2010', rough=0.6), ck, 8)
    pop_in(ck, fsn - 4, 1.0, 6)
    wobble(ck, 'rotation_euler', 2, 0.4, 30)
    point('key', (2, -6, 5), '#bfe8ff', 2000, 1.0)
    point('gl', (hp.x, -1.2, hp.z + 0.5), '#ffd86a', 200, 0.3)
    cam = Cam(30, 5)
    cam.at(0, (0.2, -7.5, 2.4), (hp.x, 0, hp.z))
    cam.at(N, (-0.3, -6.2, 2.6), (hp.x, 0, hp.z + 0.4))
    cam.shake(fd, 0.04, 6)


def S_p1_joke(C):
    N = C.N
    ter = plains(seed=11, clear=34, golden=True, az=40, el=14, trees=45, ferns=90, fern_r=(14, 80))
    a = Stego('a', place_on(ter, -3, 0), 0)
    stego_walk(a, ter, 0, N, (-3.0, 0), 0, 30)
    br = brain('brain', (0.1, 0, 0.08), 0.12, a.head)
    hologram(br, '#ff9ab0', 4.0)
    fr = frame_of(C, 'respect', 1, 0.85)
    a.head_rot(fr - 4, 0, 0)
    a.head_rot(fr + 4, -8, 25, 0)
    hz = hz_of(ter)
    cam = Cam(26, 5)
    cam.at(0, (4.0, -8.0, hz + 1.3), (-1.5, 0, hz + 1.4))
    cam.at(fr - 6, (5.5, -6.0, hz + 1.0), (0.5, 0, hz + 1.2))
    cam.at(N, (5.2, -3.6, hz + 0.9), (1.8, 0, hz + 0.9))


# ================================================================== PART 2: roof lizard
def S_p2_hook(C):
    N = C.N
    ter = plains(seed=14, clear=30, az=30, el=26, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), -35)
    a.stand(0)
    a.head_rot(0, 0, 0)
    fl = frame_of(C, 'lie', 1, 0.8)
    a.head_rot(fl - 2, -10, 25, 0)
    a.jawk(fl, 14)
    a.jawk(fl + 8, 0)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cam.at(0, (5.2, -5.0, hz + 0.7), (1.0, -0.8, hz + 1.2))
    cam.at(N, (4.5, -4.2, hz + 0.75), (1.2, -0.8, hz + 1.0))
    cam.shake(fl, 0.05, 8)


def _flat_plates(a, f, ang=88, ip='BEZIER'):
    for i, p in enumerate(a.plates):
        sd = 1 if i % 2 else -1
        key(p, 'rotation_euler', f, (R(ang * sd), 0, 0), ip)


def _up_plates(a, f, ip='BEZIER'):
    for i, p in enumerate(a.plates):
        sd = 1 if i % 2 else -1
        key(p, 'rotation_euler', f, (R(-8 * sd), 0, 0), ip)
        key(p, 'location', f, p.location[:], ip)


def S_p2_name(C):
    N = C.N
    ter = plains(seed=16, clear=30, az=40, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    m = victorian('marsh', place_on(ter, 3.6, -3.4), 140)
    fm = frame_of(C, 'marsh', 1, 0.35)
    pop_in(m, fm - 3, 1.0, 5)
    fflat = frame_of(C, 'flat', 1, 0.65)
    _up_plates(a, fflat - 6)
    _flat_plates(a, fflat + 6)
    ftile = frame_of(C, 'tiles', 1, 0.8)
    rf = roof_tiles('roof', (-0.5, 0, 2.7), 3.6, 1.8, a.root)
    pop_in(rf, ftile, 1.0, 6)
    cam = Cam(26, 5)
    cam.at(0, (3.0, -12.0, hz + 2.4), (-0.5, 0, hz + 1.6))
    cam.at(fflat, (2.0, -9.0, hz + 4.0), (-0.5, 0, hz + 1.8))
    cam.at(N, (1.6, -8.0, hz + 4.6), (-0.6, 0, hz + 2.0))


def S_p2_argue(C):
    N = C.N
    museum_room()
    a = Stego('a', (0, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    point('key', (2, -7, 6), '#fff1dc', 9000, 1.0)
    point('rim', (-4, 6, 4), '#9ad0ff', 4000, 1.0)
    point('top', (0, 0, 7), '#ffffff', 5000, 2.0)
    words = [('one', 1), ('two', 1), ('flat', 1), ('sideways', 1), ('pointy', 1)]
    fs = [frame_of(C, w, o, (k + 1) / 6) for k, (w, o) in enumerate(words)]
    _up_plates(a, 0)
    for k, f in enumerate(fs):
        for i, p in enumerate(a.plates):
            sd = 1 if i % 2 else -1
            loc0 = Vector(p.location)
            if k == 0:     # one row: all on the midline
                key(p, 'location', f - 4, loc0[:])
                key(p, 'location', f + 2, (loc0.x, 0, loc0.z))
                key(p, 'rotation_euler', f + 2, (0, 0, 0))
            elif k == 1:   # two rows, side by side pairs
                key(p, 'location', f + 2, (loc0.x, 0.35 * sd, loc0.z))
                key(p, 'rotation_euler', f + 2, (R(-12 * sd), 0, 0))
            elif k == 2:   # flat
                key(p, 'rotation_euler', f + 2, (R(88 * sd), 0, 0))
            elif k == 3:   # sideways
                key(p, 'rotation_euler', f + 2, (0, 0, R(90)))
            else:          # pointy end down
                key(p, 'rotation_euler', f + 2, (R(180), 0, 0))
                key(p, 'location', f + 2, (loc0.x, loc0.y, loc0.z + 1.0))
    for f in fs:
        key(a.body, 'location', f - 1, (0, 0, 0))
        key(a.body, 'location', f + 2, (0, 0, 0.08))
        key(a.body, 'location', f + 6, (0, 0, 0))
    cam = Cam(28, 5)
    cam.at(0, (1.5, -8.0, 3.0), (-0.6, 0, 1.9))
    cam.at(N, (2.2, -7.4, 3.3), (-0.6, 0, 2.0))


def S_p2_wrong(C):
    N = C.N
    ter = plains(seed=18, clear=30, golden=True, az=40, el=14, trees=40, ferns=80, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    fu = frame_of(C, 'straight', 1, 0.2)
    _flat_plates(a, 0)
    _flat_plates(a, fu - 3)
    _up_plates(a, fu + 4, 'BACK')
    fst = frame_of(C, 'stuck', 1, 0.85)
    hz = hz_of(ter)
    sign = box('namesign', (0.08, 2.6, 0.7), (2.6, -3.4, hz + 1.4), pbr('sign_m', '#efe7d2', rough=0.6))
    post = box('signpost', (0.1, 0.1, 1.4), (2.6, -3.4, hz + 0.7), pbr('wood', '#6a4a2e', rough=0.7))
    cu = bpy.data.curves.new('signtxt', 'FONT')
    cu.body = 'STEGOSAURUS\n= ROOF LIZARD'
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.size = 0.26
    cu.extrude = 0.01
    tx = bpy.data.objects.new('signtxt', cu)
    bpy.context.scene.collection.objects.link(tx)
    tx.data.materials.append(pbr('signink', '#2a1c12', rough=0.7))
    tx.location = (2.66, -3.4, hz + 1.4)
    tx.rotation_euler = (R(90), 0, R(90))
    tx.parent = None
    for o in (sign, post):
        pop_in(o, fst - 3, 1.0, 5)
    pop_in(tx, fst - 3, 1.0, 5)
    cam = Cam(26, 5)
    cam.at(0, (2.5, -11.0, hz + 1.8), (-0.6, 0, hz + 1.8))
    cam.at(fu + 8, (3.0, -10.0, hz + 1.6), (-0.4, 0, hz + 2.0))
    cam.at(N, (6.5, -8.5, hz + 1.4), (1.5, -2.0, hz + 1.5))
    cam.shake(fu + 4, 0.05, 6)


def S_p2_joke(C):
    N = C.N
    ter = plains(seed=19, clear=30, az=40, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    rf = roof_tiles('roof', (-0.5, 0, 2.7), 3.6, 1.8, a.root)
    fr = frame_of(C, 'roof', 1, 0.35)
    pop_in(rf, fr - 3, 1.0, 5)
    fsh = frame_of(C, 'shark', 1, 0.65)
    fc = frame_of(C, 'couch', 1, 0.88)
    sea = water('sea', hz - 50)
    sh = shark('shark', (0, -2.5, hz - 49.6), 0, 1.5)
    pop_in(sh, fsh - 2, 1.5, 6)
    wobble(sh, 'rotation_euler', 2, 0.12, 24)
    cc = couch('couch', (0, -2.3, hz - 49.9), 15, 1.2)
    pop_in(cc, fc - 2, 1.2, 6)
    pop_out(sh, fc - 2, 1.5, 3)
    # cut from the stego to the sea scene (camera jumps)
    cam = Cam(28, 5)
    cam.at(0, (3.0, -12.0, hz + 2.6), (-0.5, 0, hz + 1.8))
    cam.at(fsh - 4, (2.0, -10.0, hz + 2.8), (-0.5, 0, hz + 2.0))
    cam.at(fsh - 3, (4.5, -9.0, hz - 47.6), (0, -2.4, hz - 49.4), ip='CONSTANT')
    cam.at(N, (3.6, -7.8, hz - 47.8), (0, -2.4, hz - 49.4))


# ================================================================== PART 3: useless armor
def S_p3_hook(C):
    N = C.N
    ter = plains(seed=21, clear=30, az=40, el=28, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    fu = frame_of(C, 'useless', 1, 0.6)
    p = a.plates[5]
    wobble(p, 'rotation_euler', 0, 0.0, 10)
    for k, d in enumerate((0, 10, -8, 6, -4, 0)):
        key(p, 'rotation_euler', fu + k * 3, (R(8 + d), 0, 0))
    cam = Cam(32, 5)
    cam.at(0, (1.0, -6.5, hz + 3.2), (-0.4, 0, hz + 2.4))
    cam.at(N, (0.5, -5.2, hz + 3.0), (-0.4, 0, hz + 2.5))
    cam.shake(fu, 0.04, 6)


def S_p3_thin(C):
    N = C.N
    museum_room()
    a = Stego('a', (0, 0, 0), 0)
    a.stand(0)
    vein = pbr('veins', '#ff3a3a', rough=0.4, emit='#ff2a2a', emit_s=8.0)
    fv = frame_of(C, 'channels', 1, 0.45)
    for i, p in enumerate(a.plates):
        for k in range(3):
            for sd in (1, -1):
                c = cone(f'vein{i}_{k}{sd}', 0.035, 0.012, 0.75 * p.dimensions.z, (0.16 * (k - 1) * p.dimensions.x, 0.045 * sd, 0.05), vein, p, 8)
                pop_in(c, fv + i, 1.0, 4)
    fside = frame_of(C, 'side', 1, 0.8)
    point('key', (2, -7, 6), '#fff1dc', 6000, 1.0)
    point('rim', (-4, 6, 4), '#9ad0ff', 1200, 1.0)
    hologram(a.root, '#5ad0ff', 1.6, skip=('a_pl', 'vein'))
    cam = Cam(30, 5)
    cam.at(0, (-0.2, -6.5, 3.4), (-0.4, 0, 2.4))
    cam.at(fv, (2.5, -2.5, 3.2), (-0.4, 0, 2.4))         # see the thin edge
    cam.at(fside, (0.0, -8.0, 1.6), (-0.4, 0, 1.4))
    cam.at(N, (0.0, -9.0, 1.4), (-0.4, 0, 1.3))


def S_p3_side(C):
    N = C.N
    ter = plains(seed=23, clear=34, az=40, el=26, trees=40, ferns=70, fern_r=(16, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    r = allosaurus('allo', place_on(ter, 0.6, -11), 90, 0.62)
    fa = frame_of(C, 'nothing', 1, 0.25)
    rex_walk(r, ter, 0, fa, (0.4, -11), (0.4, -5.0), 90, 26)
    r.stand(fa + 1)
    r.jawk(fa - 6, 36)
    r.body_rot(fa, 26, 0, 0)
    r.head_rot(fa, 28, 0, 0)
    r.jawk(fa + 4, 4)
    a.body_rot(fa + 2, 0, 6, 0)
    a.body_rot(fa + 12, 0, 0, 0)
    fo = frame_of(C, 'other', 1, 0.65)
    ft = frame_of(C, 'terrifying', 1, 0.85)
    tw = a.thag_world(0)
    a.tail_pose(fo, 30, 6)
    for sp in a.spikes:
        key(sp, 'scale', ft - 1, (1, 1, 1))
        key(sp, 'scale', ft + 4, (1.25, 1.25, 1.25))
        key(sp, 'scale', ft + 10, (1, 1, 1))
    cam = Cam(24, 5)
    cam.at(0, (6.0, -12.0, hz + 1.8), (0.2, -3.0, hz + 1.6))
    cam.at(fa + 6, (5.0, -10.0, hz + 1.7), (0.2, -1.5, hz + 1.6))
    cam.at(fo, (-6.5, -5.5, hz + 1.4), (tw.x, tw.y, tw.z))
    cam.at(N, (-7.2, -4.0, hz + 1.3), (tw.x - 0.3, tw.y + 0.6, tw.z))
    cam.shake(fa, 0.05, 8)


def S_p3_show(C):
    N = C.N
    ter = plains(seed=25, clear=34, golden=True, az=35, el=14, trees=40, ferns=80, fern_r=(16, 70))
    a = Stego('a', place_on(ter, -3.5, 0), 0)
    b = Stego('b', place_on(ter, 3.8, 0.8), 180, tone=1)
    a.stand(0)
    b.stand(0)
    hz = hz_of(ter)
    fb = frame_of(C, 'bigger', 1, 0.35)
    for p in a.plates:
        key(p, 'scale', fb - 2, (1, 1, 1))
        key(p, 'scale', fb + 6, (1.25, 1.25, 1.25))
    a.body_loc(fb - 2, 0, 0)
    a.body_loc(fb + 6, 0, 0.12)
    fi = frame_of(C, 'impress', 1, 0.6)
    b.head_rot(fi, -5, -20, 8)
    hearts = []
    for k in range(4):
        h = sphere(f'heart{k}', (3.0 + 0.3 * k, 0.6, hz + 2.2 + 0.25 * k), (0.12, 0.05, 0.12), pbr('heart', '#ff5a7a', rough=0.3, emit='#ff3a5a', emit_s=2.0))
        pop_in(h, fi + 3 * k, 1.0, 5)
        key(h, 'location', fi + 40, (h.location.x, h.location.y, h.location.z + 1.0))
    fh = frame_of(C, 'heat', 1, 0.88)
    glow = a.platem
    cam = Cam(26, 5)
    cam.at(0, (0.0, -12.0, hz + 2.0), (0.0, 0.3, hz + 1.8))
    cam.at(N, (0.5, -10.5, hz + 2.2), (0.0, 0.3, hz + 2.0))


def S_p3_joke(C):
    N = C.N
    ter = plains(seed=27, clear=34, az=40, el=28, trees=40, ferns=70, fern_r=(16, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    stego_walk(a, ter, 0, N, (-1.5, 0), 0, 32)
    hz = hz_of(ter)
    bb = billboard('bb', (-0.5, 0, 2.4), parent=a.body)
    fb = frame_of(C, 'billboard', 1, 0.4)
    pop_in(bb, fb - 3, 1.0, 6)
    r = allosaurus('allo', place_on(ter, 9, 6), -140, 0.62)
    r.stand(0)
    ft = frame_of(C, 'tasty', 1, 0.75)
    r.head_rot(ft, 10, 0, 0)
    r.jawk(ft, 20)
    r.jawk(ft + 10, 2)
    cam = Cam(24, 5)
    cam.at(0, (5.0, -11.0, hz + 1.6), (0, 0, hz + 2.6))
    cam.at(N, (7.0, -10.0, hz + 1.8), (2.0, 1.0, hz + 2.6))


# ================================================================== PART 4: thagomizer
def S_p4_hook(C):
    N = C.N
    ter = plains(seed=31, clear=30, az=40, el=26, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    fc = frame_of(C, 'cartoon', 1, 0.75)
    a.tail_swing(int(N * 0.35), 1, 120)
    tw = a.thag_world(0)
    cam = Cam(26, 5)
    cam.at(0, (tw.x - 1.0, -3.0, hz + 1.3), (tw.x, tw.y, tw.z))
    cam.at(N, (tw.x - 1.6, -3.4, hz + 1.4), (tw.x + 0.3, tw.y, tw.z))
    cam.shake(int(N * 0.35), 0.06, 8)


def S_p4_spikes(C):
    N = C.N
    ter = plains(seed=33, clear=30, az=40, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.tail_pose(0, 0, -4)
    hz = hz_of(ter)
    tw = a.thag_world(0)
    fa = frame_of(C, 'arm', 1, 0.45)
    h = human('guy', place_on(ter, tw.x + 0.15, tw.y - 1.15), 90, shirt='#3a7ac4')
    pop_in(h, fa - 6, 1.0, 5)
    arm = [o for o in h.children if o.name.endswith('_arm1')]
    if arm:
        key(arm[0], 'rotation_euler', fa - 2, (0, 0, 0))
        key(arm[0], 'rotation_euler', fa + 6, (R(-80), 0, 0))
    cam = Cam(30, 5)
    # above and to the side: all four spikes spread apart, person right beside them
    cam.at(0, (tw.x + 1.2, tw.y - 4.2, tw.z + 2.6), (tw.x - 0.1, tw.y - 0.2, tw.z))
    cam.at(N, (tw.x + 0.6, tw.y - 4.6, tw.z + 2.2), (tw.x - 0.1, tw.y - 0.5, tw.z))


def S_p4_comic(C):
    N = C.N
    ter = plains(seed=35, clear=30, az=40, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 20)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    fn = frame_of(C, 'newspaper', 1, 0.2)
    np_ = newspaper('paper', place_on(ter, 2.8, -1.8, 5.0), rot=(R(20), 0, 0))
    key(np_, 'location', 0, place_on(ter, 2.8, -1.8, 9.0))
    key(np_, 'location', fn, place_on(ter, 2.8, -1.8, 5.0))
    key(np_, 'location', fn + 30, place_on(ter, 3.0, -2.2, 0.05))
    key(np_, 'rotation_euler', fn, (R(40), R(10), 0))
    key(np_, 'rotation_euler', fn + 30, (0, 0, R(15)))
    a.head_rot(fn + 24, 18, -10, 0)
    fs = frame_of(C, 'scientists', 1, 0.6)
    sci = [human('sci%d' % k, place_on(ter, 5.4 + 0.9 * k, -3.6 + 0.5 * k), 160, shirt='#e8e8e8') for k in range(3)]
    for k, s in enumerate(sci):
        pop_in(s, fs - 3 + 2 * k, 1.0, 5)
        for j in range(3):
            key(s, 'rotation_euler', fs + 8 + j * 10, (R(8), 0, R(160)))
            key(s, 'rotation_euler', fs + 13 + j * 10, (R(-4), 0, R(160)))
    cam = Cam(26, 5)
    cam.at(0, (6.0, -7.5, hz + 1.4), (2.0, -1.5, hz + 1.2))
    cam.at(fs, (7.5, -8.0, hz + 1.5), (3.5, -2.0, hz + 1.0))
    cam.at(N, (8.0, -8.5, hz + 1.6), (4.0, -2.4, hz + 1.0))


def S_p4_works(C):
    N = C.N
    museum_room()
    bm = bone_mat('vert_m', '#dccfae', '#8a7350', rough=0.7)
    root = empty('vert', (0, 0, 1.25))
    root.rotation_euler = (0, 0, R(-20))
    # caudal vertebra: round centrum facing the camera, neural spine up, chevron down, side processes
    limb('vert_c', [(0, 0.3, 0), (0, -0.3, 0)], [(0.36, 0.36), (0.34, 0.34)], bm, root)
    limb('vert_sp', [(0, 0.05, 0.3), (0, 0.15, 0.95)], [(0.1, 0.16), (0.06, 0.08)], bm, root)
    limb('vert_ch', [(0, 0.05, -0.3), (0, 0.18, -0.85)], [(0.08, 0.12), (0.05, 0.06)], bm, root)
    for sd in (1, -1):
        limb(f'vert_tp{sd}', [(0.3 * sd, 0.0, 0.05), (0.7 * sd, 0.05, 0.1)], [(0.08, 0.1), (0.05, 0.06)], bm, root)
    # the wound: a clean round hole on the front face, with a pale broken rim
    hole = cone('vert_hole', 0.13, 0.11, 0.25, (0.08, -0.37, 0.02), pbr('hole_m', '#120a06', rough=0.95), root, 24, rot=(R(90), 0, 0))
    rim = cone('vert_rim', 0.17, 0.17, 0.02, (0.08, -0.36, 0.02), bone_mat('rim_m', '#f0e6cc', '#b09870', rough=0.6), root, 24, rot=(R(90), 0, 0))
    box('plinth', (1.6, 1.6, 0.8), (0, 0, 0.4), pbr('plinth_m', '#2a2622', rough=0.5))
    spot('sp', (1.0, -3.5, 3.5), (0.1, -0.3, 1.25), '#fff4dc', 5000, 35)
    point('fillp', (-1.5, -2.5, 1.8), '#cfe0ff', 500, 0.5)
    fh = frame_of(C, 'hole', 1, 0.45)
    fm = frame_of(C, 'match', 1, 0.8)
    # a real stego tail spike (same material) slides into the hole on 'best match'
    spm = horn_mat('spike_m2', '#e6dcc0', '#5a4a34', axis='X', rough=0.4)
    spk = cone('spike', 0.12, 0.0, 1.3, (0, 0, 0), spm, None, 16, rot=(R(-90), 0, 0))
    hw = wpos(hole)
    vis(spk, fm - 14)
    key(spk, 'location', fm - 14, (hw.x, hw.y - 2.6, hw.z))
    key(spk, 'location', fm + 2, (hw.x, hw.y - 1.05, hw.z))
    pt = point('hit', (hw.x, hw.y - 0.5, hw.z), '#ffd27a', 0.0, 0.2)
    key(pt.data, 'energy', fm + 1, 0.0)
    key(pt.data, 'energy', fm + 3, 400.0)
    key(pt.data, 'energy', fm + 12, 0.0)
    cam = Cam(40, 5)
    cam.at(0, (0.6, -5.0, 2.0), (0.05, -0.2, 1.3))
    cam.at(fh, (0.5, -3.4, 1.55), (0.08, -0.35, 1.28))
    cam.at(N, (1.6, -3.4, 1.6), (0.05, -0.6, 1.27))


def S_p4_joke(C):
    N = C.N
    ter = plains(seed=37, clear=34, az=40, el=26, trees=40, ferns=70, fern_r=(16, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    fh = frame_of(C, 'hits', 1, 0.4)
    a.tail_swing(fh, -1, 120)
    hit = a.thag_world(fh)               # where the spikes are at the moment of impact
    # stand the Allosaurus so its shin is right there
    r = allosaurus('allo', place_on(ter, hit.x + 0.6, hit.y + 1.3), 165, 0.62)
    r.stand(0)
    r.body_rot(fh, 0, 0, 0)
    r.body_rot(fh + 3, -10, 14, 0)       # stagger
    r.body_rot(fh + 12, -22, 10, 0)
    r.head_rot(fh + 10, -30, 0, 15)
    r.jawk(fh + 4, 40)
    key(r.root, 'location', fh, place_on(ter, hit.x + 0.6, hit.y + 1.3))
    key(r.root, 'location', fh + 10, place_on(ter, hit.x + 1.0, hit.y + 2.4))
    fl = frame_of(C, 'laughing', 1, 0.85)
    r.body_rot(fl, -12, 8, 0)
    r.head_rot(fl, -10, -25, -10)
    r.jawk(fl, 6)
    fl_ = point('impact', (hit.x, hit.y + 0.3, hit.z + 0.3), '#fff0c0', 0.0, 0.3)
    key(fl_.data, 'energy', fh - 1, 0.0)
    key(fl_.data, 'energy', fh + 1, 6000.0)
    key(fl_.data, 'energy', fh + 5, 0.0)
    dust('d', (hit.x, hit.y + 0.4, hit.z), fh + 1, 10, 0.5, 1.0, '#d8c8a8', 18, 1)
    cam = Cam(24, 5)
    cam.at(0, (hit.x + 6.0, hit.y + 8.0, hz + 1.8), (hit.x, hit.y + 0.6, hz + 1.3))
    cam.at(N, (hit.x + 5.0, hit.y + 7.0, hz + 1.8), (hit.x + 0.4, hit.y + 1.4, hz + 1.6))
    cam.shake(fh, 0.1, 6)


def S_p5_hook(C):
    N = C.N
    ter = plains(seed=41, clear=30, az=40, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.head_rot(0, 10, 0)
    hz = hz_of(ter)
    hw, hp = a.head_world(0), a.hip_world(0)
    fh = frame_of(C, 'head', 1, 0.8)
    cam = Cam(26, 5)
    cam.at(0, (0.4, -9.0, hz + 1.6), (hp.x, 0, hp.z + 0.4))
    cam.at(fh - 4, (0.4, -9.0, hz + 1.6), (hp.x, 0, hp.z + 0.4))
    cam.at(N, (0.6, -9.0, hz + 1.2), (hw.x, 0, hw.z))


def S_p5_legs(C):
    N = C.N
    museum_room()
    a = Stego('a', (0, 0, 0), 0)
    a.stand(0)
    a.head_rot(0, 0, 0)
    fh = frame_of(C, 'hips', 1, 0.5)
    fd = frame_of(C, 'ground', 1, 0.85)
    hologram(a.root, '#5ad0ff', 1.6)
    hp = a.hip_world(0)
    hl = sphere('hipglow', (hp.x, 0, hp.z), (0.6, 0.8, 0.6), pbr('hg', '#ffd84a', rough=0.3, alpha=0.5, emit='#ffcf3a', emit_s=3.0))
    pop_in(hl, fh, 1.0, 5)
    a.head_rot(fd - 6, 0, 0)
    a.head_rot(fd + 4, 18, 0, 0)
    point('key', (2, -7, 6), '#fff1dc', 6000, 1.0)
    cam = Cam(28, 5)
    cam.at(0, (0.0, -12.0, 1.6), (-0.4, 0, 1.4))
    cam.at(N, (0.0, -11.0, 1.4), (-0.4, 0, 1.3))


def S_p5_food(C):
    N = C.N
    ter = plains(seed=43, clear=30, az=40, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    hw = a.head_world(0)
    for k in range(4):
        fern_bush(f'fb{k}', place_on(ter, hw.x + 0.5 + 0.35 * k, hw.y + (k - 1.5) * 0.6), 0.35 + 0.05 * k)
    a.head_rot(4, 22, 0, 0)
    a.munch(8, N - 4, 8, 16)
    cam = Cam(30, 5)
    cam.at(0, (hw.x + 3.5, -3.0, hz + 0.7), (hw.x + 0.4, 0, hz + 0.5))
    cam.at(N, (hw.x + 2.8, -2.5, hz + 0.6), (hw.x + 0.4, 0, hz + 0.45))


def S_p5_slow(C):
    N = C.N
    ter = plains(seed=45, clear=34, az=40, el=30, trees=40, ferns=70, fern_r=(16, 70))
    a = Stego('a', place_on(ter, -3, 0), 0)
    stego_walk(a, ter, 0, N, (-3, 0), 0, 44, amp=12)
    hz = hz_of(ter)
    fs = frame_of(C, 'shuffler', 1, 0.8)
    b = Stego('kid', place_on(ter, -9, -2.6), 0, scale=0.3, baby=True)
    stego_walk(b, ter, 0, N, (-9, -2.6), 0, 10, amp=26)
    b.place(N, place_on(ter, 6, -2.6), 0, 'LINEAR')
    cam = Cam(26, 5)
    cam.at(0, (0.5, -11.0, hz + 1.4), (-1.5, -1.0, hz + 1.2))
    cam.at(N, (1.2, -11.0, hz + 1.4), (-0.6, -1.0, hz + 1.2))


def S_p5_rear(C):
    N = C.N
    ter = plains(seed=47, clear=30, az=40, el=30, trees=10, ferns=70, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    tree = conifer('bigtree', place_on(ter, 3.6, 0.4), 9, 2)
    fr = frame_of(C, 'reared', 1, 0.25)
    a.rear_up(fr, fr + 18, 42, int(N - fr - 40))
    fb = frame_of(C, 'balancing', 1, 0.7)
    for k in range(6):
        f = fb + k * 6
        key(a.root, 'rotation_euler', f, (R(3 if k % 2 else -3), 0, 0))
    key(a.root, 'rotation_euler', fb + 40, (0, 0, 0))
    a.head_rot(fr + 18, -30, 0, 0)
    a.munch(fr + 24, fb, 8, 14)
    cam = Cam(24, 5)
    cam.at(0, (4.0, -12.0, hz + 2.2), (0.5, 0, hz + 2.2))
    cam.at(N, (4.5, -12.5, hz + 3.0), (0.5, 0, hz + 3.2))


def S_p5_joke(C):
    N = C.N
    ter = plains(seed=49, clear=30, golden=True, az=40, el=16, trees=40, ferns=80, fern_r=(14, 70))
    a = Stego('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    hw = a.head_world(0)
    for k in range(5):
        fern_bush(f'fb{k}', place_on(ter, hw.x + 0.2 + 0.35 * (k % 3), hw.y + (k - 2) * 0.5), 0.4)
    a.head_rot(0, 24, 0, 0)
    a.munch(6, N - 2, 9, 14)
    a.tail_sway(0, N, 50, 30)
    fa = frame_of(C, 'apex', 2, 0.85)
    cam = Cam(24, 5)
    cam.at(0, (-6.5, -2.5, hz + 1.2), (-0.5, 0, hz + 1.6))     # from behind: butt in the air
    cam.at(fa - 6, (-5.5, -2.2, hz + 1.1), (-0.5, 0, hz + 1.6))
    cam.at(N, (-5.0, -1.8, hz + 1.0), (-0.6, 0, hz + 1.7))


# ================================================================== PART 6: wrong era
def S_p6_hook(C):
    N = C.N
    ter = plains(seed=57, clear=34, az=30, el=34, trees=30, ferns=40, fern_r=(18, 80))
    hz = hz_of(ter)
    # bright timeline on the ground: stego (150 Mya) ... rex (68 Mya) ... you (today); spacing to scale
    bar = calendar_line('tl', place_on(ter, -5.8, 0.0, 0.0), 9.6)
    st = Stego('s', place_on(ter, -4.6, 1.2), 0, scale=0.55)
    st.stand(0)
    r = TRex('rex', place_on(ter, -0.5, 1.3), 180, 0.36)
    r.stand(0)
    h = human('you', place_on(ter, 3.2, 1.0), 180, shirt='#3a7ac4')
    for x, c in ((-4.6, '#7cc230'), (-0.5, '#ff7a5a'), (3.2, '#5ad0ff')):
        box(f'mark{x}', (0.12, 0.6, 0.5), place_on(ter, x, -0.2, 0.25), pbr(f'mk{x}', c, rough=0.4, emit=c, emit_s=1.5))
    fc = frame_of(C, 'closer', 1, 0.3)
    r.head_rot(fc, 0, 25, 0)
    h.rotation_euler = (0, 0, R(180))
    cam = Cam(24, 5)
    cam.at(0, (-0.8, -7.0, hz + 1.4), (-0.8, 1.0, hz + 1.1), lens=22)
    cam.at(N, (-0.8, -7.6, hz + 1.5), (-0.8, 1.0, hz + 1.1), lens=22)


def S_p6_when(C):
    N = C.N
    ter = plains(seed=51, clear=34, az=40, el=30, trees=55, ferns=110, fern_r=(14, 80), cycads=20, palms=12)
    a = Stego('a', place_on(ter, -2, 0), 0)
    stego_walk(a, ter, 0, N, (-2, 0), 0, 30)
    hz = hz_of(ter)
    fr = frame_of(C, 'rex', 1, 0.6)
    r = TRex('rex', place_on(ter, 14, 9), -140, 0.9)
    r.stand(0)
    hologram(r.root, '#ff7a5a', 2.2)
    pop_in(r.root, fr - 2, 0.9, 6)
    r.roar(fr + 10, 24, 36)
    cam = Cam(24, 5)
    cam.at(0, (4.0, -9.0, hz + 1.6), (-1.0, 0, hz + 1.6))
    cam.at(fr - 4, (4.5, -9.5, hz + 1.8), (1.0, 1.0, hz + 1.8))
    cam.at(N, (5.0, -10.0, hz + 2.4), (6.0, 4.0, hz + 3.2))


def S_p6_gap(C):
    N = C.N
    ter = plains(seed=59, clear=60, az=30, el=34, trees=40, ferns=40, fern_r=(40, 120))
    hz = hz_of(ter)
    L = 60.0
    bar = calendar_line('tl', place_on(ter, -30, 0, 0.0), L)
    xs = {'s': -30 + 0.0, 'r': -30 + L * 82 / 150, 'y': 30.0}   # 150 Mya -> 68 Mya -> today, to scale
    st = Stego('s', place_on(ter, xs['s'] + 1.0, 1.4), 0, scale=0.5)
    st.stand(0)
    r = TRex('rex', place_on(ter, xs['r'], 1.4), 180, 0.35)
    r.stand(0)
    h = human('you', place_on(ter, xs['y'] - 0.5, 1.0), 180, shirt='#3a7ac4')
    for k, (x, c) in enumerate(((xs['s'], '#7cc230'), (xs['r'], '#ff7a5a'), (xs['y'], '#5ad0ff'))):
        box(f'mark{k}', (0.15, 0.8, 1.2), place_on(ter, x, -0.3, 0.6), pbr(f'mk{k}', c, rough=0.4, emit=c, emit_s=1.5))
    for k in range(1, 6):   # little tick marks every ~25 million years
        x = -30 + L * (k * 25) / 150
        box(f'tick{k}', (0.08, 0.5, 0.25), place_on(ter, x, -0.2, 0.12), pbr('tickm', '#f3f0e6', rough=0.5))
    cam = Cam(24, 5)
    cam.at(0, (xs['s'] + 2.0, -6.0, hz + 2.0), (xs['s'] + 1.0, 1.0, hz + 1.0))
    cam.at(int(N * 0.55), (xs['r'] + 1.0, -6.0, hz + 2.2), (xs['r'], 1.0, hz + 1.3))
    cam.at(N, (xs['y'] - 2.0, -6.0, hz + 2.0), (xs['y'], 1.0, hz + 1.0))


def S_p6_movie(C):
    N = C.N
    ter = plains(seed=53, clear=34, az=40, el=24, trees=45, ferns=80, fern_r=(16, 80))
    a = Stego('a', place_on(ter, -2.5, 0), 0)
    a.stand(0)
    hz = hz_of(ter)
    r = TRex('rex', place_on(ter, 6.5, 1.0), 180, 0.9)
    r.stand(0)
    fm = frame_of(C, 'fight', 1, 0.2)
    r.roar(2, 22, 38)
    a.tail_swing(fm + 4, 1, 100)
    fw = frame_of(C, 'wrong', 1, 0.35)
    hologram(r.root, '#ff7a5a', 2.0)
    key(r.root, 'scale', fw - 1, (0.9,) * 3)
    key(r.root, 'scale', fw + 10, (0.001,) * 3)
    ff = frame_of(C, 'fossil', 1, 0.65)
    m = bone_mat('statue_rock', '#a8a090', '#5a5448', rough=0.85)
    meshes = [o for o in [a.root] + list(a.root.children_recursive) if o.type == 'MESH']
    for o in meshes:
        o.data.materials.append(m)
        o.active_material_index = 0
    # cut to the fossil: a stone copy appears in place of the living one
    st = Stego('st', place_on(ter, -2.5, 0), 0)
    st.stand(0)
    stone(st.root, '#a8a090', '#5a5448')
    vis(st.root, ff)
    vis(a.root, 0, ff)
    cam = Cam(24, 5)
    cam.at(0, (2.0, -12.0, hz + 2.0), (2.0, 0.5, hz + 2.0))
    cam.at(ff - 2, (1.0, -11.0, hz + 1.8), (0.5, 0.3, hz + 1.8))
    cam.at(N, (-0.5, -8.5, hz + 1.6), (-2.5, 0, hz + 1.5))


def S_p6_outro(C):
    N = C.N
    ter = env_dusk(seed=55, clear=40, trees=45, ferns=90, fern_r=(16, 80))
    a = Stego('a', place_on(ter, 0, 0), 30)
    stego_walk(a, ter, 0, N, (0, 0), 30, 34)
    hz = hz_of(ter)
    ft = frame_of(C, 'thagomizer', 1, 0.7)
    a.tail_swing(ft + 6, 1, 90)
    for sp in a.spikes:
        key(sp, 'scale', ft - 1, (1, 1, 1))
        key(sp, 'scale', ft + 5, (1.3, 1.3, 1.3))
        key(sp, 'scale', ft + 14, (1, 1, 1))
    cam = Cam(26, 5)
    cam.at(0, (-3.5, -6.5, hz + 1.2), (0.5, 0.5, hz + 1.7))
    cam.at(N, (-2.5, -7.0, hz + 1.1), (6.0, 3.5, hz + 1.8))
