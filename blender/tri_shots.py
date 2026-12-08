"""Shot functions S_<id>(C) for the Triceratops documentary."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcast import *


# ------------------------------------------------------------------ environments
def env_day(az=50, el=32, seed=1, clear=None, trees=45, ferns=110, fern_r=(3, 45), radius=(28, 150), sun_s=5.5,
            fog='#c3ccd2', haze=0.65, warm=False, cycads=10, palms=6):
    world(sun_dir=sun_vec(az, el), sun_col='#fff0d4')
    sun(az, el, sun_s, '#ffe7c4' if warm else '#fff0d8', 2.0)
    ter = terrain(seed=seed, mat=ground_mat('ground'))
    forest(ter, n_trees=trees, n_ferns=ferns, n_cycads=cycads, n_palms=palms, n_rocks=8, keep_clear=clear or [], fern_r=fern_r,
           radius=radius, seed=seed + 2)
    mountains()
    grade(fog, 30, 260, haze, lift=(1.0, 1.0, 1.02), gain=(1.03, 1.0, 0.96))
    return ter


def env_golden(az=60, el=9, seed=4, clear=None, trees=40, ferns=90, fern_r=(3, 40), sun_s=6.0, red=False):
    top, hor = ('#3b4f7a', '#ffb070') if not red else ('#3a2f52', '#ff7a3a')
    world(top, hor, 1.0, sun_vec(az, el), '#ffd7a0', 0.06, 10, ground='#3a2c20')
    sun(az, el, sun_s, '#ffb36b' if not red else '#ff8a4a', 1.5)
    fill(az + 180, 25, 1.6 if not red else 1.3, '#9fb0e0')
    exposure(0.5 if not red else 0.7)
    ter = terrain(seed=seed, mat=ground_mat('ground'))
    forest(ter, n_trees=trees, n_ferns=ferns, n_cycads=8, n_palms=6, n_rocks=6, keep_clear=clear or [], fern_r=fern_r, seed=seed + 2)
    mountains(color='#6a5a6a')
    grade('#e0a878' if not red else '#d0705a', 25, 240, 0.7, lift=(1.02, 0.99, 1.0), gain=(1.08, 0.98, 0.88), sat=1.1)
    return ter


def env_storm(seed=7, clear=None, flashes=(), N=200):
    w = world('#1a2438', '#3e4a62', 0.6, None, ground='#0b0d10')
    s = sun(-140, 25, 1.2, '#9fb4ff', 3.0)
    fill(40, 20, 0.6, '#7f94c8')
    exposure(1.1)
    bg = w.node_tree.nodes['Background'].inputs['Strength']
    keyv(bg, 0, 0.6)
    for f in flashes:
        keyv(bg, f - 1, 0.6)
        keyv(bg, f, 3.0)
        keyv(bg, f + 2, 0.9)
        keyv(bg, f + 4, 2.2)
        keyv(bg, f + 9, 0.6)
        key(s.data, 'energy', f - 1, 1.2)
        key(s.data, 'energy', f, 10.0)
        key(s.data, 'energy', f + 2, 2.5)
        key(s.data, 'energy', f + 4, 7.0)
        key(s.data, 'energy', f + 9, 1.2)
    ter = terrain(seed=seed, mat=ground_mat('groundwet', '#3b3226', '#2f3a22', '#4a3e2c', wet=True))
    forest(ter, n_trees=55, n_ferns=90, n_cycads=6, n_palms=8, n_rocks=6, keep_clear=clear or [], seed=seed + 2)
    for o in bpy.data.objects:
        if o.name.startswith(('tree', 'palm')) and o.parent is None:
            wobble(o, 'rotation_euler', 0, 0.025, 25, hash(o.name) % 50)
            wobble(o, 'rotation_euler', 1, 0.025, 30, hash(o.name) % 37)
    grade('#1a2233', 15, 120, 0.8, glare=True, lift=(0.98, 1.0, 1.06), gain=(0.95, 1.0, 1.1), sat=0.85)
    return ter


def place_on(ter, x, y, dz=0.0):
    return (x, y, ground_z(ter, x, y) + dz)


def walk_path(anim, ter, f0, f1, p0, p1, heading, period, **kw):
    anim.place(f0, place_on(ter, *p0), heading, 'LINEAR')
    anim.place(f1, place_on(ter, *p1), heading, 'LINEAR')
    anim.walk(f0, f1, period, **kw)


# ================================================================== HOOK
def S_hook_storm(C):
    N = C.N
    fl = [int(N * 0.18), int(N * 0.62)]
    ter = env_storm(clear=[(0, 0, 10)], flashes=fl, N=N)
    rex = TRex('rex', heading=-160)
    walk_path(rex, ter, 0, N, (14, 6), (6, 3.5), -160, 34, amp=20)
    cam = Cam(28, 2.8)
    cam.at(0, (-6, -4, 0.6), (8, 4, 3.8))
    cam.at(N, (-4.5, -3.2, 0.7), (6, 3.5, 4.2))
    cam.handheld(0, N, 0.04, 30)


def S_hook_trex(C):
    N = C.N
    ter = env_storm(seed=8, clear=[(0, 0, 10)], flashes=[3, int(N * 0.55)], N=N)
    rex = TRex('rex', place_on(ter, 0, 0), -150)
    rex.stand(0)
    h = int(N * 0.25)
    rex.roar(h, int(N * 0.55))
    hd = wpos(rex.head) + Vector((0, 0, -0.1))
    fwd = Vector((math.cos(R(-150)), math.sin(R(-150)), 0))
    side = Vector((-fwd.y, fwd.x, 0))
    cam = Cam(30, 2.4)
    cam.at(0, tuple(hd + fwd * 5.5 + side * 3.0 + Vector((0, 0, -0.9))), tuple(hd + fwd * 1.0))
    cam.at(N, tuple(hd + fwd * 4.6 + side * 2.4 + Vector((0, 0, -0.8))), tuple(hd + fwd * 1.0))
    cam.shake(h + 6, 0.06, 18)
    cam.handheld(0, N, 0.03, 25)


def S_hook_charge(C):
    N = C.N
    ter = env_storm(seed=9, clear=[(0, 0, 10)], flashes=[int(N * 0.45)], N=N)
    t = Trike('trike', place_on(ter, 2, 0), 180)
    t.stand(0)
    t.head_rot(0, -10, 0)
    t.head_rot(int(N * 0.5), 14, 0)   # lowers head, horns forward
    t.body_rot(int(N * 0.5), pitch=2)
    cam = Cam(24, 2.8)
    cam.at(0, (-5.5, 1.2, 0.35), (1.0, 0, 2.2))
    cam.at(N, (-4.4, 0.9, 0.4), (1.0, 0, 2.0))
    cam.shake(int(N * 0.45), 0.05, 10)


def S_hook_title(C):
    N = C.N
    ter = env_golden(az=-150, el=7, seed=11, clear=[(0, 0, 12)])
    t = Trike('trike', place_on(ter, 0, 0), 180)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, -6, 0)
    t.head_rot(N, -2, 4)
    cam = Cam(24, 3.5)
    cam.at(0, (-9.5, 0.4, 0.5), (0, 0, 2.6))
    cam.at(N, (-7.6, 0.3, 0.6), (0, 0, 2.6))


# ================================================================== LOOKS
def S_look_reveal(C):
    N = C.N
    ter = env_day(az=40, el=30, seed=12, clear=[(0, 0, 8)])
    t = Trike('trike', place_on(ter, 0, 0), 0)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, -6, 0)
    t.head_rot(int(N * 0.6), -10, -12)
    t.chew(int(N * 0.65), N, 14, 6)
    cam = Cam(35, 3.2)
    cam.at(0, (-6.5, -5.0, 2.3), (-4.0, 0, 1.6))
    cam.at(int(N * 0.55), (0.0, -6.0, 2.4), (0.5, 0, 2.4))
    cam.at(N, (5.5, -4.6, 2.2), (3.6, 0, 2.4))


def S_look_horns(C):
    N = C.N
    ter = env_day(az=70, el=28, seed=13, clear=[(0, 0, 8)])
    t = Trike('trike', place_on(ter, 0, 0), -30)
    t.stand(0)
    t.head_rot(0, -8, -6)
    t.head_rot(int(N * 0.7), -14, 8)
    t.head_rot(N, -10, 6)
    cam = Cam(50, 2.8)
    hz = ground_z(ter, 0, 0)
    head = wpos('trike_skull') + Vector((0, 0, 0.2))
    cam.at(0, tuple(head + Vector((3.2, -3.8, 0.0))), tuple(head))
    cam.at(N, tuple(head + Vector((4.6, 0.6, -0.3))), tuple(head + Vector((0, 0, 0.2))))


# ================================================================== SIZE
def S_size_walk(C):
    N = C.N
    ter = env_day(az=35, el=35, seed=14, clear=[(0, 0, 14)])
    t = Trike('trike', heading=0)
    walk_path(t, ter, 0, N, (-5, 0), (-5 + N / 28 * 1.35, 0), 0, 28)
    t.head_rot(0, -6, 0)
    cam = Cam(30, 5.6)
    cam.at(0, (-2.5, -15, 1.8), (-4.0, 0, 1.9))
    cam.at(N, (-5 + N / 28 * 1.35 + 2.0, -15, 1.8), (-5 + N / 28 * 1.35 + 0.5, 0, 1.9))


def S_size_skull(C):
    N = C.N
    ter = env_day(az=-20, el=25, seed=15, clear=[(0, 0, 8)])
    t = Trike('trike', place_on(ter, 0, 0), 180)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, -8, 0)
    t.head_rot(N, -4, -5)
    hz = ground_z(ter, 0, 0)
    cam = Cam(35, 2.8)
    cam.at(0, (-9.0, -1.2, hz + 1.4), (-3.4, 0, hz + 2.2))
    cam.at(N, (-6.6, -0.6, hz + 1.6), (-3.4, 0, hz + 2.3))


# ================================================================== FOOD
def S_food_graze(C):
    N = C.N
    ter = env_day(az=60, el=40, seed=16, clear=[(0, 0, 6)], ferns=150, fern_r=(2, 30))
    t = Trike('trike', place_on(ter, 0, 0), 20)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, 18, 0)
    t.head_rot(int(N * 0.5), 22, -8)
    t.head_rot(N, 16, 6)
    t.chew(5, N, 12, 10)
    cache = {}
    for i in range(6):
        a = i * 1.1
        x, y = 3.9 + math.cos(a) * 0.8, 1.4 + math.sin(a) * 0.9
        fern(cache, f'ff{i}', place_on(ter, x, y, -0.05), 1.3, a, i)
    cam = Cam(40, 4.0)
    cam.at(0, (8.5, -6.5, 1.6), (2.6, 0.6, 1.2))
    cam.at(N, (8.0, -5.2, 1.5), (2.9, 0.8, 1.1))


def S_food_teeth(C):
    N = C.N
    ter = env_day(az=30, el=35, seed=17, clear=[(0, 0, 6)], ferns=120, fern_r=(2, 30))
    t = Trike('trike', place_on(ter, 0, 0), 90)
    t.stand(0)
    t.head_rot(0, 2, 0)
    t.head_rot(N, 6, 4)
    t.chew(0, N, 9, 16)
    hz = ground_z(ter, 0, 0)
    cache = {}
    for i in range(5):
        fern(cache, f'ff{i}', (-1.0 - (i % 3) * 0.5, 4.4 + i * 0.35, hz - 0.05), 1.0, i * 1.3, i)
    bpy.context.scene.frame_set(1)
    mn, mx = bbox([D.objects['trike_beakU'], D.objects['trike_beakL']])
    beak = (mn + mx) / 2
    beak = (mn + mx) / 2 + Vector((0, 0.1, 0.1))
    print('BEAK', mn, mx, hz)
    cam = Cam(45, 3.4)
    cam.at(0, tuple(beak + Vector((2.4, 2.6, 0.5))), tuple(beak + Vector((0, -0.2, 0.1))))
    cam.at(N, tuple(beak + Vector((1.8, 2.8, 0.4))), tuple(beak + Vector((0, -0.2, 0.1))))


def S_food_forest(C):
    N = C.N
    ter = env_day(az=-30, el=24, seed=18, clear=[(0, 0, 7), (10, 0, 6)], trees=80, radius=(14, 120), ferns=170, fern_r=(3, 35), haze=0.85,
                  fog='#bcc7c4')
    t = Trike('trike', heading=10)
    dist = N / 28 * 1.3
    walk_path(t, ter, 0, N, (-dist / 2, -1), (dist / 2, 0.6), 10, 28)
    t.head_rot(0, 12, 0)
    for f in range(0, N, 40):
        t.head_rot(f + 20, 18, 12 if (f // 40) % 2 else -12)
    cam = Cam(32, 4.5)
    cam.at(0, (-dist / 2 + 6, -9, 1.2), (-dist / 2 + 1.5, -0.5, 1.6))
    cam.at(N, (dist / 2 + 5, -8, 1.3), (dist / 2 + 1.5, 0.6, 1.6))


# ================================================================== HORNS & FRILL
def S_frill_meet(C):
    N = C.N
    ter = env_day(az=80, el=26, seed=19, clear=[(0, 0, 12)])
    a = Trike('trikeA', place_on(ter, -4.8, 0), 0, tone=0)
    b = Trike('trikeB', place_on(ter, 4.8, 0.3), 180, tone=1)
    for t in (a, b):
        t.stand(0)
        t.breathe(0, N)
        t.head_rot(0, -6, 0)
        t.head_rot(int(N * 0.6), 6, 0)
    cam = Cam(28, 5.6)
    cam.at(0, (0, -14, 1.4), (0, 0, 2.0))
    cam.at(N, (0, -12, 1.2), (0, 0, 2.0))


def S_frill_lock(C):
    N = C.N
    ter = env_day(az=80, el=26, seed=19, clear=[(0, 0, 12)])
    a = Trike('trikeA', place_on(ter, -3.25, 0), 0, tone=0)
    b = Trike('trikeB', place_on(ter, 3.25, 0.0), 180, tone=1)
    za = ground_z(ter, -3.25, 0)
    zb = ground_z(ter, 3.25, 0)
    for t in (a, b):
        t.stand(0)
        t.head_rot(0, 14, 0)
    # shove back and forth
    for k, f in enumerate(range(0, N + 24, 24)):
        d = 0.6 * math.sin(k * 1.3)
        a.place(f, (-3.25 + d, 0, za))
        b.place(f, (3.25 + d, 0, zb))
        a.head_rot(f, 14 + 4 * math.sin(k * 2.1), 5 * math.sin(k * 1.7), 4 * math.sin(k * 1.1))
        b.head_rot(f, 14 + 4 * math.cos(k * 2.1), -5 * math.sin(k * 1.7), -4 * math.sin(k * 1.1))
        a.body_rot(f, 0, 2 * math.sin(k * 1.9))
        b.body_rot(f, 0, -2 * math.sin(k * 1.9))
    for k, f in enumerate(range(10, N, 30)):
        dust(f'du{k}', (random.Random(k).uniform(-3, 3), random.Random(k + 9).uniform(-1.5, 1.5), za), f, 6, 0.7, 2.0, seed=k)
    cam = Cam(30, 3.5)
    cam.at(0, (1.5, -7.5, 1.1), (0, 0, 1.9))
    cam.at(N, (-1.5, -6.8, 1.0), (0, 0, 1.9))
    cam.handheld(0, N, 0.05, 20)
    for f in range(12, N, 48):
        cam.shake(f, 0.04, 6)


def S_frill_show(C):
    N = C.N
    ter = env_golden(az=45, el=14, seed=21, clear=[(0, 0, 10)])
    t = Trike('trike', place_on(ter, 0, 0), -60, display=True)
    t.display(0, 0.0)
    t.display(int(N * 0.35), 0.0)
    t.display(int(N * 0.6), 0.9)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, -4, 0)
    t.head_rot(int(N * 0.45), -12, 0)
    t.head_rot(int(N * 0.65), -2, 0, 4)
    t.head_rot(int(N * 0.8), -10, 0, -4)
    t.head_rot(N, -6, 0)
    hz = ground_z(ter, 0, 0)
    h = wpos('trike_frill') + Vector((0, 0, 0.3))
    cam = Cam(45, 3.2)
    cam.at(0, tuple(h + Vector((5.5, -4.5, -0.6))), tuple(h))
    cam.at(N, tuple(h + Vector((4.5, -3.0, -0.4))), tuple(h + Vector((0, 0, 0.3))))


# ================================================================== DEFENSE vs T. REX
def env_dusk(seed=23, clear=None):
    return env_golden(az=-20, el=8, seed=seed, clear=clear, red=True, sun_s=5.5)


def S_trex_appear(C):
    N = C.N
    ter = env_dusk(clear=[(0, 0, 8), (16, 10, 8)])
    t = Trike('trike', place_on(ter, 0, 0), 30)
    t.stand(0)
    t.head_rot(0, 16, 0)
    t.chew(0, int(N * 0.4), 12, 8)
    t.head_rot(int(N * 0.55), -10, 25)
    rex = TRex('rex', heading=-140)
    walk_path(rex, ter, 0, N, (22, 15), (17, 11), -140, 34, amp=18)
    cam = Cam(30, 4.0)
    cam.at(0, (-6.0, -5.5, 1.3), (6, 4, 3.0))
    cam.at(N, (-5.5, -5.0, 1.3), (10, 7, 3.6))


def S_trex_standoff(C):
    N = C.N
    ter = env_dusk(seed=24, clear=[(0, 0, 8), (12, 0, 8)])
    t = Trike('trike', place_on(ter, 0, 0), 0)
    t.stand(0)
    t.place(0, None, -40)
    t.place(int(N * 0.35), None, 0)
    t.head_rot(0, -6, 0)
    t.head_rot(int(N * 0.6), 14, 0)
    t.head_rot(int(N * 0.7), 16, 3)
    rex = TRex('rex', place_on(ter, 13, 0.5), 180)
    rex.stand(0)
    rex.head_rot(0, 8, 0)
    rex.roar(int(N * 0.75), 30, 30)
    cam = Cam(32, 3.5)
    cam.at(0, (-5.5, -2.8, 2.6), (10, 0.5, 3.4))
    cam.at(N, (-4.6, -2.2, 2.4), (10, 0.5, 3.6))


def S_trex_charge(C):
    N = C.N
    ter = env_dusk(seed=25, clear=[(0, 0, 14)])
    t = Trike('trike', heading=0)
    run = 14
    walk_path(t, ter, 0, int(N * 0.7), (-8, 0), (-8 + run, 0), 0, 14, amp=30, bob=0.12, lift=40)
    t.head_rot(0, 16, 0)
    t.stand(int(N * 0.7) + 6)
    t.place(N, place_on(ter, -8 + run + 0.6, 0))
    rex = TRex('rex', place_on(ter, 10.5, 0), 180)
    rex.stand(0)
    hit = int(N * 0.66)
    rex.roar(int(N * 0.2), 24, 32)
    rex.place(hit, place_on(ter, 10.5, 0), 180)
    rex.place(hit + 10, place_on(ter, 13.0, 1.5), 205)
    rex.body_rot(hit, 0, 0)
    rex.body_rot(hit + 6, -10, 8)
    rex.body_rot(N, -4, 2)
    rex.jawk(hit + 2, 40)
    dust('dhit', place_on(ter, 6.5, 0), hit, 12, 1.0, 3.5, seed=3)
    for k, f in enumerate(range(0, int(N * 0.7), 7)):
        dust(f'dr{k}', place_on(ter, -8 + run * f / (N * 0.7), 0), f, 3, 0.5, 1.4, seed=k + 20, life=24)
    cam = Cam(22, 4.0)
    cam.at(0, (-12, -5.5, 0.6), (-6, 0, 1.8))
    cam.at(hit, (1.0, -6.5, 0.8), (6, 0, 2.6))
    cam.at(N, (2.5, -7.5, 1.0), (8, 0, 2.8))
    cam.handheld(0, N, 0.06, 12)
    cam.shake(hit, 0.18, 14)


def museum_room(w=24, d=40, h=9, wall='#3a3530', floor='#2a2622', dark=True):
    world('#050505', '#0a0a0a', 0.05, None, ground='#050505')
    fm = pbr('floor', floor, rough=0.35, spec=0.6)
    wm = pbr('wall', wall, rough=0.9)
    box('floor', (w, d, 0.2), (0, 0, -0.1), fm)
    box('wallL', (0.3, d, h), (-w / 2, 0, h / 2), wm)
    box('wallR', (0.3, d, h), (w / 2, 0, h / 2), wm)
    box('wallB', (w, 0.3, h), (0, d / 2, h / 2), wm)
    box('ceil', (w, d, 0.3), (0, 0, h), wm)
    box('plinth', (4.2, 9.0, 0.5), (0, 0, 0.25), pbr('plinth', '#1c1a18', rough=0.6))
    grade('#000000', 100, 200, 0.0, glare=True, vignette=0.0, lift=(1.0, 1.0, 1.02), gain=(1.05, 1.0, 0.95))


def S_trex_fossil(C):
    N = C.N
    museum_room()
    sk = fossil_skull('fskull', (0, 0, 0.5), -20, 1.0, broken_horn=True)
    mn, mx = bbox(sk.neck.children_recursive)
    c = (mn + mx) / 2
    sk.root.location.x -= c.x
    sk.root.location.y -= c.y
    spot('key', (3, -4, 6), (0, 0, 1.5), '#ffe2b8', 14000, 40, 0.6)
    exposure(0.5)
    spot('rim', (-4, 4, 5), (0, 0, 1.5), '#9ab8ff', 5000, 40, 0.5)
    point('fill', (3, -6, 2), '#ffd8a0', 150, 1.0)
    cz = (mn.z + mx.z) / 2
    cam = Cam(35, 3.0)
    cam.at(0, (5.6, -5.4, cz + 0.9), (0.0, 0, cz))
    cam.at(int(N * 0.6), (1.4, -7.2, cz + 1.1), (0.0, 0, cz))
    cam.at(N, (-3.0, -6.6, cz + 1.4), (0.0, 0, cz + 0.1))


# ================================================================== FACTS
def S_fact_baby(C):
    N = C.N
    ter = env_golden(az=40, el=14, seed=26, clear=[(0, 0, 12)])
    dist = N / 28 * 1.3
    a = Trike('mom', heading=0)
    walk_path(a, ter, 0, N, (-dist / 2, 1.5), (dist / 2, 1.5), 0, 28)
    a.head_rot(0, -4, -10)
    for i, (off, ph) in enumerate(((-2.5, 0), (-4.2, 6))):
        b = Trike(f'baby{i}', heading=0, scale=0.32, baby=True, tone=i + 1)
        b.place(0, place_on(ter, -dist / 2 + off, -1.6 - i * 1.2), 0, 'LINEAR')
        b.place(N, place_on(ter, dist / 2 + off, -1.6 - i * 1.2), 0, 'LINEAR')
        b.walk(ph, N, 12, amp=26)
        b.head_rot(0, -10, 5)
    cam = Cam(40, 4.0)
    cam.at(0, (-dist / 2 + 1, -9.5, 0.8), (-dist / 2 - 1.5, -1.2, 0.8))
    cam.at(N, (dist / 2 - 1, -8.5, 0.8), (dist / 2 - 2.5, -1.2, 0.8))


def S_fact_last(C):
    N = C.N
    ter = env_golden(az=20, el=4, seed=27, clear=[(0, 0, 10)], red=True, sun_s=4.0)
    t = Trike('trike', place_on(ter, 0, 0), 120)
    t.stand(0)
    t.head_rot(0, -4, 0)
    t.head_rot(int(N * 0.55), -16, -20)
    # asteroid streak
    ast = sphere('ast', (0, 0, 0), (2.5, 2.5, 2.5), emission('astm', '#ffe0a0', 60), None, 16)
    trail = cone('trail', 2.4, 0.1, 60, (0, 0, 0), emission('trailm', '#ff8a3a', 12), ast, 16, rot=(0, R(-90), 0))
    trail.rotation_euler = (0, R(90 + 15), 0)
    f0, f1 = int(N * 0.35), int(N * 0.92)
    key(ast, 'location', f0, (-260, 330, 210), 'LINEAR')
    key(ast, 'location', f1, (60, 420, 20), 'LINEAR')
    vis(ast, f0)
    w = bpy.context.scene.world
    bg = w.node_tree.nodes['Background'].inputs['Strength']
    keyv(bg, f1 - 1, 0.75)
    keyv(bg, f1 + 2, 8.0)
    keyv(bg, N, 3.0)
    cam = Cam(24, 5.6)
    cam.at(0, (-6, -10, 0.8), (2, 6, 4.5))
    cam.at(N, (-5.5, -9.0, 0.9), (2, 6, 5.5))


# ================================================================== DISCOVERY
def env_badlands(seed=31, clear=None):
    az, el = 50, 38
    world('#6f9fd6', '#e8dcc6', 0.9, sun_vec(az, el), '#fff4dc')
    sun(az, el, 6.0, '#fff2dc', 1.5)
    gm = ground_mat('badland', '#a8865c', '#7d8a4c', '#c4a578')
    ter = terrain(seed=seed, mat=gm, amp=9)
    rnd = random.Random(seed)
    for i in range(14):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(60, 200)
        o = box(f'mesa{i}', (rnd.uniform(20, 60), rnd.uniform(20, 60), rnd.uniform(8, 30)), (math.cos(a) * d, math.sin(a) * d, 2),
                skin_mat('mesa', '#9a6f4a', '#b98d62', '#c9a57a', z0=0, z1=30, scale=6, mottle='#7a5238', rough=0.9, bump=1.5))
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    for i in range(10):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(6, 30)
        rock(f'rk{i}', (math.cos(a) * d, math.sin(a) * d, ground_z(ter, math.cos(a) * d, math.sin(a) * d)), rnd.uniform(0.3, 1.2), i)
    grade('#e2d4bc', 40, 300, 0.6, lift=(1.0, 0.99, 0.97), gain=(1.06, 1.0, 0.9), sat=0.95)
    return ter


def S_disc_dig(C):
    N = C.N
    ter = env_badlands(clear=[(0, 0, 6)])
    hz = ground_z(ter, 0, 0)
    bm_ = bone_mat('bone')
    for side in (1, -1):
        base = Vector((0, 0.45 * side, hz - 0.3))
        pts_ = curve_pts(base, base + Vector((0.9, 0.25 * side, 1.0)), (0.2, 0, 0.15), 10)
        tube(f'hcore{side}', pts_, [0.18 * (1 - i / 9) ** 0.7 + 0.02 for i in range(10)], bm_, None, 14)
    sphere('skullbump', (-0.3, 0, hz - 0.35), (0.9, 0.8, 0.45), bm_, None, 20)
    pit = sphere('pit', (0, 0, hz - 0.55), (2.6, 2.2, 0.6), ground_mat('pitdirt', '#8a6a48', '#8a6a48', '#a08058'), None, 24)
    wood = pbr('wood', '#6a4a2c', rough=0.7)
    metal = pbr('iron', '#3a3836', rough=0.4, metal=1.0)
    pick = empty('pick', (1.8, -1.6, hz + 0.05), rot=(R(80), 0, R(30)))
    cone('pick_h', 0.03, 0.03, 0.9, (0, 0, 0), wood, pick, 8)
    box('pick_b', (0.6, 0.05, 0.06), (0, 0, 0.9), metal, pick)
    box('crate', (0.7, 0.5, 0.45), (-2.2, 1.6, hz + 0.2), wood, rot=(0, 0, R(20)))
    cone('tent', 2.2, 0.02, 2.6, (-16, 14, ground_z(ter, -16, 14)), pbr('canvas', '#d8ccb0', rough=0.95), None, 6)
    cam = Cam(32, 4.0)
    cam.at(0, (4.5, -3.8, hz + 1.2), (0.3, 0.1, hz + 0.3))
    cam.at(N, (3.2, -2.4, hz + 0.9), (0.3, 0.1, hz + 0.35))


def S_disc_skull(C):
    N = C.N
    museum_room(wall='#2c2824', floor='#3a2e24')
    box('table', (3.5, 2.2, 0.9), (0.2, 0, 0.45), pbr('wood2', '#4a3220', rough=0.6))
    sk = fossil_skull('skull', (0, 0, 0.9), 200, 0.9)
    mn, mx = bbox(sk.neck.children_recursive)
    c = (mn + mx) / 2
    sk.root.location.x -= c.x - 0.2
    sk.root.location.y -= c.y
    lamp = point('lamp', (1.5, -1.5, 2.6), '#ffc27a', 600, 0.4)
    spot('key', (2.5, -3, 5), (0, 0, 1.4), '#ffe0b0', 6000, 35, 0.6)
    spot('rim', (-3, 3, 4), (0, 0, 1.4), '#8aa8ff', 3000, 40)
    cz = (mn.z + mx.z) / 2
    cam = Cam(35, 3.2)
    cam.at(0, (-4.8, -3.4, cz + 0.6), (0.2, 0, cz))
    cam.at(N, (-3.6, -1.8, cz + 0.5), (0.2, 0, cz))


def S_disc_museum(C):
    N = C.N
    museum_room(w=26, d=40, h=11, wall='#4a443c', floor='#3a342c')
    skeleton('skel', (0, 0, 0.5), 30)
    for k, (x, y) in enumerate(((5, -6), (-5, -6), (5, 6), (-5, 6))):
        spot(f'sp{k}', (x, y, 10), (0, 0, 2), '#ffe6c0', 16000, 45, 0.6, 0.5)
    point('amb', (-4, -8, 5), '#ffd9a8', 4000, 3.0)
    exposure(0.6)
    cam = Cam(20, 5.6)
    cam.at(0, (-3.5, -8.0, 1.0), (0, 0.5, 2.4))
    cam.at(N, (-7.0, -5.0, 1.3), (0, 0.5, 2.4))


# ================================================================== ENDING
def S_end_fact(C):
    N = C.N
    ter = env_golden(az=10, el=12, seed=33, clear=[(0, 0, 10)])
    t = Trike('trike', place_on(ter, 0, 0), 60)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, 18, 0)
    t.chew(0, int(N * 0.5), 12, 8)
    t.head_rot(int(N * 0.6), -8, -20)
    cam = Cam(35, 5.0)
    cam.at(0, (-6, -13, 1.6), (0.5, 0.5, 1.8))
    cam.at(N, (-3, -12.5, 1.8), (0.8, 0.8, 1.9))


def S_end_hero(C):
    N = C.N
    ter = env_golden(az=180, el=5, seed=34, clear=[(0, 0, 12)], red=True, sun_s=5.0)
    t = Trike('trike', place_on(ter, 0, 0), 200)
    t.stand(0)
    t.breathe(0, N)
    t.head_rot(0, -4, 0)
    t.head_rot(int(N * 0.5), -10, 10)
    t.head_rot(N, -8, 6)
    cam = Cam(24, 4.0)
    cam.at(0, (-7.5, -6.0, 0.4), (0, 0, 2.6))
    cam.at(N, (-5.0, -4.6, 0.5), (0, 0, 2.8))
