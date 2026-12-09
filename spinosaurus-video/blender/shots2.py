"""Shots #5 .. ending."""
import math, random
import bpy
from mathutils import Vector
from core import *
from cast import *
from kit import *

R = math.radians


# ============================================================ #5 SINK
def S_sink_pals(C):
    N = C.N
    underwater()
    pg = Penguin('peng', (-3.0, 4, 0.2), -70, 1.4)
    hp = Hippo('hippo', (3.0, 6, 0.1), -120, 1.0)
    fp = C.word(0, 'penguin')
    fh = C.word(0, 'hippo')
    pop(pg.root, fp, 1.4, 8)
    vis(pg.root, fp - 1)
    pop(hp.root, fh, 1.0, 8)
    vis(hp.root, fh - 1)
    for f in (fp + 12, fp + 24):
        key(pg.head, 'rotation_euler', f, (0, R(25), 0))
        key(pg.head, 'rotation_euler', f + 6, (0, 0, 0))
    for f in (fh + 12, fh + 26):
        key(hp.head, 'rotation_euler', f, (0, R(15), 0))
        key(hp.head, 'rotation_euler', f + 7, (0, 0, 0))
    bubbles('pb', (-2, 4, 2.0), 0, N, 10, 6, s=0.15)
    cam = Cam(30)
    cam.at(0, (0.2, -5, 2.0), (0.2, 4, 1.6))
    cam.at(N, (0.2, -4, 1.9), (0.2, 4, 1.5))


def S_sink_dive(C):
    N = C.N
    underwater()
    sp = spino(loc=(-6, 6, 12), heading=0, fin=True)
    f_land = C.lines[1]['e'] + 2
    sp.place(0, (-8, 6, 12.5))
    sp.body_rot(0, pitch=-20)
    sp.place(C.lines[1]['s'], (-3, 6, 7), ip='LINEAR')
    sp.place(f_land, (0, 6, 0.0), ip='LINEAR')
    sp.body_rot(f_land - 6, pitch=-12)
    sp.body_rot(f_land, pitch=0)
    sp.tail_wag(0, C.lines[1]['s'], 14, 20)
    sp.eyes.lidk(0, 15)
    sp.eyes.lidk(C.lines[1]['s'], -100)
    sp.eyes.look(C.lines[1]['s'], pitch=-30)
    sp.eyes.pupil_size(f_land, 0.6)
    sp.eyes.lidk(f_land + 18, 30)
    sp.eyes.look(f_land + 18, yaw=-60)
    blinks(sp.eyes, f_land + 24, N, 2, (30, 50), 30)
    dust_burst('thud', (-1, 6, 0.3), f_land, 9, 1.0, 3.5, '#d9c79a', 1, 30)
    bubbles('sdb', (0, 5, 4), f_land, N, 12, 8, s=0.2, spread=1.5)
    # judging fish
    rnd = random.Random(9)
    for i in range(3):
        fr, ft = fish(f'jf{i}', (-14, 2 + i, 3 + i * 0.8), 0.8, ['#f2c94c', '#f2994a', '#e86a6a'][i])
        a = f_land + 4 + i * 6
        key(fr, 'location', 0, (-14, 2 + i, 3 + i * 0.8))
        key(fr, 'location', a, (-14, 2 + i, 3 + i * 0.8))
        key(fr, 'location', a + 30, (-1.5 + i * 1.6, 1.5 + i * 0.3, 3.2 + i * 0.8))
        key(fr, 'rotation_euler', a + 30, (0, 0, 0))
        key(fr, 'rotation_euler', a + 40, (0, 0, R(-80)))
        fish_swim(ft, a, N, 10, 20)
    cam = Cam(30)
    cam.at(0, (-6, -10, 11), (-6, 6, 10))
    cam.at(C.lines[1]['s'], (-3, -10, 7), (-3, 6, 6))
    cam.at(f_land, (0, -11, 3), (0, 6, 2))
    cam.shake(f_land, 0.2, 9)
    cam.at(N, (0.5, -12, 3.0), (0.5, 6, 2.4))


# ============================================================ #4 SAIL
def S_sail_spine(C):
    N = C.N
    riverbank()
    sun(az=-40, el=45)
    sp = spino(loc=(0, 6, -0.9), heading=0)
    for l in sp.legs:
        l.rotation_euler = (0, R(-70), 0)
    sp.eyes.lidk(0, 30)
    blinks(sp.eyes, 5, N, 4, (40, 70), 30)
    sci = Person('sci', (-0.6, 5.6, 2.45), -90, glasses=True, hat='helmet', hair=None, height=0.75)
    sci.head_rot(0, pitch=-35)
    sci.blinks(0, N)
    tape = box('tape', (0.06, 0.03, 1.0), (0, 0, 0), toon('tape', '#f4d03f'), sci.arms[0], 0.01)
    tape.location = (0, 0.05, -0.6)
    key(tape, 'scale', 0, (1, 1, 0.01))
    key(tape, 'scale', int(N * .45), (1, 1, 1.6))
    key(tape, 'scale', int(N * .55), (1, 1, 1.4))
    key(tape, 'scale', int(N * .65), (1, 1, 0.01))
    sci.arm(0, 0, 0, 175)
    sci.arm(int(N * .65), 0, 0, 175)
    sci.arm(int(N * .75), 0, 20, 0)
    sci.head_rot(int(N * .7), pitch=-35)
    sci.head_rot(int(N * .8), pitch=0, yaw=-60)
    cam = Cam(30)
    cam.at(0, (-0.6, -2.5, 4.3), (-0.6, 6.5, 4.4))
    cam.at(int(N * .5), (-0.6, -4, 4.5), (-0.6, 6.5, 4.6))
    cam.at(N, (-0.6, -5, 4.5), (-0.6, 6.5, 4.5))


