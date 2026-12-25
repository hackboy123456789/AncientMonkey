from clips_head import *
WD = (1, 1.3, .95)                                                                                        # his belly stays wide


# ---------------------------------------------------------------- 7 try three
def t7a():
    stage('storm', clear=2.8); g = turtle.Anky(); r = goat.Rex(); v = View(27, 9, None); fl = flash(3); pf = [Puff(f'p{k}', 9, (0, 0, 0), t, .07, .42, '#8d8a7c', up=.12, seed=k, life=12) for k, t in enumerate((4, 10, 16, 22))]
    def st(f):
        fl(f); y = tk(f, (0, 5.4), (26, 2.7, 'l')); X(r, f, .42, y, 0, s=2.6, hd=-94, walk=f / 6.0, amp=34, p=10, np_=-4, hp=tk(f, (0, -4), (14, -10)), jaw=tk(f, (0, 10), (10, 34, 'b'), (26, 26)), lid=tk(f, (0, .2), (26, .35)), al=60, ar=60, twag=10 * math.sin(f * .5)); [p(f, (.42, tk(p.f0, (0, 5.4), (26, 2.7, 'l')), 0)) for p in pf]
        lift = tk(f, (10, 0), (20, 1, 'b')); T(g, f, -.05, 1.25, 0, hd=84, bs=WD, drop=.36 - .20 * lift, np_=18, hp=6, lid=1, whip=[a * (1 - lift) + 3 * lift * math.sin(f * .6) for a in (-8, -10, 14, 16)] + [0], tz=tk(f, (10, 12), (20, -62, 'b')), legs=(0, 0, 0, 0))
        v(f, tk(f, (0, (.30, -3.3, .72)), (26, (.22, -3.0, .60))), tk(f, (0, (.10, 0, .85)), (26, (.14, 0, 1.12))), 26, shake=.012 * abs(math.sin(f * .52)))
    return st
def swingset(mood='storm'):
    """T. rex's shin right in front of the club. Hero faces right-back, his tail sweeps from left to right."""
    stage(mood, clear=2.8); g = turtle.Anky(); r = goat.Rex(); return g, r
def strike(g, f, u, **k):
    """u -1 club far back .. 0 at the shin .. 1 through"""
    a = tk(u, (-1, (-46, -50, -48, -40, 0)), (0, (-2, -2, 0, 2, 0)), (1, (22, 24, 22, 18, 0))); T(g, f, -.30, 1.35, 0, hd=96, bs=WD, whip=list(a), tz=4, legs=(0, 0, 0, 0), **k)
def t7b():
    g, r = swingset(); v = View(31, 6, None); strike(g, 0, 0, idle=0); C_ = W(g.club, (-.12, 0, 0)); fo = empty('mv_foc', tuple(C_)); v.c.cam.data.dof.focus_object = fo
    def st(f):
        u = tk(f, (26, -.86), (31, -.95), (38, -.62), (43, -.20, 'l'), (46, .0, 'l')); strike(g, f, u, np_=10, lid=1); c = W(g.club, (-.12, 0, 0)); fo.location = c; X(r, f, C_.x + .52, C_.y - .02, 0, s=2.1, hd=146, p=6, np_=tk(f, (28, 6), (40, 28)), hp=tk(f, (28, 4), (40, 40)), jaw=tk(f, (28, 26), (40, 6)), lid=tk(f, (28, .3), (39, -.6, 'b')), ew=tk(f, (36, 1), (41, 1.25, 'b')), legs=(8, -26), al=40, ar=40); lock(r.root, r.legs[1][0], (C_.x + .24, C_.y + .02, C_.z + .02), (.012, .016, -.315))
        v(f, tk(f, (26, off(C_, -.15, -3.0, .12)), (46, off(C_, -.02, -2.6, -.02))), tk(f, (26, off(C_, -.02, 0, .62)), (46, off(C_, .06, 0, .55))), tk(f, (26, 25), (46, 25)), hand=.6)
    return st
