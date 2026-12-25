from clips_head import *


# ---------------------------------------------------------------- 3 bone skin
def t3a():
    stage('noon', clear=2.4); r = goat.Rex(); d = turtle.Turtle(); v = View(30, 7, None); X(r, 0, -1.0, .5, 0, s=2.2, hd=-28, np_=14, hp=6, jaw=8, idle=0); H = W(r.head, (.352, 0, -.052)); fo = empty('mv_foc'); v.c.cam.data.dof.focus_object = fo
    def st(f):
        sw = 24 * math.sin((f - 3) * .42) * tk(f, (0, 1), (32, .75)); g = tk(f, (0, 1), (8, 0)); X(r, f, -1.0, .5, 0, s=2.2, hd=-28, np_=14 + 4 * math.sin(f * .3), hp=6 + 4 * math.sin(f * .42), hr=.18 * sw, jaw=8, lid=tk(f, (0, .2), (14, .5), (20, .5)), look=-18, lp=20, cr=8, al=60 + 14 * math.sin(f * .8), ar=60 - 14 * math.sin(f * .8)); m = W(r.head, (.352, -.012, -.052))
        T(d, f, 0, 0, 0, roll3=(0, 90 + sw * .8, -14), ny=-34, hy=-44, hp=tk(f, (0, -20), (12, 4)), lid=tk(f, (0, .0), (10, .5), (20, .55)) + blink(f, 22), brow=.6, ba=12, gy=-8, jaw=tk(f, (0, 14), (10, 3)), legs=[14 * math.sin(f * .7 + 1.7 * k) for k in range(4)], cap_=40, tail=0, idle=.4); lock(d.root, d.tail, m, (-.060, 0, -.018)); h = W(d.head); fo.location = h
        v(f, tk(f, (0, off(H, .12, -1.45, -.10)), (32, off(H, .05, -1.22, -.12))), tk(f, (0, off(H, -.08, 0, -.06)), (32, off(H, -.03, 0, -.15))), 31)
    return st
def t3b():
    stage('noon', clear=2.0); d = turtle.Turtle(); v = View(33, 6, d.shell); sp = Splash('sk', 34, emission('spark_nofog', '#fff0b0', 3), (.1, -.12, .16), 45, .016, .020, .006, .0008, floor=0, life=16); T(d, 0, 0, 0, 0, hd=-46, idle=0)
    def st(f):
        J = [hit(f, a, 1, 7, 1.5) for a in (41, 46, 51, 56, 61)]; j = sum(J); T(d, f, 0, 0, 0, hd=-46, sq=.07 * j, r=3 * J[1] - 3 * J[2], hy=tk(f, (36, 6), (42, -30, 'b'), (49, -34), (54, 26, 'b'), (62, 20)), hp=tk(f, (36, 0), (42, 14), (54, 12), (62, -6)), ny=tk(f, (42, -16), (54, 16)), lid=tk(f, (32, .5), (40, .6), (43, -.5, 'b'), (56, -.2), (62, .3)), ew=1 + .10 * abs(J[0] + J[3]), jaw=tk(f, (40, 3), (43, 18, 'b'), (52, 6), (60, 14)), brow=tk(f, (40, .2), (43, 1)), ba=-10, gy=tk(f, (42, -14), (54, 14)), legs=(0, 0, 0, 0), knees=(0, 0, 0, 0), tail=30 * J[4], cap_=14 * j)
        bony(d, f, 40, 1.0); sp(f, W(d.neck, (.05, -.04, .03))); v(f, tk(f, (32, (.34, -1.02, .30)), (66, (.22, -.92, .36))), tk(f, (32, (.06, 0, .19)), (66, (.07, 0, .20))), 37, shake=.004 * abs(j))
    return st
def bigface(cl=2.0, hd=-70, **k):
    stage('noon', clear=cl); d = turtle.Turtle(); bony(d, 0); T(d, 0, 0, 0, 0, hd=hd, idle=0); return d, W(d.head)
