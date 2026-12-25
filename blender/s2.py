from clips_head import *
from s1 import home, hold, upright


# ---------------------------------------------------------------- 3 bones
def p3a():
    st, o, fm = home(R0=.80, bites=((68, .30, .30), (150, .24, .20), (-4, .20, .24)), clear=6); d = penguin.Penguin(); v = View(33, 6, d.head); W0 = (.80, -.12, WL); sp = drops('dr', 46, W0, 24, .075, .028, .016, 22); rp = [river.ripples(.80, -.12, WL + .012 + .002 * k, [(.12, .02)], '#ffffff', .8, 1, 11 + k) for k in range(3)]
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); o.location.z = z; a = tk(f, (12, 0), (26, 1, 'l')); x = tk(f, (0, .10), (10, .30)) + .50 * a; h = .34 * math.sin(math.pi * min(1, a) * .82) if a > 0 else 0; dive = max(0, (a - .82) / .18); w = tk(f, (0, 0), (10, 4, 'l'))
        P(d, f, x, -.10, z + h - .62 * dive, hd=-34, walk=w if f < 10 else None, amp=22, legs=None if f < 10 else (-38, -30), p=10 * a, np_=tk(f, (0, 6), (10, 12), (14, -14)), hp=tk(f, (0, 8), (9, 20), (14, -8)), lid=tk(f, (0, .1), (9, -.1), (12, .98, 'l')), jaw=tk(f, (0, 4), (9, 14), (12, 2)), brow=1.5, ba=-16, fl=tk(f, (0, 30), (9, 60), (13, 150, 'b')), fr=tk(f, (0, 30), (9, 50), (13, 60)), fs=(0, tk(f, (9, 0), (13, 62))), sq=.10 * tk(f, (6, 0), (10, 1), (13, 0)), puff=1 + .10 * tk(f, (9, 0), (12, 1)), tie=6)
        sp(f)
        for k, r in enumerate(rp): t = max(0, f - 24 - 3 * k); r.scale = ((1 + t * .32,) * 3) if t > 0 else (Z,) * 3
        v(f, tk(f, (0, (.20, -1.72, .48)), (31, (.52, -1.62, .34))), tk(f, (0, (.26, 0, .32)), (31, (.62, 0, .14))), 33, shake=.007 * abs(hit(f, 24, 1, 7)))
    return step
FLOOR = -1.9
def seabed(z=FLOOR, seed=2):
    n = 90; V, C_ = [], []; A, B = C3('#d8c79a'), C3('#6f8f8a')
    for j in range(n + 1):
        for i in range(n + 1): x, y = (i / n * 2 - 1) * 9, -4 + 16 * (j / n) ** 1.5; q = noise.noise(Vector((x * .5, y * .5, seed))); V.append((x, y, z + .10 * q * min(1, abs(x) + abs(y)) + .012 * math.sin(y * 26 + 4 * noise.noise(Vector((x, y, 3)))))); C_.append(mix(A, B, .5 + q))
    o = raw('terrain_bed', V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], C_, vmat('sandv', rough=.9, spec=.1, fine=.4, fscale=60), None); g = random.Random(seed)
    for k in range(9): x = g.choice((-1, 1)) * g.uniform(.7, 2.6); r = g.uniform(.12, .38); q = stone(f'con_st{k}', r, ('#5f7f86', '#2c4a58'), k); q.location = (x, g.uniform(.6, 4), z + r * .3)
    for k in range(16):                                                                                  # sea weed
        x, y = g.choice((-1, 1)) * g.uniform(.55, 2.4), g.uniform(.4, 3.5); h = g.uniform(.4, 1.1); e = empty(f'mv_wd{k}', (x, y, z)); t = limb(f'{e.name}m', [(.05 * math.sin(i * 1.3 + k), 0, h * i / 5) for i in range(6)], [(.030 * (1 - i / 6) + .004, .006) for i in range(6)], vmat('weedv', rough=.5, spec=.3, trans=.2), e, seg=10); paint(t, lambda p: mix(C3('#1f6a4a'), C3('#7fc05a'), p.z / h)); WEED.append((e, k))
    return o
WEED = []
def sway(f):
    for e, k in WEED: e.rotation_euler = (0, R(9 * math.sin(f * .09 + k)), 0)