def t7c():
    stage('storm', clear=2.6); r = goat.Rex(); v = View(32, 7, r.head); g = turtle.Anky(); X(r, 0, 0, .4, 0, s=1.75, hd=-72, idle=0); H = W(r.head); lump = sphere('mv_lump', (.030, .016, -.335), (.046, .052, .060), pbr('lump_nofog', '#ff5a4a', rough=.35, emit='#ff2a1a', emit_s=.35), r.legs[1][0], 24); ss_ = Stars('sq', 7, 46, .10, .55, 12); tr = pbr('tear', '#cfeeff', rough=.03, spec=1, alpha=.7); tt = [(sphere(f'mv_te{k}', (0, 0, -9), (.016, .016, .020), tr, None, 14), k) for k in range(8)]; [setattr(o, 'scale', (1.25,) * 3) for o in r.arms]
    def st(f):
        j = hit(f, 46, 1, 10, 1.6); hp_ = abs(math.sin((f - 62) * .42)) * tk(f, (60, 0), (64, 1)); fz = tk(f, (46, 0), (50, 1, 'b')); hw = tk(f, (58, 0), (63, 1, 'b')); X(r, f, .10 * math.sin(f * .21) * hw, .4, .16 * hp_, s=1.75, hd=tk(f, (46, -72), (59, -72), (64, -126)), r=6 * math.sin(f * .42) * hw, p=tk(f, (46, 4), (50, -4, 'b'), (62, 14)), np_=tk(f, (46, 6), (50, -2, 'b'), (62, 4)) + 6 * hp_, hp=tk(f, (46, 8), (50, 9), (62, -12, 'b')) + 8 * hp_, hr=tk(f, (46, 0), (52, 9), (62, 0)) + 10 * math.sin(f * .42) * hw + 4 * j, jaw=tk(f, (46, 8), (49, 2, 'b'), (58, 2), (63, 44, 'b'), (80, 34)) + 6 * math.sin(f * 1.3) * hw, lid=tk(f, (46, .2), (49, -.7, 'b'), (59, -.6), (64, .8)), ew=tk(f, (46, 1), (49, 1.8, 'b'), (59, 1.6), (64, 1.15)), cr=tk(f, (46, 0), (50, 26, 'b'), (59, 22), (66, 8)), look=0, al=tk(f, (46, 40), (50, 90, 'b'), (62, -10)) + 18 * math.sin(f * 1.5) * hw, ar=tk(f, (46, 40), (50, 90, 'b'), (62, -10)) - 18 * math.sin(f * 1.5) * hw, legs=(tk(f, (46, 0), (52, -24, 'b'), (62, -50)), 0))
        q = pumps(f, Z, (66, .75), (75, 1.05), (84, 1.35)); lump.scale = (q, q, q); ss_(f, off(H, 0, -.4, .05)); e = [W(x, (.02, 0, .0)) for x in r.gaze]
        for o, k in tt: t = (f - 64 - k * 2.5) % 11; on = f > 64 + k * 2.5; sd = 1 if k % 2 else -1; p = e[k % 2]; o.location = (p.x + sd * .028 * t, p.y - .02 * t, p.z + .035 * t - .0052 * t * t) if on else (0, 0, -9)
        T(g, f, -1.25, 2.6, 0, hd=70, bs=WD, drop=.36, np_=18, lid=1, legs=(0, 0, 0, 0))
        v(f, tk(f, (46, off(H, .12, -1.55, -.05)), (58, off(H, .08, -1.30, -.03)), (65, (-.25, -4.0, H.z - .55), 'out'), (94, (-.30, -3.3, H.z - .62))), tk(f, (46, off(H, .03, 0, -.20)), (58, off(H, .02, 0, -.20)), (65, (-.34, .4, H.z - .50), 'out'), (94, (-.36, .4, H.z - .55))), tk(f, (46, 34), (65, 28)), shake=.05 * abs(j) + .010 * hp_, roll=3 * j)
    return st
