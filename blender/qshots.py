"""Shot functions S_<id>(C) for 'Why It Sucked to Be a Quetzalcoatlus'."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcast import *
from qcast import *
from tri_shots import env_day, env_golden, env_storm, env_badlands, museum_room, place_on, walk_path


def V(*a):
    return Vector(a)


def hp_at(q, f, obj=None):
    sc = bpy.context.scene
    sc.frame_set(f)
    return wpos(obj or q.head)


def follow(cam, q, f0, f1, off, look=(0, 0, 0), step=6, lens=None, smooth=0.0, obj=None):
    """Camera follows the animal's body: pos = body + off, look at body + look."""
    prev = None
    for f in list(range(f0, f1, step)) + [f1]:
        b = hp_at(q, f, obj or q.body)
        if prev is not None and smooth:
            b = prev.lerp(b, 1 - smooth)
        prev = b
        cam.at(f, tuple(b + V(*off)), tuple(b + V(*look)), lens)


def cliff_env(top=30.0):
    """Golden-hour clifftop: big rock plateau with the edge at x=+3, valley below."""
    ter = env_golden(az=75, el=10, seed=12, clear=[(0, 0, 60)], trees=60, ferns=40, fern_r=(40, 120))
    rm = skin_mat('cliffrock', '#6d5240', '#8f6c52', '#a58468', z0=0, z1=top, scale=5, mottle='#4a3628', rough=0.9, bump=1.5)
    c = box('cliff', (26, 40, top + 6), (-10, 0, top / 2 - 3), rm)
    for i, (y, s) in enumerate(((-12, 7), (14, 9), (-30, 8), (30, 10))):
        o = rock(f'crag{i}', (2.0, y, top - 4), s, i, rm)
    for i in range(5):
        rock(f'top{i}', (-4 - i * 3.3, (-1) ** i * (5 + i * 1.7), top), 0.6 + 0.25 * i, i + 7, rm)
    return ter, top


def ground_quetz(ter, x=0, y=0, heading=0, **kw):
    q = Quetz('q', place_on(ter, x, y), heading, **kw)
    return q


# ================================================================== HOOK
def S_hook_cliff(C):
    N = C.N
    ter, top = cliff_env()
    q = Quetz('q', (0, 0, top), 0)
    q.stand(0)
    q.neck_rot(0, -50)
    q.neck_rot(40, -60)
    fw = C.wt('wings', 1, 65)
    q.wing(fw - 4)
    q.wing(fw + 12, 'BEZIER', up=0.45, spread=0.55)
    q.wing(N, 'BEZIER', up=0.55, spread=0.45)
    q.body_loc(fw - 4)
    q.body_loc(fw + 12, dz=0.25)
    q.neck_rot(fw + 12, -62)
    cam = Cam(26, 5.6)
    cam.at(0, (-2.5, -11.5, top + 0.5), (1.2, 0, top + 3.0))
    cam.at(N, (0.5, -13.5, top + 0.9), (1.8, 0, top + 3.8))


def S_hook_cliff2(C):
    N = C.N
    ter = env_golden(az=95, el=8, seed=14, trees=60, ferns=30)
    q = Quetz('q', (-26, 4, 46), 0)
    q.fly_pose(0)
    q.place(0, (-26, 4, 46), 0, 'LINEAR')
    q.place(N, (12, 0, 49), -4, 'LINEAR')
    q.flap(0, 50, 24)
    q.soar(50, N, 60)
    q.body_rot(70, -8, -12)
    q.body_rot(N, -8, -18)
    cam = Cam(30, 5.6)
    cam.at(0, (-14, -14, 41.0), (-24, 4, 47.5))
    cam.at(int(N * 0.5), (-4, -15, 40.5), (-6, 2, 48.0))
    cam.at(N, (2, -11, 40.0), (10, 0, 50.0), 24)


def S_hook_fail(C):
    N = C.N
    ter = env_day(az=40, el=30, seed=3, clear=[(0, 0, 14)])
    base = V(*place_on(ter, 0, 0))
    q = Quetz('q', tuple(base), 0)
    f = C.wt('about', 1, 28) - 6
    q.stand(f - 10)
    q.body_loc(f, dz=-0.45, dx=-0.1)
    q.body_rot(f, 10)
    q.neck_rot(f, -35)
    q.head_rot(f, 75)
    q.wing(f, flare=0.4)
    for s in (1, -1):
        q.leg(f, s, -25, 40, -15)
    for s in (1, -1):
        q.leg(f + 5, s, 35, 0, 0)
    q.body_loc(f + 5, dz=-0.1, dx=0.3)
    q.wing(f + 6, 'BEZIER', push=0.4, flare=0.6)
    q.trip(f + 6, 10)
    dust('dust', place_on(ter, 3.6, 0), f + 16, 10, 0.6, 2.4, life=26)
    # wing twitch afterwards
    q.wing(f + 40, 'BEZIER', flop=1.0)
    q.wing(f + 46, 'BEZIER', flop=0.85, up=0.15)
    q.wing(f + 52, 'BEZIER', flop=1.0)
    cam = Cam(30, 5.6)
    cam.at(0, (3.5, -13, 2.2), (0.5, 0, 2.6))
    cam.at(f + 14, (4.0, -12, 1.8), (1.8, 0, 1.4))
    cam.shake(f + 16, 0.12, 10)
    cam.at(N, (4.2, -8.5, 1.2), (2.8, 0, 0.8))