def S_sail_three(C):
    N = C.N
    riverbank()
    sun(az=-40, el=45)
    sp = spino(loc=(0, 6, 0), heading=-20)
    blinks(sp.eyes, 5, N, 6)
    fw = C.word(0, 'warm')
    fc = C.word(0, 'cooling')
    fd = C.word(1, 'display')
    # scarf
    sc = skin('scarf', [(-3.6, 1.0, 5.6), (-1.5, 1.2, 6.6), (0.5, 1.0, 5.4), (0.9, 1.3, 4.0)], [0.3, 0.32, 0.3, 0.25],
              toon('scarf', ('#d63b3b', '#f2f2f2'), tex=('knitX', 2.5)), sp.body_piv, ink=0.03)
    sc2 = skin('scarf2', [(-3.6, -1.0, 5.6), (-1.5, -1.2, 6.6), (0.5, -1.0, 5.4)], [0.3, 0.32, 0.3],
               toon('scarf', ('#d63b3b', '#f2f2f2'), tex=('knitX', 2.5)), sp.body_piv, ink=0.03)
    for o in (sc, sc2):
        vis(o, fw - 3, fc - 3)
    shiver(sp.root, fw, fc - 3, 0.05, 1, 2)
    # fan
    fan = empty('fan', (6, 2, 0), None)
    fan.rotation_euler = (0, 0, R(160))
    metal = toon('fanmetal', '#c8ced6')
    cyl('fanpole', 0.15, 0.15, 3.5, (0, 0, 0), metal, fan, 0.03)
    cyl('fanbase', 0.8, 0.8, 0.2, (0, 0, 0), metal, fan, 0.03)
    hub = empty('fanhub', (0, 0, 3.8), fan)
    hub.rotation_euler = (0, R(90), 0)
    for i in range(4):
        b = sphere(f'blade{i}', (0, 0, 0.9), (0.4, 0.06, 0.9), toon('blade', '#7fb6e6'), hub, 0.025)
        b.rotation_euler = (0, 0, 0)
        piv = empty(f'bp{i}', (0, 0, 0), hub)
        b.parent = piv
        piv.rotation_euler = (0, 0, i * math.pi / 2)
    key(hub, 'rotation_euler', fc - 3, (0, R(90), 0), 'LINEAR')
    key(hub, 'rotation_euler', fd, (0, R(90), R(3000)), 'LINEAR')
    vis(fan, fc - 3, fd - 3)
    sp.eyes.lidk(fc, 60)
    sp.eyes.lidk(fd - 3, -100)
    # disco
    dm = toon('disco', ('#e8e8f0', '#9aa0b0'), tex=('tilesX', 6))
    ball = sphere('discoball', (0, 6, 11), (1.0, 1.0, 1.0), dm, None, 0.04, 16)
    key(ball, 'rotation_euler', fd - 3, (0, 0, 0), 'LINEAR')
    key(ball, 'rotation_euler', N, (0, 0, R(360)), 'LINEAR')
    cyl('discostring', 0.03, 0.03, 10, (0, 6, 12), toon('metal', '#7c8590'), None, 0)
    beams = []
    cols = ['#ff4fd8', '#4fe3ff', '#fff04f', '#7dff4f']
    for i in range(8):
        bmat = flat('beam' + cols[i % 4], cols[i % 4], 1.5, alpha=0.35)
        piv = empty(f'beampiv{i}', (0, 6, 11))
        cyl(f'beam{i}', 0.05, 1.4, 14, (0, 0, 0), bmat, piv, 0, 12, rot=(math.pi, 0, 0))
        a0 = i * 45
        key(piv, 'rotation_euler', fd - 3, (R(35), 0, R(a0)), 'LINEAR')
        key(piv, 'rotation_euler', N, (R(35), 0, R(a0 + 160)), 'LINEAR')
        beams.append(piv)
    for o in [ball] + beams:
        vis(o, fd - 3)
    bpy.data.objects['discostring'].hide_render = True
    vis(bpy.data.objects['discostring'], fd - 3)
    for k in range(8):
        f = fd + k * 6
        sp.head_rot(f, pitch=8 * (1 if k % 2 else -1), yaw=-10)
        key(sp.body_piv, 'rotation_euler', f, (R(5 * (1 if k % 2 else -1)), 0, 0))
    sp.eyes.lidk(fd, 20)
    cam = Cam(30)
    cam.at(0, (8, -9, 4), (-0.5, 6, 4.5))
    cam.cut(fw - 3, (6, -7, 4.5), (-1, 6, 5.0))
    cam.at(fc - 4, (6, -6.5, 4.5), (-1, 6, 5.0))
    cam.cut(fc - 3, (10, -6, 3.5), (0, 6, 4.0))
    cam.at(fd - 4, (10, -5.5, 3.5), (0, 6, 4.0))
    cam.cut(fd - 3, (3, -12, 3.5), (0, 6, 5.5), 24)
    cam.at(N, (3, -11, 3.5), (0, 6, 5.5), 24)
    finish_cuts(cam, [fw - 3, fc - 3, fd - 3])