def t7d():
    from s1 import xmat, bonem, glass
    g, r = swingset(); dim(.35); v = View(33, 6, None); strike(g, 0, 0, idle=0); C_ = W(g.club, (-.12, 0, 0)); fo = empty('mv_foc', off(C_, .2, -.1, 0)); v.c.cam.data.dof.focus_object = fo; glass(r.root.children_recursive); BM = bonem(); pv, ft = r.legs[1]
    limb('xb_fem', [(-.02, 0, .05), (.03, .012, -.06), (.066, .016, -.185)], [.030, .020, .034], BM, pv, seg=22); limb('xb_tia', [(.068, .016, -.212), (.036, .016, -.265), (.010, .016, -.312)], [.032, .018, .016], BM, pv, seg=22); lo = empty('mv_tib', (.008, .016, -.316), pv); limb('xb_tib', [(0, 0, 0), (-.026, 0, -.050), (-.054, 0, -.098)], [.016, .017, .024], BM, lo, seg=22); limb('xb_mt', [(-.056, 0, -.112), (-.040, 0, -.160), (-.022, 0, -.206)], [.022, .015, .018], BM, lo, seg=18)
    for k, a_ in enumerate((-32, 0, 32)): c_, s_ = math.cos(R(a_)), math.sin(R(a_)); limb(f'xb_toe{k}', [(0, 0, .004), (c_ * .07, s_ * .07, .010), (c_ * .15, s_ * .15, -.008)], [.015, .012, .009], BM, ft, seg=12)
    CR = emission('crk_nofog', '#ff1206', 1.5); ZG = [(-.052, .020), (-.030, -.006), (-.016, .018), (.002, -.012), (.018, .014), (.034, -.008), (.054, .016)]; ck = [tube('mv_ck0', [(x, .060, z) for x, z in ZG], [.0055] * 7, CR, lo, 8), tube('mv_ck1', [(-.016, .060, .018), (-.026, .060, .044), (-.012, .060, .066)], [.0045, .0035, .001], CR, lo, 8), tube('mv_ck2', [(.002, .060, -.012), (-.010, .060, -.038), (.006, .060, -.064)], [.0045, .0035, .001], CR, lo, 8), tube('mv_ck3', [(.018, .060, .014), (.034, .060, .040)], [.004, .001], CR, lo, 8)]; sp = Splash('sk', 26, emission('spark_nofog', '#fff0b0', 4), (0, 0, 0), 117, .04, .05, .010, .003, floor=0, life=12); ss_ = Stars('sx', 7, 117, .06, .34, 9)
    def st(f):
        u = tk(f, (94, -.62), (111, -.30, 'l'), (117, .0, 'in'), (118, .0), (123, -.30, 'out'), (134, -.36)); j = hit(f, 117, 1, 12, 1.3); strike(g, f, u, np_=10, lid=1, idle=.3); X(r, f, C_.x + .5, C_.y, 0, s=2.1, hd=176, p=4, np_=10, hp=10, legs=(tk(f, (117, 0), (123, 5, 'b')), -34), idle=.2); lock(r.root, pv, (C_.x + .235, C_.y, C_.z + .02), (.008, .016, -.316)); b = tk(f, (117, 0), (120, 1, 'b')); lo.rotation_euler = (0, R(20 * b), 0); [setattr(o, 'scale', (max(Z, tk(f, (118 + k * .8, 0), (121 + k * .8, 1, 'b')) * (1 + .12 * math.sin(f * 1.1))),) * 3) for k, o in enumerate(ck)]
        at = off(C_, .20, -.06, .02); sp(f, at); ss_(f, off(at, 0, -.2, 0)); v(f, tk(f, (94, off(C_, .05, -1.75, .30)), (116, off(C_, .14, -1.25, .16)), (134, off(C_, .20, -1.0, .10))), tk(f, (94, off(C_, .06, 0, .10)), (116, off(C_, .16, 0, .08)), (134, off(C_, .20, 0, .06))), 32, shake=.045 * abs(j), hand=.5)
    return st
def dim(k):
    for n in ('keysun', 'fillsun'): bpy.data.objects[n].data.energy *= k