def S_hook_title(C):
    N = C.N
    ter = env_day(az=60, el=30, seed=5, clear=[(0, 0, 12)])
    q = ground_quetz(ter, 0, 0, -60)
    q.stand(0, -40, 95)
    q.body_loc(0, dz=-0.3)
    q.body_loc(20, dz=0.0)
    q.neck_rot(24, -62)
    q.head_rot(24, 80, 0, 18)
    q.head_rot(C.wt('quetzal', 1, 13) + 20, 80, 0, -14)
    fs = C.wt('sucked', 1, 99)
    q.head_rot(fs - 10, 85, 0, 0)
    q.neck_rot(fs - 10, -60)
    q.neck_rot(fs + 10, -30)
    q.head_rot(fs + 10, 115, 0, 8)
    q.body_loc(fs + 10, dz=-0.2)
    h = hp_at(q, 30)
    cam = Cam(32, 4.0)
    cam.at(0, (h.x + 6.2, h.y - 1.0, h.z - 1.3), (h.x + 0.3, h.y - 0.4, h.z - 0.9))
    cam.at(N, (h.x + 5.4, h.y - 0.9, h.z - 1.1), (h.x + 0.3, h.y - 0.4, h.z - 0.8))


# ================================================================== INTRO
def S_intro_name(C):
    N = C.N
    ter = env_day(az=50, el=35, seed=7, clear=[(x, 0, 6) for x in range(-14, 16, 4)])
    fh = C.wt('hey', 1, 222)
    q = Quetz('q', place_on(ter, -8, 0), 0)
    fe = fh - 14
    walk_path(q, ter, 0, fe, (-8, 0), (2.5, 0), 0, 34)
    q.stand(fe + 6)
    q.neck_rot(fh - 2, -55)
    q.neck_rot(fh + 6, -55, -55)
    q.head_rot(fh + 6, 85, 0, 10)
    q.body_rot(fh + 6, 0, 0, -12)
    cam = Cam(32, 5.6)
    cam.at(0, (-6, -14, 3.2), (-6.5, 0, 3.4))
    cam.at(fe, (3.8, -14, 3.2), (3.2, 0, 3.4), ip='BEZIER')
    h = hp_at(q, fh + 8)
    cam.at(fh + 6, (h.x + 0.5, h.y - 6.5, h.z - 0.3), (h.x, h.y, h.z - 0.2), 40)
    cam.at(N, (h.x + 0.5, h.y - 6.0, h.z - 0.3), (h.x, h.y, h.z - 0.2), 42)


def S_intro_texas(C):
    N = C.N
    ter = env_badlands(seed=33, clear=[(0, 0, 9)])
    hz = ground_z(ter, 0, 0)
    q = Quetz('qf', (0, 0, hz + 0.25), 30, fossil=True)
    q.root.rotation_euler = (R(88), 0, R(30))
    q.wing(0, flare=1.0)
    q.neck_rot(0, -20, 0)
    q.head_rot(0, 40, 0)
    for s in (1, -1):
        q.leg(0, s, 50, -40, 0)
    pit = sphere('pit', (0.5, 0.5, hz - 0.5), (5.5, 5.0, 0.55), ground_mat('pitdirt', '#9a7450', '#9a7450', '#b08a62'), None, 28)
    human('student', place_on(ter, 3.6, -4.2), 140, shirt='#7a2a2a', pants='#4a5a7a', hat=True)
    wood = pbr('wood', '#6a4a2c', rough=0.7)
    box('crate', (0.8, 0.55, 0.5), (-4.5, -3.0, ground_z(ter, -4.5, -3.0) + 0.25), wood, rot=(0, 0, R(20)))
    hat = pbr('cowhat', '#a5774a', rough=0.8)
    hz2 = ground_z(ter, -4.5, -3.0) + 0.5
    cone('hat_brim', 0.32, 0.3, 0.03, (-4.5, -3.0, hz2), hat, None, 24)
    cone('hat_crown', 0.15, 0.12, 0.16, (-4.5, -3.0, hz2 + 0.02), hat, None, 16)
    cone('tent', 2.4, 0.02, 2.8, (-14, 10, ground_z(ter, -14, 10)), pbr('canvas', '#d8ccb0', rough=0.95), None, 6)
    # a little Texas flag on a stick
    box('pole', (0.04, 0.04, 1.6), (5.5, 2.0, ground_z(ter, 5.5, 2.0) + 0.8), wood)
    fz = ground_z(ter, 5.5, 2.0) + 1.35
    box('flag_b', (0.02, 0.25, 0.5), (5.5, 2.15, fz), pbr('fb', '#1f3a8a', rough=0.7))
    box('flag_w', (0.02, 0.5, 0.25), (5.5, 2.52, fz + 0.125), pbr('fw', '#f0f0f0', rough=0.7))
    box('flag_r', (0.02, 0.5, 0.25), (5.5, 2.52, fz - 0.125), pbr('fr', '#b0202a', rough=0.7))
    cam = Cam(28, 5.6)
    cam.at(0, (9, -10, hz + 6.0), (0.5, 0.5, hz + 0.2))
    cam.at(N, (6.5, -7, hz + 3.8), (0.8, 0.8, hz + 0.3))