def S_sail_glasses(C):
    N = C.N
    riverbank()
    sun(az=-60, el=45)
    sp = spino(loc=(0, 6, 0), heading=-60)
    fg = C.word(0, 'cool')
    ft = C.word(0, 'think')
    sg = sunglasses('shades', sp.head, (1.05, 0, 0.62), 1.1)
    sg.rotation_euler = (0, R(-10), 0)
    key(sg, 'location', 0, (1.05, 0, 6.0))
    key(sg, 'location', fg - 10, (1.05, 0, 6.0))
    key(sg, 'location', fg, (1.05, 0, 0.62), 'LINEAR')
    key(sg, 'location', fg + 3, (1.05, 0, 0.7))
    key(sg, 'location', fg + 6, (1.05, 0, 0.62))
    key(sg, 'location', ft, (1.05, 0, 0.62))
    key(sg, 'location', ft + 6, (1.2, 0, 0.42))
    sp.head_rot(0, pitch=0, yaw=-20)
    sp.head_rot(fg + 2, pitch=12, yaw=-20, roll=-12)
    sp.head_rot(ft, pitch=12, yaw=-20, roll=-12)
    sp.head_rot(ft + 6, pitch=-4, yaw=-25, roll=0)
    sp.eyes.lidk(ft + 4, 40)
    sp.eyes.look(ft + 4, pitch=15)
    blinks(sp.eyes, 5, fg - 8, 3)
    h = wp(sp.skull, fg)
    cam = Cam(40)
    cam.at(0, (h.x + 6, h.y - 4, h.z), (h.x + 0.6, h.y, h.z - 0.2))
    cam.at(N, (h.x + 5, h.y - 3.2, h.z), (h.x + 0.6, h.y, h.z - 0.2))


def S_sail_wind(C):
    N = C.N
    riverbank()
    sun(az=-40, el=45)
    sp = spino(loc=(0, 10, 0), heading=0)
    fw = int(C.lines[0]['s'] + 6)
    sp.place(0, (0, 10, 0))
    sp.place(fw, (0, 10, 0))
    sp.place(N, (0, -1, 0))
    sp.body_rot(fw, roll=0)
    sp.body_rot(fw + 6, roll=14)
    sp.body_rot(N, roll=10)
    sp.eyes.pupil_size(fw, 0.55)
    sp.eyes.look(fw, yaw=-70)
    sp.walk(fw, N, period=6, amp=40, arm=60)
    for i in range(fw, N, 5):
        p = wp(sp.root, i)
        dust_burst(f'wd{i}', (p.x - 2, p.y + 0.5, 0.2), i, 2, 0.4, 1.2, '#eadbbd', i, 14)
    wm = flat('wind', '#ffffff', 1.2, alpha=0.8)
    rnd = random.Random(3)
    for i in range(14):
        z = rnd.uniform(1, 8)
        x = rnd.uniform(-10, 8)
        s = skin(f'gust{i}', [(0, 0, 0), (2, 0, 0.3), (4, 0, 0)], [0.05, 0.08, 0.03], wm, None, ink=0, sub=1)
        s.rotation_euler = (0, 0, R(-90))
        f0 = rnd.randint(max(fw - 10, 0), N - 10)
        key(s, 'location', f0, (x, 22, z), 'LINEAR')
        key(s, 'location', f0 + 14, (x, -6, z), 'LINEAR')
        vis(s, f0, f0 + 14)
    cam = Cam(32)
    cam.at(0, (14, -12, 4.5), (0, 8, 3.2))
    cam.at(N, (13, -13, 4.5), (0, 0, 3.2))


# ============================================================ #3 NEIGHBOURS
def S_hood_rival(C):
    N = C.N
    riverbank()
    sun(az=-40, el=45)
    sp = spino(loc=(-3, 6, 0), heading=-80)
    ca = Dino('carch', 'carch', color='#8a7d70', loc=(18, 6, 0), heading=180, scale=1.0, leg=2.0)
    fcw = C.word(0, 'carcharodontosaurus')
    fsh = C.word(1, 'shark')
    fgn = C.word(1, 'great')
    ca.walk(fcw - 30, fcw + 30, period=18, amp=28)
    ca.place(0, (24, 7, 0))
    ca.place(fcw - 30, (24, 7, 0), 180, 'LINEAR')
    ca.place(fcw + 30, (6, 7, 0))
    ca.head_rot(fcw + 30, 0, 0)
    ca.head_rot(fsh, pitch=10, yaw=-50)
    ca.jawk(fsh, 0)
    ca.jawk(fsh + 6, 30)
    ca.jawk(fgn + 30, 30)
    ca.jawk(fgn + 36, 0)
    ca.eyes.lidk(fsh, -10)
    a = ca.arms[1]
    for k in range(5):
        key(a, 'rotation_euler', fsh + 4 + k * 5, (R(-40 + (25 if k % 2 else -25)), R(-110), 0))
    key(a, 'rotation_euler', fsh + 30, (0, 0, 0))
    sp.head_rot(0, yaw=0)
    sp.head_rot(fgn, pitch=0, yaw=0)
    sp.eyes.look(fgn - 2, 0)
    sp.eyes.look(fgn + 4, yaw=80)
    sp.eyes.lidk(fgn + 4, 40)
    blinks(ca.eyes, fsh + 40, N, 4)
    cam = Cam(28)
    cam.at(0, (-40, -60, 45), (0, 0, 0))
    f_down = max(C.lines[0]['s'] + 50, 40)
    cam.at(f_down, (-6, -18, 6), (3, 6, 3))
    cam.at(fsh - 6, (2, -14, 4), (3.5, 6, 4))
    cam.at(N, (1.5, -10, 4.2), (2, 6, 4.3))