def t7e():
    stage('storm', clear=2.8); g = turtle.Anky(); r = goat.Rex(); v = View(27, 9, g.head); fl = flash(144, 158); pf = Puff('pa', 26, (.4, .9, 0), 144, .09, .9, '#8d8a7c', up=.18); sm = pbr('steam', '#eef3f5', rough=1, alpha=.15); ste = [(sphere(f'fx_st{i}', (0, 0, -9), (1, 1, 1), sm, None, 14), i) for i in range(14)]; [setattr(o, 'visible_shadow', False) for o, _ in ste]
    def st(f):
        fl(f); j = hit(f, 144, 1, 15, 1.2); up = tk(f, (134, 1), (140, 1.15), (144, 0, 'in')); T(g, f, -.02, .35, 0, hd=-76, bs=WD, sq=.05 * j, whip=[-9 + 3 * math.sin(f * .22 - .5 * k) for k in range(4)] + [0], tz=tk(f, (134, -84), (141, -104), (145, -78, 'in'), (152, -96, 'b'), (182, -94)), np_=tk(f, (134, 14), (141, -8), (144, 12, 'in'), (156, 0)), hp=tk(f, (134, 10), (141, -8), (144, 12, 'in'), (156, 2)), hy=tk(f, (134, -10), (150, 4), (182, 8)), lid=tk(f, (134, .5), (141, .2), (145, -.6, 'b'), (154, -.5), (164, .5), (182, .55)), ba=14, brow=-.4, jaw=tk(f, (142, 2), (146, 24, 'b'), (154, 18), (162, 3)), legs=(tk(f, (134, 0), (140, -24), (144, 0, 'in')), 0, 0, 0), knees=(tk(f, (134, 0), (140, 40), (144, 0, 'in')), 0, 0, 0), cap_=20 * j)
        pf(f); h = abs(math.sin(f * .45)); X(r, f, .95 + .010 * (f - 134), 5.0 + .05 * (f - 134), .16 * h, s=1.9, hd=60, p=10, jaw=30, legs=(-55, 10), al=70, ar=70, hy=10 * math.sin(f * .45)); n = W(g.head, (.115, 0, -.006))
        for o, i in ste: sd = 1 if i % 2 else -1; t = f - 148 - (i // 2) * 1.6; on = 0 <= t < 14; o.location = (n.x + sd * (.05 + .040 * t), n.y - .02 * t, n.z - .022 * t) if on else (0, 0, -9); o.scale = ((.03 + .012 * t) * (1 - t / 14) if on else 1e-5,) * 3
        v(f, tk(f, (134, (.62, -2.5, .22)), (144, (.55, -2.75, .22), 'in'), (182, (.22, -2.9, .30))), tk(f, (134, (.18, 0, .80)), (144, (.14, 0, .82)), (182, (.10, 0, .84))), 27, shake=.05 * abs(j))
    return st


# ---------------------------------------------------------------- 8 the neighbor
EVE = 'evening'
def nap(g, f, x=0, y=.45, **k): T(g, f, x, y, 0, **dict(dict(hd=-64, bs=WD, drop=.40, np_=26, hp=2, legs=(0, 0, 0, 0), whip=[24, 26, 24, 20, 0], tz=8, lid=1), **k))
def t8a():
    stage(EVE, clear=2.6, flowers=2.2); g = turtle.Anky(); v = View(30, 7, g.head); pl = turtle.pillow('mv_pil', 4.4); nap(g, 0, idle=0); q = W(g.head, (.02, 0, -.075)); pf = Puff('pp', 14, (q.x, q.y - .1, .12), 12, .06, .5, '#fff4ea', up=.12, life=13); lg = bark_log(); bb = bubble(); bf = butterfly(); nz_ = lambda: W(g.head, (.112, 0, -.008))
    def st(f):
        dn = tk(f, (4, 0), (12, 1, 'in')); j = hit(f, 12, 1, 12, 1.2); nap(g, f, drop=.40 * dn, np_=tk(f, (0, -4), (4, -6), (12, 26, 'in')), hp=tk(f, (0, -4), (12, 2)), hr=tk(f, (12, 0), (24, 7)), hy=tk(f, (12, 0), (24, 5)), lid=(tk(f, (0, .5), (8, .7), (14, 1)), tk(f, (0, .5), (10, .6), (20, 1))), jaw=tk(f, (12, 5), (20, 2)) + 1.5 * math.sin(f * .28) * (f > 22), sq=.03 * j + .015 * math.sin(f * .28) * (f > 20), cap_=14 * j); pl.location = (q.x, q.y, 0); pl.rotation_euler = (0, 0, R(26)); pl.scale = (3.9 * (1 + .06 * j), 3.9 * (1 + .06 * j), 2.2 * (1 - .10 * dn + .10 * j)); pf(f); bb(f, nz_(), .11, 24, f > 21)
        n = nz_(); u = tk(f, (8, 0), (34, 1)); bf(f, Vector((.95, -.5, 1.35)).lerp(Vector(W(g.head, (.09, 0, .034))), u) + Vector((.07 * math.sin(f * .5), 0, .05 * math.sin(f * .8))) * (1 - u), 1 - .75 * tk(f, (32, 0), (36, 1)))
        v(f, tk(f, (0, (.55, -3.1, 1.05)), (16, (.50, -2.75, .80)), (48, (.40, -2.25, .62))), tk(f, (0, (.18, 0, .72)), (16, (.20, 0, .52)), (48, (.22, 0, .44))), 30, shake=.012 * abs(j))
    return st
def bark_log():
    import pas; o = pas.bark('flog2', .30, 3.4, 'pine', 5); o.rotation_euler = (0, R(90), R(12)); o.location = (-.3, 2.35, .22); return o
def butterfly():
    e = empty('mv_bf'); sphere('mv_bfb', (0, 0, 0), (.022, .006, .006), pbr('bugk', '#1a1214', rough=.4), e, 14); W1 = pbr('bfw', '#ffb52e', rough=.4, emit='#ffb52e', emit_s=.25); w = []
    for s in (1, -1): p = empty(f'mv_bfp{s}', (0, 0, .003), e); sphere(f'mv_bfa{s}', (.012, .030 * s, 0), (.026, .030, .0015), W1, p, 18); sphere(f'mv_bfc{s}', (-.018, .022 * s, 0), (.018, .021, .0015), pbr('bfw2', '#ff7f3a', rough=.4), p, 18); w.append(p)
    def go(f, at, sp=1.0): e.location = at; e.rotation_euler = (0, R(-10), R(-100)); [setattr(p, 'rotation_euler', (R(s * (22 + 48 * math.sin(f * 1.5 * sp))), 0, 0)) for p, s in zip(w, (1, -1))]
    return go
def pair(mood, clear=3.0, **k):
    stage(mood, clear=clear, **k); g = turtle.Anky(); n = turtle.Anky('nk', C='nb', cap_=False); flowerpot(n.head); return g, n
def t8b():
    g, n = pair(EVE, clear=4.6, flowers=2.0); v = View(28, 9, None); pl = turtle.pillow('mv_pil', 4.4); T(g, 0, -.42, .30, 0, hd=-78, bs=WD, drop=.40, np_=26, hp=2, legs=(0, 0, 0, 0), idle=0); q = W(g.head, (.02, 0, -.075)); pl.location = (q.x, q.y, 0); pl.rotation_euler = (0, 0, R(12)); ss_ = Stars('sb', 8, 57, .11, .55, 10); fe = [(sphere(f'mv_fe{k}', (0, 0, -9), (.030, .012, .006), pbr('feath', '#ffffff', rough=.8), None, 12), k) for k in range(12)]; bb = bubble()
    def st(f):
        j = hit(f, 57, 1, 14, 1.2); t = max(0, f - 57); kx = tk(f, (57, 0), (60, -.13, 'out'), (68, -.10)); T(g, f, -.42 + kx, .30, .16 * math.sin(math.pi * min(1, t / 7)), hd=-78, r=-9 * j - 8 * math.sin(math.pi * min(1, t / 8)), bs=WD, drop=tk(f, (57, .40), (60, .05), (66, .30)), np_=tk(f, (56, 26), (60, 2, 'b'), (74, 8)), hp=tk(f, (57, 2), (60, -6), (74, 2)), hy=tk(f, (60, 0), (66, 40, 'b')), hr=8 * j, legs=(0, 0, 0, 0), whip=[-20, -22, -20, -16, 0], tz=-6, lid=(tk(f, (57, 1), (59, -.7, 'b'), (68, .1), (74, .45)),) * 2, ew=tk(f, (57, 1), (59, 1.3, 'b'), (68, 1.05)), jaw=tk(f, (57, 3), (59, 20, 'b'), (70, 4)), brow=tk(f, (57, .1), (59, 1.2, 'b'), (72, -.3)), ba=tk(f, (62, 0), (72, 16)), sq=.10 * j, cap_=30 * j, gy=tk(f, (60, 0), (64, 18)))
        pl.scale = (3.9, 3.9, 2.2); s_ = tk(f, (48, .75), (52, 1.0), (57, 0, 'in'), (60, .16), (74, .25)); T(n, f, 2.42, .50, 0, hd=-14, bs=WD, whip=[-34 * s_, -34 * s_, -30 * s_, -22 * s_, 0], tz=tk(f, (48, 26), (57, 2, 'in'), (74, 6)), ny=-40, hy=tk(f, (57, -48), (74, -56)), hp=tk(f, (57, 0), (66, 4)) + 3 * math.sin(f * .7), jaw=tk(f, (57, 4), (63, 18, 'b')), lid=tk(f, (57, .3), (63, .0), (70, .0)) + blink(f, 69), brow=1, legs=(0, 0, 0, 0), hr=tk(f, (62, 0), (69, -14)))
        hitp = W(n.club, (-.20, 0, 0)); ss_(f, off(hitp, -.10, -.45, .15)); bb(f, W(g.head, (.112, 0, -.008)), .11, 24, f < 57)
        for o, k in fe: u = f - 58 - k * .3; a = k * 2.4; o.location = (q.x + math.cos(a) * .030 * min(u, 14), q.y - .1 + math.sin(a) * .020 * min(u, 14), .12 + .075 * u - .0042 * u * u if u < 9 else .45 - .012 * (u - 9)) if u > 0 else (0, 0, -9); o.rotation_euler = (f * .2 + k, .4 * math.sin(f * .3 + k), a)
        v(f, tk(f, (48, (.10, -3.25, .90)), (62, (.12, -3.05, .85)), (69, (2.25, -3.05, 1.0), 's'), (74, (2.35, -2.9, 1.0))), tk(f, (48, (.02, 0, .60)), (62, (.04, 0, .62)), (69, (2.82, .1, .78), 's'), (74, (2.86, .1, .80))), 28, shake=.055 * abs(j), roll=4 * j)
    return st
def t8c():
    g, n = pair(EVE, clear=3.4, flowers=1.6); v = View(29, 11, None); HT = (90, 97, 104); ss_ = [Stars(f's{k}', 8, t, .11, .5, 8, seed=k) for k, t in enumerate(HT)]; pf = [Puff(f'pp{k}', 9, (0, 0, 0), t, .06, .42, '#d9c8b0', up=.12, life=10, seed=k) for k, t in enumerate(HT)]
    def st(f):
        J = [hit(f, t, 1, 7, 1.4) for t in HT]; a = tk(f, (74, .5), (92, 1.0), (97, 0, 'in'), (99, .04), (104, .8), (113, .9)); b = tk(f, (74, .7), (84, 1.0), (90, 0, 'in'), (92, .04), (96, .7), (100, 1.0), (104, 0, 'in'), (106, .04), (111, .6)); dg, dn = J[0] + J[2], J[1]
        T(g, f, -.70 - .10 * dg, .10, .09 * abs(dg), hd=-86, r=-14 * dg, bs=WD, whip=[-20 + 46 * a, -20 + 44 * a, -16 + 36 * a, -12 + 26 * a, 0], tz=-34 + 10 * a, hy=tk(f, (74, 30), (82, 6), (113, 2)), hp=2 + 4 * dg, hr=6 * dg, lid=tk(f, (74, .45), (80, .52)) - .5 * abs(dg), jaw=3 + 16 * abs(dg), ba=14, brow=-.3, legs=(0, 0, 0, 0), cap_=22 * abs(dg), sq=.05 * dg, idle=.6)
        T(n, f, .74 + .10 * dn, .55, .09 * abs(dn), hd=94, r=-14 * dn, bs=WD, whip=[-14 + 48 * b, -14 + 48 * b, -14 + 40 * b, -12 + 30 * b, 0], tz=tk(f, (74, 10), (113, 10)), ny=46, hy=58, hp=2 + 4 * dn, hr=6 * dn, lid=.1, jaw=12 + 8 * abs(dn), brow=.8, legs=(0, 0, 0, 0), sq=-.05 * dn, idle=.6)
        for k, (s, p) in enumerate(zip(ss_, pf)): src = n if k != 1 else g; c = W(src.club, (-.20, 0, 0)); s(f, off(c, 0, -.35, .20)); p(f, off(c, 0, -.3, .1))
        jj = sum(abs(x) for x in J); v(f, tk(f, (74, (.22, -4.2, 1.95)), (113, (.10, -4.3, 2.35))), tk(f, (74, (.05, .1, .50)), (113, (.05, .2, .42))), 29, shake=.026 * jj)
    return st
def t8d():
    H = stage('night', clear=2.8, hole=(1.5, 1.4, 9)); r = goat.Rex(); g = turtle.Anky(); v = View(27, 10, None); S = 13.0; pl = turtle.pillow('mv_pil', 2.3, g.body); pl.location = (-.18, 0, .40); pl.rotation_euler = (0, R(-4), R(90)); area = eyel((.0, 3.1, 2.6), 60, (1, .55, .35), 1.6, (60, 0, 0)); ov = bpy.data.objects['eyel']; ov.rotation_euler = (R(-120), 0, 0); X(r, 0, 0, 6.6, 0, s=S, hd=-90, jaw=40, p=26, np_=26, hp=-94, lid=1, idle=0); br = [Puff(f'b{k}', 9, (0, 2.0, .7), 121 + 14 * k, .16, .7, '#c9d6f2', up=.7, life=18, seed=k) for k in range(2)]
    def st(f):
        b = math.sin((f - 113) * .17); X(r, f, 0, 6.6, 0, s=S, hd=-90, jaw=38 + 2.0 * b, p=26, np_=26, hp=-94, lid=1, idle=0); lock(r.root, r.jaw, (.0, 3.3, .02), (.17, 0, -.02)); [setattr(p, 'at', (0, 2.0, .7)) or p(f) for p in br]; area.energy = 60
        u = f - 113; T(g, f, .04, .10 + .026 * u, 0, hd=90 + 3 * math.sin(f * .2), bs=WD, walk=u / 7.5, amp=16, np_=4, hp=6, hy=tk(f, (113, -34), (124, -10), (140, 0)), hr=5 * math.sin(f * .3), whip=[7 * math.sin(f * .21 - .5 * k) for k in range(4)] + [0], tz=tk(f, (113, 6), (150, 6)), lid=.5)
        v(f, tk(f, (113, (.45, -3.0, 1.35)), (150, (.10, -2.1, 1.10))), tk(f, (113, (.0, 2, 1.15)), (150, (.0, 2, 1.20))), tk(f, (113, 27), (150, 28)))
    return st
def t8e():
    from s1 import cave
    e = cave(mood='night'); g = turtle.Anky(); v = View(36, 7, g.head)
    def st(f):
        yw = tk(f, (158, 0), (164, 1), (171, .7)); T(g, f, .02, tk(f, (150, 1.05), (164, .56)), .02, hd=-90 + 4 * math.sin(f * .3), s=.40, bs=WD, walk=(f - 150) / 6, amp=16, np_=tk(f, (150, 6), (164, -10)), hp=tk(f, (150, 6), (164, -10)), jaw=3 + 30 * yw, tongue=.25 * yw, lid=tk(f, (150, .5), (158, .6), (164, 1)), brow=.3 + .5 * yw, ba=-12, whip=[8 * math.sin(f * .3), 8, 8, 6, 0], cap_=-8 * yw); e.scale = (1, 1, 1 + .012 * math.sin(f * .12))
        v(f, tk(f, (150, (.14, -1.25, .36)), (178, (.12, -1.02, .30))), tk(f, (150, (.02, .3, .34)), (178, (.02, .3, .32))), 36)
    return st
