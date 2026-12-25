from clips_head import *
from s1 import home, hold, upright
from s2 import wp
BIG = ((68, .55, .50), (160, .5, .40), (-10, .45, .40))
SP = dict(spread=1)


# ---------------------------------------------------------------- 5 he grows
def p5a():
    st, o, fm = home('pink', R0=1.0, bites=((68, .30, .30), (150, .24, .20)), clear=6, seed=12); d = Wing(); m = mosa.Mosa(); nk = props.napkin(m.body); nk.location = (1.10, 0, .04); v = View(32, 7, d.head); eyel((-.7, -1.7, 1.0), 6, (1, .85, .8), .6, (60, 0, -25)); w1 = river.ripples(.35, 1.7, WL + .01, [(.7, .05), (1.0, .03)], '#ffffff', .6, .6, 6); dr = pbr('drool', '#eafcff', rough=.04, spec=1, alpha=.72); D_ = sphere('mv_dro', (0, 0, -9), (.030, .030, .045), dr, None, 20)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); o.location.z = z; r = tk(f, (0, .72), (9, 1, 'out')); lk = tk(f, (22, 0), (28, 1), (36, 1), (42, 0)); swim(m, f, .60, 2.95, -1.42 + 1.32 * r + .02 * math.sin(f * .13), hd=-106, p=-24, hp=20, s=1.0, wag=3, jaw=7 + 9 * lk + 3 * math.sin(f * .3), lid=tk(f, (0, .3), (20, .5), (30, .15)), tongue=.35 * lk, gy=-12, gp=tk(f, (0, 6), (20, 20)), ba=14)
        t0 = tk(f, (24, 0), (32, 1)); wp(d, f, -.22, -.12, z, w=dict(sfold=.0, spread=1 - .55 * t0, glide=0, up=.25 * (1 - t0) * (.5 + .5 * math.sin(f * .5)), down=.55 * t0), hd=-82 + 46 * t0, hy=tk(f, (0, 26), (8, 30), (16, -26), (24, 0), (32, 58)), hp=tk(f, (0, 6), (16, 8), (30, -14)), lid=tk(f, (0, .3), (20, .3), (30, -.4, 'b')), smile=tk(f, (0, .6), (22, .6), (28, 0)), jaw=tk(f, (0, 4), (24, 4), (31, 15)), brow=tk(f, (0, 1), (30, 2.4)), ba=tk(f, (24, 0), (31, -16)), np_=-4, bob=.003 * math.sin(f * 2.3) * (f > 32), gy=20 * t0)
        q = W(m.jaw, (1.15, .1, -.03)); k = (f - 26) / 14; D_.location = (q.x, q.y, q.z - max(0, k) * .10 - max(0, k - .6) ** 2 * 1.4); D_.scale = (1, 1, 1 + max(0, k) * .6) if f > 26 else (Z,) * 3
        v(f, tk(f, (0, (.02, -1.95, .42)), (48, (.08, -1.70, .40))), tk(f, (0, (.06, .2, .46)), (48, (.06, .2, .48))), 32)
    return step