def S_intro_notdino(C):
    N = C.N
    ter = env_day(az=60, el=32, seed=9, clear=[(-6, 3, 7), (6, -1, 5)])
    trikes = []
    for i, (x, y, h) in enumerate(((-11, 2, -20), (-6, 5.5, -120), (-6.5, -1.5, 80))):
        t = Trike(f't{i}', place_on(ter, x, y), h, tone=i)
        t.stand(0)
        trikes.append(t)
    for k, t in enumerate(trikes):
        for f in range(0, N, 40):
            t.head_rot(f + k * 9, -6 + (k * 3), 12 if (f // 40 + k) % 2 else -12)
            t.jawk(f + k * 9 + 6, 14)
            t.jawk(f + k * 9 + 14, 0)
    q = Quetz('q', place_on(ter, 7, -1), 160)
    q.stand(0)
    q.neck_rot(0, -55, 10)
    fs = C.wt('never', 1, 173)
    q.neck_rot(fs - 6, -55, 10)
    q.neck_rot(fs + 10, -28, 5)
    q.head_rot(fs + 10, 120, 0, 0)
    q.body_loc(fs + 10, dz=-0.25)
    cam = Cam(26, 8)
    cam.at(0, (0, -17, 2.6), (-0.5, 2, 2.6))
    cam.at(N, (0.5, -15, 2.6), (0, 2, 2.6))


def S_intro_size(C):
    N = C.N
    ter = env_day(az=45, el=35, seed=11, clear=[(0, 0, 20), (-14, 0, 9)])
    q = Quetz('q', place_on(ter, 4.5, 0), 180)
    giraffe('g', place_on(ter, -4.0, 3.5), 0)
    human('h', place_on(ter, 0.6, -1.4), -90, hat=False)
    fhd = C.wt('head', 1, 64)
    fw = C.wt('wings', 1, 120)
    fpl = C.wt('airplane', 1, 191) - 8
    q.stand(0)
    q.stand(fhd - 6)
    # head comes down next to the human for scale
    q.neck_rot(fhd + 10, 32, 10)
    q.head_rot(fhd + 10, 62, 0, 0)
    q.body_loc(fhd + 10, dz=-0.2)
    q.neck_rot(fw - 14, 32, 10)
    q.head_rot(fw - 14, 62)
    q.neck_rot(fw + 6, -55)
    q.head_rot(fw + 6, 85)
    q.body_loc(fw + 6, dz=0.0)
    q.wing(fw - 2)
    q.wing(fw + 16, 'BEZIER', spread=0.8, up=0.2)
    q.body_loc(fw + 16, dz=0.35)
    q.wing(N, 'BEZIER', spread=0.75, up=0.25)
    pl, prop = small_plane('plane', place_on(ter, 15, 8), 180)
    vis(pl, fpl)
    for f in range(0, N, 2):
        key(prop, 'rotation_euler', f, (R(f * 50), 0, 0), 'LINEAR')
    cam = Cam(24, 8)
    cam.at(0, (0.5, -17, 2.6), (0.2, 0, 2.6))
    cam.at(fhd - 8, (0.5, -15, 2.4), (0.2, 0, 2.3))
    cam.at(fhd + 14, (1.2, -7.0, 1.6), (0.4, 0, 1.4), 30)
    cam.at(fw - 12, (1.3, -6.6, 1.6), (0.4, 0, 1.4), 30)
    cam.at(fw + 20, (-8.5, -6.5, 3.0), (6, 2.0, 3.6), 24)
    cam.at(N, (-9.5, -6.0, 3.0), (8, 3.0, 3.6), 24)


def S_intro_weight(C):
    N = C.N
    ter = env_day(az=70, el=30, seed=13, clear=[(0, 0, 10)])
    q = Quetz('q', place_on(ter, 0, 0), -20)
    q.stand(0)
    # breathing / gentle sway
    for f in range(0, N, 30):
        q.body_rot(f, 0, 2 if (f // 30) % 2 else -2)
    fh = C.wt('hollow', 1, 132)
    # a gust lifts it off its feet
    p0 = V(*place_on(ter, 0, 0))
    q.place(fh - 4, tuple(p0))
    q.wing(fh - 4)
    q.wing(fh + 4, 'BEZIER', flare=0.7, glide=0.3)
    q.place(fh + 12, tuple(p0 + V(0.3, 1.8, 1.4)))
    q.body_rot(fh + 12, -10, -25)
    q.neck_rot(fh + 12, -35, 25)
    q.place(fh + 24, tuple(p0 + V(0.4, 2.6, 0.0)))
    q.body_rot(fh + 24, 5, 8)
    q.wing(fh + 24, 'BEZIER', flare=0.2)
    q.neck_rot(fh + 30, -55, -5)
    q.wing(fh + 34)
    q.body_rot(fh + 34, 0, 0)
    fp = C.wt('pool', 1, 241)
    # boing boing
    for k, f in enumerate(range(fp - 10, N, 8)):
        q.body_loc(f, dz=0.0 if k % 2 else 0.35)
        q.neck_rot(f, -55 + (6 if k % 2 else -6))
    cam = Cam(30, 5.6)
    cam.at(0, (8.5, -9.5, 3.0), (0.6, 0.6, 3.0))
    cam.at(N, (7.0, -8.0, 3.2), (0.6, 1.6, 3.2))


# ================================================================== FLYING
def S_fly_takeoff(C):
    N = C.N
    ter = env_day(az=40, el=28, seed=15, clear=[(x, 0, 8) for x in range(-4, 40, 6)])
    base = V(*place_on(ter, 0, 0))
    q = Quetz('q', tuple(base), 0)
    q.stand(0)
    q.neck_rot(20, -72, 0)
    q.head_rot(20, 60)
    q.neck_rot(55, -55)
    q.head_rot(55, 85)
    for k, f in enumerate(range(62, 92, 8)):
        q.body_loc(f, dz=-0.15 if k % 2 == 0 else 0.0)
    fv = C.wt('launched', 1, 102) - 6
    q.place(fv, tuple(base), 0)
    fa = q.vault(fv, base, (1, 0, 0.0), climb=8, dist=18, flaps=2)
    q.fly_pose(fa + 2, 'down', 1.0)
    q.flap(fa + 2, N + 10, 24)
    q.place(N, tuple(base + V(26, 0, 13)))
    dust('dust', tuple(base + V(0.4, 0, 0)), fv + 16, 10, 0.55, 2.2, life=24)
    cam = Cam(26, 8)
    cam.at(0, (1.0, -11, 2.4), (0.8, 0, 3.2))
    cam.at(fv, (1.2, -10.5, 2.2), (1.0, 0, 3.0))
    follow(cam, q, fv + 14, N, (-1.0, -12, -1.5), (1.0, 0, 0.3), 6, smooth=0.3)


def S_fly_lunch(C):
    N = C.N
    ter = env_day(az=60, el=30, seed=17, clear=[(x, 0, 8) for x in range(-4, 40, 6)])
    base = V(*place_on(ter, 0, 0))
    q = Quetz('q', tuple(base), 0)
    q.stand(0)
    q.place(0, tuple(base), 0)
    fa = q.vault(6, base, (1, 0, 0), climb=6, dist=12, flaps=2)
    q.fly_pose(fa + 2, 'down', 1.0)
    q.flap(fa + 2, N + 10, 22)
    q.place(N, tuple(base + V(18, 0, 9)))
    dust('dust', tuple(base + V(0.4, 0, 0)), 22, 10, 0.55, 2.2, life=24)
    cam = Cam(22, 8)
    cam.at(0, (9, -6, 0.8), (0, 0, 3.0))
    cam.at(20, (9, -6, 0.8), (0.5, 0, 3.2))
    for f in range(26, N + 1, 6):
        b = hp_at(q, f, q.body)
        cam.at(f, (9 + 0.3 * (f - 20) / 6, -6, 0.8), tuple(b))


def S_fly_fail(C):
    N = C.N
    ter = env_day(az=50, el=30, seed=19, clear=[(0, 0, 12)])
    base = V(*place_on(ter, 0, 0))
    q = Quetz('q', tuple(base), 0)
    f = 4
    q.stand(f)
    q.body_loc(f + 8, dz=-0.45, dx=-0.1)
    q.body_rot(f + 8, 10)
    q.neck_rot(f + 8, -35)
    q.head_rot(f + 8, 75)
    q.wing(f + 8, flare=0.4)
    for s in (1, -1):
        q.leg(f + 8, s, -25, 40, -15)
        q.leg(f + 13, s, 35, 0, 0)
    q.body_loc(f + 13, dz=-0.15, dx=0.1)
    q.wing(f + 16, push=1.0)
    q.body_loc(f + 16, dz=0.35, dx=0.25)
    q.body_rot(f + 16, -22)
    q.place(f + 16, tuple(base))
    # one wing opens, the other does not
    q.wing(f + 24, 'BEZIER', side=1, up=1.0)
    q.wing(f + 24, 'BEZIER', side=-1, push=0.6)
    q.place(f + 24, tuple(base + V(1.0, 0, 1.2)))
    q.body_rot(f + 24, -15, -35)
    q.place(f + 36, tuple(base + V(2.4, 0, 1.6)))
    q.body_rot(f + 36, 10, -70)
    q.neck_rot(f + 36, -10, 0, 20)
    q.wing(f + 36, 'BEZIER', side=1, brake=1.0)
    q.wing(f + 36, 'BEZIER', side=-1, flare=1.0)
    q.place(N, tuple(base + V(3.4, 0, 1.0)))
    q.body_rot(N, 40, -110)
    cam = Cam(26, 8)
    cam.at(0, (2, -13, 2.2), (0.5, 0, 2.8))
    cam.at(N, (3, -11, 2.4), (2.5, 0, 2.8))


def S_fly_fail2(C):
    N = C.N
    ter = env_day(az=50, el=30, seed=19, clear=[(0, 0, 12), (-5, 6, 5)])
    base = V(*place_on(ter, 3.4, 0))
    q = Quetz('q', tuple(base), 0)
    q.stand(0)
    q.trip(-12, 10)
    q.body_rot(0, 42, 14, 6)
    q.wing(0, flop=1.0)
    q.wing(int(N * 0.6), 'BEZIER', flop=0.9, up=0.1)
    q.wing(N, 'BEZIER', flop=1.0)
    dust('dust', tuple(base + V(1.0, 0, 0)), -20, 8, 0.6, 2.5, life=50)
    trikes = []
    for i, (x, y) in enumerate(((-5, 8), (-8, 5), (-3, 4.5))):
        t = Trike(f't{i}', place_on(ter, x, y), -40 - i * 10, tone=i)
        t.stand(0)
        t.head_rot(0, -5, 40)
        t.head_rot(6 + i * 4, -5, 40)
        t.head_rot(16 + i * 4, -12, -20)
        trikes.append(t)
    cam = Cam(30, 5.6)
    cam.at(0, (-12, 12, 6.0), (2.5, -1, 0.6))
    cam.at(N, (-11, 11, 5.8), (2.5, -1, 0.5))


def S_fly_soar(C):
    N = C.N
    ter = env_golden(az=200, el=18, seed=21, trees=70, ferns=20, sun_s=6.5)
    exposure(0.6)
    q = Quetz('q', (0, 0, 60), 0)
    q.fly_pose(0, 'glide', 1.0)
    # wide circle
    for f in range(0, N + 1, 8):
        a = f / N * 1.4
        q.place(f, (math.sin(a) * 40 - 0, -math.cos(a) * 40 + 40, 60 + 2 * math.sin(f / 50)), math.degrees(a), 'LINEAR')
        q.body_rot(f, -6, -18)
    q.soar(0, N, 70, 0.3)
    fj = C.wt('judging', 1, 181)
    q.neck_rot(fj - 16, 6)
    q.neck_rot(fj, 18, -30, -20)
    q.head_rot(fj, 40, 0, -20)
    cam = Cam(30, 8)
    for f in range(0, N + 1, 8):
        a = f / N * 1.4
        p = V(math.sin(a) * 40, -math.cos(a) * 40 + 40, 60)
        side = V(math.sin(a + 0.35), -math.cos(a + 0.35), 0).normalized()
        cam.at(f, tuple(p - side * (15 - 3 * f / N) + V(0, 0, -1.2 - 1.5 * f / N)), tuple(p + V(0, 0, 0.5)), ip='LINEAR')


def S_fly_land(C):
    N = C.N
    ter = env_day(az=40, el=30, seed=23, clear=[(x, 0, 8) for x in range(-30, 16, 6)])
    q = Quetz('q', (0, 0, 0), 0)
    gz = ground_z(ter, 4, 0)
    ft = C.wt('touchdown', 1, 85) + 4
    q.fly_pose(0, 'glide', 1.0)
    q.place(0, (-34, 0, gz + 10), 0, 'LINEAR')
    q.place(ft - 30, (-8, 0, gz + 3.2), 0)
    q.soar(0, ft - 30, 60, 0.3)
    # flare / brake
    q.wing(ft - 20, 'BEZIER', brake=1.0)
    q.wing(ft - 12, 'BEZIER', down=0.8, spread=0.2)
    q.wing(ft - 6, 'BEZIER', brake=1.0)
    q.body_rot(ft - 14, -35)
    for s in (1, -1):
        q.leg(ft - 14, s, -30, -10, 10)
    q.neck_rot(ft - 14, -30)
    q.place(ft, (2, 0, gz - 0.15))
    # ... and the controlled emergency
    q.trip(ft, 12)
    q.place(ft + 24, (5.5, 0, gz - 0.2))
    q.body_rot(ft + 24, 50, 30, 20)
    q.body_rot(ft + 40, 44, 18, 25)
    dust('dust', (3, 0, gz), ft + 4, 10, 0.6, 2.5, life=24)
    dust('dust2', (5.5, 0, gz), ft + 18, 8, 0.5, 2.0, life=24, seed=4)
    cam = Cam(26, 8)
    cam.at(0, (-6, -20, 4.0), (-28, 0, 9))
    cam.at(ft - 20, (-2, -18, 3.0), (-5, 0, 3.5))
    cam.at(ft + 6, (2, -14, 2.2), (3, 0, 1.8))
    cam.shake(ft + 2, 0.18, 12)
    cam.at(N, (3.5, -11, 1.8), (5, 0, 1.2))


# ================================================================== FOOD
def S_food_walk(C):
    N = C.N
    ter = env_day(az=50, el=34, seed=25, clear=[(x, 0, 6) for x in range(-16, 18, 4)], ferns=140)
    q = Quetz('q', place_on(ter, -12, 0), 0)
    fu = C.wt('umbrella', 1, 269) - 24
    walk_path(q, ter, 0, fu, (-12, 0), (6, 0), 0, 32)
    q.stand(fu + 6)
    q.neck_rot(fu + 6, -55, -45)
    q.head_rot(fu + 6, 85, 0, 6)
    q.wing(fu + 6, 'BEZIER', flare=0.6)
    q.wing(N, 'BEZIER', flare=0.8)
    cam = Cam(28, 8)
    cam.at(0, (-10, -15, 2.6), (-10.5, 0, 2.6), ip='LINEAR')
    cam.at(fu, (6.5, -15, 2.6), (6, 0, 2.6), ip='LINEAR')
    cam.at(N, (8.0, -9, 2.4), (6.5, 0, 2.4), 32)


def S_food_hunt(C):
    N = C.N
    ter = env_day(az=70, el=25, seed=27, clear=[(0, 0, 3), (5, -3, 4)], ferns=320, fern_r=(1.5, 30), trees=50)
    rnd = random.Random(5)
    cache = {}
    for i in range(40):
        x, y = rnd.uniform(-8, 10), rnd.uniform(-6, 6)
        if (abs(y) < 1.6 and -4 < x < 8) or math.hypot(x - 5, y + 3) < 4:
            continue
        fern(cache, f'xf{i}', place_on(ter, x, y), rnd.uniform(0.35, 0.7) * (1 if x < 2 else 0.6), rnd.uniform(0, 6.28), i)
    q = Quetz('q', place_on(ter, -8, 0), 0)
    walk_path(q, ter, 0, N, (-8, 0), (-2, 0), 0, 48, bob=0.04, head_bob=2.0, neck=-20, head=95)
    lizard('liz', place_on(ter, 3.2, 0.3, 0.02), 150, 1.4)
    cam = Cam(24, 4.0)
    cam.at(0, (5.0, -3.0, 0.5), (-3, 0, 2.6))
    cam.at(N, (4.8, -2.8, 0.45), (-0.5, 0, 2.8))


def S_food_gulp(C):
    N = C.N
    ter = env_day(az=60, el=30, seed=29, clear=[(0, 0, 8)])
    q = Quetz('q', place_on(ter, 0, 0), 0)
    q.stand(0)
    q.neck_rot(0, -50)
    gz = ground_z(ter, 0, 0)
    fb = C.wt('baby', 1, 81)
    fl = C.wt('lizard', 1, 114)
    g1, g2, g3 = C.wt('gulp', 1, 103), C.wt('gulp', 2, 126), C.wt('gulp', 3, 169)
    baby = Trike('baby', (3.7, 0.0, gz), 160, scale=0.16, baby=True)
    baby.stand(0)
    baby.walk(0, fb + 4, 14, 20, 0.0)
    liz = lizard('liz', (3.7, -0.3, gz + 0.01), 120, 2.4)

    def strike(f0, fs):
        q.neck_rot(f0, -50)
        q.head_rot(f0, 85)
        q.neck_rot(fs - 6, 20)
        q.head_rot(fs - 6, 55)
        q.body_loc(fs - 6, dz=-0.25)
        q.jawk(fs - 9, 0)
        q.jawk(fs - 6, 14)
        q.jawk(fs - 3, 0)
        q.neck_rot(fs + 4, -62)
        q.head_rot(fs + 4, 20)
        q.body_loc(fs + 4, dz=0.0)
    strike(fb - 2, fb + 8)
    vis(baby.root, 0, fb + 6)
    q.gulp(g1, 14, 1.0)
    q.neck_rot(g1 + 12, -50)
    q.head_rot(g1 + 12, 85)
    strike(fl - 4, fl + 6)
    vis(liz, 0, fl + 4)
    q.gulp(g2, 12, 0.75)
    q.neck_rot(g2 + 10, -55, -40)
    q.head_rot(g2 + 10, 90, 0, 10)
    q.neck_rot(g3 - 10, -55, -40)
    q.head_rot(g3 - 8, 30)
    q.neck_rot(g3 - 4, -62, -10)
    q.gulp(g3, 14, 1.3)
    cam = Cam(24, 5.6)
    cam.at(0, (2.4, -10.5, 2.4), (2.0, 0, 2.7))
    cam.at(N, (2.2, -9.8, 2.5), (1.8, 0, 2.9))


def S_food_neck(C):
    N = C.N
    ter = env_day(az=60, el=40, seed=31, clear=[(0, 0, 9)])
    p0 = V(*place_on(ter, 0, 0))
    q = Quetz('q', tuple(p0), 0)
    q.stand(0)
    bug = sphere('bug', tuple(p0 + V(-1.0, -2.0, 2.6)), (0.06, 0.04, 0.04), pbr('bugm', '#202020', rough=0.3), None, 10)
    for f in range(0, N, 6):
        key(bug, 'location', f, tuple(p0 + V(-1.0 + 0.3 * math.sin(f * 0.7), -2.0 + 0.3 * math.cos(f * 0.5), 2.6 + 0.2 * math.sin(f))), 'LINEAR')
    # try to look: neck strains
    fs = C.wt('stiff', 1, 46)
    q.neck_rot(fs - 10, -55, -6)
    for k, f in enumerate(range(fs, fs + 40, 5)):
        q.neck_rot(f, -55, -10 + (3 if k % 2 else -3), 3 if k % 2 else -3)
    q.neck_rot(fs + 44, -55, 0)
    ft = C.wt('turning', 1, 100) - 4
    step = (N - ft) // 5
    h = 0
    p = p0.copy()
    q.place(ft, tuple(p), 0)
    for i in range(5):
        f = ft + i * step
        h += 36
        dirv = V(math.cos(R(h)), math.sin(R(h)), 0)
        p = p + dirv * (0.7 if i % 2 == 0 else -0.5)
        q.place(f + step - 2, (p.x, p.y, ground_z(ter, p.x, p.y)), h)
        q.body_loc(f + step // 2, dz=0.15)
        q.body_loc(f + step - 2, dz=0.0)
    q.walk(ft, N, 12, 0.06, 2.0)
    cam = Cam(24, 8)
    cam.at(0, (p0.x + 2, p0.y - 9, p0.z + 11), tuple(p0 + V(0.8, 0, 1.5)))
    cam.at(N, (p0.x + 1, p0.y - 7, p0.z + 12), tuple(p0 + V(0.2, 0, 1.5)))


# ================================================================== PREDATORS
def S_pred_baby(C):
    N = C.N
    ter = env_day(az=40, el=20, seed=33, clear=[(0, 0, 2.5)], ferns=300, fern_r=(1.5, 30), trees=60, fog='#aab6b8', haze=0.8)
    q = Quetz('qb', place_on(ter, 0, 0), -30, scale=0.28, baby=True)
    q.stand(0)
    for k, f in enumerate(range(6, N, 22)):
        q.neck_rot(f, -55, 25 if k % 2 else -25)
    fe = C.wt('everything', 1, 109)
    rexes = []
    for i, (x, y, h) in enumerate(((-6, 4, -30), (5, 6, -120), (-2, 8, -80))):
        r = TRex(f'r{i}', place_on(ter, x, y), h, scale=0.32)
        r.stand(0)
        r.head_rot(0, -10, 0)
        p = V(x, y, 0)
        tgt = p.lerp(V(0, 0, 0), 0.45)
        r.place(fe - 4 + i * 4, place_on(ter, x, y), h, 'LINEAR')
        r.place(N, place_on(ter, tgt.x, tgt.y), h, 'LINEAR')
        r.walk(fe - 4 + i * 4, N, 18, 26, 0.05)
        r.jawk(fe + 10 + i * 5, 30)
    cam = Cam(26, 4.0)
    cam.at(0, (1.8, -3.6, 0.6), (0, 0.5, 0.75))
    cam.at(C.wt('snack', 1, 80), (1.2, -2.6, 0.6), (0, 0.3, 0.8))
    cam.at(fe, (1.3, -2.8, 0.6), (0, 0.4, 0.8))
    cam.at(N, (2.4, -4.2, 0.9), (0, 2.5, 1.0), 22)


def S_pred_adult(C):
    N = C.N
    ter = env_day(az=-30, el=22, seed=35, clear=[(0, 0, 10)], fog='#b8b8b0')
    q = Quetz('q', place_on(ter, 0, 0), -150)
    q.stand(0)
    r = TRex('r', place_on(ter, -10, -6), 25, scale=0.42)
    fp = C.wt('predators', 1, 30)
    r.place(0, place_on(ter, -10, -6), 25, 'LINEAR')
    r.place(fp + 20, place_on(ter, -4.2, -3.2), 25, 'LINEAR')
    r.walk(0, fp + 20, 22, 26, 0.05)
    r.stand(fp + 26)
    fn = C.wt('nightmare', 1, 112)
    # the Quetz rises up and looms
    q.neck_rot(fp + 10, -55)
    q.neck_rot(fp + 30, 10)
    q.head_rot(fp + 30, 75)
    q.body_loc(fp + 30, dz=0.3)
    q.wing(fp + 14)
    q.wing(fp + 34, 'BEZIER', brake=0.75, spread=0.25)
    q.jawk(fp + 34, 30)
    q.jawk(fp + 50, 30)
    q.jawk(fp + 56, 0)
    r.head_rot(fp + 30, -10, 0)
    r.head_rot(fp + 40, 15, 25)
    r.place(fp + 44, place_on(ter, -4.2, -3.2), 25, 'BEZIER')
    r.place(fp + 56, place_on(ter, -4.2, -3.2), 205, 'BEZIER')
    r.place(N, place_on(ter, -22, -11), 205, 'LINEAR')
    r.walk(fp + 56, N, 14, 34, 0.08)
    cam = Cam(20, 8)
    cam.at(0, (5.5, -9.5, 0.8), (-2.5, -1.5, 3.0))
    cam.at(fn, (4.8, -8.5, 0.6), (-1.0, -0.5, 3.8))
    cam.at(N, (4.6, -8.2, 0.6), (-1.0, -0.5, 4.0))


def S_pred_trex(C):
    N = C.N
    ter = env_golden(az=-20, el=10, seed=37, clear=[(0, 0, 18)], red=True, sun_s=5.5)
    fill(160, 25, 1.4, '#ffd0a0')
    exposure(0.9)
    q = Quetz('q', place_on(ter, -2, 2), 20)
    q.stand(0)
    r = TRex('r', place_on(ter, 14, 6), 190)
    fr = C.wt('tyrannosaurus', 1, 8)
    r.place(0, place_on(ter, 16, 7), 195, 'LINEAR')
    r.place(60, place_on(ter, 8, 5), 195, 'LINEAR')
    r.walk(0, 60, 30, 24, 0.12)
    r.stand(64)
    r.roar(C.wt('picky', 1, 82) - 8, 26, 40)
    q.neck_rot(20, -55, -30)
    q.head_rot(30, 85, 0, 0)
    fn = C.wt('running', 1, 115) - 10
    # quetz flees on all fours: knuckle-walking sprint
    q.place(fn, place_on(ter, -2, 2), 20)
    q.place(fn + 10, place_on(ter, -2.2, 1.8), 200)
    q.place(N, place_on(ter, -16, -3), 200, 'LINEAR')
    q.walk(fn + 10, N, 14, 0.12, 6.0, neck=-35, head=90)
    r.place(fn + 20, place_on(ter, 8, 5), 195, 'LINEAR')
    r.place(N, place_on(ter, -1, 1), 195, 'LINEAR')
    r.walk(fn + 20, N, 22, 28, 0.15)
    cam = Cam(24, 8)
    cam.at(0, (-6, -15, 2.4), (4, 3, 3.5))
    cam.at(fn, (-7, -14, 2.4), (2, 2, 3.2))
    cam.at(N, (-16, -12, 1.6), (-12, -2, 2.6), 30)


def S_pred_vault(C):
    N = C.N
    ter = env_golden(az=-20, el=10, seed=39, clear=[(x, 0, 9) for x in range(-14, 40, 6)], red=True, sun_s=5.5)
    fill(160, 25, 1.4, '#ffd0a0')
    exposure(0.9)
    base = V(*place_on(ter, 0, 0))
    q = Quetz('q', tuple(base), 0)
    q.stand(0)
    q.place(0, tuple(base + V(-3, 0, 0)), 0, 'LINEAR')
    q.walk(0, 28, 14, 0.12, 6.0, neck=-35, head=90)
    q.place(28, tuple(base), 0, 'LINEAR')
    fv = 34
    q.stand(fv)
    q.place(fv, tuple(base), 0)
    fa = q.vault(fv, base, (1, 0, 0), climb=9, dist=16, flaps=3)
    q.fly_pose(fa + 2, 'down')
    q.flap(fa + 2, N + 10, 20)
    q.place(N, tuple(base + V(24, 0, 14)))
    r = TRex('r', place_on(ter, -14, 0), 0)
    r.place(0, place_on(ter, -16, 0), 0, 'LINEAR')
    fl = fv + 40
    r.place(fl, place_on(ter, -2.5, 0), 0, 'LINEAR')
    r.walk(0, fl, 20, 30, 0.15)
    r.head_rot(fl - 8, 0)
    r.head_rot(fl, -28)
    r.jawk(fl - 6, 45)
    r.jawk(fl + 2, 0)
    r.body_rot(fl, -10)
    r.place(fl + 12, place_on(ter, 0.5, 0), 0, 'BEZIER')
    r.stand(fl + 14)
    r.head_rot(fl + 20, -10, 0)
    r.roar(fl + 40, 30, 40)
    dust('dust', tuple(base + V(0.4, 0, 0)), fv + 16, 10, 0.55, 2.2, life=24)
    cam = Cam(22, 8)
    cam.at(0, (-4, -17, 2.4), (-3, 0, 3.5))
    cam.at(fv + 20, (0, -16, 2.6), (1, 0, 4.0))
    for f in range(fv + 26, N + 1, 6):
        b = hp_at(q, f, q.body)
        cam.at(f, (b.x * 0.6, -16 - b.x * 0.15, 2.6 + (b.z - base.z) * 0.3), (b.x * 0.8 - 1.5, 0, (b.z + base.z + 3) * 0.5))


def S_pred_storm(C):
    N = C.N
    flashes = [12, C.wt('glider', 1, 66) + 4, C.wt('kidnapping', 1, 140) + 2]
    ter = env_storm(seed=41, flashes=flashes, N=N)
    q = Quetz('q', (0, 0, 30), 0)
    q.fly_pose(0)
    rnd = random.Random(3)
    fk = C.wt('kidnapping', 1, 140)
    p = V(0, 0, 30)
    for f in range(0, fk, 8):
        p = p + V(1.2, rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8))
        q.place(f, tuple(p), rnd.uniform(-15, 15), 'BEZIER')
        q.body_rot(f, rnd.uniform(-25, 15), rnd.uniform(-45, 45), 0)
        q.neck_rot(f, rnd.uniform(-10, 20), rnd.uniform(-15, 15))
    q.flap(0, fk, 12, 1.0)
    # yoink
    q.place(fk, tuple(p), 0)
    q.place(N, tuple(p + V(-10, 90, 25)), 120, 'BEZIER')
    q.body_rot(fk + 10, 20, 120)
    q.body_rot(N, -30, 400, 90)
    q.wing(fk + 4, 'BEZIER', flop=1.0)
    q.wing(fk + 12, 'BEZIER', brake=1.0)
    q.wing(N, 'BEZIER', up=1.0)
    cam = Cam(26, None)
    pc = V(0, 0, 30)
    rnd = random.Random(3)
    for f in range(0, fk, 8):
        pc = pc + V(1.2, rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8))
        rnd.uniform(-15, 15), rnd.uniform(-25, 15), rnd.uniform(-45, 45), rnd.uniform(-10, 20), rnd.uniform(-15, 15)
        cam.at(f, tuple(pc + V(-4, -10.5, -1.0)), tuple(pc + V(0, 0, 1.0)), ip='BEZIER')
    cam.at(fk, tuple(pc + V(-4, -10.5, -1.0)), tuple(pc + V(0, 0, 1.0)))
    cam.at(N, tuple(pc + V(-4, -10.5, -1.0)), tuple(pc + V(-10, 90, 25)))
    cam.handheld(0, N, 0.15, 10)


# ================================================================== ENDING
def S_end_asteroid(C):
    N = C.N
    ter = env_golden(az=20, el=5, seed=43, clear=[(0, 0, 10)], red=True, sun_s=4.0)
    fill(200, 25, 1.2, '#ffc0a0')
    q = Quetz('q', place_on(ter, 0, 0), 60)
    q.stand(0)
    fa = C.wt('asteroid', 1, 200)
    fh = C.wt('hit', 1, 213)
    q.neck_rot(fa - 40, -55)
    q.neck_rot(fa - 10, -78, -10)
    q.head_rot(fa - 10, 40)
    ast = sphere('ast', (0, 0, 0), (2.5, 2.5, 2.5), emission('astm', '#ffe0a0', 60), None, 16)
    trail = cone('trail', 2.4, 0.1, 60, (0, 0, 0), emission('trailm', '#ff8a3a', 12), ast, 16)
    trail.rotation_euler = (0, R(90 + 15), 0)
    f0 = fa - 60
    key(ast, 'location', f0, (-260, 330, 230), 'LINEAR')
    key(ast, 'location', fh, (60, 420, 20), 'LINEAR')
    vis(ast, f0)
    w = bpy.context.scene.world
    bg = w.node_tree.nodes['Background'].inputs['Strength']
    keyv(bg, fh - 1, 1.0)
    keyv(bg, fh + 2, 9.0)
    keyv(bg, N, 4.0)
    cam = Cam(24, 8)
    cam.at(0, (-5, -9, 1.6), (3, 6, 5.0))
    cam.at(N, (-4.5, -8.0, 1.5), (3, 6, 6.5))
    cam.shake(fh + 2, 0.12, 20)


def S_end_birds(C):
    N = C.N
    ter = env_day(az=50, el=35, seed=45, clear=[(0, 0, 4)])
    gz = ground_z(ter, 0, 0)
    rk = rock('perch', (0, 0, gz - 0.25), 0.5, 3)
    rk.scale = (1.0, 1.0, 0.8)
    bpy.context.view_layer.update()
    top = bbox([rk])[1].z
    root, body, neck, head = pigeon('pg', (0, 0, top - 0.02), -100, 1.0)
    pigeon_bob(neck, 0, N, 12, 0.035)
    fb = C.wt('birds', 1, 97)
    key(root, 'rotation_euler', fb - 6, (0, 0, R(-100)))
    key(root, 'rotation_euler', fb, (0, 0, R(-70)))
    key(head, 'rotation_euler', fb, (R(20), 0, 0))
    key(head, 'rotation_euler', fb + 30, (R(-15), 0, 0))
    cam = Cam(50, 2.8)
    cam.at(0, (0.5, -2.4, top + 0.35), (0, 0, top + 0.18))
    cam.at(fb, (0.3, -1.6, top + 0.3), (0, 0, top + 0.2))
    cam.at(N, (0.25, -1.2, top + 0.28), (0, 0, top + 0.22))


def S_end_final(C):
    N = C.N
    museum_room(w=30, d=40, h=14)
    D.objects['plinth'].scale = (2.5, 1.2, 1)
    q = Quetz('qs', (0, 0, 0.5), -90, fossil=True)
    q.stand(0)
    q.wing(0, brake=0.7, spread=0.3)
    q.neck_rot(0, -62)
    q.head_rot(0, 80)
    spot('spotA', (6, -10, 13), (0, 0, 4), '#ffe8c8', 9000, 40, 0.6)
    spot('spotB', (-6, -8, 12), (0, 0, 5), '#c8d8ff', 4000, 45, 0.6)
    point('fillp', (0, -12, 3), '#ffd8b0', 1500, 2)
    bpy.context.view_layer.update()
    mn, mx = bbox([D.objects['qs_crest']])
    root, body, neck, head = pigeon('pg', ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z - 0.03), -90, 1.3)
    pigeon_bob(neck, 0, N, 12, 0.035)
    bpy.context.view_layer.update()
    fp = C.wt('pigeon', 1, 171)
    fs = C.wt('still', 1, 144)
    hp = wpos(q.head)
    cam = Cam(24, 4.0)
    cam.at(0, (3, -14, 1.6), (0, 0, 3.0))
    cam.at(fs - 6, (2, -12, 2.0), (0, 0, 3.6))
    cam.at(fp - 4, (hp.x + 0.6, hp.y - 2.4, hp.z + 0.2), (hp.x, hp.y, hp.z + 0.4), 50)
    cam.at(N, (hp.x + 0.45, hp.y - 1.9, hp.z + 0.25), (hp.x, hp.y, hp.z + 0.45), 55)


def S_end_outro(C):
    N = C.N
    ter = env_golden(az=90, el=4, seed=47, red=True, sun_s=6.0, trees=60, ferns=30)
    q = Quetz('q', (0, 0, 20), 0)
    q.fly_pose(0, 'glide')
    q.place(0, (-6, 0, 18), 0, 'LINEAR')
    q.place(N, (110, 6, 34), 0, 'LINEAR')
    q.flap(0, 40, 24)
    q.soar(40, N, 70, 0.3)
    q.body_rot(N, -8, 10)
    cam = Cam(35, None)
    cam.at(0, (-18, -6, 15), (0, 0, 19))
    cam.at(N, (-16, -5, 15.5), (60, 3, 26))