def p3b():
    WEED.clear(); S = 2.2; st = ice.under(surf=S, rays_=8); seabed(); d = penguin.Penguin(); x = props.XRay(d); v = View(33, 0); T0 = 74; ZF = FLOOR + .02; zy = lambda f: tk(f, (32, S - .42), (36, 1.62, 'out'), (T0, ZF, 'l')) if f < T0 else ZF; tr = Trail('bt', 46, lambda t: (0, 0, zy(t) + .55), 32, 88, .045, .08, .028); pf = Puff('sd', 16, (0, 0, ZF), T0, .10, .42, '#d8cfae', up=.22, life=20); eyel((.5, -1.2, -1.0), 9, (.8, .95, 1), .8, (75, 0, 20))
    def step(f):
        st(f); sway(f); z = zy(f); on = 40 <= f < 70 and f not in (41, 43); x.show(on); x.hollow([0] * 5); j = hit(f, T0, 1, 10, 1.3); s_ = min(1, (f - 32) / 8)
        P(d, f, 0, 0, z, hd=-62 + 10 * math.sin(f * .1), sq=.20 * max(0, j), r=6 * math.sin(f * .21) * (f < T0), legs=(8 * math.sin(f * .5), -8 * math.sin(f * .5)) if f < T0 else None, fl=tk(f, (32, 165), (42, 150), (70, 140), (T0 + 2, 26)), fb=12, fs=0, lid=tk(f, (32, .95), (38, .95), (42, -.35, 'b'), (66, -.2), (T0 + 1, .98, 'l'), (T0 + 7, .55)), jaw=tk(f, (32, 3), (44, 16), (66, 12), (T0 + 4, 2)), brow=tk(f, (32, 0), (42, 2.4), (76, 0)), ba=tk(f, (40, -16), (78, 4)), np_=tk(f, (40, 0), (48, 14), (62, 8), (T0, -8)), hp=tk(f, (40, 0), (48, 18), (62, 0), (80, 4)), gp=tk(f, (40, 0), (48, 24), (60, 10), (72, 0)), puff=1.08, ew=1.08)
        tr(f, S - .02); pf(f); c = tk(f, (32, z + .1), (40, z + .28), (T0 - 6, z + .30), (T0 + 2, ZF + .30)); v(f, (.10, tk(f, (32, -1.95), (50, -1.55), (74, -1.75), (90, -1.50)), c + tk(f, (32, -.42), (46, .05), (74, .20), (90, .10))), (.0, 0, c), 33, shake=.012 * abs(j))
    return step
POPS = (94, 99, 104, 109, 114)
def p3c():
    WEED.clear(); S = 2.2; st = ice.under(surf=S, rays_=6, bubbles=40); seabed(); d = penguin.Penguin(); x = props.XRay(d); v = View(35, 0); ZF = FLOOR + .02; tr = Trail('bt', 30, lambda t: (0, 0, ZF + .3 + max(0, t - 116) * .02), 92, 126, .05, .16, .024, 5); eyel((.5, -1.2, -1.0), 9, (.8, .95, 1), .8, (75, 0, 20)); s_ = [Stars(f'sk{k}', 7, t, .030, .26, 8, '#fff2a0', k) for k, t in enumerate(POPS)]; at = ((.0, -.12, .07), (0, -.12, .15), (0, -.14, .28), (.13, -.1, .24), (0, -.13, .47))
    def step(f):
        st(f); sway(f); x.show(True); x.hollow([min(1, max(0, (f - t) / 5)) for t in POPS]); n = sum(f >= t for t in POPS); j = sum(hit(f, t, 1, 5, 1.6) for t in POPS); up = tk(f, (113, 0), (126, 1, 'in')); z = ZF + 1.15 * up + .01 * n; k = 1 + .035 * n
        P(d, f, 0, 0, z, hd=-70, sq=-.05 * j, hr=5 * j, r=4 * j, fl=30 + 9 * n + 10 * j, fb=5 * j, lid=tk(f, (90, .5), (95, 0), (113, -.1), (118, -.5, 'b')), jaw=tk(f, (90, 2), (95, 9), (112, 7), (117, 26, 'b')), brow=tk(f, (90, 0), (96, 1.4), (118, 2.6)), ba=-10, gp=tk(f, (90, 22), (108, 18), (114, 0)), hp=tk(f, (90, 16), (108, 10), (114, 0), (120, -14)), puff=k, ew=1.06, legs=(-14 * up, -14 * up)); [q(f, (a[0], a[1], z + a[2])) for q, a in zip(s_, at)]; tr(f, S - .02)
        v(f, tk(f, (90, (.12, -1.28, ZF + .34)), (113, (.02, -1.08, ZF + .34)), (126, (.02, -1.35, ZF + .80))), tk(f, (90, (0, 0, ZF + .30)), (113, (0, 0, ZF + .32)), (126, (0, 0, ZF + .98))), 34)
    return step