def p5b():
    st, o, fm = home('pink', R0=1.5, bites=BIG, clear=6, seed=12); d = Wing(); q = quetz.Quetz(); hd_, hq = hid(d.root), hid(q.root); v = View(30, 0); eyel((-.9, -2.4, 1.6), 14, (1, .85, .8), .9, (62, 0, -20)); s1, s2 = Stars('sa', 11, 57, .05, .55, 10, '#ffe36a', 1), Stars('sb', 13, 77, .07, .95, 10, '#ffe36a', 3); p1, p2 = Puff('p1', 14, (0, 0, .02), 57, .10, .5, '#ffffff', up=.14, life=14), Puff('p2', 18, (0, 0, .02), 77, .14, .95, '#ffffff', up=.2, life=16)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); o.location.z = z; a = f < 57; hd_(a); hq(not a); sx = tk(f, (48, 0), (53, .03), (57, .22, 'in')); s_ = pumps(f, .150, (57, .215), (77, .46)); j = hit(f, 57, 1, 10, 1.3) + hit(f, 77, 1, 10, 1.3); hsz = tk(f, (57, 2.1), (70, 1.9), (77, 1.7), (84, 1.25))
        wp(d, f, 0, 0, z, w=dict(spread=.6, down=.4), hd=-62, sq=-sx + .02 * math.sin(f * 2.6), jaw=tk(f, (48, 6), (56, 18)), lid=tk(f, (48, 0), (56, -.4)), brow=2, ba=-8, ew=1.1, s=1 if a else .01)
        w_ = tk(f, (57, 1), (74, .0), (77, .8, 'b'), (90, 0)); Q(q, f, -.22, 0, z, hd=-62, dz=-.35 * max(0, tk(f, (70, 0), (76, 1), (79, 0, 'b'))), wing=dict(flare=w_ * .9), np_=tk(f, (57, 14), (62, 4), (72, 20), (78, -6, 'b'), (90, 2)), hp=tk(f, (57, -10), (72, 12), (79, -14, 'b'), (90, 14)), hy=tk(f, (64, 0), (70, 18), (76, 0), (88, -10)), jaw=tk(f, (57, 14), (66, 4), (74, 3), (79, 16, 'b'), (90, 5)), lid=tk(f, (57, -.4), (66, .2), (74, .95), (78, -.4, 'b'), (92, .1)), gp=tk(f, (57, 0), (64, 30), (72, 0), (86, 0), (91, 26)), hs=hsz, s=s_ if not a else .01, brow=1.5, ba=-6)
        s1(f, (0, -.2, .45)); s2(f, (0, -.3, 1.1)); p1(f); p2(f); c = tk(f, (48, .38), (56, .38), (62, .56, 'out'), (76, .62), (81, 1.42, 'out'), (95, 1.56)); D_ = tk(f, (48, 1.45), (56, 1.45), (62, 2.2, 'out'), (76, 2.15), (81, 3.7, 'out'), (95, 3.2)); v(f, (.10, -D_, c - .12), (.09 + .10 * tk(f, (76, 0), (86, 1)), 0, c), 31, shake=.012 * abs(j))
    return step
def p5c():
    st, o, fm = home('pink', R0=1.9, clear=7, seed=13); q = quetz.Quetz(); g = props.Giraffe(); g.root.location = (.92, .42, .10); v = View(33, 0); eyel((0, -2.6, 2.6), 16, (1, .85, .8), .9, (62, 0, 0)); lf = [sphere(f'mv_gl{k}', (0, 0, -9), (.05, .018, .006), pbr('leafg', '#5aa83a', rough=.5), None, 12) for k in range(3)]
    def step(f):
        st(f); Q(q, f, -.42, .20, 0, hd=-84, s=.455, np_=tk(f, (95, 8), (105, -2, 'b')), hp=tk(f, (95, 12), (106, 17)), hy=tk(f, (95, 0), (106, 0), (113, 24)), jaw=tk(f, (95, 2), (108, 3), (114, 7)), lid=tk(f, (95, .2), (104, .40), (112, .35)), smile=.6, brow=(.8, 1.8), gy=tk(f, (105, 0), (112, 20)), hs=1.22, ba=0)
        t = tk(f, (100, 0), (106, 1, 'b')); g.root.rotation_euler = (0, 0, R(-146)); g.neck.rotation_euler = (0, R(tk(f, (95, 8), (101, 8), (107, -5, 'b'))), R(2 * math.sin(f * .2))); g.head.rotation_euler = (R(4 * math.sin(f * .3)), R(tk(f, (95, 8), (101, 6), (107, -6, 'b'))), R(tk(f, (95, 14), (101, 10), (106, -22)))); pface(g.hd, f, jaw=tk(f, (95, 6 + 5 * math.sin(f * 1.2)), (101, 5), (106, 36, 'b')), lid=tk(f, (95, .5), (101, .4), (106, -.5, 'b')), ew=1 + .28 * t, ba=0, gy=-16 * t, cr=0, low=.1)
        h = W(g.head, (.24, 0, -.10))
        for k, l in enumerate(lf): d_ = max(0, f - 105 - k); l.location = (h.x - .02 * k - .010 * d_ * (k - 1), h.y - .05, h.z - .02 - .0045 * d_ * d_); l.rotation_euler = (f * .2 * k, .4 * k, f * .1)
        v(f, tk(f, (95, (-.02, -3.35, 1.80)), (121, (.0, -2.95, 1.92))), tk(f, (95, (.02, 0, 1.86)), (121, (.03, 0, 1.92))), 33)
    return step