def S_hood_queue(C):
    N = C.N
    riverbank()
    sun(az=-60, el=45)
    sau = Sauropod('sau', (26, 6, 0), 180, 0.9)
    shiver(sau.root, 0, N, 0.06, 1, 2)
    rnd = random.Random(11)
    cols = ['#8a7d70', '#7a5c8a', '#b07040', '#5c7a8a', '#a0a050', '#9a5050', '#607a50']
    dinos = []
    x = 18
    for i in range(7):
        s = rnd.uniform(0.6, 1.0)
        d = Dino(f'q{i}', 'carch', color=cols[i], loc=(x, 6 + rnd.uniform(-0.5, 0.5), 0), heading=0, scale=s, leg=2.0, teeth=False)
        blinks(d.eyes, 0, N, i, (30, 70))
        d.head_rot(0, yaw=rnd.uniform(-10, 10))
        dinos.append(d)
        x -= 8 * s + 1.5
    x -= 6
    sp = spino(loc=(x - 2, 6, 0), heading=0)
    sp.eyes.lidk(0, 35)
    sp.head_rot(0, yaw=-25)
    sp.tail_wag(0, N, 40, 10)
    for i in range(10):
        sp.head_rot(20 + i * 30, yaw=-25 + (10 if i % 2 else 0))
    cam = Cam(30)
    cam.at(0, (34, -6, 4), (26, 6, 3))
    cam.at(int(N * .25), (32, -9, 5), (24, 6, 3))
    cam.at(N, (x - 4, -12, 5), (x, 6, 3))


def S_hood_fish(C):
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    y = -9.5
    sp = spino(loc=(0, y, ground_z(0, y)), heading=-15)
    fg = C.word(0, 'fish') + 4
    sp.head_rot(0, pitch=-30)
    sp.head_rot(fg - 6, pitch=-30)
    sp.head_rot(fg, pitch=-50)
    sp.head_rot(fg + 8, pitch=25)
    sp.jawk(fg - 8, 0)
    sp.jawk(fg - 2, 30)
    sp.jawk(fg + 2, 12)
    sp.eyes.lidk(0, 15)
    free, ft = fish('freefish', (5, y - 3, -0.6), 2.2, '#9bb3c2', saw=True)
    key(free, 'location', 0, (6, y - 3, -0.8))
    key(free, 'location', fg, tuple(wp(sp.skull, fg) + Vector((2.5, -0.8, -0.4))))
    vis(free, 0, fg)
    fish_swim(ft, 0, fg, 8, 25)
    held, ht = fish('heldfish', (2.6, 0, -0.3), 2.2, '#9bb3c2', saw=True)
    held.parent = sp.jaw
    held.rotation_euler = (R(80), 0, R(90))
    vis(held, fg)
    for k in range(10):
        key(held, 'rotation_euler', fg + 4 + k * 4, (R(80), 0, R(90 + (25 if k % 2 else -25))))
    fish_swim(ht, fg, N, 4, 45)
    fs = C.lines[0]['e'] + 10
    key(held, 'rotation_euler', fs - 1, (R(80), 0, R(90)))
    key(held, 'rotation_euler', fs + 2, (R(80), 0, R(-60)), 'LINEAR')
    key(held, 'rotation_euler', fs + 10, (R(80), 0, R(60)))
    sp.head_rot(fs, pitch=25)
    sp.head_rot(fs + 3, pitch=15, yaw=-28, roll=-10)
    sp.head_rot(fs + 16, pitch=20, yaw=-10)
    sp.eyes.lidk(fs, -100)
    sp.eyes.lidk(fs + 3, 92, 'LINEAR')
    sp.eyes.lidk(fs + 8, 92)
    sp.eyes.lidk(fs + 14, 35)
    for i in range(0, 8):
        dust_burst(f'spl{i}', tuple(wp(sp.skull, fg) + Vector((1.5, 0, -0.8))), fg + i * 3, 2, 0.35, 1.5, '#d6f1ff', i, 12)
    cam = Cam(30)
    h = wp(sp.skull, fg + 8)
    cam.at(0, (h.x + 9, h.y + 8, 1.0), (h.x + 1, h.y, 0.8))
    cam.at(fg + 6, (h.x + 8, h.y + 7, 1.5), (h.x + 1, h.y, 2.6))
    cam.shake(fs + 1, 0.15, 8)
    cam.at(N, (h.x + 7, h.y + 6.2, 1.7), (h.x + 1, h.y, 2.8))


def S_hood_snorkel(C):
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    y = -12
    sp = spino(loc=(0, y, -3.55), heading=-20)
    sp.head_rot(0, pitch=-8)
    fr = C.lines[1]['s']
    sp.head_rot(fr - 8, pitch=-8)
    sp.head_rot(fr + 6, pitch=20)
    for k in range(2):
        sp.head_rot(fr + 14 + k * 10, pitch=8)
        sp.head_rot(fr + 19 + k * 10, pitch=20)
    sp.eyes.lidk(0, -20)
    blinks(sp.eyes, 10, N, 2, (40, 70), -20)
    sp.eyes.lidk(fr + 6, 40)
    nos = wp(bpy.data.objects['spino_nos'], 0)
    bubbles('snb', (nos.x, nos.y, -0.4), 0, fr - 8, 18, 1.5, s=0.12, spread=0.3)
    h = wp(sp.skull, 0)
    cam = Cam(38)
    cam.at(0, (h.x + 3.5, h.y + 5.5, -0.1), (h.x + 1.6, h.y, -0.2))
    cam.at(fr - 8, (h.x + 3.8, h.y + 6.0, 0.0), (h.x + 1.6, h.y, 0.0))
    cam.at(N, (h.x + 5, h.y + 7, 0.8), (h.x + 1.2, h.y, 1.4))


# ============================================================ #2 REDESIGNS
def turntable_set(bg='#22314f'):
    sky(bg, '#3a4d74', ambient=0.2)
    sun(az=-40, el=50)
    ped = cyl('turnped', 9, 9, 0.6, (0, 0, 0), toon('turnped', '#e9e2d0'), None, 0.06, 48)
    tt = empty('turn', (0, 0, 0.6))
    return tt