def balloon(d, f, z, **k): P(d, f, **{**dict(z=z, puff=1.42, fl=74, fb=8, sq=0, legs=(-16 + 5 * math.sin(f * .3), -16 - 5 * math.sin(f * .3)), hd=-62), **k})
def p3d():
    st, o, fm = home(R0=.80, bites=((68, .30, .30), (150, .24, .20), (-4, .20, .24)), clear=6, seed=6); d = penguin.Penguin(); c, l = props.suitcase(s=1.12); c.location = (-.12, .0, 0); c.rotation_euler = (0, 0, R(9)); v = View(33, 6, d.head); sp = drops('dr', 60, (.62, -.10, WL), 128, .085, .032, .018, 24); rp = tube('mv_rope', [(0, 0, 0), (0, 0, 1)], [.006, .006], pbr('rope', '#e5432e', rough=.6), None, 8)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); o.location.z = z; u = tk(f, (127, 0), (136, 1, 'out')); x = tk(f, (127, .62), (140, .02)); hz = -.62 + 1.14 * u - .10 * tk(f, (136, 0), (142, 1)) + .05 * math.sin((f - 136) * .22) * (f > 136); b = tk(f, (127, 1.05), (134, 1.05), (140, 1.46, 'b')); go = tk(f, (156, 0), (171, 1, 'in')); y = -.02 - 1.42 * go; hz += .015 * go
        P(d, f, x - .05 * go, y, z + hz, hd=-62 - 24 * go + 16 * math.sin(f * .12), p=-4 * go, r=6 * math.sin(f * .2), puff=b, fl=74 + 10 * math.sin(f * .5), fb=8, legs=(-16 + 8 * math.sin(f * .4), -16 - 8 * math.sin(f * .4)), lid=tk(f, (127, .98), (133, .95), (137, -.4, 'b'), (150, .0), (154, .3)), jaw=tk(f, (127, 2), (138, 18), (146, 4), (156, 3)), brow=tk(f, (136, 0), (140, 2.2), (152, 1)), ba=-8, smile=tk(f, (146, 0), (152, .5)), hp=tk(f, (136, 0), (142, 14), (150, -4)), gp=tk(f, (137, 0), (142, 26), (150, 0)), ew=1.05, tie=10 * math.sin(f * .3), hr=8 * math.sin(f * .17))
        sp(f); upd(); a = Vector((c.location.x, 0, z + .205)); c.location.z = z + .02 * abs(hit(f, 140, 1, 10, 1)); q = W(d.legs[1][1], (0, 0, -.02)); g = q - a; rp.location = a; rp.scale = (1, 1, max(.01, g.length)) if f > 134 else (Z,) * 3; rp.rotation_euler = g.to_track_quat('Z', 'Y').to_euler()
        v(f, tk(f, (126, (.30, -1.95, .40)), (142, (.06, -1.95, .52)), (172, (.03, -1.72, .66))), tk(f, (126, (.42, 0, .24)), (138, (.06, 0, .52)), (156, (.02, 0, .56)), (172, (.0, 0, .66))), 33)
    return step


