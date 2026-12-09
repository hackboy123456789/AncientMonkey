"""One function per shot. Each builds its scene and animation for frames 0..C.N-1."""
import math, random
from mathutils import Vector
from core import *
from cast import *
from kit import *

R = math.radians


# ============================================================ HOOK
def hero_setup(C, rise=True):
    riverbank()
    sun(az=-150, el=40)
    sp = spino(loc=(0, -14, -2.1), heading=-20)
    return sp


def S_hook_rise(C):
    N = C.N
    sp = hero_setup(C)
    sp.place(0, (0, -14, -4.8))
    sp.place(int(N * 0.38), (0, -14, -2.3))
    sp.place(N, (0, -14, -2.1))
    sp.head_rot(0, pitch=-25)
    sp.head_rot(int(N * .38), pitch=10)
    sp.head_rot(int(N * .55), pitch=4, yaw=-12)
    sp.head_rot(N, pitch=6, yaw=-20)
    f_teeth = C.word(1, 'teeth')
    sp.jawk(f_teeth - 6, 0)
    sp.jawk(f_teeth, 32)
    sp.jawk(f_teeth + 18, 32)
    sp.jawk(f_teeth + 26, 0)
    blinks(sp.eyes, 20, N, seed=2, every=(50, 90))
    sp.tail_wag(0, N, 40, 8)
    bubbles('rb', (0, -12, -0.3), 0, int(N * .38), 14, 2.0, s=0.25, spread=3)
    # low heroic angle from the water, looking up: sail against the sky
    cam = Cam(22)
    cam.at(0, (4.5, -25.5, -0.2), (0.5, -14, 1.0))
    cam.at(int(N * .4), (4.2, -24.5, -0.22), (0.8, -14, 3.0))
    cam.at(C.lines[2]['s'], (4.5, -23.2, -0.2), (1.6, -14, 3.1), 24)
    cam.at(N, (4.8, -22.3, -0.15), (2.3, -14, 3.0), 27)


def S_hook_slap(C):
    N = C.N
    sp = hero_setup(C)
    sp.head_rot(0, pitch=6, yaw=-20)
    sp.tail_wag(0, N, 40, 8)
    cam = Cam(36)
    h = wp(sp.skull, 0)
    # river side, low: the fish leaps out of the water toward camera side and arcs into the snout against the sky
    cam.at(0, (h.x + 2.8, h.y - 9.0, 0.6), (h.x + 1.8, h.y, h.z - 0.9))
    cam.at(N, (h.x + 2.8, h.y - 8.4, 0.6), (h.x + 1.8, h.y, h.z - 0.9))
    slap(sp, 18, cam, side=-1, fish_color='#ffa21f', start_off=(1.8, 0, -4.0))


def S_hook_q1(C):
    """It can't run: tiny legs spinning."""
    N = C.N
    riverbank()
    sun(az=-40, el=45)
    sp = spino(loc=(0, 8, 0), heading=0)
    sp.walk(0, N + 8, period=4, amp=55, bob=0.12, arm=30)
    sp.place(0, (-0.5, 8, 0), ip='LINEAR')
    sp.place(N, (0.5, 8, 0), ip='LINEAR')
    sp.eyes.lidk(0, 15)
    sp.eyes.pupil_size(0, 0.8)
    for i in range(0, N, 5):
        dust_burst(f'd{i}', (-2.5 + i * 0.04, 8, 0.2), i, 3, 0.3, 1.0, '#eadbbd', i, 12)
    cam = Cam(30)
    cam.at(0, (-0.5, -4.5, 1.2), (-0.8, 8, 2.4))
    cam.at(N, (-0.2, -4.2, 1.1), (-0.6, 8, 2.3))


def S_hook_q2(C):
    """It can't float: sinking."""
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    sp = spino(loc=(0, -16, -2.6), heading=-20)
    sp.place(0, (0, -16, -2.6))
    sp.place(N, (0, -16, -6.5), ip='LINEAR')
    sp.head_rot(0, pitch=20)
    sp.eyes.lidk(0, 15)
    sp.eyes.look(0, yaw=-40, pitch=10)
    bubbles('sb', (1, -16, -0.35), 0, N, 12, 1.5, s=0.2, spread=3)
    cam = Cam(32)
    cam.at(0, (8, -6, 0.4), (0.5, -16, 1.5))
    cam.at(N, (7.5, -6.5, 0.3), (0.5, -16, 1.0))