def spino_variants(tt):
    vs = []
    v1 = spino('v1', loc=(0, 0, 0), leg=1.8)          # old upright "land" spino
    v1.body_rot(0, pitch=38)
    v1.root.location = (1.2, 0, 0.3)
    v1.tail1.rotation_euler = (0, R(34), 0)
    v1.tail2.rotation_euler = (0, R(22), 0)
    v2 = spino('v2', loc=(0, 0, 0), fin=True)          # swimming spino
    v2.body_rot(0, pitch=-6)
    for l in v2.legs:
        l.rotation_euler = (0, R(-60), 0)
    v2.root.location = (0, 0, 1.0)
    v3 = spino('v3', loc=(0, 0, 0))                    # wading spino
    v4 = spino('v4', loc=(0, 0, 0), quad=True)        # quadruped
    for v in (v1, v2, v3, v4):
        v.root.parent = tt
        vs.append(v)
    return vs


def show_only(vs, idx, f):
    for i, v in enumerate(vs):
        for x in tree(v.root):
            key(x, 'hide_render', f, i != idx, 'CONSTANT')


def S_redo_morph(C):
    N = C.N
    tt = turntable_set()
    vs = spino_variants(tt)
    key(tt, 'rotation_euler', 0, (0, 0, R(-30)), 'LINEAR')
    key(tt, 'rotation_euler', N, (0, 0, R(150)), 'LINEAR')
    fa1 = C.word(0, 'again')
    fa2 = C.word(0, 'again', 2)
    switches = [(0, 2), (fa1, 3), (fa2, 1)]
    for w, idx in (('land', 0), ('swimming', 1), ('wading', 2), ('fours', 3)):
        switches.append((C.word(1, w) - 2, idx))
    for f, idx in switches:
        show_only(vs, idx, f)
        if f > 0:
            dust_burst(f'pf{f}', (0, 0, 3), f, 7, 1.0, 3, '#ffffff', f, 10)
            cam_shake_f = f
    for v in vs:
        blinks(v.eyes, 0, N, 3)
    cam = Cam(30)
    cam.at(0, (0, -24, 6), (0, 0, 3))
    cam.at(N, (0, -21, 5.5), (0, 0, 3))
    for f, idx in switches[1:]:
        cam.shake(f, 0.08, 6)