def t3c():
    d, H = bigface(); v = View(46, 4, d.head); sp = [Puff(f'pq{k}', 6, (0, 0, 0), t, .010, .06, '#e8dcc0', up=.02, life=8, seed=k) for k, t in enumerate((76, 86))]
    def st(f):
        a, b = tk(f, (71, 0), (76, 1, 'in')), tk(f, (81, 0), (86, 1, 'in')); j = hit(f, 76, 1, 8, 1.5) + hit(f, 86, 1, 8, 1.5); T(d, f, 0, 0, 0, hd=-70, hr=tk(f, (66, 0), (76, -7), (86, 7), (94, 0)) + 2 * j, hp=2 + 2 * j, hy=2, lid=(tk(f, (71, .25), (76, 1, 'in')), tk(f, (81, .25), (86, 1, 'in'))), shut=(tk(f, (66, 0), (70, 1)), tk(f, (66, 0), (70, 1))), gy=tk(f, (72, 0), (75, -16), (80, -16), (82, 0)), brow=(tk(f, (70, 0), (74, .8)), tk(f, (78, 0), (83, .8))), jaw=3 + 5 * abs(j), cap_=10 * j, idle=.4); bony(d, f)
        for q, s in zip(sp, (0, 1)): q(f, off(W(d.hd['eyes'][s], (.02, 0, -.028)), 0, -.03, 0))
        v(f, tk(f, (66, off(H, .16, -.92, .04)), (95, off(H, .02, -.80, .02))), off(H, .015, 0, .012), 47, shake=.004 * abs(j))
    return st
def bug():
    """Fat little beetle with wings."""
    e = empty('mv_bug'); BD = pbr('bugb', '#d8342a', rough=.2, spec=.6); K = pbr('bugk', '#1a1214', rough=.4); sphere('mv_bgb', (0, 0, 0), (.0135, .011, .010), BD, e, 24); sphere('mv_bgh', (.0125, 0, .001), (.0065, .007, .006), K, e, 18); [sphere(f'mv_bge{s}', (.0170, .0040 * s, .0035), (.0030,) * 3, pbr('bugw', '#ffffff', rough=.2, emit='#ffffff', emit_s=.3), e, 14) for s in (1, -1)]; [sphere(f'mv_bgq{s}', (.0193, .0040 * s, .0035), (.0014,) * 3, K, e, 10) for s in (1, -1)]; w = []
    for i, (x, y) in enumerate(((.004, .006), (-.005, .006), (.004, -.006), (-.005, -.006))): sphere(f'mv_bgs{i}', (x, y, .0062), (.0026, .0026, .0016), K, e, 10)
    for s in (1, -1): p = empty(f'mv_bgw{s}', (-.001, .003 * s, .008), e); sphere(f'mv_bgwm{s}', (-.004, .012 * s, 0), (.007, .014, .0008), pbr('bugwing', '#dff0ff', rough=.1, alpha=.45), p, 16); w.append(p)
    return e, w
def t3d():
    d, H = bigface(); v = View(52, 4, d.head); e, w = bug(); a0 = W(d.hd['eyes'][0], (.034, -.004, .004)); st_ = Stars('sb', 6, 120, .012, .07, 8)
    def st(f):
        sh = tk(f, (95, 1), (102, .28), (114, .22), (119, 1, 'in'), (128, 1), (134, .4)); j = hit(f, 120, 1, 9, 1.4); T(d, f, 0, 0, 0, hd=-70, lid=(sh, sh), shut=1, gy=tk(f, (102, 0), (108, 14), (116, 6)), gp=tk(f, (104, 0), (110, -8), (117, 2)), brow=(tk(f, (104, .5), (112, -.3)), tk(f, (104, .5), (112, -.3))), ba=10, hp=2 * j, hr=2 * j, jaw=2, idle=.4, cap_=8 * j); bony(d, f); u = tk(f, (100, 0), (120, 1, 'l')); q = u * u
        p = Vector(off(a0, .16, -.30, .10)).lerp(Vector(a0), q) + Vector((.020 * math.sin(f * .9), 0, .018 * math.cos(f * .7))) * (1 - u)
        if f >= 120: k = f - 120; p = Vector(a0) + Vector((.0, -.004, -.0004 * max(0, k - 4) ** 2.1))
        e.location = p; e.rotation_euler = (0, R(tk(f, (119, 10), (121, 70))), R(118)); e.scale = ((1 if f < 120 else 1 - .3 * max(0, j)), 1 + .25 * abs(j), 1) if f > 100 else (Z,) * 3; st_(f, off(a0, 0, -.03, .01))
        for s, o in zip((1, -1), w): o.rotation_euler = (R(s * (20 + 45 * math.sin(f * 2.3)) if f < 120 else s * -30), 0, 0)
        v(f, tk(f, (95, off(H, .10, -.88, .03)), (122, off(H, .05, -.66, .03)), (140, off(H, .05, -.62, .03))), tk(f, (95, off(H, .01, 0, .012)), (122, off(H, .022, 0, .022))), 50, shake=.003 * abs(j))
    return st