def S_hook_q3(C):
    """Scientists can't agree: head keeps getting swapped."""
    N = C.N
    riverbank()
    sun(az=-40, el=45)
    sp = spino(loc=(0, 8, 0), heading=0)
    ca = Dino('alt', 'carch', color='#7a8a99', loc=(0, 8, 0))
    for o in (ca.body, ca.tail1, ca.legs[0], ca.legs[1], ca.arms[0], ca.arms[1]):
        hide(o)
    ca.head.parent = sp.body_piv
    ca.head.location = sp.head.location
    sci = Person('sci', (3.5, 4.5, 0), 140, glasses=True, hat='helmet', hair=None)
    sci.arm(0, 0, 10, 0)
    sci.arm(0, 1, 10, 0)
    swaps = [0, int(N * .3), int(N * .55), int(N * .78)]
    for i, f in enumerate(swaps):
        a, b = (sp.head, ca.head) if i % 2 == 0 else (ca.head, sp.head)
        key(a, 'scale', f, (1, 1, 1), 'CONSTANT')
        key(b, 'scale', f, (0.001,) * 3, 'CONSTANT')
        sci.arm(f, i % 2, 70, 40)
        sci.arm(f + 6, i % 2, 10, 0)
    for f in swaps[1:]:
        dust_burst(f'pb{f}', (4.2, 8, 4.0), f, 5, 0.6, 1.2, '#ffffff', f, 10)
    sci.head_rot(0, yaw=-10, roll=10)
    sci.head_rot(N, yaw=-10, roll=-12)
    sci.blinks(0, N)
    cam = Cam(30)
    cam.at(0, (2.5, -6, 3), (1.5, 8, 3.2))
    cam.at(N, (2.5, -5.2, 3), (1.5, 8, 3.2))


def S_hook_q4(C):
    """And the only skeleton... got blown up."""
    N = C.N
    museum()
    sun(az=-30, el=60, strength=3.0)
    sk = Dino('skel', 'skeleton', color='#efe6cf', loc=(0, 0, 0.8), heading=0)
    cam = Cam(28)
    cam.at(0, (6, -16, 4), (0, 0, 4))
    cam.at(N, (5, -14, 4), (0, 0, 4))
    fb = C.word(0, 'blown')
    flash_card(cam, fb, 8)
    cam.shake(fb, 0.3, 10)
    vis(sk.root, 0, fb + 2)
    pile = sphere('pile', (0, 0, 0.8), (3, 1.6, 0.9), toon('dust', '#cfc4ad'), None, 0.05, 16)
    vis(pile, fb + 2)
    rnd = random.Random(3)
    for i in range(10):
        dust_burst(f'smk{i}', (rnd.uniform(-4, 4), 0, 2), fb + 1, 4, 1.4, 4, '#9c938a', i, 40)


def S_hook_title(C):
    """Seven worst things... number one isn't even its fault."""
    N = C.N
    riverbank()
    sun(az=-100, el=40)
    sp = spino(loc=(0, 2, 0), heading=-90)
    h = wp(sp.skull, 0)
    sp.head_rot(0, pitch=-8, yaw=-35)
    sp.eyes.lidk(0, 35)
    sp.eyes.look(0, yaw=-30)
    blinks(sp.eyes, 10, N, 4, (40, 70), 35)
    f2 = C.lines[1]['s']
    fs = C.word(1, 'fault') - 4
    for a in sp.arms:
        key(a, 'rotation_euler', fs - 4, (0, 0, 0))
        key(a, 'rotation_euler', fs + 4, (0, R(-55), 0))
        key(a, 'rotation_euler', fs + 20, (0, R(-55), 0))
        key(a, 'rotation_euler', fs + 30, (0, 0, 0))
    sp.head_rot(fs, pitch=-8, yaw=-35, roll=0)
    sp.head_rot(fs + 5, pitch=-2, yaw=-35, roll=14)
    sp.head_rot(fs + 22, pitch=-2, yaw=-35, roll=14)
    sp.head_rot(fs + 32, pitch=-8, yaw=-35)
    cam = Cam(35)
    cam.at(0, (h.x - 7, h.y - 6, h.z - 0.5), (h.x, h.y, h.z - 1.0))
    cam.at(f2, (h.x - 6, h.y - 5, h.z - 0.5), (h.x, h.y, h.z - 1.0))
    cam.at(N, (h.x - 4.5, h.y - 3.8, h.z - 0.3), (h.x + 0.3, h.y - 0.3, h.z - 0.5), 38)