# ---------------------------------------------------------------- 4 the ring finger
def p4a():
    st, o, fm = home('gold', R0=.80, bites=((68, .30, .30), (150, .24, .20), (-4, .20, .24)), clear=6, seed=9); d = penguin.Penguin(); v = View(33, 6, d.head); eyel((-.7, -1.6, 1.0), 6, (1, .9, .75), .6, (60, 0, -25))
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); o.location.z = z; bk = tk(f, (0, 1), (13, 0, 'out')); y = -1.42 * bk; pd = tk(f, (8, 0), (13, 1), (28, 1), (33, 0)); w = f * .85; det = tk(f, (33, 0), (38, 1)); hz = .46 + .045 * math.sin(f * .16)
        P(d, f, .03 * math.sin(f * .3), y, z + hz, hd=-86 + 26 * tk(f, (0, 0), (14, 1)) + 12 * math.sin(f * .1), p=16 * pd, r=5 * math.sin(f * .2), puff=1.46 - .10 * det, fl=78 + 34 * pd * math.sin(w), fr=78 + 34 * pd * math.sin(w + math.pi), fs=(40 * pd * math.cos(w), 40 * pd * math.cos(w + math.pi)), fb=8, legs=(-16 + 34 * pd * math.sin(w), -16 - 34 * pd * math.sin(w)), lid=tk(f, (0, .1), (14, .0), (30, .55), (36, .15)), jaw=tk(f, (0, 3), (12, 12), (28, 3), (36, 9), (46, 14)), ba=tk(f, (10, 8), (28, -8), (36, 20)), brow=tk(f, (28, 0), (32, -.5), (38, 1)), gy=tk(f, (8, 0), (13, -26), (20, 26), (27, 0)), gp=tk(f, (26, 0), (30, 22), (36, 0)), hp=tk(f, (26, 0), (30, 14), (37, -8)), tie=8 * math.sin(f * .3), hr=6 * math.sin(f * .2)); m = o
        v(f, tk(f, (0, (.0, -1.72, .66)), (14, (.16, -1.72, .62)), (32, (-.20, -1.55, .64)), (55, (.06, -1.24, .74))), tk(f, (0, (0, 0, .66)), (30, (0, 0, .62)), (55, (0, 0, .76))), 33)
    return step
def rise(f, t0=0): return .16 + .02 * math.sin(f * .16)
def wp(d, f, x=0, y=0, z=0, wl=None, wr=None, w=None, **k):
    d.W.set(wl, wr, **(w or {})); P(d, f, x, y, z, **k)
def p4b():
    st, o, fm = home('gold', R0=1.0, bites=((68, .30, .30), (150, .24, .20)), clear=6, seed=9); d = Wing(); v = View(36, 7); eyel((-.7, -1.6, 1.0), 6, (1, .9, .75), .6, (60, 0, -25)); s1, s2 = Stars('sa', 6, 82, .026, .20, 9, '#ffe36a', 1), Stars('sb', 9, 56, .035, .3, 9, '#ffe36a', 4)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); o.location.z = z; g = tk(f, (81, 0), (84, .12, 'b'), (88, .12), (100, 1, 's')); k = pumps(f, .55, (57, 1.0)); d.W.e.scale = (.16 * k,) * 3; wg = 5 * math.sin(f * .9) * (f < 81)
        wp(d, f, -.20, .10, z, dict(short=1 - g, spread=g), dict(short=1), hd=-150, ny=22, hy=tk(f, (55, 20), (62, 44), (100, 40)), hp=tk(f, (55, 0), (64, 4)), r=2 * math.sin(f * .2), gy=tk(f, (57, 0), (62, 22), (84, 22), (100, 30)), lid=tk(f, (55, .3), (60, -.2, 'b'), (80, .1), (84, -.45, 'b')), jaw=tk(f, (55, 4), (62, 12), (76, 4), (86, 24)), brow=tk(f, (56, 0), (62, 1.8), (76, .8), (85, 2.6)), ba=-6, smile=tk(f, (64, 0), (72, .5), (82, 0)), sq=.06 * hit(f, 57, 1, 9))
        d.W.e.rotation_euler = (0, 0, R(wg * .5)); p = wingpt(d.W, 1, lambda: quetz.spread(-20, 0, 0, .05, .06), quetz.IK); s1(f, (p.x, p.y - .06, p.z)); s2(f, (0, -.2, .35 + z)); v(f, tk(f, (55, (.02, -1.42, .52)), (66, (.06, -1.12, .52)), (84, (.06, -1.08, .52)), (101, (-.02, -1.46, .50))), tk(f, (55, (-.06, 0, .36)), (66, (-.04, 0, .37)), (101, (-.02, 0, .36))), 33)
    return step