def p5d():
    st, o, fm = home('pink', R0=1.9, clear=7, seed=13); q = quetz.Quetz(); vm = props.vending(); e, pl = props.seesaw(); e.scale = (1.0, 1.4, 1.5); v = View(30, 0); eyel((.3, -2.8, 1.8), 16, (1, .85, .8), .9, (62, 0, 10)); pf = Puff('pf', 16, (-.78, -.05, .03), 138, .12, .5, '#ffffff', up=.2, life=15); cans = [cone(f'mv_cn{k}', .030, .030, .11, (0, 0, -9), pbr(f'can{k}', ('#2d6fd2', '#ffc21a', '#2f9c66', '#e5432e')[k], rough=.25, spec=.6), None, 16) for k in range(4)]
    def step(f):
        st(f); t = tk(f, (121, 1), (132, 1), (138, -1, 'in')); an = 12.5 * t + (3 * hit(f, 138, 1, 12, 1.0)); pl.rotation_euler = (0, R(an / 1.0), 0); u = Vector((math.cos(R(an)), 0, -math.sin(R(an)))); n = Vector((-u.z, 0, u.x)); pv = Vector((0, 0, .262)); T = lambda x, h: pv + u * x + n * h
        dr = tk(f, (121, 1.6), (134, .36, 'in'), (138, 0, 'l')) if f < 138 else 0; a = T(-.78, .052); vm.location = (a.x, 0, a.z + dr); vm.rotation_euler = (0, R(an if f >= 134 else 5 * math.sin(f * .4)), 0); vm.scale = (1.12,) * 3
        fly = tk(f, (138, 0), (144, 1, 'out'), (152, 0, 'in')) * .16; b = T(.62, .05); Q(q, f, b.x + .12, .02, b.z + fly, hd=-140, roll3=None, p=0, s=.36, hs=1.3, wing=dict(flare=tk(f, (136, 0), (142, 1.1, 'b'), (154, .1))), np_=tk(f, (121, 6), (136, 6), (141, -14, 'b'), (152, 0)), hp=tk(f, (121, 10), (134, 16), (142, -10), (154, 6)), hy=tk(f, (121, -14), (136, -14), (146, 44)), ny=tk(f, (121, 0), (146, 14)), jaw=tk(f, (121, 3), (137, 3), (141, 20, 'b'), (154, 6)), lid=tk(f, (121, .35), (136, .3), (141, -.5, 'b'), (154, .1)), brow=2, ba=-8, smile=tk(f, (146, 0), (154, .6)))
        for k, c in enumerate(cans): d_ = f - 139 - k; c.location = (a.x + .1 + .022 * (k + .4) * d_, -.30 - .012 * d_ * (k % 2 + 1), max(.04, .45 + .055 * d_ - .0042 * d_ * d_)) if d_ > 0 else (0, 0, -9); c.rotation_euler = (d_ * .3, d_ * .25 * (k + 1), 0)
        pf(f); v(f, tk(f, (121, (.02, -4.3, 1.05)), (157, (.04, -4.1, 1.10))), tk(f, (121, (.03, 0, 1.06)), (136, (.03, 0, 1.02)), (143, (.05, 0, 1.24)), (157, (.05, 0, 1.18))), 31, shake=.016 * abs(hit(f, 138, 1, 10, 1.4)))
    return step
def p5e():
    st, o, fm = home('dusk', R0=1.6, bites=BIG, clear=6, seed=14); q = quetz.Quetz(); v = View(31, 0); eyel((-.9, -2.4, 1.4), 10, (.75, .85, 1), 1.0, (62, 0, -20)); bs = [props.beam(f'bm{sd}', q.head, 3.6, .62, k=.17, at=(.22, .16 * sd, .12)) for sd in (1, -1)]; sp = bpy.data.lights.new('lampl', 'SPOT'); sp.energy = 0; sp.spot_size = R(52); sp.spot_blend = .5; sp.color = (1, .86, .52); sp.shadow_soft_size = .1; so = bpy.data.objects.new('lampl', sp); bpy.context.scene.collection.objects.link(so); EXTRA.append((sp, 'energy')); mo, go = props.moth(s=2.0); c, l = props.suitcase(s=1.3); c.location = (.30, -.10, 0); c.rotation_euler = (0, 0, R(12)); bench = None
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .4); o.location.z = z; c.location.z = z; k = 0 if f < 170 else (1 if f not in (172, 173, 176) else .1); k *= tk(f, (193, 1), (194, 0, 'h')); Q(q, f, -.52, .15, z, hd=-22, s=.44, np_=tk(f, (157, 0), (168, -8)), nc=tk(f, (157, 0), (168, 26)), hp=tk(f, (157, 6), (168, 44)), jaw=tk(f, (157, 3), (178, 2), (184, 9), (194, 3)), lid=tk(f, (157, .4), (169, .3), (171, .0)), gy=0, gp=0, smile=.2, brow=0, idle=.45, wing=dict(flare=.0), hs=1.25)
        for b in bs: b.scale = (k or Z,) * 3
        h = W(q.head, (.25, 0, .10)); t = W(q.head, (3, 0, .1)); so.location = h; so.rotation_euler = (t - h).to_track_quat('-Z', 'Y').to_euler(); sp.energy = 190 * k; a = f * .33; m_ = W(q.head, (1.55, 0, -.25)); go(f, (m_.x + .20 * math.cos(a), m_.y - .25 + .12 * math.sin(a), m_.z + .10 * math.sin(a * 1.7)), a * 57 + 90); mo.scale = (1.9 if f > 172 else Z,) * 3
        v(f, tk(f, (157, (.10, -3.55, .95)), (203, (.10, -3.15, .92))), tk(f, (157, (.06, 0, 1.08)), (203, (.08, 0, 1.02))), 31)
    return step