# ---------------------------------------------------------------- 4 he grows
def t4a():
    stage('noon', clear=2.4); r = goat.Rex(); d = turtle.Turtle(); bony(d, 0); v = View(36, 6, None); X(r, 0, -.75, .55, 0, s=2.2, hd=-34, np_=10, hp=2, jaw=24, idle=0); H = W(r.head, (.26, 0, -.05)); v.c.cam.data.dof.focus_object = d.head
    def st(f):
        c = max(0, math.sin((f - 12) * .75)) * tk(f, (11, 0), (13, 1), (27, 1), (31, 0)); X(r, f, -.75, .55, 0, s=2.2, hd=-34, np_=10, hp=2 - 3 * c, jaw=27 - 6 * c, lid=tk(f, (0, .3), (14, .75), (26, .75), (32, .3)), look=-10, lp=10, al=30, ar=30, hr=4 * math.sin(f * .37)); m = W(r.jaw, (.245, 0, .000)); T(d, f, *m, hd=-34, s=.95, p=4, drop=.28, legs=(0, 0, 0, 0), ny=-14, hy=tk(f, (0, -20), (10, -34), (22, -20)), lid=tk(f, (0, .3), (12, .5)) + blink(f, 8, 24), shut=1, jaw=3, brow=.2, sq=.07 * c, gy=tk(f, (0, 0), (10, -14), (22, 12)), cap_=8 * c)
        v(f, tk(f, (0, off(H, .34, -1.75, .06)), (33, off(H, .28, -1.45, .02))), off(H, -.02, 0, .02), 34, shake=.004 * c)
    return st