# ============================================================ NUMBERS
def S_n7(C):
    number_card(C, '7', '#ff9f1c', '#ffbf4a', 'half')


def S_n6(C):
    number_card(C, '6', '#2ec4b6', '#5ad8cc', 'open')


def S_n5(C):
    number_card(C, '5', '#3a86ff', '#6aa4ff', 'half')


def S_n4(C):
    number_card(C, '4', '#ff5d8f', '#ff86ab', 'det')


def S_n3(C):
    number_card(C, '3', '#8ac926', '#a7dc4f', 'open')


def S_n2(C):
    number_card(C, '2', '#9b5de5', '#b685ee', 'half')


def S_n1(C):
    number_card(C, '1', '#7a1020', '#94202f', 'open')


# ============================================================ #7 LEGS
def land_setup(az=-40):
    riverbank()
    sun(az=az, el=45)


def S_legs_tilt(C):
    N = C.N
    land_setup()
    sp = spino(loc=(0, 6, 0), heading=0)
    sp.breathe(0, N)
    sp.tail_wag(0, N, 48, 6)
    blinks(sp.eyes, 5, N, 7)
    ft = C.word(0, 'tiny')
    for i, l in enumerate(sp.legs):
        for k in range(4):
            key(l, 'rotation_euler', ft + 4 + k * 5, (0, R(18 * (1 if (k + i) % 2 else -1)), 0))
        key(l, 'rotation_euler', ft + 26, (0, 0, 0))
    cam = Cam(30)
    cam.at(0, (-1, -9, 5.5), (-0.5, 6, 5.5))
    cam.at(ft - 10, (-1, -9, 5.0), (-0.5, 6, 4.8))
    cam.at(ft + 6, (-1.5, -5, 1.0), (-2.0, 6, 0.9), 34)
    cam.at(N, (-1.5, -4.3, 0.9), (-2.0, 6, 0.9), 34)


def S_legs_factory(C):
    N = C.N
    land_setup()
    sp = spino(loc=(0, 6, 0), heading=0)
    blinks(sp.eyes, 5, N, 8)
    fl = C.word(0, 'ran out') + 4
    metal = toon('metal', '#7c8590')
    rest = [Vector(l.location) for l in sp.legs]
    for l, r0 in zip(sp.legs, rest):
        key(l, 'location', 0, tuple(r0 + Vector((0, 0, 9))))
        key(l, 'location', fl - 18, tuple(r0 + Vector((0, 0, 9))))
        key(l, 'location', fl, tuple(r0), 'LINEAR')
    bar = box('cranebar', (0.4, 2.2, 0.3), (-2.6, 6, 11.0), metal, None, 0.04)
    cyl('cranepole', 0.18, 0.18, 14, (0, 0, 0.1), metal, bar, 0.04)
    key(bar, 'location', 0, (-2.6, 6, 11.0))
    key(bar, 'location', fl - 18, (-2.6, 6, 11.0))
    key(bar, 'location', fl, (-2.6, 6, 2.0), 'LINEAR')
    key(bar, 'location', fl + 8, (-2.6, 6, 2.0))
    key(bar, 'location', fl + 26, (-2.6, 6, 16))
    key(sp.body_piv, 'location', fl - 1, (0, 0, 0))
    key(sp.body_piv, 'location', fl + 2, (0, 0, 0.35), 'LINEAR')
    key(sp.body_piv, 'location', fl + 7, (0, 0, -0.08))
    key(sp.body_piv, 'location', fl + 11, (0, 0, 0))
    crate = box('crate', (2.2, 2.0, 1.3), (-1.4, 6, 0.65), toon('crate', ('#b5834e', '#9d6f3f'), tex=('planksZ', 1.2)), None, 0.05)
    key(crate, 'location', fl - 1, (-1.4, 6, 0.65))
    key(crate, 'location', fl + 6, (-9, -1, 2.5), 'LINEAR')
    key(crate, 'rotation_euler', fl - 1, (0, 0, 0))
    key(crate, 'rotation_euler', fl + 6, (R(40), R(-60), R(30)), 'LINEAR')
    vis(crate, 0, fl + 6)
    sp.head_rot(0, pitch=0, yaw=0)
    sp.head_rot(fl + 8, pitch=-40, yaw=-25)
    sp.head_rot(fl + 34, pitch=-40, yaw=-25)
    sp.head_rot(fl + 44, pitch=0, yaw=-70)
    sp.eyes.lidk(fl + 40, -100)
    sp.eyes.lidk(fl + 44, 35)
    sp.eyes.look(fl + 44, yaw=-20)
    cam = Cam(30)
    cam.at(0, (-0.5, -10, 3.5), (-0.5, 6, 3.0))
    cam.at(N, (-0.5, -8.8, 3.3), (-0.5, 6, 2.8))