# ---------------------------------------------------------------- 6 the vault
TINY = ((60, .5, .46), (170, .5, .44), (-50, .5, .44))
def stormlight(): eyel((-1.2, -2.6, 1.3), 13, (.75, .87, 1), 1.0, (62, 0, -25)); return eyel((1.3, 1.6, 1.5), 26, (1, .62, .40), .8, (-60, 0, 140))
def p6a():
    st, o, fm = home('dusk', R0=1.6, bites=BIG, clear=6, seed=15); o2 = ice.slab('floe2', 1.02, TINY, 2); sw = swap((o, 0), (o2, 9)); q = quetz.Quetz(); m = mosa.Mosa(); v = View(31, 0); stormlight(); cr, dr = crumbs('cr', 34, (.7, -.55, .02), 9, .075, .04, .036), drops('dr', 60, (.7, -.6, 0), 8, .10, .05, .022, 28); w1 = river.ripples(0, 0, WL + .012, [(.40, .04), (.62, .03)], '#dff4ff', .6, .6, 6)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); j = hit(f, 9, 1, 14, .9); z += .03 * j; sw(f, z, 0, 2.5 * j); fm.scale = (.62, .62, 1) if f > 9 else (1, 1, 1); b = tk(f, (0, 1), (5, 1), (9, 0, 'in')); sk = tk(f, (9, 0), (20, 1, 'in'))
        if f < 22: swim(m, f, 1.02, -.62 - .30 * 0, -.70 + .55 * tk(f, (0, .5), (5, 1), (9, .85)) - 1.6 * sk, hd=158, p=-26 + 20 * sk, s=.92, wag=3, jaw=34 * b, hp=-16 * b, lid=.1, ba=22); m.root.location = m.root.location + Vector((1.45, -.55, -.55))
        else: a = R(200 - (f - 22) * 6.2); swim(m, f, 1.75 * math.cos(a), 1.65 * math.sin(a) + .1, -.40, hd=math.degrees(a) - 90, s=.62, wag=16, sp=.4, lid=.1, ba=22, jaw=3)
        w1.location = (m.root.location.x, m.root.location.y, WL + .012)
        s_ = tk(f, (8, 0), (15, 1, 'b')); lk = tk(f, (21, 0), (27, 1), (32, 1), (37, -1), (43, -1), (48, .8), (53, .8), (58, -.4)); Q(q, f, 0, .05, z + .12 * abs(math.sin(math.pi * tk(f, (9, 0), (16, 1, 'l')))), hd=-62, s=.40, p=0, wing=dict(flare=.9 * s_, stepA=0), np_=tk(f, (0, 20), (9, 18), (16, -10, 'b'), (40, 0)), ny=22 * lk, hy=34 * lk, hp=tk(f, (0, 26), (12, 0), (20, 16), (40, 22)), jaw=tk(f, (0, 3), (10, 22, 'b'), (24, 5), (44, 8)), lid=tk(f, (0, .4), (10, -.5, 'b'), (40, -.2)), brow=2.2, ba=-14, hs=1.3); cr(f); dr(f)
        v(f, tk(f, (0, (.24, -3.8, 1.15)), (58, (.16, -3.35, 1.02))), tk(f, (0, (.24, 0, .92)), (58, (.20, 0, .96))), 31, shake=.020 * abs(j))
    return step