def t4b():
    stage('noon', clear=2.8); r = goat.Rex(); d = turtle.Turtle(); bony(d, 0); g = turtle.Anky(); v = View(27, 8, None); pf = [Puff('pa', 20, (.38, .15, 0), 57, .15, .85, '#f0dcb2', up=.16, life=17), Puff('pb', 22, (.35, 0, 0), 76, .10, 1.15, '#e4d09c', up=.16)]; rr = random.Random(2); pb = [(sphere(f'mv_pb{k}', (0, 0, -9), (.022 * rr.uniform(.6, 1.5),) * 3, pbr('pebm', '#a58a63', rough=.9), None, 12), rr.uniform(-1.3, 1.5), rr.uniform(-1.0, .1), rr.uniform(.12, .34)) for k in range(16)]
    def st(f):
        J = [hit(f, a, 1, 11, 1.2) for a in (41, 49, 58, 67, 76)]; big = f >= 61
        def rex(f): dn = tk(f, (40, 0), (49, .62)); up = tk(f, (49, 0), (56, 1, 'out'), (80, 1.3)); X(r, f, -1.05 - .45 * up, .55 + .3 * up, 0, s=2.2, hd=-22, p=34 * dn - 49 * min(1, up), np_=10 + 34 * dn - 47 * up, hp=2 + 6 * dn - 8 * up, jaw=tk(f, (33, 22), (41, 40, 'b'), (49, 62, 'b'), (57, 70), (66, 30), (74, 44)), lid=tk(f, (40, .3), (42, -.5), (58, -.6)), ew=tk(f, (40, 1), (42, 1.15, 'b'), (49, 1.35, 'b'), (66, 1.2)), cr=tk(f, (40, 6), (48, 26), (64, 10)), look=0, al=60 + 30 * math.sin(f * 1.3), ar=60 - 30 * math.sin(f * 1.3), legs=(-20 * up, 14 * up))
        rex(min(f, 49)); m = W(r.jaw, (.20, 0, .0)); rex(f); u = min(1, max(0, (f - 49) / 9)); a = math.sin(math.pi * u); m = (m[0] + (.36 - m[0]) * u, m[1] + (.15 - m[1]) * u - .30 * a, m[2] * (1 - u * u) + .10 * a); fl = (1 - u) * (u > 0)                                     # too big for the mouth: he pops out and falls
        s_ = pumps(f, .92, (41, 1.45), (49, 2.1)); T(d, f, *m, hd=-22 - 36 * u, s=s_ if not big else Z, p=18 * tk(f, (40, 0), (49, .62)) * (1 - u) - 26 * a, r=16 * a, drop=.28 * (1 - u), legs=tuple(38 * fl * math.sin(f * 1.7 + k * 1.6) for k in range(4)), lid=tk(f, (33, .5), (41, -.5), (47, .3), (49, -.6)), shut=1, jaw=tk(f, (40, 3), (42, 16, 'b')), hy=tk(f, (33, 10), (44, -30)), brow=.8, sq=.10 * (J[0] + J[1]) + .22 * max(0, J[2]), cap_=14 * (J[0] + J[1]) + 20 * a)
        S = pumps(f, .60, (67, .79), (76, 1.0)); T(g, f, .36, .15, 0, hd=-58, s=S if big else Z, sq=.10 * (J[2] + J[3]) + .09 * J[4], drop=.10 * max(0, J[4]), hy=tk(f, (58, -20), (70, -20), (80, -8)), ny=-8, hp=tk(f, (58, 0), (64, -10), (75, -12), (78, 14), (83, 4)), lid=tk(f, (58, -.4), (66, .3), (68, -.5), (77, .9), (82, .45)), jaw=tk(f, (58, 16), (65, 3), (68, 14), (76, 3)), brow=.7, tail=20, legs=(0, 0, 0, 0), cap_=16 * sum(J[2:])); g.setclub(Z, Z)
        [p(f) for p in pf]; t = f - 76
        for o, x, y, h in pb: o.location = (x, y, .02 + (max(0, h * 4 * (t / 9) * (1 - t / 9)) if 0 <= t < 9 else 0))
        j = sum(abs(x) for x in J); v(f, tk(f, (33, (.35, -2.45, 1.25)), (49, (.35, -2.75, 1.15)), (58, (.35, -3.0, 1.0), 'out'), (83, (.30, -3.35, .90))), tk(f, (33, (-.12, .2, 1.42)), (49, (-.02, .2, 1.20)), (57, (.05, .2, .95)), (62, (.28, .2, .70), 'out'), (83, (.32, .2, .62))), tk(f, (33, 30), (58, 27)), shake=.020 * j + .035 * abs(J[4]))
    return st
