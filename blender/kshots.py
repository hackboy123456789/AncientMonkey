"""Shot functions S_<id>(C) for 'Why It Sucked to Be an Ankylosaurus'."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcast import *
from qcast import human
from acast import gas_puffs
from kcast import *
from tri_shots import env_day, env_golden, env_badlands, museum_room, place_on

STRIDE = 1.15   # metres per walk period (amp 20) at scale 0.8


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


def hologram(root, color='#5ad0ff', strength=2.5):
    m = pbr('holo', color, rough=0.3, alpha=0.28, emit=color, emit_s=strength)
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(m)
    return m


def anky_walk(a, ter, f0, f1, p0, heading, period=26, **kw):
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


def rear(a, f=0):
    """Gas spawn point behind the hips and the backwards direction (world)."""
    bpy.context.scene.frame_set(f)
    b = wpos(a.body)
    t1 = wpos(a.tail[1])
    back = t1 - b
    back.z = 0
    back.normalize()
    p = wpos(a.tail[0]) + back * 0.3
    p.z = b.z + 0.75 * a.S
    return p, back


def hz_of(ter, x=0, y=0):
    return ground_z(ter, x, y)


# ================================================================== HOOK
def S_hook_tank(C):
    N = C.N
    ter = plains(seed=3, clear=30, golden=True, az=40, el=12, trees=50, ferns=80, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, -4, 0), 0)
    anky_walk(a, ter, 0, N, (-4, 0), 0, 26)
    a.head_rot(0, 4, 0)
    fc = C.wt('club', 1, int(N * 0.5))
    a.tail_swing(fc + 6, 1, 90)
    fr = C.wt('rex', 1, int(N * 0.8))
    r = TRex('rex', place_on(ter, 3, 13), -80)
    r.stand(0)
    vis(r.root, fr - 8)
    r.head_rot(fr, -5, 0, 0)
    r.head_rot(fr + 14, 10, 25, 12)     # tilts head: 'hmm... no.'
    key(r.root, 'location', fr + 10, place_on(ter, 3, 13))
    key(r.root, 'location', N, place_on(ter, 3.5, 15))
    hz = hz_of(ter)
    cam = Cam(22, 5)
    cam.at(0, (5.5, -5.0, hz + 0.45), (-1.5, 0, hz + 1.3))
    cam.at(N, (8.5, -6.0, hz + 0.55), (3.0, 2.5, hz + 1.9))


def S_hook_bite(C):
    N = C.N
    ter = plains(seed=3, clear=30, golden=True, az=40, el=12, trees=50, ferns=80, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    r = TRex('rex', place_on(ter, 0.4, 4.9), -90)
    r.stand(0)
    fb = C.wt('bites', 1, 14)
    ft = C.wt('teeth', 1, int(N * 0.55))
    r.body_rot(0, 8, 0, 0)
    r.head_rot(0, -10, 0, 0)
    r.jawk(0, 5)
    r.jawk(fb - 6, 40)
    r.body_rot(fb, 30, 0, 0)
    r.head_rot(fb, 34, 0, 0)
    r.jawk(fb + 3, 2, 'LINEAR')
    # recoil: ouch
    r.body_rot(ft - 2, 30, 0, 0)
    r.body_rot(ft + 8, 4, 0, -4)
    r.head_rot(ft + 8, -30, 10, 18)
    r.jawk(ft + 6, 34)
    r.body_rot(N, 2, 0, -6)
    r.head_rot(N, -18, 8, 12)
    # a tooth pings off
    tm = pbr('rex_tooth', '#efe6cf', rough=0.35)
    t = cone('flying_tooth', 0.05, 0.0, 0.2, place_on(ter, 0.3, 1.0, 1.7), tm)
    vis(t, ft - 1)
    key(t, 'location', ft - 1, place_on(ter, 0.3, 1.0, 1.7))
    key(t, 'location', ft + 10, place_on(ter, 1.8, -1.2, 3.4))
    key(t, 'location', ft + 26, place_on(ter, 3.2, -3.0, 0.1))
    key(t, 'rotation_euler', ft - 1, (0, 0, 0))
    key(t, 'rotation_euler', ft + 26, (R(700), R(300), 0))
    dust('d', place_on(ter, 0.3, 0.8, 1.6), fb + 2, 6, 0.4, 0.8, '#d8c8a8', 18, 1)
    cam = Cam(28, 5)
    cam.at(0, (7.5, -6.5, hz + 1.6), (0.2, 1.6, hz + 2.0))
    cam.at(N, (6.8, -5.8, hz + 1.5), (0.3, 1.4, hz + 2.1))
    cam.shake(fb + 2, 0.06, 8)
    cam.shake(ft, 0.05, 8)


def S_hook_fail(C):
    N = C.N
    ter = plains(seed=3, clear=30, golden=True, az=40, el=12, trees=50, ferns=80, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.body_rot(8, 0, 0, 0)
    a.body_rot(16, 0, -25, 0)          # tips...
    a.body_loc(16, 0, 0.2)
    a.on_back(30)
    a.kick(30, N, 7, 34)
    a.head_rot(30, -20, 0, 0)
    a.head_rot(N, -24, 14, 0)
    a.tail_sway(30, N, 30, 30)
    dust('d', place_on(ter, 0, 0.4), 30, 12, 0.8, 2.5, '#c8b48a', 30, 2)
    hz = hz_of(ter)
    cam = Cam(30, 5)
    cam.at(0, (5.5, -6.0, hz + 1.8), (0, 0, hz + 0.9))
    cam.at(N, (4.2, -4.6, hz + 2.2), (0, 0, hz + 0.8))
    cam.shake(31, 0.05, 8)


def S_hook_title(C):
    N = C.N
    ter = plains(seed=6, clear=30, golden=True, az=40, el=10, trees=50, ferns=60, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), -25)
    a.stand(0)
    a.breathe(0, N)
    a.tail_sway(0, N, 70, 16)
    a.head_rot(0, 0, 0, 0)
    ft = C.wt('ankylosaurus', 1, 10)
    a.head_rot(ft, -10, 8, 0)
    fs = C.wt('sucked', 1, int(N * 0.7))
    a.head_rot(fs - 6, -10, 8, 0)
    a.head_rot(fs + 14, 22, 0, 6)
    h = a.head_world(0)
    cam = Cam(26, 4)
    cam.at(0, (h.x + 4.5, h.y - 3.2, h.z + 0.1), (h.x - 1.2, h.y + 0.7, h.z + 0.3))
    cam.at(N, (h.x + 3.6, h.y - 2.5, h.z + 0.05), (h.x - 1.0, h.y + 0.6, h.z + 0.2))


# ================================================================== INTRO
def S_intro_name(C):
    N = C.N
    ter = plains(seed=8, clear=30, trees=45, ferns=80, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N, 40, 0.03)
    a.tail_sway(0, N, 80, 14)
    fb = C.wt('belly', 1, int(N * 0.65))
    fw = C.wt('weight', 1, N - 30)
    key(a.belly, 'scale', fb - 4, (1, 1, 1))
    key(a.belly, 'scale', fb + 6, (1.06, 1.15, 1.24))
    a.head_rot(fw - 8, 0, 0, 0)
    a.head_rot(fw + 6, 6, -38, 0)          # turns to look at its own belly
    hz = hz_of(ter)
    cam = Cam(30, 6)
    cam.at(0, (1.0, -11.0, hz + 1.4), (-0.6, 0, hz + 1.0))
    cam.at(fb - 6, (0.8, -9.5, hz + 1.2), (-0.6, 0, hz + 0.9))
    cam.at(fb + 10, (-0.1, -5.2, hz + 0.45), (-0.2, 0, hz + 0.75))
    cam.at(N, (0.2, -5.6, hz + 0.5), (0.2, 0, hz + 0.8))


def S_intro_size(C):
    N = C.N
    ter = plains(seed=10, clear=34, trees=45, ferns=60, fern_r=(18, 80), extra=[(0, -12, 8)])
    a = Ankylo('a', (0, 0, 0), 0)
    anky_walk(a, ter, 0, N, (-5, 0), 0, 26)
    ft = C.wt('truck', 1, int(N * 0.7))
    tr = delivery_truck('truck', place_on(ter, -0.8, 4.2), 0)
    tr.scale = (0.001,) * 3
    pop_in(tr, ft - 4)
    key(tr, 'location', ft, place_on(ter, -0.8, 4.2))
    key(tr, 'location', N, place_on(ter, -0.8, 4.2))
    hz = hz_of(ter)
    cam = Cam(26, 8)
    cam.at(0, (-2.0, -11.0, hz + 1.6), (-2.0, 1.8, hz + 1.4))
    cam.at(N, (1.0, -11.5, hz + 1.7), (1.0, 2.0, hz + 1.5))


def S_intro_when(C):
    N = C.N
    ter = plains(seed=12, clear=40, trees=50, ferns=70, fern_r=(18, 90))
    a = Ankylo('a', place_on(ter, 0, 0), -20)
    a.stand(0)
    a.head_rot(0, 18, 0, 0)
    a.munch(0, int(N * 0.4), 8, 12)
    ftr = C.wt('triceratops', 1, int(N * 0.45))
    fty = C.wt('tyrannosaurus', 1, int(N * 0.65))
    t = Trike('trike', place_on(ter, 8, 7), -140, 0.9)
    t.stand(0)
    t.head_rot(0, 10, 0)
    vis(t.root, ftr - 6)
    pop_in(t.root, ftr - 6, 0.9)
    t.chew(ftr, N, 12, 8)
    a.head_rot(ftr - 4, 18, 0, 0)
    a.head_rot(ftr + 6, -6, 26, 0)
    r = TRex('rex', place_on(ter, -3.5, 9), -60)
    r.stand(0)
    vis(r.root, fty - 6)
    pop_in(r.root, fty - 6, 1.0)
    r.roar(fty + 20, 26, 34)
    a.head_rot(fty, -6, 26, 0)
    a.head_rot(fty + 10, -10, -30, 0)
    fn = C.wt('terrible', 1, N - 20)
    a.head_rot(fn, 14, -4, 0)
    hz = hz_of(ter)
    cam = Cam(24, 8)
    cam.at(0, (6.0, -9.5, hz + 1.2), (0.5, 2.0, hz + 1.3))
    cam.at(N, (7.0, -10.5, hz + 1.5), (0.5, 4.0, hz + 2.8))


def S_intro_bones(C):
    N = C.N
    museum_room(w=26, d=40, h=9)
    spot('key', (4, -6, 8), (0, 0, 0.8), '#ffe7c8', 5000, 45, 0.6)
    spot('rim', (-5, 6, 7), (0, 0, 0.8), '#b0c8ff', 2500, 50, 0.7)
    bm = bone_mat('fossil', '#b8a582', '#5a4a34')
    # the few bits we actually have: a skull, some armour plates, bits of tail
    sk = Ankylo('real', (0, 0, 0.5), 0)
    keep = ('real_skull', 'real_jawm', 'real_sqh', 'real_qjh', 'real_os1', 'real_os3', 'real_os8', 'real_os14', 'real_os22',
            'real_tail4_m', 'real_tail5_m', 'real_clubc', 'real_clubl1', 'real_clubl-1', 'real_hd')
    for o in [sk.root] + list(sk.root.children_recursive):
        if o.type == 'MESH':
            if any(o.name.startswith(k) for k in keep):
                o.data.materials.clear()
                o.data.materials.append(bm)
            else:
                o.hide_render = True
    sk.body_loc(0, 0, -0.05)
    for p, ang in zip(sk.tail, (-5, -3, -1, 0, 1, 1)):
        p.rotation_euler = (0, R(ang), 0)
    # hologram of everything else fades in
    ghost = Ankylo('ghost', (0, 0, 0.5), 0)
    hm = hologram(ghost.root)
    fm = C.wt('missing', 1, int(N * 0.7))
    a_in = hm.node_tree.nodes.get('Principled BSDF')
    if a_in is not None:
        keyv(a_in.inputs['Alpha'], 0, 0.0)
        keyv(a_in.inputs['Alpha'], int(N * 0.35), 0.0)
        keyv(a_in.inputs['Alpha'], int(N * 0.5), 0.28)
        keyv(a_in.inputs['Alpha'], fm, 0.28)
        keyv(a_in.inputs['Alpha'], fm + 4, 0.05)
        keyv(a_in.inputs['Alpha'], fm + 8, 0.28)
    cam = Cam(32, 5)
    cam.at(0, (5.5, -7.0, 2.6), (-0.6, 0, 0.9))
    cam.at(N, (2.5, -8.0, 2.2), (-0.8, 0, 0.9))


# ================================================================== ARMOR
def S_armor_plates(C):
    N = C.N
    ter = plains(seed=14, clear=30, trees=40, ferns=70, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    hz = hz_of(ter)
    fh = C.wt('head', 1, int(N * 0.8))
    cam = Cam(35, 3.2)
    cam.at(0, (-3.6, -2.2, hz + 2.4), (-2.0, 0, hz + 1.45))
    cam.at(fh - 10, (0.6, -2.4, hz + 2.3), (0.9, 0, hz + 1.4))
    cam.at(N, (3.6, -1.8, hz + 1.6), (2.1, 0, hz + 0.95))


def S_armor_heavy(C):
    N = C.N
    ter = plains(seed=16, clear=36, trees=45, ferns=70, fern_r=(14, 80))
    a = Ankylo('a', (0, 0, 0), 0)
    fr = C.wt('running', 1, int(N * 0.6))
    # trudge, then a frantic 'run' that goes almost nowhere
    p = anky_walk(a, ter, 0, fr, (-3, 0), 0, 28)
    a.place(fr + 1, place_on(ter, *p), 0, 'LINEAR')
    a.place(N, place_on(ter, p[0] + 0.9, p[1]), 0, 'LINEAR')
    a.walk(fr + 1, N, 8, 30, 0.08, 34)
    for i in range(4):
        dust(f'd{i}', place_on(ter, p[0] - 1.6 + i * 0.3, 1.1 * (1 if i % 2 else -1)), fr + 4 + i * 6, 5, 0.22, 0.8, '#c8b48a', 20, i)
    hz = hz_of(ter)
    cam = Cam(28, 6)
    cam.at(0, (-1.5, -9.0, hz + 1.2), (-1.5, 0, hz + 1.0))
    cam.at(N, (0.8, -8.0, hz + 1.1), (0.4, 0, hz + 1.0))


def S_armor_belly(C):
    N = C.N
    ter = plains(seed=18, clear=30, trees=40, ferns=60, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N, 40, 0.03)
    fb = C.wt('belly', 1, int(N * 0.35))
    # leans over so we see the soft underside
    a.body_rot(fb - 6, 0, 0, 0)
    a.body_rot(fb + 12, 0, 24, 0)
    a.body_loc(fb + 12, 0, 0.22, 0)
    fo = C.wt('fall', 1, N - 30)
    a.body_rot(fo - 6, 0, 24, 0)
    a.body_rot(fo + 4, 0, 34, 0)   # wobble!
    a.body_rot(fo + 14, 0, 0, 0)
    a.body_loc(fo + 14, 0, 0, 0)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cam.at(0, (0.5, -6.5, hz + 1.1), (0, 0, hz + 0.9))
    cam.at(fb + 12, (0.2, -4.6, hz + 0.25), (0, 0, hz + 0.7))
    cam.at(N, (0.2, -5.6, hz + 0.4), (0, 0, hz + 0.8))
    cam.shake(fo + 4, 0.04, 8)


def S_armor_flip(C):
    N = C.N
    ter = plains(seed=20, clear=34, trees=45, ferns=60, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.on_back(0)
    a.kick(0, N, 9, 30)
    a.head_rot(0, -20, 0, 0)
    a.head_rot(N, -24, 18, 0)
    r = TRex('rex', (0, 0, 0), -110)
    rex_walk(r, ter, 0, int(N * 0.55), (4, 11), (2.4, 5.6), -110, 30)
    r.stand(int(N * 0.6))
    fs = C.wt('snack', 1, N - 26)
    r.body_rot(int(N * 0.6), 14, 0, 0)
    r.head_rot(int(N * 0.6), 18, 0, 10)
    r.jawk(fs - 10, 4)
    r.jawk(fs, 36)
    r.head_rot(fs, 24, 0, 0)
    hz = hz_of(ter)
    cam = Cam(26, 6)
    cam.at(0, (6.0, -6.5, hz + 1.2), (0.8, 1.6, hz + 1.6))
    cam.at(N, (5.4, -5.8, hz + 1.1), (0.8, 2.0, hz + 2.4))


# ================================================================== FOOD
def S_food_low(C):
    N = C.N
    ter = plains(seed=22, clear=30, trees=55, ferns=60, fern_r=(12, 70))
    a = Ankylo('a', place_on(ter, 0, 0), 15)
    a.stand(0)
    a.head_rot(0, 22, 0, 0)
    a.munch(0, N, 8, 14)
    a.head_rot(int(N * 0.5), 24, 14, 0)
    a.head_rot(N, 24, -10, 0)
    for i, (x, y, s) in enumerate(((2.8, 1.0, 0.8), (3.0, -0.6, 0.7), (2.2, 1.9, 0.6), (3.6, 0.4, 0.9), (2.0, -1.4, 0.6))):
        fern_bush(f'fb{i}', place_on(ter, x, y), s)
    # a tall tree with all the good leaves... out of reach
    conifer('tall', place_on(ter, 9.5, 8.0), 14, 3)
    hz = hz_of(ter)
    cam = Cam(26, 5)
    cam.at(0, (6.5, -4.5, hz + 0.9), (1.8, 0.4, hz + 0.6))
    cam.at(N, (7.2, -5.2, hz + 1.1), (2.2, 0.6, hz + 0.8))


def S_food_teeth(C):
    N = C.N
    ter = plains(seed=24, clear=30, trees=45, ferns=60, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.head_rot(0, 4, 0, 0)
    ft = C.wt('tiny', 1, 30)
    a.jawk(ft - 6, 0)
    a.jawk(ft, 14)
    a.jawk(int(N * 0.6), 14)
    a.jawk(int(N * 0.65), 2)
    a.munch(int(N * 0.68), N, 8, 12)
    h = a.head_world(0)
    fl = C.wt('leaf', 1, int(N * 0.35))
    tp = tooth_prop('bigtooth', tuple(h + V(0.55, 0.95, 0.15)), 0.001)
    key(tp, 'scale', fl - 2, (0.001,) * 3)
    key(tp, 'scale', fl + 5, (0.15,) * 3)
    key(tp, 'scale', fl + 8, (0.13,) * 3)
    key(tp, 'rotation_euler', fl, (0, 0, R(-20)))
    key(tp, 'rotation_euler', N, (0, 0, R(30)))
    cam = Cam(40, 3)
    cam.at(0, tuple(h + V(3.2, -1.9, 0.3)), tuple(h + V(0.7, 0, 0.0)))
    cam.at(N, tuple(h + V(2.6, -1.5, 0.25)), tuple(h + V(0.8, -0.2, 0.1)))


def S_food_belly(C):
    N = C.N
    ter = plains(seed=26, clear=30, trees=45, ferns=60, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.head_rot(0, 22, 0, 0)
    a.munch(0, int(N * 0.5), 6, 16)
    for i, (x, y) in enumerate(((2.6, 0.6), (2.8, -0.5), (3.3, 0.2))):
        fern_bush(f'fb{i}', place_on(ter, x, y), 0.7)
    fb = C.wt('belly', 1, int(N * 0.25))
    key(a.belly, 'scale', 0, (1, 1, 1))
    key(a.belly, 'scale', fb, (1.03, 1.04, 1.09))
    key(a.belly, 'scale', int(N * 0.55), (1.12, 1.23, 1.36))
    fg = C.wt('gas', 1, int(N * 0.65))
    a.head_rot(fg - 6, 22, 0, 0)
    a.head_rot(fg + 4, -4, -20, 0)
    pr, back = rear(a)
    for i, ff in enumerate((fg, C.wt('constant', 1, fg + 30), C.wt('armored', 1, fg + 50), C.wt('gas', 2, fg + 70))):
        gas_puffs(f'gas{i}', tuple(pr), ff, n=6, s=0.45, spread=1.4, life=36, seed=3 + i, rise=0.8, dirv=back)
        key(a.belly, 'scale', ff - 1, (1.12, 1.23, 1.36))
        key(a.belly, 'scale', ff + 3, (1.08, 1.16, 1.24))
    hz = hz_of(ter)
    cam = Cam(24, 6)
    cam.at(0, (1.0, -7.5, hz + 1.0), (0.0, 0, hz + 0.9))
    cam.at(fg - 2, (-1.0, -7.0, hz + 1.0), (-1.0, 0, hz + 0.9))
    cam.at(N, (-3.5, -6.5, hz + 1.1), (-2.0, 0, hz + 0.9))


# ================================================================== TAIL CLUB
def S_tail_club(C):
    N = C.N
    ter = plains(seed=28, clear=30, trees=45, ferns=60, fern_r=(14, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.tail_sway(0, int(N * 0.6), 50, 20)
    fs = C.wt('swing', 1, int(N * 0.75))
    a.tail_swing(fs + 6, 1, 110)
    # a rock on the swing path gets smashed
    cw = a.club_world(fs + 6)
    rk = rock('target', (cw.x, cw.y + 0.35, hz_of(ter, cw.x, cw.y)), 0.45, 4)
    vis(rk, 0, fs + 7)
    for i in range(6):
        s = cone(f'chip{i}', 0.12, 0.0, 0.18, (cw.x, cw.y + 0.35, cw.z), bone_mat('rockchip', '#7a7266', '#3a3630'))
        vis(s, fs + 7)
        ang = i / 6 * math.tau
        key(s, 'location', fs + 7, (cw.x, cw.y + 0.35, cw.z))
        key(s, 'location', fs + 22, (cw.x + 1.6 * math.cos(ang), cw.y + 1.8 + abs(math.sin(ang)), hz_of(ter, cw.x, cw.y) + 0.1))
        key(s, 'rotation_euler', fs + 22, (R(300 + 40 * i), R(200), 0))
    dust('d', (cw.x, cw.y + 0.4, cw.z), fs + 7, 10, 0.6, 1.4, '#b8a88a', 26, 2)
    hz = hz_of(ter)
    c0 = a.club_world(0)
    cam = Cam(30, 4)
    cam.at(0, (c0.x - 1.6, c0.y - 3.2, hz + 0.9), (c0.x, c0.y, hz + 0.6))
    cam.at(fs - 10, (c0.x - 2.4, c0.y - 4.2, hz + 1.2), (c0.x + 0.4, c0.y, hz + 0.6))
    cam.at(N, (c0.x - 3.0, c0.y - 5.0, hz + 1.4), (c0.x + 0.6, c0.y + 0.8, hz + 0.6))
    cam.shake(fs + 7, 0.05, 8)


def S_tail_trex(C):
    N = C.N
    ter = plains(seed=31, clear=34, golden=True, az=40, el=16, trees=45, ferns=60, fern_r=(16, 80))
    a = Ankylo('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    r = TRex('rex', (0, 0, 0), 20)
    rex_walk(r, ter, 0, int(N * 0.5), (-7.6, -4.6), (-3.6, -3.0), 20, 30)
    r.stand(int(N * 0.5) + 1)
    fs = C.wt('shins', 1, N - 24)
    a.head_rot(int(N * 0.3), 0, -30, 0)
    a.tail_swing(fs, 1, 120)
    # ouch: rex hops on one leg
    r.body_rot(fs + 1, 0, 0, 0)
    r.body_rot(fs + 5, -6, 14, 0)
    key(r.body, 'location', fs + 1, (0, 0, 0))
    key(r.body, 'location', fs + 7, (0, 0, 0.6))
    key(r.body, 'location', fs + 14, (0, 0, 0.0))
    key(r.body, 'location', fs + 20, (0, 0, 0.5))
    r.roar(fs + 3, 20, 40)
    hz = hz_of(ter)
    cam = Cam(22, 6)
    cam.at(0, (4.0, -12.0, hz + 1.5), (-3.0, -1.5, hz + 1.8))
    cam.at(N, (3.0, -12.5, hz + 1.4), (-3.5, -2.0, hz + 1.6))
    cam.shake(fs + 1, 0.06, 10)


def S_tail_zuul(C):
    N = C.N
    ter = plains(seed=32, clear=34, trees=45, ferns=60, fern_r=(14, 80))
    z = Ankylo('zuul', place_on(ter, 0, 0), 0, kind='zuul')
    z.stand(0)
    z.breathe(0, N)
    hz = hz_of(ter)
    # cracked, healed plates on its side: red-highlighted
    hl = pbr('damage', '#c23a2a', rough=0.5, emit='#ff4a2a', emit_s=1.5)
    fd = C.wt('damaged', 1, int(N * 0.25))
    for o in z.root.children_recursive:
        if o.name.startswith('zuul_sp') and o.name.endswith('-1') and int(''.join(c for c in o.name[7:-2] if c.isdigit()) or 0) % 3 == 0:
            o2 = o.copy()
            o2.data = o.data.copy()
            o2.data.materials.clear()
            o2.data.materials.append(hl)
            bpy.context.scene.collection.objects.link(o2)
            o2.parent = o.parent
            o2.scale = (1.15, 1.15, 1.15)
            vis(o2, fd)
    fo = C.wt('other', 1, N - 30)
    b = Ankylo('rival', place_on(ter, -7.5, -1.8), 180)
    b.stand(0)
    vis(b.root, fo - 30)
    key(b.root, 'location', fo - 30, place_on(ter, -9.5, -1.8))
    key(b.root, 'location', fo - 8, place_on(ter, -7.2, -1.8))
    b.tail_swing(fo, -1, 110)
    z.tail_swing(fo + 10, 1, 110)
    cam = Cam(30, 5)
    cam.at(0, (1.0, -5.5, hz + 1.0), (0.4, 0, hz + 0.9))
    cam.at(fo - 34, (0.0, -6.5, hz + 1.2), (-0.4, 0, hz + 0.9))
    cam.at(N, (-2.5, -10.0, hz + 1.8), (-3.4, -0.6, hz + 0.8))


def S_tail_fight(C):
    N = C.N
    ter = plains(seed=34, clear=30, trees=45, ferns=60, fern_r=(14, 80))
    fern_bush('prize', place_on(ter, -2.2, 0.6), 0.9)
    a = Ankylo('a', place_on(ter, 0, -2.0), 0)
    b = Ankylo('b', place_on(ter, -4.4, 3.2), 180, kind='zuul')
    a.stand(0)
    b.stand(0)
    a.head_rot(0, 14, 0, 0)
    b.head_rot(0, 14, 0, 0)
    # they swing round and bonk each other's flanks, repeatedly
    fw = C.wt('weapon', 1, int(N * 0.3))
    for i, f in enumerate(range(fw, N - 10, 26)):
        (a if i % 2 == 0 else b).tail_swing(f, 1, 100)
    hz = hz_of(ter)
    cam = Cam(26, 6)
    cam.at(0, (-1.0, -12.5, hz + 3.6), (-2.2, 0, hz + 0.7))
    cam.at(N, (-2.8, -12.0, hz + 3.2), (-2.2, 0, hz + 0.7))


# ================================================================== CAMOUFLAGE
def S_camo_mine(C):
    N = C.N
    museum_room(w=18, d=26, h=7, wall='#3a3128', floor='#2c251e')
    world('#020202', '#050403', 0.02, None, ground='#050403')
    n = Ankylo('boreo', (0, 0, 0.35), -10, 0.7, kind='nodo')
    n.stand(0)
    for (front, side), (piv, knee) in n.legs.items():
        piv.rotation_euler = (R(20 * side), 0, 0)
    stone(n.root)
    m = helmet_miner('miner', (-1.9, -2.0, 0), 46)
    fm = C.wt('miner', 1, int(N * 0.4))
    vis(m, fm - 6)
    point('lamp_l', (-1.75, -1.85, 1.8), '#fff1c8', 300, 0.3)
    sp = spot('beam', (-1.8, -1.9, 1.76), (0, 0, 0.6), '#fff1c8', 900, 30, 0.4, 0.05)
    spot('fill', (-4, -5, 6), (0, 0, 0.5), '#9bb0d8', 600, 60, 0.8)
    fs = C.wt('statue', 1, N - 30)
    cam = Cam(30, 4)
    cam.at(0, (6.5, -6.0, 2.2), (0.6, 0, 0.7))
    cam.at(fs, (4.0, -4.2, 1.6), (0.3, 0, 0.7))
    cam.at(N, (3.6, -3.6, 1.4), (0.3, 0, 0.7))


def S_camo_color(C):
    N = C.N
    ter = plains(seed=36, clear=30, trees=55, ferns=90, fern_r=(10, 70))
    n = Ankylo('boreo', place_on(ter, 0, 0), 20, 0.75, kind='nodo')
    anky_walk(n, ter, 0, N, (0, 0), 20, 28)
    hz = hz_of(ter)
    cam = Cam(28, 6)
    cam.at(0, (3.5, -6.5, hz + 2.4), (0.5, 0.2, hz + 0.9))
    cam.at(N, (5.5, -4.5, hz + 0.9), (2.0, 1.2, hz + 0.9))


def S_camo_joke(C):
    N = C.N
    ter = env_day(az=50, el=30, seed=38, clear=[(0, 0, 10), (-6, 9, 6)], trees=50, ferns=200, fern_r=(2, 45), cycads=14)
    n = Ankylo('boreo', place_on(ter, 0, 0, -0.15), 30, 0.75, kind='nodo')
    n.stand(0)
    n.head_rot(0, 18, 0, 0)
    for i in range(8):
        a = i / 8 * math.tau
        fern_bush(f'cov{i}', place_on(ter, 2.0 * math.cos(a), 1.6 * math.sin(a)), 0.75)
    r = TRex('rex', (0, 0, 0), 0)
    fn = C.wt('neighborhood', 1, N - 30)
    rex_walk(r, ter, 0, N, (-16, 7.5), (8, 7.5), 0, 30)
    # tank holds its breath; the eyes follow the rex
    n.head_rot(int(N * 0.4), 18, 10, 0)
    n.head_rot(N, 18, -18, 0)
    hz = hz_of(ter)
    cam = Cam(24, 6)
    cam.at(0, (2.5, -9.0, hz + 1.4), (-1.0, 3.0, hz + 2.0))
    cam.at(N, (3.5, -8.5, hz + 1.3), (2.5, 3.5, hz + 2.0))


# ================================================================== BABY
def S_baby_small(C):
    N = C.N
    ter = plains(seed=40, clear=30, golden=True, az=60, el=14, trees=45, ferns=60, fern_r=(14, 80))
    mom = Ankylo('mom', place_on(ter, -1.0, 2.5), 0)
    mom.stand(0)
    mom.head_rot(0, 14, -10, 0)
    bb = Ankylo('baby', (0, 0, 0), 15, 0.22, baby=True)
    anky_walk(bb, ter, 0, N, (0.4, -1.0), 15, 14, amp=28)
    fc = C.wt('cannon', 1, N - 26)
    bb.tail_swing(int(N * 0.55), 1, 60, 6, 5)
    bb.tail_swing(fc, -1, 60, 6, 5)
    hz = hz_of(ter)
    cam = Cam(32, 3)
    cam.at(0, (3.0, -3.6, hz + 0.45), (1.0, -0.6, hz + 0.25))
    cam.at(N, (3.6, -3.0, hz + 0.45), (1.8, -0.3, hz + 0.25))


def S_baby_grow(C):
    N = C.N
    ter = plains(seed=42, clear=34, trees=45, ferns=60, fern_r=(14, 80))
    bb = Ankylo('baby', place_on(ter, 0, 0), 0, 0.25, baby=True)
    bb.stand(0)
    bb.head_rot(0, 18, 0, 0)
    bb.munch(0, N, 8, 12)
    key(bb.root, 'scale', 0, (0.25,) * 3)
    key(bb.root, 'scale', N, (0.45,) * 3)
    r = TRex('juv', place_on(ter, -5.2, 2.6), -25, 0.45)
    r.stand(0)
    fh = C.wt('hoping', 1, int(N * 0.6))
    vis(r.root, fh - 8)
    r.head_rot(fh, 12, 0, 0)
    r.jawk(fh + 6, 20)
    bb.head_rot(fh + 4, -4, 30, 0)
    hz = hz_of(ter)
    cam = Cam(28, 4)
    cam.at(0, (2.6, -3.2, hz + 0.7), (0, 0.6, hz + 0.4))
    cam.at(N, (3.6, -6.0, hz + 1.3), (-2.2, 1.2, hz + 1.0))


# ================================================================== ENDING
def S_end_rock(C):
    N = C.N
    ter = env_golden(az=10, el=6, seed=44, clear=[(0, 0, 40)], red=True, sun_s=4.0, trees=40, ferns=40, fern_r=(20, 120))
    a = Ankylo('a', place_on(ter, 0, 0), 30)
    a.stand(0)
    a.head_rot(0, 18, 0, 0)
    a.munch(0, int(N * 0.5), 8, 12)
    fa = C.wt('asteroid', 1, int(N * 0.7))
    a.head_rot(fa - 10, 18, 0, 0)
    a.head_rot(fa + 4, -32, 10, 0)     # looks up
    rk, trail = asteroid('ast', (0, 0, 0), 14.0)
    p0 = V(-150, 420, 260)
    p1 = V(-40, 240, 30)
    key(rk, 'location', 0, tuple(p0), 'LINEAR')
    key(rk, 'location', N, tuple(p1), 'LINEAR')
    d = (p1 - p0).normalized()
    rk.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    trail.rotation_euler = (0, 0, 0)
    hz = hz_of(ter)
    cam = Cam(22, 8)
    cam.at(0, (4.0, -6.5, hz + 0.6), (0.5, 3.0, hz + 2.6))
    cam.at(N, (4.2, -6.8, hz + 0.6), (-1.0, 6.0, hz + 4.2))


def S_end_lost(C):
    N = C.N
    ter = env_golden(az=10, el=6, seed=44, clear=[(0, 0, 40)], red=True, sun_s=4.0, trees=40, ferns=40, fern_r=(20, 120))
    a = Ankylo('a', place_on(ter, 0, 0), 30)
    a.stand(0)
    a.head_rot(0, -32, 10, 0)
    fr = C.wt('rock', 1, N - 30)
    # far-off impact flash + shockwave wall of dust
    fl = point('flash', (-60, 300, 20), '#ffd0a0', 0, 30)
    key(fl.data, 'energy', 0, 0)
    key(fl.data, 'energy', 12, 0)
    key(fl.data, 'energy', 18, 8e6)
    key(fl.data, 'energy', 60, 1.5e6)
    key(fl.data, 'energy', N, 4e5)
    for i in range(5):
        dust(f'wave{i}', (-60 + i * 30, 160 - i * 20, 6), 20 + i * 4, 12, 18, 40, '#c08060', 80, i)
    a.head_rot(fr - 6, -32, 10, 0)
    a.head_rot(fr + 6, 20, 0, 8)         # sad slump
    hz = hz_of(ter)
    cam = Cam(24, 8)
    cam.at(0, (5.0, -6.0, hz + 0.8), (-0.5, 4.0, hz + 2.0))
    cam.at(N, (4.0, -5.0, hz + 0.8), (-0.5, 4.0, hz + 1.6))
    cam.shake(26, 0.08, 16)


def S_end_final(C):
    N = C.N
    ter = plains(seed=46, clear=34, golden=True, az=80, el=10, trees=55, ferns=50, fern_r=(18, 90))
    a = Ankylo('a', place_on(ter, 0, 0), 30)
    a.stand(0)
    a.breathe(0, N)
    a.tail_sway(0, N, 60, 14)
    fc = C.wt('club', 1, int(N * 0.6))
    b = Ankylo('friend', place_on(ter, -4.8, -0.6), 120, tone=1)
    b.stand(0)
    a.tail_swing(fc + 6, 1, 100)
    b.body_rot(fc + 8, 0, 0, 0)
    b.body_rot(fc + 12, 0, -14, 0)
    b.body_rot(fc + 26, 0, 0, 0)
    ff = C.wt('fat', 1, N - 20)
    key(a.belly, 'scale', ff - 3, (1, 1, 1))
    key(a.belly, 'scale', ff + 3, (1.09, 1.17, 1.27))
    a.head_rot(ff, 8, -30, 0)
    hz = hz_of(ter)
    cam = Cam(24, 7)
    cam.at(0, (5.5, -6.5, hz + 1.4), (-1.0, 1.6, hz + 0.9))
    cam.at(N, (3.5, -7.5, hz + 1.3), (-1.4, 1.8, hz + 0.9))


def S_end_outro(C):
    N = C.N
    ter = env_golden(az=10, el=5, seed=48, clear=[(0, 0, 40)], sun_s=5.0, trees=45, ferns=40, fern_r=(20, 120))
    a = Ankylo('a', (0, 0, 0), 10)
    a.stand(0)
    a.place(0, place_on(ter, 0, 0), 10)
    a.head_rot(0, 6, -30, 0)
    fl = C.wt('legend', 1, int(N * 0.35))
    a.head_rot(fl, -6, 0, 0)
    fg = C.wt('gassy', 1, int(N * 0.6))
    pr, back = rear(a)
    gas_puffs('gas', tuple(pr), fg, n=6, s=0.8, spread=2.0, life=40, seed=11, rise=0.8, color='#c8a050', dirv=back)
    anky_walk(a, ter, fg + 8, N, (0, 0), 10, 26)
    hz = hz_of(ter)
    cam = Cam(24, 8)
    cam.at(0, (-4.0, -5.0, hz + 0.8), (0.5, 0, hz + 1.0))
    cam.at(N, (-8.5, -10.0, hz + 1.0), (2.0, 0.6, hz + 1.2), 20)