def p6b():
    st, o, fm = home('dusk', R0=1.02, bites=TINY, clear=6, seed=15); q = quetz.Quetz(); m = mosa.Mosa(); v = View(34, 0); stormlight(); w1 = river.ripples(.15, 1.45, WL + .02, [(.35, .05), (.55, .04), (.8, .03)], '#dff4ff', .7, .5, 6); fg = sphere('mv_bulge', (0, 0, -9), (.75, .55, .22), None, None, 50); fg.data.materials.clear(); fg.data.materials.append(bpy.data.objects['terrain_sea'].data.materials[0])
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .3); o.location.z = z; c = tk(f, (58, 0), (76, .55), (84, 1, 'b')); tr = .010 * math.sin(f * 2.7) * tk(f, (88, 0), (108, 1)); Q(q, f, 0, .05, z + tr * .3, hd=-58, s=.40, dz=-.62 * c, p=10 * c, wing=dict(flare=tk(f, (58, .9), (72, .4), (82, 0)), lift=1.85 * c), hip=(24 * c, 24 * c), knee=(-44 * c, -44 * c), np_=tk(f, (58, 0), (84, 26, 'b'), (108, 30)), nc=-8 * c, hp=tk(f, (58, 14), (84, -22), (108, -24)), hy=tk(f, (60, -18), (70, 14), (82, 0)), ny=0, jaw=tk(f, (58, 6), (84, 3), (90, 2)), lid=tk(f, (58, -.1), (82, .1), (92, .42)), low=tk(f, (84, .1), (92, .55)), ba=tk(f, (58, -10), (90, 24)), brow=tk(f, (58, 1.5), (90, -.6)), gy=tk(f, (84, 0), (94, 0)), hs=1.3, idle=.35, tie=3 * math.sin(f * .5)); swim(m, f, 0, 0, -30)
        b = tk(f, (94, 0), (111, 1, 'in')); fg.location = (.15, 1.25, WL - .22 + .20 * b); w1.scale = ((.6 + b),) * 3
        v(f, tk(f, (58, (.30, -3.1, .72)), (84, (.42, -2.55, .66)), (111, (.50, -2.15, .80))), tk(f, (58, (.14, 0, .86)), (84, (.30, 0, .84)), (111, (.44, 0, .96))), 33, shake=.002 * tk(f, (98, 0), (111, 1)))
    return step
def p6c():
    """The arm launch, step by step: deep crouch, hands planted, elbows straighten hard, hind legs swing up, off he goes; then the ice breaks."""
    st, o, fm = home('dusk', R0=1.02, bites=TINY, clear=6, seed=15); q = quetz.Quetz(); m = mosa.Mosa(); v = View(27, 0); stormlight(); d1, d2 = drops('d1', 90, (0, .25, 0), 120, .135, .055, .028, 34), drops('d2', 60, (0, .1, .3), 126, .10, .06, .022, 24, 5); cr = crumbs('cr', 40, (0, .2, .02), 120, .12, .055, .045, 32); pf = Puff('mist', 34, (0, .45, 0), 120, .12, 1.15, '#a9c4dc', up=.9, life=20); ch = crumbs('ch', 22, (.02, -.12, .03), 115, .050, .030, .016, 20); ph = Puff('ph', 12, (.02, -.14, .02), 115, .05, .34, '#e8f2ff', up=.05, life=12)
    def step(f):
        st(f); br = f >= 120; jh = hit(f, 115, 1, 7, 1.4); z = -.035 * abs(jh) if not br else -tk(f, (120, 0), (131, .6)); o.location = (0, 0, z); o.rotation_euler = (R(tk(f, (120, 0), (131, 30))), R(tk(f, (120, 0), (131, -18))), 0); j = hit(f, 120, 1, 14, 1.3) + hit(f, 127, .8, 10, 1.6) + .35 * jh
        u = tk(f, (111, 0), (113, -.10), (115, 0), (121, 1)); hz = tk(f, (120.5, 0), (130, 1.42, 'out'), (146, 2.05)); w = tk(f, (126, 0), (134, 1)); wu = tk(f, (129, 0), (136, 1), (146, .1)); dz = -.60 + .95 * u if not br else tk(f, (120, -.60 + .95 * 5 / 6), (122, .35)); cu = max(0, min(2, 1.875 * (1 - u)))
        Q(q, f, -.10 + .13 * hz, .05 - .10 * hz, z * (not br) + hz, hd=-44 - 18 * tk(f, (120, 0), (130, 1)), s=.40, dz=dz, p=tk(f, (111, 10), (114, 14), (119, 12), (127, -28), (146, -10)), wing=dict(lift=cu * (1 - w), push=max(0, u) * (1 - w), up=w * wu, spread=w * (1 - wu)), hip=tk(f, (111, 24), (114, 10), (121, 70)), knee=tk(f, (111, -44), (114, -60), (120, -14)), np_=tk(f, (111, 20), (115, 6), (121, 0), (128, 36), (146, 44)), hp=tk(f, (111, -14), (116, 4), (122, -20), (130, 30), (146, 26)), jaw=tk(f, (111, 2), (115, 3), (121, 18), (146, 10)), lid=tk(f, (111, .42), (115, .62), (121, -.3), (146, 0)), ba=18, brow=1, hs=1.25, idle=.5)
        mz = tk(f, (118, -2.6), (127, -.15, 'out'), (133, -.05), (146, -1.9, 'in')); ja = tk(f, (118, 44), (124, 46), (127, 2, 'in'), (146, 5)); swim(m, f, .0, .30, mz - 1.2, rot=(0, -86, 0), s=1.0, wag=5, jaw=ja, hp=-.5 * ja, lid=.05, ba=24, gy=0)
        d1(f); d2(f); cr(f); pf(f); ch(f); ph(f); v(f, tk(f, (111, (.30, -2.75, .34)), (119, (.32, -2.60, .26)), (128, (.42, -3.9, .20)), (146, (.42, -4.0, .35))), tk(f, (111, (.22, 0, .80)), (119, (.22, 0, .92)), (128, (.14, 0, 1.88)), (146, (.14, 0, 2.20))), 26, shake=.020 * abs(j))
    return step