def t4c():
    stage('noon', clear=2.8); g = turtle.Anky(); g.setclub(Z, Z); v = View(30, 8, None); fr, dr, L_ = fridge(); fr.rotation_euler = (0, 0, R(14)); pf = Puff('pf', 14, (-.52, -.55, 0), 92, .06, .42, '#e4d09c', up=.10); gl = river.glow('lvl', '#fff06a', 3); ln = [river.noshadow(raw(f'fx_lv{k}', [(0, 0, -.008), (.07, 0, -.008), (.07, 0, .008), (0, 0, .008)], [(0, 1, 2, 3)], [(.95,) * 3] * 4, gl, None)) for k in range(16)]; cold = Puff('cl', 9, (-.45, -.85, .35), 106, .045, .16, '#eef8ff', up=-.08, life=15)
    def st(f):
        j = hit(f, 92, 1, 11, 1.2); z = tk(f, (84, 2.4), (92, 0, 'in')) + .06 * max(0, math.sin((f - 92) * .8)) * (92 < f < 96); fr.location = (-.52, -.45, z); fr.scale = (-1 - .06 * j, 1 + .06 * j, 1 - .10 * j); o = tk(f, (102, 0), (109, 1, 'b')); dr.rotation_euler = (0, 0, R(112 * o)); L_.energy = 14 * min(1, o * 2)
        T(g, f, .34, .45, 0, hd=-62, sq=.02 * j, bob=.03 * max(0, j), ny=tk(f, (90, 0), (97, -30), (121, -32)), hy=tk(f, (83, -4), (90, -8), (97, -34), (121, -36)), hp=tk(f, (90, 6), (97, 6), (108, 10)), lid=tk(f, (83, .5), (91, .4), (93, -.5, 'b'), (102, .2), (108, -.3), (118, .1)), jaw=tk(f, (92, 3), (94, 12, 'b'), (102, 3), (110, 12)), tongue=tk(f, (108, 0), (113, .35)), gy=-14, brow=tk(f, (90, .2), (94, 1)), tail=24, legs=(0, 0, 0, 0), cap_=12 * j); pf(f); cold(f)
        for k, q in enumerate(ln): on = f > 95 + k * .5; q.location = (-.74 + .105 * k, -.70 + .012 * k, .875); q.scale = (1 if on else Z,) * 3
        v(f, tk(f, (83, (.20, -3.05, .74)), (121, (.05, -2.65, .74))), tk(f, (83, (.06, 0, .70)), (121, (-.04, 0, .62))), 30, shake=.030 * abs(j))
    return st
def t4d():
    stage('noon', clear=2.6); g = turtle.Anky(); g.setclub(Z, Z); r = goat.Rex(); v = View(28, 9, None); roadsign('SLOW', (.50, -.62, 0), 1.12, 6); bb = bubble(); pf = [Puff(f'p{k}', 9, (.1, 0, 0), t, .07, .4, '#e4d09c', up=.12, seed=k, life=12) for k, t in enumerate((127, 131, 135, 139))]; pt = Puff('pt', 16, (0, .1, .3), 144, .07, .5, '#e4d09c', up=.2)
    def st(f):
        j = hit(f, 143, 1, 11, 1.2); T(g, f, .42, .15, 0, hd=190, drop=.40, np_=20, hp=8, hr=0, hy=34, ny=26, lid=(tk(f, (142, 1), (145, .35, 'b')), tk(f, (142, 1), (145, .35, 'b'))), jaw=3 + 2 * math.sin(f * .3), sq=.02 * math.sin(f * .28) + .04 * j, tail=-20, legs=(0, 0, 0, 0), cap_=10 * j, brow=.1)
        y = tk(f, (121, 7.5), (143, 1.25, 'l')); u = max(0, f - 143); X(r, f, .18, y - .20 * u, .035 * u, s=2.0, hd=-90, walk=(f - 121) / 4.0 if f < 143 else None, amp=40, legs=None if f < 143 else (-40, -70), p=8 + min(80, 9.0 * u), np_=-6 - 2 * u, hp=-4 - 2 * u, jaw=tk(f, (121, 24), (142, 28), (146, 54, 'b')), lid=tk(f, (142, .1), (145, -.6)), ew=tk(f, (143, 1), (146, 1.3, 'b')), al=60 + 40 * math.sin(f * 1.2), ar=60 - 40 * math.sin(f * 1.2), twag=20 * math.sin(f * .8))
        [p(f, (.18, tk(p.f0, (121, 7.5), (143, 1.25, 'l')), 0)) for p in pf]; pt(f); n = W(g.head, (.112, 0, -.008)); bb(f, n, .10, 24, f < 143); v(f, tk(f, (121, (.20, -3.0, .62)), (143, (.12, -2.75, .50)), (158, (.12, -2.7, .48))), tk(f, (121, (.02, 0, .66)), (143, (.02, 0, .72)), (158, (.02, 0, .85))), 28, shake=.008 * abs(math.sin(f * .78)) * (f < 143) + .035 * abs(j))
    return st