def S_legs_run(C):
    N = C.N
    land_setup(-60)
    sp = spino(loc=(-4, 6, 0), heading=0)
    prey = Dino('prey', 'prey', color='#d9b44a', loc=(6, 6.5, 0), heading=0, scale=1.3)
    fstop = int(N * 0.45)
    fc = N - 48
    sp.walk(0, fc, period=5, amp=55, bob=0.15, arm=35)
    sp.place(0, (-4, 6, 0), ip='LINEAR')
    sp.place(fc, (6, 6, 0))
    sp.eyes.lidk(0, 10)
    sp.head_rot(0, pitch=-5)
    prey.walk(0, fstop, period=12, amp=35, bob=0.1)
    prey.place(0, (5, 6.5, 0), ip='LINEAR')
    prey.place(fstop, (24, 6.5, 0))
    prey.stand(fstop + 6)
    prey.head_rot(fstop, 0, 0)
    prey.head_rot(fstop + 12, pitch=0, yaw=150)
    prey.eyes.lidk(fstop + 12, 40)
    prey.eyes.look(fstop + 12, yaw=10)
    fy = fstop + 30
    prey.jawk(fy, 0)
    prey.jawk(fy + 10, 35)
    prey.jawk(fy + 26, 35)
    prey.jawk(fy + 34, 0)
    sp.body_rot(fc, 0, 0)
    sp.body_rot(fc + 10, pitch=-10, roll=0)
    sp.chomp(fc + 10, 6, 8, 18)
    sp.eyes.lidk(fc, 10)
    sp.eyes.lidk(fc + 10, 45)
    for i in range(0, fc, 9):
        dust_burst(f'd{i}', (-6 + i * 0.07, 6, 0.2), i, 2, 0.35, 1.0, '#eadbbd', i, 12)
    sm = toon('sweat', '#8fd3ff', thresh=0.05)
    for i in range(6):
        f = fc + 6 + i * 6
        h = wp(sp.skull, f)
        d = sphere(f'sw{i}', tuple(h + Vector((0, 0, 0.8))), (0.1, 0.1, 0.16), sm, None, 0.012, 10)
        vis(d, f, f + 14)
        key(d, 'location', f, tuple(h + Vector((0.2, 0, 0.8))))
        key(d, 'location', f + 14, tuple(h + Vector((0.6 * (1 if i % 2 else -1), -0.5, -0.4))))
    cam = Cam(26)
    for f in range(0, N + 1, 12):
        a, b = wp(sp.root, f).x, wp(prey.root, f).x
        x = (a - 8 + b + 2.5) / 2
        d = max(13, 0.74 * (abs(b - a) + 10.5))
        cam.at(f, (x, 6 - d, 1.6), (x, 6, 2.5))


def S_legs_river(C):
    N = C.N
    land_setup(-120)
    sp = spino(loc=(0, 4, 0), heading=0)
    ft = int(N * 0.25)
    sp.place(0, (0, 4, 0), 0)
    sp.place(ft, (0, 4, 0), -90)
    sp.walk(ft, N, period=16, amp=26)
    sp.place(ft + 2, (0, 4, 0))
    sp.place(N, (0, -2.5, ground_z(0, -2.5)), ip='LINEAR')
    sp.eyes.lidk(ft, 15)
    sp.head_rot(ft, pitch=-5)
    sp.tail_wag(0, N, 32, 10)
    f2 = C.lines[1]['s']
    cam = Cam(28)
    cam.at(0, (9, 0, 3.0), (0, 4, 3.0))
    cam.at(f2 - 4, (6, 14, 3.6), (0, -2, 2.8))
    cam.at(N, (5.5, 12.5, 3.4), (0, -5, 2.4))