def p6d():
    st, o, fm = home('dusk', R0=.9, bites=TINY, clear=6, seed=15); o.location.z = -9; q = quetz.Quetz(); m = mosa.Mosa(); v = View(27, 0); eyel((-1.0, -1.6, 4.2), 40, (.8, .9, 1), 1.2, (35, 0, -25)); eyel((1.6, 1.2, 3.0), 40, (1, .62, .40), .8, (-60, 0, 140)); g = random.Random(7); dm = pbr('drop', '#e8fbff', rough=.05, spec=1); dr = [(sphere(f'fx_dq{i}', (0, 0, -9), (1, 1, 1), dm, None, 10), g.uniform(-1.3, 1.3), g.uniform(-1.0, 1.4), g.uniform(-.3, 2.6), g.uniform(.008, .030), g.uniform(.5, 1.3)) for i in range(110)]; w1 = [river.ripples(0, .3, WL + .012 + .003 * k, [(.5, .035), (.62, .022)], '#eaf8ff', .24, 1, 20 + k) for k in range(2)]
    def step(f):
        st(f); u = (f - 146) / 41
        for k, w in enumerate(w1): w.scale = (.8 + ((f * .02 + k / 2) % 1) * 2.4,) * 3
        for o_, x, y, z0, r, vv in dr: o_.location = (x, y, z0 + .022 * vv * (f - 146) - .00050 * (f - 146) ** 2); o_.scale = (r,) * 3
        b = math.sin((f - 146) * .17); wu, wd = max(0, b), max(0, -b); z = .45 + .85 * u; Q(q, f, .05, .1 - .25 * u, z, hd=-86 + 20 * math.sin(f * .05), p=-34, s=.46, hs=1.4, wing=dict(up=wu * .8, down=wd * .8, spread=1 - .8 * wu - .8 * wd), np_=30, hp=-34 + 6 * math.sin(f * .2), hip=66, knee=-26, jaw=tk(f, (146, 16), (166, 4), (176, 14)), lid=tk(f, (146, -.4), (164, -.1), (172, .95), (178, .1)), smile=tk(f, (164, 0), (178, .7)), ba=tk(f, (146, -10), (176, 0)), brow=2, gp=tk(f, (146, 20), (166, 0)), hy=tk(f, (146, 20), (164, -10)))
        swim(m, f, .05, .42, -1.30 - 1.0 * u, rot=(0, -84, -90 + 16 * u), s=1.15, wag=6, jaw=tk(f, (146, 5), (152, 30), (158, 3, 'in'), (166, 26), (172, 3, 'in')), lid=.05, ba=24)
        v(f, tk(f, (146, (.30, -2.5, 4.10)), (187, (.12, -2.3, 4.55))), tk(f, (146, (.05, .05, 1.10)), (187, (.03, -.30, 2.15))), 25, roll=tk(f, (146, -5), (187, 4)))
    return step