def S_redo_update(C):
    N = C.N
    tt = turntable_set('#1b2a40')
    sp = spino('sp', loc=(0, 0, 0.6), heading=-90)
    sp.eyes.lidk(0, 10)
    sp.eyes.look(0, 0)
    h = wp(sp.skull, 0)
    ring = empty('spin', (h.x, h.y - 0.6, h.z + 3.1))
    ring.rotation_euler = (R(90), 0, 0)
    dots = []
    for i in range(8):
        a = i / 8 * math.tau
        d = sphere(f'dot{i}', (math.cos(a) * 0.9, math.sin(a) * 0.9, 0), (0.16,) * 3, flat('dot', '#ffffff', 1.5), ring, 0)
        dots.append(d)
    fend = C.lines[0]['e']
    for k in range(0, fend, 3):
        for i, d in enumerate(dots):
            act = (k // 3) % 8
            s = 1.3 if i == act else (0.9 if i == (act - 1) % 8 else 0.55)
            key(d, 'scale', k, (s * 0.16 / 0.16,) * 3, 'CONSTANT')
    vis(ring, 0, fend + 2)
    hat = tophat('hat', sp.head, (0.6, 0, 0.55), 0.9)
    pop(hat, fend + 4, 0.9, 7)
    vis(hat, fend + 3)
    sp.eyes.blink(fend + 14, 10)
    sp.head_rot(fend + 4, pitch=0)
    sp.head_rot(fend + 10, pitch=6, roll=8)
    cam = Cam(40)
    cam.at(0, (h.x, h.y - 10.5, h.z + 1.3), (h.x, h.y, h.z + 1.8))
    cam.at(N, (h.x, h.y - 9.5, h.z + 1.3), (h.x, h.y, h.z + 1.8))


def cafe_people(seed=1):
    rnd = random.Random(seed)
    men = []
    for i, x in enumerate((-8, -3, 2, 7)):
        p = Person(f'man{i}', (x - 0.9, 1.5, 0.45), 0, coat=rnd.choice(['#4a6fa5', '#7a4a3a', '#5a7a4a', '#8a6a9a']),
                   pants='#3a3a44', skin_c=rnd.choice(['#c89a6a', '#b07a50', '#e0b088']), hair='#1e1612', moustache=True)
        for l in p.legs:
            l.rotation_euler = (0, R(-85), 0)
        p.body_piv.location = (0, 0, -0.4)
        p.blinks(0, 600, i)
        men.append(p)
        cyl(f'chair{i}', 0.3, 0.3, 0.45, (x - 0.95, 1.5, 0), toon('chair', '#6b4a32'), None, 0.02, 12)
    return men


def S_redo_cafe(C):
    N = C.N
    cafe()
    men = cafe_people()
    sci = Person('sci', (-12, -0.5, 0), 0, glasses=True, hat='helmet', hair=None)
    sci.blinks(0, N)
    stops = [(-8.9, int(N * .25)), (-3.9, int(N * .5)), (1.1, int(N * .75))]
    f = 0
    pos = -12
    for x, fs in stops:
        sci.walk(f, fs - 18, 14, 25)
        sci.place(f, (pos, -0.5, 0), 0, 'LINEAR')
        sci.place(fs - 18, (x + 0.9, -0.5, 0), 0)
        sci.place(fs - 12, (x + 0.9, -0.5, 0), 90)
        key(sci.body_piv, 'rotation_euler', fs - 12, (0, 0, 0))
        key(sci.body_piv, 'rotation_euler', fs - 6, (0, R(25), 0))
        key(sci.body_piv, 'rotation_euler', fs + 2, (0, R(25), 0))
        key(sci.body_piv, 'rotation_euler', fs + 6, (0, 0, 0))
        sci.head_rot(fs - 6, yaw=0, roll=12)
        sci.head_rot(fs + 4, yaw=0, roll=-12)
        sci.place(fs + 6, (x + 0.9, -0.5, 0), 0)
        f = fs + 6
        pos = x + 0.9
    for i, m in enumerate(men):
        m.head_rot(0, yaw=-90)
    cam = Cam(30)
    cam.at(0, (-10, -9.5, 2.6), (-8.5, 1, 1.3))
    cam.at(N, (2, -9.5, 2.6), (1.5, 1, 1.3))


def S_redo_shake(C):
    N = C.N
    cafe()
    sci = Person('sci', (-0.62, 0.27, 0), 0, glasses=True, hat='helmet', hair=None)
    man = Person('fh', (0.62, -0.27, 0), 180, coat='#7a4a3a', skin_c='#b07a50', hair='#1e1612', moustache=True)
    sci.blinks(0, N)
    man.blinks(0, N, 7)
    for p in (sci, man):
        p.arm(0, 1, 0, 78)
        for k in range(4):
            p.arm(4 + k * 4, 1, 0, 72 + (14 if k % 2 else -10))
    fb = C.word(0, 'worked')
    b = bone_prop('bone', (0, 0, 0), 1.4, sci.arms[0])
    b.location = (0, 0, -1.05)
    b.rotation_euler = (R(90), 0, 0)
    vis(b, fb)
    pop(b, fb, 1.0, 6)
    sci.arm(fb, 0, 0, 0)
    sci.arm(fb + 6, 0, 10, 175)
    sci.arm(fb + 6, 1, 0, 0)
    man.arm(fb + 6, 1, 0, 0)
    fs = C.word(0, 'science')
    rnd = random.Random(4)
    for i in range(40):
        c = box(f'conf{i}', (0.08, 0.08, 0.02), (rnd.uniform(-3, 3), rnd.uniform(-2, 1), 6),
                flat('conf' + str(i % 5), ['#ff4f6a', '#ffd23f', '#3fd0ff', '#7dff6a', '#c56aff'][i % 5]), None, 0)
        f0 = fs + rnd.randint(0, 10)
        key(c, 'location', f0, (c.location.x, c.location.y, 5))
        key(c, 'location', f0 + 50, (c.location.x + rnd.uniform(-1, 1), c.location.y, 0.1))
        key(c, 'rotation_euler', f0, (0, 0, 0))
        key(c, 'rotation_euler', f0 + 50, (rnd.uniform(0, 12), rnd.uniform(0, 12), 0))
        vis(c, f0)
    cam = Cam(32)
    cam.at(0, (1, -7, 1.8), (0, 0, 1.4))
    cam.at(N, (1, -6, 1.8), (0, 0, 1.5))


def S_redo_push(C):
    N = C.N
    cafe()
    sci = Person('sci', (0, 0, 0), -90, glasses=True, hat='helmet', hair=None)
    sci.head_rot(0, yaw=0)
    sci.head_rot(N, yaw=0, pitch=5)
    sci.blinks(0, N)
    s = bpy.data.objects['sun']
    key(s.data, 'energy', 0, 3.2)
    key(s.data, 'energy', N, 1.2)
    cam = Cam(40)
    cam.at(0, (0, -6, 1.85), (0, 0, 1.75))
    cam.at(N, (0, -2.6, 1.85), (0, 0, 1.82), 50)


# ============================================================ #1 BOMB
def museum_scene(skeleton=True):
    m = museum()
    sun(az=-30, el=60, strength=3.0)
    sk = Dino('skel', 'skeleton', color='#efe6cf', loc=(0, 0, 0.8), heading=0) if skeleton else None
    for x in (-5.5, 5.5):
        cyl(f'stand{x}', 0.06, 0.06, 2.6, (x * 0.4, 0, 0.8), toon('metal', '#555a60'), None, 0.02)
    return m, sk


def stromer(loc, heading):
    return Person('stromer', loc, heading, coat='#3f4b3f', pants='#2c2f2c', skin_c='#f0c49a', hair=None, moustache=True, glasses=True)


def S_bomb_museum(C):
    N = C.N
    m, sk = museum_scene()
    st = stromer((-6.5, -4, 0), 120)
    st.blinks(0, N)
    st.arm(0, 0, 10)
    st.arm(int(N * .5), 0, 30, 120)
    st.arm(int(N * .5) + 30, 0, 10)
    rnd = random.Random(2)
    for i in range(5):
        p = Person(f'vis{i}', (rnd.uniform(-10, 8), -5.5 - rnd.uniform(0, 2.5), 0), 90,
                   coat=rnd.choice(['#a5524a', '#4a6fa5', '#9a8a4a', '#6a4a7a']), hair=rnd.choice(['#2b1d14', '#7a5a3a', '#c9a060']),
                   height=rnd.uniform(0.8, 1.05))
        p.head_rot(0, pitch=-15)
        x0 = p.root.location.x
        p.walk(0, N, 16, 20)
        p.place(0, (x0, p.root.location.y, 0), 0, 'LINEAR')
        p.place(N, (x0 + 4, p.root.location.y, 0), 0, 'LINEAR')
        p.head_rot(0, yaw=60, pitch=-15)
        p.blinks(0, N, i)
    cam = Cam(26)
    cam.at(0, (-10, -20, 5), (0, 0, 4))
    cam.at(N, (4, -20, 5), (0, 0, 4))


def S_bomb_beg(C):
    N = C.N
    m, sk = museum_scene()
    st = stromer((-1.2, -6, 0), 0)
    di = Person('director', (1.2, -6, 0), 180, coat='#6b6e75', pants='#4a4c52', hair='#2a2a2a', height=1.05, belly=1.15)
    st.blinks(0, N)
    di.blinks(0, N, 5)
    # stromer pleads
    fb = C.word(0, 'begged')
    for k in range(10):
        f = fb + k * 6
        st.arm(f, 0, 30 + (30 if k % 2 else 0), 60)
        st.arm(f, 1, 30 + (0 if k % 2 else 30), 60)
    st.arm(fb + 64, 0, 10)
    st.arm(fb + 64, 1, 10)
    # director: crossed arms
    di.arm(0, 0, 46, 50)
    di.arm(0, 1, 46, 54)
    fn = C.word(1, 'said no')
    for k in range(5):
        di.head_rot(fn + k * 5, yaw=(18 if k % 2 else -18))
    di.head_rot(fn + 26, yaw=0)
    di.head_rot(fn + 26, yaw=0, pitch=-8)
    cam = Cam(32)
    cam.at(0, (0, -14, 2.2), (0, -6, 1.6))
    cam.cut(C.lines[1]['s'], (-2.4, -10.4, 1.9), (0.9, -6, 1.8), 40)
    cam.at(N, (-2.2, -10, 1.9), (0.9, -6, 1.85), 42)
    finish_cuts(cam, [C.lines[1]['s']])


def S_bomb_boom(C):
    N = C.N
    m, sk = museum_scene()
    s = bpy.data.objects['sun']
    fb = C.lines[0]['e'] - 6
    rnd = random.Random(1)
    for k in range(0, fb, 4):
        key(s.data, 'energy', k, 3.0 if rnd.random() > 0.35 else 0.8, 'CONSTANT')
    for i in range(12):
        f = rnd.randint(10, fb)
        dust_burst(f'cd{i}', (rnd.uniform(-8, 8), rnd.uniform(-4, 4), 15.5), f, 2, 0.25, 0.6, '#d8cdb8', i, 20)
    cam = Cam(28)
    cam.at(0, (8, -18, 4), (0, 0, 4))
    cam.at(fb, (6, -16, 4), (0, 0, 4))
    cam.at(N, (6, -16, 4), (0, 0, 4))
    flash_card(cam, fb, 12, hold=3)
    cam.shake(fb, 0.4, 14)
    vis(sk.root, 0, fb + 2)
    for i in range(16):
        dust_burst(f'smk{i}', (rnd.uniform(-6, 6), rnd.uniform(-2, 2), rnd.uniform(1, 4)), fb + 1, 3, 2.2, 5, '#8c837a', i, N - fb)
    key(s.data, 'energy', fb, 3.0, 'CONSTANT')


def pile_scene():
    m, sk = museum_scene(False)
    pm = toon('dust', '#cfc4ad')
    sphere('pile', (0, 0, 0.8), (3, 1.6, 0.8), pm, None, 0.05, 16)
    rnd = random.Random(2)
    for i in range(8):
        sphere(f'pb{i}', (rnd.uniform(-2.5, 2.5), rnd.uniform(-1, 1), 1.1), (0.5, 0.5, 0.4), pm, None, 0.03, 10)
    return m


def S_bomb_dust(C):
    N = C.N
    pile_scene()
    spine = empty('spinep', (0.4, 0, 1.4))
    cyl('spine', 0.1, 0.07, 3.0, (0, 0, 0), toon('bone', '#efe6cf', thresh=0.1), spine, 0.03, 10)
    ft = C.lines[0]['e'] + 6
    key(spine, 'rotation_euler', ft - 1, (0, R(-4), 0))
    key(spine, 'rotation_euler', ft + 3, (0, R(-12), 0))
    key(spine, 'rotation_euler', ft + 12, (0, R(-84), 0), 'LINEAR')
    key(spine, 'rotation_euler', ft + 15, (0, R(-78), 0))
    key(spine, 'rotation_euler', ft + 18, (0, R(-84), 0))
    rnd = random.Random(5)
    for i in range(8):
        p = puff(f'cs{i}', (rnd.uniform(-6, 6), rnd.uniform(-2, 3), rnd.uniform(1, 4)), 2.2, '#8c837a')
        key(p, 'scale', 0, (1.0,) * 3)
        key(p, 'scale', 45, (0.001,) * 3)
    cam = Cam(32)
    cam.at(0, (4.5, -12, 2.8), (0, 0, 1.5))
    cam.at(N, (3, -8.5, 2.3), (0, 0, 1.3))


def S_bomb_mop(C):
    N = C.N
    pile_scene()
    spine = empty('spinep', (0.4, 0, 1.4))
    spine.rotation_euler = (0, R(-84), 0)
    cyl('spine', 0.1, 0.07, 3.0, (0, 0, 0), toon('bone', '#efe6cf', thresh=0.1), spine, 0.03, 10)
    mop = empty('mop', (4.2, -1.2, 0.8))
    bucket = cyl('bucket', 0.45, 0.55, 0.7, (0, 0, 0), toon('bucket', '#9aa4ae'), mop, 0.03, 20)
    stick = empty('stickp', (0.9, 0, 0), mop)
    stick.rotation_euler = (0, R(-15), 0)
    cyl('stick', 0.05, 0.05, 2.6, (0, 0, 0.3), toon('stick', '#c49a5a'), stick, 0.02)
    for i in range(8):
        a = i / 8 * math.tau
        sphere(f'strand{i}', (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.18), (0.06, 0.06, 0.25), toon('mophead', '#f0ece0'), stick, 0.012, 8)
    pop(mop, 4, 1.0, 8)
    cam = Cam(32)
    cam.at(0, (4.5, -10.5, 2.3), (1.7, -0.3, 1.3))
    cam.at(N, (4.3, -8.8, 2.0), (2.2, -0.6, 1.6))


# ============================================================ ENDING
def S_end_montage(C):
    N = C.N
    void('#ffcf33', '#ffe066', f1=N)
    sun(az=-30, el=50)
    beats = [('ever', None), ('run', 'run'), ('float', 'float'), ('redesigned', 'redo'), ('blown', 'boom')]
    fr = [0] + [C.word(0, w) - 3 for w, _ in beats[1:]]
    cam = Cam(30)
    xs = [0, 40, 80, 120, 160]
    # beat 0: hero pose
    s0 = spino('m0', loc=(0, 0, -2.5), heading=-30)
    s0.head_rot(0, pitch=15)
    s0.eyes.lidk(0, 20)
    # beat 1: running legs
    s1 = spino('m1', loc=(40, 0, -2.5), heading=0)
    s1.walk(0, N, 4, 55, 0.12, 30)
    s1.eyes.lidk(0, 10)
    # beat 2: floating on side
    s2 = spino('m2', loc=(80, 0, -2.5), heading=0)
    roll_hips(s2, 0, 88, (80, 0, -2.5), 0)
    s2.walk(0, N, 10, 45, 0)
    s2.eyes.lidk(0, 40)
    # beat 3: redesign flicker
    tt = empty('tt3', (120, 0, -2.5))
    vs = spino_variants(tt)
    for k in range(0, N, 5):
        show_only(vs, (k // 5) % 4, k)
    # beat 4: skeleton + boom
    sk = Dino('m4', 'skeleton', color='#efe6cf', loc=(160, 0, -2.5), heading=-20)
    fbm = fr[4] + 8
    vis(sk.root, 0, fbm)
    dust_burst('mb', (161, 0, 1), fbm, 12, 1.5, 5, '#8c837a', 1, 30)
    for i, (x, f) in enumerate(zip(xs, fr)):
        p = (x + 2, -20, 2.5)
        l = (x + 1, 0, 1.8)
        if i == 0:
            cam.at(0, p, l)
        else:
            cam.cut(f, p, l)
        nxt = fr[i + 1] - 1 if i + 1 < len(fr) else N
        cam.at(nxt, (x + 2, -18.5, 2.5), l)
    finish_cuts(cam, fr[1:])
    flash_card(cam, fbm, 6)
    cam.shake(fbm, 0.3, 10)


def S_end_stage(C):
    N = C.N
    stage()
    sp = spino('star', loc=(0, 2, 1.2), heading=-62)
    fb = 6
    for k in range(3):
        f = fb + k * 30
        sp.body_rot(f, pitch=0)
        sp.body_rot(f + 8, pitch=-16)
        sp.body_rot(f + 20, pitch=0)
        sp.head_rot(f + 8, pitch=-18)
        sp.head_rot(f + 20, pitch=5)
    sp.eyes.lidk(0, 20)
    ft = C.word(0, 'mad') - 30
    rnd = random.Random(8)
    for i in range(9):
        f0 = ft + i * 5
        h = wp(sp.skull, f0 + 14)
        end = (h.x + rnd.uniform(-1.5, 1.5), h.y - 1.0, h.z + rnd.uniform(-2.5, 0.5))
        tomato(f'tom{i}', (rnd.uniform(-8, 8), -12, 1), end, f0, f0 + 14)
    fh = ft + 14
    sp.eyes.lidk(fh, 92)
    sp.eyes.lidk(fh + 30, 35)
    sp.head_rot(fh, pitch=5)
    sp.head_rot(fh + 4, pitch=0, roll=10)
    cam = Cam(30)
    cam.at(0, (0, -16, 3.2), (0, 2, 4.3))
    cam.at(N, (0, -14, 3.2), (0, 2, 4.4))


def S_end_hero(C):
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    sp = spino(loc=(0, -14, -2.1), heading=-20)
    sp.head_rot(0, pitch=10, yaw=-15)
    sp.head_rot(N, pitch=14, yaw=-20)
    sp.eyes.lidk(0, 20)
    sp.tail_wag(0, N, 40, 8)
    cam = Cam(24)
    cam.at(0, (9, -3.5, 0.2), (0.5, -14, 3.2))
    cam.at(N, (8.5, -5.0, 0.3), (1.5, -14.3, 3.4), 27)


def S_end_slap(C):
    N = C.N
    riverbank()
    sun(az=-150, el=40)
    sp = spino(loc=(0, -14, -2.1), heading=-20)
    sp.head_rot(0, pitch=14, yaw=-20)
    sp.eyes.lidk(0, 20)
    sp.tail_wag(0, N, 40, 8)
    cam = Cam(27)
    cam.at(0, (8.5, -5.0, 0.3), (1.5, -14.3, 3.4))
    cam.at(N, (8.3, -5.3, 0.3), (1.5, -14.3, 3.4))
    fh = 14
    slap(sp, fh, cam, side=1)
    sp.head_rot(fh + 24, pitch=-10, yaw=-25)
    sp.eyes.lidk(fh + 24, 45)
    black_card(cam, N - 8)