def p4c():
    st, o, fm = home('gold', R0=1.0, bites=((68, .30, .30), (150, .24, .20)), clear=6, seed=9); d = Wing(); v = View(28, 7, d.head); eyel((-.7, -1.6, 1.0), 6, (1, .9, .75), .6, (60, 0, -25)); pf = Puff('sn', 14, (0, .05, .02), 112, .08, .5, '#ffffff', up=.12, life=14)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); o.location.z = z; fl_ = tk(f, (101, 0), (107, 1), (113, -1, 'in'), (120, .15, 'out'), (130, 0)); w = dict(spread=1 - abs(fl_), up=max(0, fl_), down=max(0, -fl_)); h = .10 * math.sin(math.pi * tk(f, (112, 0), (121, 1, 'l')))
        wp(d, f, 0, 0, z + h, w=w, hd=-90 + 8 * math.sin(f * .15), cp=-10, np_=-6, hp=tk(f, (101, -4), (112, -14), (124, -6)), lid=tk(f, (101, 0), (110, .45), (124, .35)), smile=.6, jaw=tk(f, (101, 16), (108, 4), (116, 12), (126, 5)), brow=1.4, gy=0, legs=(-14, -14) if h > .01 else None, sq=.08 * hit(f, 121, 1, 7)); pf(f)
        v(f, tk(f, (101, (.10, -2.30, .30)), (130, (-.05, -2.05, .26))), (.0, 0, .46 + h * .5), 28, roll=2)
    return step
def p4d():
    st, o, fm = home('gold', R0=1.0, bites=((68, .30, .30), (150, .24, .20)), clear=6, seed=9); d = Wing(); v = View(36, 5.6); eyel((.5, -1.4, .9), 6, (1, .9, .75), .6, (60, 0, 20)); r, tg = props.ring(s=1.25); s1 = Stars('sa', 10, 140, .030, .20, 10, '#fff6c0', 1); cp = quetz.spread()[0]; n = len(cp) - 1
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); o.location.z = z; sg = tk(f, (140, 0), (146, 1)); wp(d, f, -.34, .72, z, w=dict(spread=1 - .16 * sg, down=.16 * sg), hd=-138, ny=16, hy=tk(f, (130, 30), (150, 36), (162, 40)), hp=tk(f, (130, -4), (146, 6), (160, -2)), hr=tk(f, (146, 0), (156, 12)), gy=tk(f, (130, 20), (150, 24)), lid=tk(f, (130, .2), (140, -.1), (146, -.5, 'b'), (160, -.3), (168, .2)), jaw=tk(f, (130, 8), (146, 24, 'b'), (160, 18), (170, 4)), brow=2, ba=tk(f, (140, 0), (150, -20)), ew=1 + .14 * sg, tie=0)
        q = tk(f, (128, 1.05), (141, .80, 'out')); fi = quetz.IK + (n - quetz.IK) * min(1, q); a = int(fi); pose = lambda: [[Vector(x) * (1 - .16 * sg) + Vector(y) * .16 * sg for x, y in zip(cp, DN)]]; p, p2 = wingpt(d.W, 1, pose, a), wingpt(d.W, 1, pose, max(quetz.IK, a - 2)); p = p + (p - p2) * (fi - a) / 2 + (p - p2).normalized() * max(0, q - 1) * 3; dr = (p - p2).normalized(); r.location = p; r.rotation_euler = (0, -math.asin(max(-1, min(1, dr.z))), math.atan2(dr.y, dr.x)); r.rotation_euler.rotate_axis('Z', R(-46)); tg.scale = (1.55,) * 3; tg.rotation_euler = (R(16 * math.sin(f * .45) * math.exp(-max(0, f - 141) * .06)), 0, R(46) - math.atan2(dr.y, dr.x)); s1(f, (p.x, p.y - .05, p.z + .1))
        F_ = W(d.head, (.02, 0, .0)); G = Vector(p) + Vector((-.01, 0, .02)); wr = tk(f, (130, 0), (141, 1), (153, 1), (163, .22), (179, .12)); L_ = F_.lerp(G, wr); D_ = tk(f, (130, .86), (141, .88), (153, .78), (163, 1.10), (179, .88)); v(f, (L_.x + tk(f, (130, .10), (150, -.12), (179, .10)), L_.y - D_, L_.z + tk(f, (130, .02), (141, .05), (153, .03), (179, .06))), (L_.x, L_.y, L_.z - tk(f, (130, .05), (141, .15), (153, .15), (163, .07), (179, .06))), 33)
    return step
DN = quetz.spread(-34, -6, 16, .30)[0]