# ============================================================ #6 SWIM
def S_swim_toe(C):
    N = C.N
    land_setup(-30)
    sp = spino(loc=(0, 6, 0), heading=180)
    fp = C.word(0, 'paddle')
    sp.fin_on(fp, 10)
    sp.tail_wag(0, fp, 60, 6)
    sp.tail_wag(fp + 10, N, 18, 22)
    fn = C.word(0, 'newt')
    newt = Dino('newt', 'prey', color='#e8743a', loc=(4.5, 3.5, 0), heading=160, scale=0.4, fin=True, teeth=False)
    pop(newt.root, fn, 0.4, 7)
    vis(newt.root, fn - 1)
    newt.tail_wag(fn, N, 10, 25)
    t = wp(sp.tail2, 0)
    cam = Cam(32)
    cam.at(0, (t.x + 1, t.y - 9, t.z + 0.5), (t.x - 1.5, t.y, t.z - 0.4))
    cam.at(fp, (t.x + 1, t.y - 8, t.z + 0.5), (t.x - 1.5, t.y, t.z - 0.4))
    cam.at(N, (t.x + 2.0, t.y - 8.5, t.z + 0.6), (t.x + 0.5, t.y, t.z - 0.6))


def swimmer(name='spino', y=-16, z=-2.75, heading=0):
    return spino(name, loc=(0, y, z), heading=heading, fin=True)


def S_swim_zoom(C):
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    sp = swimmer()
    sp.place(0, (-26, -16, -2.75), ip='LINEAR')
    sp.place(N, (16, -16, -2.75), ip='LINEAR')
    sp.tail_wag(0, N, 10, 30)
    sp.walk(0, N, period=8, amp=40, bob=0.05)
    sp.head_rot(0, pitch=8)
    sp.eyes.lidk(0, 15)
    sp.jawk(0, 18)
    for i in range(0, N, 3):
        p = wp(sp.root, i)
        dust_burst(f'w{i}', (p.x - 4, -16, -0.3), i, 2, 0.4, 1.4, '#ffffff', i, 14)
    gz = ground_z(6.0, -7.0)
    sci = Person('sci', (6.0, -7.0, gz), 120, glasses=True, hat='helmet', hair=None)
    fu = C.word(0, 'monster') - 6
    sci.arm(0, 1, 10)
    sci.arm(fu, 1, 10)
    sci.arm(fu + 6, 1, -130, 10)
    sci.blinks(0, N)
    cam = Cam(26)
    cam.at(0, (-14, -5, 1.2), (-20, -16, 1.0))
    cam.at(int(N * .5), (0, -4.5, 1.0), (-1, -16, 1.0))
    cam.at(int(N * .8), (2, -3, 1.4), (8, -16, 1.2))
    cam.at(N, (2.2, -3.2, 1.4), (8.2, -16, 1.2))


def S_swim_tip(C):
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    sp = swimmer()
    fa = C.word(0, 'actually')
    ft = C.word(0, 'tip')
    base = (2, -16, -2.4)
    sp.place(0, (-6, -16, -2.6), ip='LINEAR')
    sp.place(fa, base)
    sp.tail_wag(0, fa, 14, 25)
    sp.walk(0, fa, period=10, amp=30, bob=0.03)
    sp.eyes.lidk(0, 15)
    sp.eyes.lidk(fa, -100)
    sp.eyes.pupil_size(fa, 1.0)
    sp.eyes.pupil_size(fa + 4, 0.6)
    sp.eyes.look(fa + 4, yaw=-50)
    roll_hips(sp, ft - 2, 0, base, 0)
    for k in range(1, 9):
        roll_hips(sp, ft - 2 + k * 4, 88 * (k / 8) ** 1.6, base, 0, 'LINEAR')
    for k in range(4):
        roll_hips(sp, ft + 32 + k * 10, 88 + (4 if k % 2 == 0 else -2), base, 0)
    cam = Cam(32)
    cam.at(0, (-4, -2, 1.0), (-4, -16, 2.5))
    cam.at(fa, (1.5, -3.5, 1.0), (2.0, -16, 2.6))
    cam.at(ft + 4, (2.0, -4.0, 1.2), (2.3, -16, 2.0))
    cam.at(N, (1.0, -7.5, 4.6), (1.5, -16, -0.3))


