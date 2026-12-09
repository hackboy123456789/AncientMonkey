"""Shot functions S_<id>(C) for 'Why It Sucked to Be an Argentinosaurus'."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcast import *
from qcast import human, lizard
from acast import *
from tri_shots import env_day, env_golden, env_badlands, museum_room, place_on, walk_path

STRIDE = 2.9   # metres per walk period at amp 14, scale 1


def V(*a):
    return Vector(a)


def at_f(obj, f):
    bpy.context.scene.frame_set(f)
    return wpos(obj)


def argo_walk(a, ter, f0, f1, p0, heading, period=40, scale=1.0, **kw):
    """Walk in a straight line at the natural stride speed; returns end point."""
    d = STRIDE * scale * (f1 - f0) / period
    h = math.radians(heading)
    p1 = (p0[0] + d * math.cos(h), p0[1] + d * math.sin(h))
    a.place(f0, place_on(ter, *p0), heading, 'LINEAR')
    a.place(f1, place_on(ter, *p1), heading, 'LINEAR')
    a.walk(f0, f1, period, **kw)
    return p1


def rear_of(a, f=0):
    """Point just behind/below the tail base and the backwards direction (world)."""
    bpy.context.scene.frame_set(f)
    b = wpos(a.body)
    t0 = wpos(a.tail[0])
    t2 = wpos(a.tail[2])
    back = (t2 - b)
    back.z = 0
    back.normalize()
    p = t0 + back * 2.5
    p.z = b.z + 3.2 * a.S
    return p, back


def hologram(root, color='#5ad0ff', strength=2.5):
    m = pbr('holo', color, rough=0.3, alpha=0.28, emit=color, emit_s=strength)
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(m)
    return m


def pop_in(o, f, s=1.0, dur=6):
    key(o, 'scale', f - 1, (0.001,) * 3)
    key(o, 'scale', f + dur, (s * 1.12,) * 3)
    key(o, 'scale', f + dur + 4, (s,) * 3)


def plains(seed=3, clear=30, golden=False, extra=(), **kw):
    cl = [(0, 0, clear)] + list(extra)
    if golden:
        return env_golden(seed=seed, clear=cl, **kw)
    return env_day(seed=seed, clear=cl, **kw)


# ================================================================== HOOK
def S_hook_walk(C):
    N = C.N
    ter = plains(seed=3, clear=40, golden=True, az=70, el=12, trees=55, ferns=70, fern_r=(30, 90),
                 extra=[(10, -48, 14), (20, -50, 14)])
    a = Argento('a', place_on(ter, -6, 0), 0)
    argo_walk(a, ter, 0, N, (-6, 0), 0, 44)
    a.neck_pose(0, -4, 6)
    a.neck_pose(N, -8, -6)
    a.tail_sway(0, N, 90, 12)
    # three school buses pop in alongside
    fb = C.wt('buses', 1, int(N * 0.45)) - 8
    for i in range(3):
        b = school_bus(f'bus{i}', place_on(ter, -14 + i * 12.3 + 6, 12), 0)
        pop_in(b, fb + i * 4)
    # ten elephants
    fe = C.wt('elephants', 1, int(N * 0.8)) - 6
    for i in range(10):
        e = elephant(f'el{i}', place_on(ter, -18 + i * 4.2 + 6, -12), 0, 0.95)
        pop_in(e, fe + i * 2, 0.95)
    cam = Cam(24, 8)
    cam.at(0, (6, -46, 5), (2, 0, 7))
    cam.at(N, (20, -50, 5.5), (10, 0, 6))


def S_hook_walk2(C):
    N = C.N
    ter = plains(seed=3, clear=40, golden=True, az=70, el=12, trees=55, ferns=70, fern_r=(30, 90))
    a = Argento('a', place_on(ter, 0, 0), 20)
    argo_walk(a, ter, 0, N, (0, 0), 20, 44)
    a.tail_sway(0, N, 90, 14)
    a.neck_pose(0, 0, 0)
    fc = C.wt('champion', 1, int(N * 0.75))
    a.neck_pose(fc - 10, 0, 0)
    a.neck_pose(fc + 8, -14, 10)
    a.head_rot(fc + 8, -15, 0, 0)
    a.jawk(fc - 2, 0)
    a.jawk(fc + 6, 25)
    a.jawk(fc + 26, 0)
    # hero low angle under the chest
    cam = Cam(16, 11)
    cam.at(0, (16, -10, 0.8), (6, 2, 11))
    cam.at(N, (24, -7, 0.6), (12, 5, 13))
    cam.shake(fc + 4, 0.06, 12)


def S_hook_fail(C):
    N = C.N
    ter = plains(seed=3, clear=40, golden=True, az=70, el=12, trees=55, ferns=70, fern_r=(30, 90))
    a = Argento('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.neck_pose(0, -6, 0)
    h0 = a.head_world(0)
    b, wings = bug('bug', tuple(h0 + V(2.5, 1.8, 0.6)))
    b.scale = (2.6,) * 3
    buzz(b, wings, 0, N)
    fy = C.wt('about', 1, 20)
    # bug zig-zags around the face; the giant tries to follow it
    path = [V(2.5, 1.8, 0.6), V(1.6, -1.6, 0.3), V(2.4, 1.2, -0.4), V(1.8, -1.4, 0.8), V(2.6, 0.6, 0.0), V(1.2, -1.0, 0.2)]
    step = max(6, N // (len(path) + 1))
    for i, p in enumerate(path):
        key(b, 'location', i * step, tuple(h0 + p), 'BEZIER')
        yaw = 14 if p.y > 0 else -14
        a.neck_pose(i * step + 4, -6, yaw * 2.2)
        a.head_rot(i * step + 4, 0, yaw * 1.3, -yaw * 0.6)
        a.body_rot(i * step + 6, 0, yaw * 0.06, 0)
    fl = len(path) * step
    # bug lands right on the tip of the nose; dinosaur goes cross-eyed and freezes
    nose = h0 + V(1.6, 0, 0.55)
    key(b, 'location', fl, tuple(nose))
    a.neck_pose(fl, -6, 0)
    a.head_rot(fl, 6, 0, 0)
    a.body_rot(fl, 0, 0, 0)
    a.head_rot(N, 8, 0, 0)
    cam = Cam(40, 4)
    cam.at(0, tuple(h0 + V(9, -8, 0.5)), tuple(h0 + V(1.2, 0, 0.2)))
    cam.at(fl, tuple(h0 + V(6.5, -5.5, 0.3)), tuple(h0 + V(1.2, 0, 0.3)))
    cam.at(N, tuple(h0 + V(4.2, -2.6, 0.4)), tuple(h0 + V(1.4, 0, 0.45)), 48)


def S_hook_title(C):
    N = C.N
    ter = plains(seed=6, clear=40, golden=True, az=40, el=10, trees=50, ferns=60, fern_r=(30, 90))
    a = Argento('a', place_on(ter, 0, 0), -30)
    a.stand(0)
    a.breathe(0, N)
    a.tail_sway(0, N, 100, 10)
    a.neck_pose(0, -4, 0)
    ft = C.wt('argentinosaurus', 1, 10)
    a.neck_pose(ft, -10, 8)
    a.head_rot(ft, -6, 0, 0)
    fs = C.wt('sucked', 1, int(N * 0.7))
    a.neck_pose(fs - 6, -10, 8)
    a.neck_pose(fs + 14, 14, 0, 18)
    a.head_rot(fs + 14, 24, 0, 6)
    h = a.head_world(0)
    cam = Cam(22, 6)
    cam.at(0, (h.x + 5, h.y - 11, h.z - 2.5), (h.x - 2.5, h.y, h.z - 1.5))
    cam.at(N, (h.x + 4, h.y - 9, h.z - 2.2), (h.x - 2, h.y, h.z - 1.6))


# ================================================================== INTRO
def badlands_bone(ter, x=0, y=0):
    hz = ground_z(ter, x, y)
    bb = big_bone('fib', (x, y, hz + 0.08), 25, 1.7)
    sphere('mound', (x, y, hz - 0.25), (1.6, 0.9, 0.38), ground_mat('mounddirt', '#a8865c', '#a8865c', '#b8966a'), None, 20)
    return bb, hz


def S_intro_log(C):
    N = C.N
    ter = env_badlands(seed=31, clear=[(0, 0, 9)])
    bb, hz = badlands_bone(ter)
    # 1987 farm: fence posts + wire
    wood = pbr('post', '#5a4128', rough=0.85)
    for i in range(9):
        x = -12 + i * 3.2
        box(f'fpost{i}', (0.12, 0.12, 1.3), (x, 7, ground_z(ter, x, 7) + 0.55), wood)
    for z in (0.7, 1.05):
        box(f'wire{z}', (26, 0.01, 0.01), (0.8, 7, ground_z(ter, 0, 7) + z), pbr('wire', '#777777', metal=1, rough=0.4))
    fr = farmer('farmer', place_on(ter, -7, -3), 20)
    fl = C.wt('log', 1, N - 30)
    fb = C.wt('bone', 1, int(N * 0.55))
    # walks in, stops at the bone, crouches to look, then sits on it like a bench
    key(fr, 'location', 0, place_on(ter, -7, -3), 'LINEAR')
    stop = min(fb - 4, N - 40)
    for k, f in enumerate(range(0, stop, 6)):
        t = f / max(stop, 1)
        p = V(*place_on(ter, -7 + 5.6 * t, -3 + 2.2 * t))
        key(fr, 'location', f, tuple(p + V(0, 0, 0.05 if k % 2 else 0)), 'LINEAR')
    p_stop = V(*place_on(ter, -1.4, -0.8))
    key(fr, 'location', stop, tuple(p_stop))
    key(fr, 'rotation_euler', stop, (0, 0, R(20)))
    key(fr, 'rotation_euler', stop + 10, (0, R(25), R(30)))   # leans to look
    key(fr, 'rotation_euler', fl - 10, (0, R(25), R(30)))
    key(fr, 'rotation_euler', fl, (0, 0, R(70)))
    key(fr, 'location', fl - 10, tuple(p_stop))
    key(fr, 'location', fl, place_on(ter, -0.3, -1.1))
    cam = Cam(30, 5.6)
    cam.at(0, (5, -9, hz + 3.2), (-2, 0, hz + 0.8))
    cam.at(N, (3.2, -5.2, hz + 1.6), (0, 0, hz + 0.6))


def S_intro_log2(C):
    N = C.N
    ter = env_badlands(seed=31, clear=[(0, 0, 30)])
    bb, hz = badlands_bone(ter)
    fr = farmer('farmer', place_on(ter, -0.3, -1.1), 70)
    # the animal it actually belonged to looms behind him, offended
    a = Argento('a', place_on(ter, -13, 9), -35)
    a.stand(0)
    a.neck_pose(0, 30, -40, 30)
    a.head_rot(0, 40, -20, 0)
    fr_ = C.wt('review', 1, int(N * 0.6))
    fw = C.wt('wood', 1, N - 20)
    a.neck_pose(fw - 4, 30, -40, 30)
    a.neck_pose(fw + 10, 10, -30, 10)
    a.head_rot(fw + 10, 5, -25, 12)  # recoils
    a.jawk(fw - 2, 0)
    a.jawk(fw + 6, 18)
    a.jawk(N, 18)
    cam = Cam(24, 8)
    cam.at(0, (8, -12, hz + 1.5), (-4, 4, hz + 5))
    cam.at(fr_, (6.5, -10, hz + 1.4), (-4, 5, hz + 6))
    cam.at(N, (5.5, -9, hz + 1.2), (-5, 6, hz + 7))


def S_intro_name(C):
    N = C.N
    ter = plains(seed=9, clear=40, az=50, el=30)
    a = Argento('a', place_on(ter, 0, 0), 90)
    argo_walk(a, ter, 0, N, (0, -10), 90, 46)
    a.tail_sway(0, N, 92, 12)
    a.neck_pose(0, -2, 10)
    fk = C.wt('keychain', 1, N - 40)
    # tiny souvenir keychain swings into the foreground
    cam = Cam(28, 2.8)
    cam.at(0, (55, -20, 9), (0, 0, 9))
    cam.at(N, (50, -10, 9), (0, 5, 9))
    bpy.context.scene.frame_set(0)
    kc = keychain('kc', (0, 0, 0), cam.cam)
    kc.scale = (0.06,) * 3
    kc.location = (0.1, 0.07, -1.0)
    bpy.data.objects.remove(bpy.data.objects['kc_tag'])
    tiny = Argento('mini', (0, 0, 0), 0, 0.03, tone=1)
    tiny.root.parent = kc
    tiny.root.location = (0, 0, -1.55)
    vis(kc, fk - 6)
    for k, f in enumerate(range(fk - 6, N, 8)):
        key(kc, 'rotation_euler', f, (R(-90), 0, R(14 if k % 2 else -14) * (0.85 ** k)))
    cam.cam.data.dof.focus_distance = 1.0
    cam.cam.data.dof.focus_object = None
    for f_, d_ in ((fk - 8, 45.0), (fk + 6, 1.0)):
        cam.cam.data.dof.focus_distance = d_
        cam.cam.data.keyframe_insert('dof.focus_distance', frame=f_)


def bones_display(z=0.5):
    """The known Argentinosaurus material: 3 vertebrae, rib pieces, the fibula."""
    for i, x in enumerate((-1.6, 0, 1.6)):
        vertebra(f'v{i}', (x, 1.2, z), 0, 0.95 if i != 1 else 1.0)
    rm = bone_mat('ribm', '#b09a74', '#5e4a32')
    for i in range(3):
        limb(f'rib{i}', [(-1.2 + i * 1.1, -1.4, z + 0.05), (-1.0 + i * 1.1, -2.2, z + 0.12), (-0.6 + i * 1.1, -3.0, z + 0.05)],
             [0.08, 0.07, 0.04], rm)
    big_bone('fibd', (0, -0.3, z + 0.18), 90, 1.6)


def S_intro_bones(C):
    N = C.N
    museum_room(w=40, d=60, h=16)
    box('plinth2', (6, 10, 0.5), (0, 0, 0.25), pbr('plinth', '#1c1a18', rough=0.6))
    bones_display(0.5)
    spot('key', (6, -8, 12), (0, 0, 1), '#fff2dc', 9000, 40)
    spot('rim', (-8, 8, 10), (0, 0, 1), '#9fc4ff', 4000, 50)
    fr = C.wt('rebuilt', 1, int(N * 0.65))
    a = Argento('holo_a', (6, 2, 0), 200, 0.55)
    a.stand(0)
    hm = hologram(a.root)
    vis(a.root, fr - 2)
    pl = point('holo_l', (4, 2, 4), '#5ad0ff', 0, 6)
    key(pl.data, 'energy', fr - 2, 0)
    key(pl.data, 'energy', fr + 8, 4000)
    cam = Cam(32, 4)
    cam.at(0, (4.5, -5.5, 2.6), (0, 0, 0.9))
    cam.at(fr - 4, (5.5, -7.5, 3.2), (0, 0, 1.0))
    cam.at(N, (14, -20, 6), (3, 1, 3.5), 28)


def S_intro_vert(C):
    N = C.N
    museum_room(w=24, d=40, h=9)
    box('plinth2', (3, 2.2, 0.3), (0, 0, 0.15), pbr('plinth', '#1c1a18', rough=0.6))
    vertebra('vbig', (0, 0, 0.3), -20, 1.0)
    h = human('visitor', (0.0, -1.3, 0), 90, shirt='#3a6a8a', pants='#2a2a30')
    spot('key', (4, -5, 7), (0, 0, 1), '#fff2dc', 6000, 40)
    spot('rim', (-4, 4, 6), (0, 0, 1.2), '#ffd0a0', 2500, 50)
    fo = C.wt('one', 2, int(N * 0.7))
    # the visitor turns to look at the camera, deadpan
    key(h, 'rotation_euler', 0, (0, 0, R(90)))
    key(h, 'rotation_euler', fo - 6, (0, 0, R(90)))
    key(h, 'rotation_euler', fo + 4, (0, 0, R(-60)))
    cam = Cam(30, 4)
    cam.at(0, (3.8, -4.8, 1.3), (0, -0.5, 1.0))
    cam.at(fo - 2, (3.2, -4.0, 1.25), (0, -0.6, 1.05))
    cam.at(N, (2.0, -2.8, 1.35), (0, -0.8, 1.3), 40)


def S_intro_size(C):
    N = C.N
    ter = plains(seed=11, clear=45, az=60, el=30)
    a = Argento('a', place_on(ter, 0, 4), 0)
    a.stand(0)
    a.breathe(0, N)
    a.tail_sway(0, N, 96, 10)
    fe = C.wt('elephants', 1, int(N * 0.55)) - 6
    fg = C.wt('glued', 1, int(N * 0.75))
    fc = C.wt('confused', 1, N - 20)
    els = []
    for i in range(10):
        x = -24 + i * 5.2
        e = elephant(f'el{i}', place_on(ter, x, -14), 90)
        pop_in(e, fe + i * 2)
        els.append(e)
        # fly into the body and vanish
        key(e, 'location', fg - 2 + i, place_on(ter, x, -14))
        key(e, 'location', fg + 10 + i, (x * 0.4, 3, 6.5))
        key(e, 'scale', fg + 6 + i, (1, 1, 1))
        key(e, 'scale', fg + 12 + i, (0.001,) * 3)
    a.body_rot(fg + 10, 0, 0, 0)
    for k in range(4):
        key(a.torso, 'scale', fg + 12 + k * 4, (1, 1.08 if k % 2 == 0 else 1.0, 1.08 if k % 2 == 0 else 1.0))
    a.neck_pose(fc - 8, -4, 0)
    a.head_rot(fc - 8, 0, 0, 0)
    a.neck_pose(fc + 6, -2, -60, 20)
    a.head_rot(fc + 6, 20, -40, 30)
    a.neck_pose(fc + 24, -2, 40, 20)
    a.head_rot(fc + 24, 20, 40, -30)
    cam = Cam(22, 11)
    cam.at(0, (2, -72, 9), (1, 0, 7))
    cam.at(N, (4, -66, 9), (2, 0, 7.5))


# ================================================================== FOOD
def S_food_eat(C):
    N = C.N
    ter = plains(seed=14, clear=26, az=60, el=30, trees=70)
    a = Argento('a', place_on(ter, 0, 0), 15)
    a.stand(0)
    a.tail_sway(0, N, 90, 10)
    h = a.head_world(0)
    t = conifer('feed_tree', place_on(ter, h.x + 2.6, h.y + 1.0), 16, 4)
    a.neck_pose(0, -6, 6, 4)
    a.head_rot(0, 10, 0, 0)
    a.munch(6, N - 4, 9, 18)
    for f in range(0, N, 36):
        a.neck_pose(f + 18, -8, -6, 6)
        a.neck_pose(f + 36, -6, 6, 4)
    cam = Cam(30, 5)
    cam.at(0, (h.x + 8, h.y - 14, h.z - 1), (h.x + 1, h.y, h.z))
    cam.at(N, (h.x + 6, h.y - 10, h.z - 0.5), (h.x + 1, h.y, h.z))


def S_food_chew(C):
    N = C.N
    ter = plains(seed=14, clear=26, az=60, el=30, trees=70, ferns=200, fern_r=(2, 40))
    a = Argento('a', place_on(ter, 0, 0), 15)
    a.stand(0)
    h = a.head_world(0)
    t = conifer('feed_tree', place_on(ter, h.x + 2.6, h.y + 1.0), 16, 4)
    fr = C.wt('ripped', 1, int(N * 0.35))
    fs = C.wt('swallowed', 1, int(N * 0.5))
    fv = C.wt('vacuuming', 1, N - 30)
    # bite, tug, rip
    a.neck_pose(0, -6, 6, 4)
    a.jawk(fr - 12, 22)
    a.jawk(fr - 6, 0)
    a.neck_pose(fr - 6, -6, 6, 4)
    a.neck_pose(fr + 2, -4, -4, -2)
    a.head_rot(fr + 2, -6, -8, 0)
    wobble(t, 'rotation_euler', 0, 0.06, 6)
    a.jawk(fs - 4, 0)
    a.head_rot(fs - 4, -6, -8, 0)
    a.head_rot(fs + 4, -25, 0, 0)   # gulp
    a.head_rot(fs + 14, 0, 0, 0)
    # vacuum: neck swoops down and sweeps the ferns side to side
    a.neck_pose(fv - 20, -6, 0, 4)
    a.neck_pose(fv - 4, 32, 0, 14)
    a.head_rot(fv - 4, 10, 0, 0)
    for k, f in enumerate(range(fv, N, 7)):
        a.neck_pose(f, 32, 50 if k % 2 else -50, 14)
        a.jawk(f, 26)
    hz = a.head_world(fv + 2)
    cam = Cam(28, 5)
    cam.at(0, (h.x + 7, h.y - 11, h.z - 0.8), (h.x + 1, h.y, h.z))
    cam.at(fv - 10, (h.x + 6, h.y - 10, h.z - 1.5), (h.x + 1, h.y, h.z - 1))
    cam.at(fv + 6, (h.x + 6, h.y - 18, 4), (h.x - 1, h.y, 3))
    cam.at(N, (h.x + 5, h.y - 17, 3.5), (h.x - 1, h.y, 2.5))


def S_food_gas(C):
    N = C.N
    ter = plains(seed=17, clear=40, az=40, el=28)
    a = Argento('a', place_on(ter, 0, 0), 180)
    a.stand(0)
    a.breathe(0, N, 60, 0.03)
    a.tail_sway(0, N, 90, 10)
    a.neck_pose(0, 4, 20, 10)
    fm = C.wt('methane', 1, int(N * 0.7))
    # tail lifts politely... and the green cloud rolls out
    a.tail_pose(fm - 16, 0, 0)
    a.tail_pose(fm - 4, 0, -30)
    a.tail_pose(fm + 40, 0, -30)
    a.tail_pose(N, 0, 0)
    bpy.context.scene.frame_set(0)
    rear, back = rear_of(a)
    gas_puffs('gas', tuple(rear), fm, n=10, s=2.5, spread=9, life=60, seed=3, rise=2.5, dirv=back)
    for k in range(3):
        key(a.torso, 'scale', fm - 10 + k * 3, (1, 1.04 if k % 2 == 0 else 1.0, 1.04 if k % 2 == 0 else 1.0))
    cam = Cam(26, 8)
    cam.at(0, (-18, -40, 6), (2, 0, 6))
    cam.at(N, (-12, -34, 5), (8, 0, 5))
    cam.shake(fm + 2, 0.06, 12)


def S_food_gas2(C):
    N = C.N
    ter = plains(seed=17, clear=40, az=40, el=28)
    a = Argento('a', place_on(ter, 0, 0), 180)
    a.stand(0)
    a.neck_pose(0, 0, 10, 0)
    fg = C.wt('gassy', 1, 20)
    bpy.context.scene.frame_set(0)
    rear, back = rear_of(a)
    gas_puffs('gas', tuple(rear), fg - 10, n=16, s=14, spread=60, life=max(40, N - fg), seed=7, rise=18, dirv=back)
    # whole world goes green
    grade('#b8c890', 40, 260, 0.45, lift=(0.99, 1.02, 0.97), gain=(0.97, 1.05, 0.9), sat=1.0)
    cam = Cam(22, 11)
    cam.at(0, (34, -62, 9), (0, 0, 8))
    cam.at(N, (48, -86, 16), (0, 0, 12))


# ================================================================== MOVING
def S_walk_slow(C):
    N = C.N
    ter = plains(seed=21, clear=60, az=50, el=32, trees=40, ferns=60, fern_r=(40, 100), extra=[(-20, -22, 12)])
    a = Argento('a', (0, 0, 0), 0)
    argo_walk(a, ter, 0, N, (-30, 6), 0, 40)
    a.tail_sway(0, N, 80, 14)
    fgr = C.wt('grandma', 1, int(N * 0.6))
    g, legs, arms = grandma('granny', place_on(ter, -22, -8), 0)
    # power-walks in at ~2.2 m/s, overtakes and keeps going
    v = 2.6 / 24.0
    f0 = max(0, fgr - 50)
    key(g, 'location', 0, place_on(ter, -22 - v * f0 * 0 - 12, -8), 'LINEAR')
    key(g, 'location', N, place_on(ter, -34 + v * N, -8), 'LINEAR')
    power_walk(legs, arms, 0, N, 11, 34)
    cam = Cam(24, 8)
    cam.at(0, (-27, -21, 1.6), (-26, 0, 4.5))
    cam.at(N, (-34 + v * N - 2, -20, 1.6), (-31 + v * N, 0, 4.0))


def S_walk_turn(C):
    N = C.N
    ter = plains(seed=22, clear=50, az=50, el=40, trees=30, ferns=40, fern_r=(40, 120))
    a = Argento('a', place_on(ter, 0, 0), 0)
    a.place(0, place_on(ter, 0, 0), 0)
    a.place(N, place_on(ter, 0.5, 1.5), 22)
    a.walk(0, N, 34, 9)
    a.neck_pose(0, 0, 0)
    a.neck_pose(N, 0, 40)
    a.tail_pose(0, 0)
    a.tail_pose(N, -30)
    # sundial-style shadow sweep: sun rotates fast (time lapse)
    sun_o = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN')
    key(sun_o, 'rotation_euler', 0, tuple(sun_o.rotation_euler))
    e = sun_o.rotation_euler.copy()
    key(sun_o, 'rotation_euler', N, (e.x, e.y, e.z + R(70)))
    cam = Cam(24, 11)
    cam.at(0, (44, -44, 34), (2, 0, 4))
    cam.at(N, (46, -40, 36), (2, 1, 4))


def S_walk_steps(C):
    N = C.N
    ter = plains(seed=25, clear=40, az=45, el=30, trees=30, ferns=40, fern_r=(25, 80))
    for o in bpy.data.objects:
        if o.name == 'terrain':
            o.data.materials[0] = ground_mat('mudground', '#5a4630', '#4a5030', '#6a5438', wet=True)
    pits = []
    for i in range(5):
        x = -14 + i * 4.4
        y = 2.0 if i % 2 else -2.0
        pits.append(footprint_pit(f'pit{i}', place_on(ter, x, y), r=1.15, depth=0.9))
    # a small dinosaur stuck in the nearest print, struggling
    px, py = -14 + 2 * 4.4, -2.0
    sm = Mapu('small', place_on(ter, px, py, -0.55), 200, 0.13, tone=1)
    sm.body_rot(0, -20, 0, 0)
    for k, f in enumerate(range(0, N, 7)):
        sm.head_rot(f, -20 if k % 2 else 10, 15 if k % 2 else -15)
        sm.jawk(f, 30 if k % 2 else 5)
        sm.body_rot(f, -20, 8 if k % 2 else -8, 0)
    # the giant walks off into the distance
    a = Argento('a', (0, 0, 0), 0)
    argo_walk(a, ter, 0, N, (10, 0), 0, 40)
    fd = C.wt('death', 1, N - 30)
    cam = Cam(26, 4)
    cam.at(0, (px + 3.2, py - 5.5, 1.6), (px, py, 0.0))
    cam.at(fd - 10, (px + 2.8, py - 4.6, 1.4), (px, py, 0.0))
    cam.at(N, (px + 5, py - 11, 4.5), (px + 8, py + 1, 2), 22)


# ================================================================== BABY
def nest(ter, x=0, y=0, n=9):
    hz = ground_z(ter, x, y)
    sand = ground_mat('nestsand', '#a88a62', '#a88a62', '#b89a70')
    sphere('nestmound', (x, y, hz - 0.15), (0.75, 0.75, 0.25), sand, None, 20)
    eggs = []
    rnd = random.Random(2)
    for i in range(n):
        a = i / n * math.tau
        r = 0.22 if i < n - 1 else 0.0
        eggs.append(egg(f'egg{i}', (x + r * math.cos(a) + rnd.uniform(-0.03, 0.03), y + r * math.sin(a), hz + 0.07)))
    return eggs, hz


def S_baby_egg(C):
    N = C.N
    ter = plains(seed=27, clear=20, az=55, el=25, ferns=160, fern_r=(1.5, 30))
    eggs, hz = nest(ter)
    fc = C.wt('coconut', 1, N - 24)
    co = coconut('coco', (0.55, -0.35, hz + 0.08))
    pop_in(co, fc - 4)
    # the mom's huge foot right beside the nest for scale
    a = Argento('mom', place_on(ter, -4.5, 3.0), -40)
    a.stand(0)
    cam = Cam(45, 2.8)
    cam.at(0, (1.4, -1.6, hz + 0.6), (0.05, 0, hz + 0.08))
    cam.at(fc - 6, (1.2, -1.3, hz + 0.45), (0.15, -0.1, hz + 0.08))
    cam.at(N, (1.0, -1.1, hz + 0.35), (0.3, -0.2, hz + 0.08))


def S_baby_alone(C):
    N = C.N
    ter = plains(seed=27, clear=40, az=55, el=25, ferns=140, fern_r=(1.5, 40))
    eggs, hz = nest(ter)
    a = Argento('mom', (0, 0, 0), 0)
    fl = C.wt('left', 1, int(N * 0.3))
    a.stand(0)
    a.place(0, place_on(ter, -3, 5), 20)
    a.neck_pose(0, 30, -30, 30)
    a.neck_pose(fl - 6, 30, -30, 30)
    a.neck_pose(fl + 10, -4, 0)
    argo_walk(a, ter, fl, N, (-3, 5), 20, 40)
    # the last egg wobbles and a baby head pokes out on "good luck, kid"
    fk = C.wt('luck', 1, N - 20)
    e = eggs[-1]
    for k, f in enumerate(range(fk - 20, N, 4)):
        key(e, 'rotation_euler', f, (R(12 if k % 2 else -12), 0, 0))
    bh = sphere('babyhead', (0, 0, 0), (0.05, 0.035, 0.035), a.skin, e, 12)
    sphere('babyeye', (0.035, 0.022, 0.012), (0.009, 0.007, 0.009), pbr('eye_wet', '#0b0806', rough=0.05, spec=0.9), bh, 8)
    key(bh, 'location', fk - 2, (0, 0, 0))
    key(bh, 'location', fk + 6, (0.03, 0, 0.08))
    cam = Cam(22, 4)
    cam.at(0, (1.3, -1.4, hz + 0.3), (-4, 6, hz + 4))
    cam.at(fk - 10, (1.1, -1.2, hz + 0.3), (-6, 12, hz + 4))
    cam.at(N, (0.6, -0.55, hz + 0.18), (0, 0, hz + 0.12), 30)


def S_baby_snack(C):
    N = C.N
    ter = plains(seed=29, clear=14, az=60, el=20, ferns=220, fern_r=(1.5, 30), golden=False)
    b = Argento('baby', place_on(ter, 0, 0), 30, 0.035)
    argo_walk(b, ter, 0, N, (-0.5, -0.4), 30, 16, scale=0.035)
    b.tail_sway(0, N, 30, 20)
    # a big predator head slides in behind it, sniffing
    fs = C.wt('snack', 1, N - 24)
    m = Mapu('mapu', place_on(ter, -9, 4), -25, 0.9)
    m.stand(0)
    m.body_rot(0, 18, 0, 0)
    m.head_rot(0, 30, 0, 0)
    key(m.root, 'location', 0, place_on(ter, -11, 6), 'BEZIER')
    key(m.root, 'location', fs - 4, place_on(ter, -8.0, 4.0), 'BEZIER')
    m.jawk(fs - 6, 0)
    m.jawk(fs + 2, 30)
    m.head_rot(fs + 2, 40, 0, 0)
    cam = Cam(26, 4)
    cam.at(0, (1.6, -2.4, 0.4), (-0.3, 0, 0.25))
    cam.at(N, (1.8, -3.2, 0.7), (-0.8, 0.5, 0.9), 22)


def S_baby_grow(C):
    N = C.N
    ter = plains(seed=31, clear=40, az=60, el=30, ferns=60, fern_r=(25, 80))
    a = Argento('grow', place_on(ter, 0, 0), 20, 0.035)
    a.stand(0)
    a.tail_sway(0, N, 60, 14)
    fg = C.wt('grow', 1, 10)
    f1 = C.wt('seventy', 1, int(N * 0.65)) + 10
    steps = 6
    for i in range(steps + 1):
        f = fg + (f1 - fg) * i // steps
        s = 0.035 * (1 / 0.035) ** (i / steps)
        key(a.root, 'scale', f, (s,) * 3, 'BEZIER')
    # camera pulls back exponentially in sync
    cam = Cam(30, 8)
    for i in range(steps + 1):
        f = fg + (f1 - fg) * i // steps
        s = 0.035 * (1 / 0.035) ** (i / steps)
        cam.at(f, (s * 30, -s * 48, max(0.4, s * 9)), (s * 4, 0, s * 7))
    cam.at(N, (34, -54, 9), (5, 0, 8))
    cam.shake(f1 + 2, 0.08, 14)


# ================================================================== PREDATORS
def env_dusk(seed=33, clear=40):
    return env_golden(az=200, el=7, seed=seed, clear=[(0, 0, clear)], trees=60, ferns=70, fern_r=(20, 90), sun_s=5.0)


def S_pred_mapu(C):
    N = C.N
    ter = env_dusk(35, 30)
    m = Mapu('mapu', place_on(ter, 0, 0), -90)
    m.stand(0)
    fr = C.wt('mapusaurus', 1, 20)
    m.roar(fr + 4, 30)
    fg = C.wt('groups', 1, N - 30)
    gang = []
    for i, (x, y, h) in enumerate(((-7, 6, -70), (6, 7, -110), (-11, -2, -60), (10, 1, -120))):
        g = Mapu(f'g{i}', place_on(ter, x, y + 12), h, 0.85 + 0.05 * (i % 2), tone=i % 2)
        g.place(0, place_on(ter, x, y + 12))
        g.place(fg - 10 + i * 3, place_on(ter, x, y + 12))
        g.place(fg + 20 + i * 3, place_on(ter, x, y))
        g.walk(fg - 10 + i * 3, fg + 20 + i * 3, 28)
        g.head_rot(fg + 20, 10, 0, 0)
        gang.append(g)
    cam = Cam(26, 6)
    cam.at(0, (2, -16, 3.6), (0, 0, 4.0))
    cam.at(fg - 14, (2, -18, 3.6), (0, 0, 4.2))
    cam.at(N, (2, -26, 4.5), (0, 3, 3.8), 22)


def S_pred_gang(C):
    N = C.N
    ter = env_dusk(37, 45)
    a = Argento('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    a.tail_sway(0, N, 90, 10)
    a.neck_pose(0, 20, -50, 20)
    a.head_rot(0, 20, -20, 0)
    m = Mapu('mapu', place_on(ter, 6, -14), 100)
    m.stand(0)
    m.head_rot(0, -30, 0, 0)
    fb = C.wt('but', 1, int(N * 0.55))
    for i, (x, y, h) in enumerate(((-6, -12, 70), (14, -10, 125), (-12, 10, -40), (16, 12, -120))):
        g = Mapu(f'g{i}', place_on(ter, x * 1.6, y * 1.8), h, 0.88, tone=i % 2)
        g.place(fb - 6 + i * 2, place_on(ter, x * 1.6, y * 1.8))
        g.place(fb + 24 + i * 2, place_on(ter, x, y))
        g.walk(fb - 6 + i * 2, fb + 24 + i * 2, 26)
        g.head_rot(fb + 24, -20, 0, 0)
    a.neck_pose(fb + 8, 20, -50, 20)
    a.neck_pose(fb + 30, -4, 30, 0)
    a.head_rot(fb + 30, 10, 30, 0)
    cam = Cam(20, 11)
    cam.at(0, (34, -46, 18), (2, 0, 4))
    cam.at(N, (38, -52, 26), (2, 0, 3))


def S_pred_defend(C):
    N = C.N
    ter = env_dusk(39, 45)
    a = Argento('a', place_on(ter, 0, 0), 0)
    a.stand(0)
    a.breathe(0, N)
    fe = C.wt('enormous', 1, 20)
    a.neck_pose(fe - 6, -4, 0)
    a.neck_pose(fe + 8, -16, 0)
    a.head_rot(fe + 8, -14, 0, 0)
    fw = C.wt('swing', 1, int(N * 0.3))
    a.tail_whip(fw - 2, 1, 80, 14)
    mz = []
    for i, (x, y, h) in enumerate(((-20, 7, -10), (-22, -6, 20), (-14, 11, -40))):
        g = Mapu(f'g{i}', place_on(ter, x, y), h, 0.88, tone=i % 2)
        g.stand(0)
        # duck as the tail passes
        g.body_rot(fw + 4 + i * 2, 0, 0, 0)
        g.body_rot(fw + 10 + i * 2, 25, 0, 0)
        g.body_loc = None
        key(g.body, 'location', fw + 4 + i * 2, (0, 0, 0))
        key(g.body, 'location', fw + 10 + i * 2, (0, 0, -0.9))
        key(g.body, 'location', fw + 30 + i * 2, (0, 0, 0))
        g.body_rot(fw + 30 + i * 2, 0, 0, 0)
        mz.append(g)
    fs = C.wt('seven', 1, N - 40)
    argo_walk(a, ter, fs, N, (0, 0), 0, 40)
    cam = Cam(22, 11)
    cam.at(0, (-6, -46, 6), (-6, 0, 5))
    cam.at(fw + 30, (-10, -48, 6), (-8, 0, 4))
    cam.at(N, (4, -50, 7), (2, 0, 5))
    cam.shake(fw + 8, 0.07, 10)


def S_pred_slow(C):
    N = C.N
    ter = env_dusk(41, 60)
    a = Argento('a', (0, 0, 0), 0)
    argo_walk(a, ter, 0, N, (-20, 0), 0, 40)
    a.tail_sway(0, N, 80, 12)
    a.neck_pose(0, -2, 0)
    v = STRIDE / 40.0
    for i, (y, lag) in enumerate(((-8, 4), (9, 10), (-13, -8))):
        g = Mapu(f'g{i}', (0, 0, 0), 0, 0.88, tone=i % 2)
        p0 = (-20 + lag, y)
        p1 = (-20 + lag + v * N, y)
        g.place(0, place_on(ter, *p0), 0, 'LINEAR')
        g.place(N, place_on(ter, *p1), 0, 'LINEAR')
        g.walk(0, N, 34, 14, 0.06)
        g.head_rot(0, 0, 25 if y > 0 else -25)
    cam = Cam(22, 11)
    cam.at(0, (-6, -52, 8), (-12, 0, 5))
    cam.at(N, (-6 + v * N, -52, 8), (-12 + v * N, 0, 5))


# ================================================================== ENDING
def S_end_gone(C):
    N = C.N
    ter = env_golden(az=10, el=4, seed=43, clear=[(0, 0, 60)], red=True, sun_s=4.0, trees=40, ferns=40, fern_r=(40, 120))
    a = Argento('a', (0, 0, 0), 15)
    argo_walk(a, ter, 0, N, (0, 0), 15, 44)
    a.tail_sway(0, N, 90, 12)
    a.neck_pose(0, 4, 0)
    fv = C.wt('vanished', 1, N - 40)
    # fades into the haze: shrink into the fog via grade + a dust veil
    dust('veil', place_on(ter, 30, 9), fv - 4, 14, 6, 14, '#e0a070', 70, 2)
    for o in [a.root] + list(a.root.children_recursive):
        if o.type == 'MESH':
            pass
    key(a.root, 'scale', fv, (1, 1, 1))
    key(a.root, 'scale', fv + 24, (1, 1, 0.001))
    vis(a.root, 0, fv + 24)
    cam = Cam(30, 11)
    cam.at(0, (-36, -18, 5), (8, 4, 7))
    cam.at(N, (-34, -16, 4.5), (18, 6, 6))


def S_end_log(C):
    N = C.N
    ter = env_badlands(seed=31, clear=[(0, 0, 9)])
    bb, hz = badlands_bone(ter)
    fr = farmer('farmer', place_on(ter, -2.6, -1.6), 20)
    ff = C.wt('farmer', 1, int(N * 0.5))
    fl = C.wt('log', 1, N - 20)
    vis(fr, ff - 6)
    key(fr, 'location', ff - 6, place_on(ter, -2.6, -1.6))
    key(fr, 'location', fl - 10, place_on(ter, -1.2, -0.7))
    key(fr, 'rotation_euler', fl - 10, (0, 0, R(30)))
    key(fr, 'rotation_euler', fl, (0, 0, R(70)))
    key(fr, 'location', fl, place_on(ter, -0.3, -1.1))
    # time-lapse: rock erodes away (the mound sinks to reveal the bone)
    md = bpy.data.objects['mound']
    key(md, 'location', 0, (0, 0, hz + 0.25))
    key(md, 'location', ff - 10, (0, 0, hz - 0.25))
    cam = Cam(30, 5.6)
    cam.at(0, (2.5, -4.5, hz + 1.2), (0, 0, hz + 0.1))
    cam.at(N, (3.5, -6.5, hz + 2.0), (0, 0, hz + 0.5))


def S_end_final(C):
    N = C.N
    ter = plains(seed=45, clear=45, golden=True, az=80, el=9, trees=55, ferns=50, fern_r=(30, 90))
    a = Argento('a', place_on(ter, 0, 0), 30)
    a.stand(0)
    a.breathe(0, N)
    a.tail_sway(0, N, 90, 12)
    a.neck_pose(0, -8, 10)
    fgs = C.wt('gassy', 1, int(N * 0.6))
    fh = C.wt('gangs', 1, int(N * 0.7))
    ffw = C.wt('firewood', 1, N - 20)
    bpy.context.scene.frame_set(0)
    rear, back = rear_of(a)
    gas_puffs('gas', tuple(rear), fgs - 4, n=8, s=2.2, spread=7, life=40, seed=9, rise=2, dirv=back)
    for i, (x, y) in enumerate(((-22, -18), (-28, -6), (-18, -26))):
        g = Mapu(f'g{i}', place_on(ter, x, y), 40, 0.85, tone=i % 2)
        g.stand(0)
        vis(g.root, fh - 4)
    cf = human('farmer2', place_on(ter, 10, -20), 120, shirt='#a83a2a', pants='#34507a', hat=True)
    vis(cf, ffw - 6)
    cam = Cam(22, 8)
    cam.at(0, (30, -50, 4), (0, 0, 9))
    cam.at(N, (16, -56, 4), (-2, 0, 9))


def S_end_outro(C):
    N = C.N
    ter = env_golden(az=10, el=5, seed=47, clear=[(0, 0, 50)], sun_s=5.0, trees=45, ferns=40, fern_r=(40, 120))
    a = Argento('a', (0, 0, 0), 10)
    a.stand(0)
    a.place(0, place_on(ter, 0, 0), 10)
    a.neck_pose(0, 10, -30, 10)
    a.head_rot(0, 10, -20, 0)
    fl = C.wt('legend', 1, int(N * 0.35))
    a.neck_pose(fl, -4, 0)
    a.head_rot(fl, -6, 0, 0)
    fg = C.wt('gassy', 1, int(N * 0.6))
    bpy.context.scene.frame_set(0)
    rear, back = rear_of(a)
    gas_puffs('gas', tuple(rear), fg, n=6, s=1.8, spread=6, life=40, seed=11, rise=2, color='#c8a050', dirv=back)
    argo_walk(a, ter, fg + 10, N, (0, 0), 10, 44)
    cam = Cam(24, 11)
    cam.at(0, (-30, -36, 3), (6, 0, 9))
    cam.at(N, (-40, -44, 3.5), (14, 4, 9), 20)