def S_swim_float(C):
    N = C.N
    riverbank(palms=False)
    sun(az=-150, el=55)
    sp = swimmer()
    base = (0, -18, -2.3)
    roll_hips(sp, 0, 88, base, 30)
    for k in range(6):
        roll_hips(sp, 20 + k * 25, 88 + (3 if k % 2 else -2), base, 30 + k * 2)
    sp.walk(0, N, period=10, amp=45, bob=0.0)
    sp.eyes.lidk(0, 40)
    blinks(sp.eyes, 10, N, 9, (40, 60), 40)
    c = Vector(base) + Vector((0.3, -0.6, 0))
    cam = Cam(30)
    cam.at(0, (c.x - 1.5, c.y - 2.5, 23), (c.x, c.y, 0), roll=0)
    cam.at(N, (c.x - 1.0, c.y - 1.8, 20), (c.x, c.y, 0), roll=12)


def S_swim_wade(C):
    N = C.N
    riverbank()
    sun(az=-150, el=45)
    y = -7.6
    gz = ground_z(0, y)
    sp = spino(loc=(0, y, gz), heading=-10)
    sp.body_rot(0, pitch=6)
    sp.head_rot(0, pitch=-38)
    sp.head_rot(N, pitch=-42)
    sp.eyes.look(0, pitch=-25)
    sp.eyes.lidk(0, 0)
    blinks(sp.eyes, 40, N, 3, (70, 100), 0)
    cam = Cam(30)
    h = wp(sp.skull, 0)
    cam.at(0, (h.x + 12, h.y + 9, 2.2), (h.x - 1, h.y, 1.5))
    cam.at(N, (h.x + 9.5, h.y + 7, 2.0), (h.x - 1, h.y, 1.4))


def S_swim_pose(C):
    N = C.N
    land_setup(-130)
    y = -4
    sp = spino(loc=(0, y, ground_z(0, y)), heading=-10)
    fp = 4
    sp.body_rot(fp, 0)
    sp.body_rot(fp + 8, pitch=8)
    sp.head_rot(fp, 0)
    sp.head_rot(fp + 8, pitch=12, yaw=-30)
    a0, a1 = sp.arms
    key(a0, 'rotation_euler', fp + 8, (R(-30), R(-120), 0))
    key(a1, 'rotation_euler', fp + 8, (0, R(-20), 0))
    sp.eyes.lidk(fp + 8, 20)
    rnd = random.Random(5)
    for i in range(5):
        s = sphere(f'star{i}', (rnd.uniform(-2, 4), y - 2, rnd.uniform(3, 7)), (0.18, 0.04, 0.18), flat('sparkle', '#fff6a8', 2.0), None, 0)
        pop(s, fp + 10 + i * 5, 1.0, 6)
        key(s, 'scale', fp + 24 + i * 5, (0.001,) * 3)
    fh = C.lines[0]['e'] + 14
    cam = Cam(30)
    h = wp(sp.skull, fp + 8)
    cam.at(0, (h.x + 6, h.y - 13, 3.0), (h.x - 3, h.y, h.z - 1.2))
    cam.at(fh - 2, (h.x + 5.5, h.y - 12, 3.1), (h.x - 2.5, h.y, h.z - 1.0))
    cam.at(N, (h.x + 5.0, h.y - 11, 3.3), (h.x - 2.0, h.y, h.z - 0.9))
    bpy.context.scene.frame_set(0)
    slap(sp, fh, cam, side=1, start_off=(2.0, 0, -5.0))
    key(a0, 'rotation_euler', fh + 10, (R(-30), R(-120), 0))
    key(a0, 'rotation_euler', fh + 20, (R(10), R(-75), 0))
    for k in range(4):
        key(a0, 'rotation_euler', fh + 24 + k * 6, (R(10 + (8 if k % 2 else -8)), R(-75), 0))
    key(sp.body_piv, 'rotation_euler', fh + 16, (0, R(-6), 0))


from shots2 import *
