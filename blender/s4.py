import os
from clips_head import *
from s1 import home, hold, upright, pose0, cam0, CASE


# ---------------------------------------------------------------- 7 hello
def p7a():
    st, o, fm = home('gold', R0=.9, clear=6, seed=16); o.location.z = -60; fm.scale = (Z,) * 3; m = mosa.Mosa(); v = View(31, 0); eyel((-.9, -2.8, 1.7), 16, (1, .9, .75), .9, (62, 0, -20)); c, l = props.suitcase(s=2.3); W0 = (.1, .2, WL); d1 = drops('d1', 90, W0, 13, .11, .07, .028, 30); pf = Puff('mist', 22, W0, 13, .13, 1.1, '#ffffff', up=.5, life=13); w1 = [river.ripples(.1, .2, WL + .012 + .003 * k, [(.8, .05), (1.0, .03)], '#ffffff', .6, .7, 20 + k) for k in range(2)]
    cl = [props.shirt(f'sh{k}', co_, None, 2.4) for k, co_ in enumerate(('#e5432e', '#2d6fd2', '#ffffff', '#ffc21a', '#2f9c66'))]; bt = [penguin.bowtie(f'mv_bt{k}', None, (0, 0, -9), .30, co_) for k, co_ in enumerate(('#2d6fd2', '#7a4ac8'))]; my = penguin.bowtie('mv_my', m.body, (1.02, 0, -.40), .62, '#e5432e', (0, R(20), 0)); g = random.Random(5); fly = [(g.uniform(-.045, .045), g.uniform(-.04, -.005), g.uniform(.075, .120), g.uniform(-.2, .2)) for _ in range(7)]; T0 = 13
    def step(f):
        st(f); z = tk(f, (0, .95), (13, -.10, 'in'), (18, -.42, 'out'), (30, .02), (46, .06)); j = hit(f, 13, 1, 14, 1.1); a = tk(f, (0, -58), (13, -16, 'in'), (30, -12)); swim(m, f, .52, 1.75, z - .10, hd=-108 + 6 * math.sin(f * .1), p=a, r=tk(f, (0, 22), (13, 0)), s=.92, wag=5, jaw=tk(f, (0, 30), (12, 24), (16, 13), (46, 13)), hp=tk(f, (0, -4), (18, 8), (30, 8)), hy=tk(f, (28, 0), (36, 10)), lid=tk(f, (0, -.2), (12, .95, 'l'), (24, .95), (29, .15), (38, .45)), gy=tk(f, (28, 0), (33, -8)), cr=tk(f, (28, 0), (32, 13), (38, 11)), low=tk(f, (34, .1), (42, .6)), ba=tk(f, (0, 20), (28, -14)))
        q = W(m.jaw, (1.18, 0, -.16)); mr = m.jaw.matrix_world.to_3x3().normalized(); c.location = q; c.rotation_euler = (mr @ Matrix.Rotation(R(90), 3, 'Z')).to_euler(); l.rotation_euler = (R(tk(f, (T0, 0), (T0 + 3, 118, 'b'), (46, 104))), 0, 0); my[0].scale = (.62 * tk(f, (27, 0), (32, 1, 'b')) + Z,) * 3
        for k, (e, (vx, vy, vz, tw)) in enumerate(zip(cl + [b[0] if isinstance(b, (tuple, list)) else b for b in bt], fly)): t = f - T0 - k * .5; e.location = (.05 + vx * t, .3 + vy * t, .55 + vz * t - .0036 * t * t) if t > 0 else (0, 0, -9); e.rotation_euler = (.3 * math.sin(t * .3 + k), .5 * math.sin(t * .25 + k), tw * t)
        for k, w in enumerate(w1): w.scale = (.5 + .05 * max(0, f - 13 - 5 * k),) * 3 if f > 13 + 5 * k else (Z,) * 3
        d1(f); pf(f); v(f, tk(f, (0, (.0, -3.6, .70)), (18, (.0, -3.3, 1.15)), (46, (.03, -2.75, 1.20))), tk(f, (0, (.06, 0, .85)), (15, (.06, 0, .55)), (46, (.07, 0, .52))), 31, shake=.022 * abs(j))
    return step
def sunball(at, r=1.5):
    s_ = sphere('mv_sun', at, (r * .34,) * 3, emission('sun_nofog', '#fff6d8', 3.0), None, 40); s_.visible_shadow = False; n = 60; V, C_ = [(0, 0, 0)], [(.55,) * 3]
    for q, k in ((.34, .5), (.6, .22), (1.0, .08), (1.6, 0)): V += [(math.cos(i / n * math.tau) * q * r, 0, math.sin(i / n * math.tau) * q * r) for i in range(n)]; C_ += [(k,) * 3] * n
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + b * n + i, 1 + b * n + n + i, 1 + b * n + n + (i + 1) % n, 1 + b * n + (i + 1) % n) for b in range(3) for i in range(n)]; h = raw('mv_halo', V, F, C_, river.glow('halo', '#ffe9b0', 1.5), None); h.visible_shadow = False; h.location = (at[0], at[1] - .1, at[2]); return s_
def bits(n=46, seed=3):
    """Shreds of cloud that fly by: speed you can see."""
    g = random.Random(seed); m = pbr('wisp', '#fffaf0', rough=1, spec=0, alpha=.55); L = [(sphere(f'fx_ct{i}', (0, 0, -90), (1, 1, 1), m, None, 14), g.uniform(-2.4, 2.4), g.uniform(-1.6, 3.4), g.uniform(-1.6, 3.0), g.uniform(.05, .20)) for i in range(n)]; [setattr(o[0], 'visible_shadow', False) for o in L]; return L
def fl(b, up=.75, dn=.75): return dict(up=max(0, b) * up, down=max(0, -b) * dn, spread=1 - max(0, b) * up - max(0, -b) * dn)
def p7b():
    ice.heaven(z=-1.6, seed=4, near=-2); q = quetz.Quetz(); v = View(30, 0); eyel((-1.1, -3.2, 1.6), 34, (1, .92, .8), 1.2, (66, 0, -18)); sunball((.25, 26, 5.2), 6.5); b = bits(); pf = Puff('cp', 60, (0, .3, -.75), 50, .26, 1.8, '#fffaf0', up=1.1, life=22); fl_ = flash(56); cl = [inst(bpy.data.objects[f'src_cl{k % 4}'], f'mv_cw{k}', (x, y, z), (0, 0, k), s_) for k, (x, y, z, s_) in enumerate(((-.5, .5, -.95, .9), (.6, .6, -1.0, .95), (0, .2, -1.10, 1.0), (-1.2, 1.1, -1.1, 1.1), (1.3, 1.2, -1.05, 1.1)))]
    for o in cl: o.hide_render = o.hide_viewport = False
    def step(f):
        fl_(f); u = tk(f, (46, -2.6), (56, .28, 'out'), (92, .12)); op = tk(f, (51, 0), (57, 1, 'b')); w = fl(math.sin((f - 57) * .20) * tk(f, (60, 0), (66, 1))) if f >= 57 else dict(push=1 - op, spread=op); j = hit(f, 56, 1, 14, 1.1)
        Q(q, f, .0, .1, u - .08, hd=-88 + 4 * math.sin(f * .1), p=tk(f, (46, -52), (58, -20), (92, -14)), s=.42, hs=1.3, wing=w, np_=tk(f, (46, 26), (58, 38), (92, 42)), hp=tk(f, (46, -26), (57, 2, 'b'), (92, 6)), hy=tk(f, (62, 0), (72, 16), (86, -14)), hip=70, knee=-24, jaw=tk(f, (46, 4), (57, 22, 'b'), (72, 8), (92, 6)), lid=tk(f, (46, .5), (56, -.2, 'b'), (72, .28)), smile=tk(f, (56, .2), (66, .7)), brow=2, ba=tk(f, (46, 12), (58, 0)), r=3 * math.sin(f * .14)); pf(f)
        for o, x, y, z, r in b: zz = (z + 1.6 - .06 * (f - 46) * (1 + r * 3)) % 4.6 - 1.6; o.location = (x * 1.2, y, zz); o.scale = (r * .10, r * .10, r * 2.2)
        v(f, tk(f, (46, (.35, -3.3, .15)), (57, (.12, -3.7, 1.00)), (92, (-.10, -3.1, 1.25))), tk(f, (46, (.0, 0, .62)), (57, (.0, 0, 1.32)), (92, (.0, 0, 1.38))), 29, roll=tk(f, (46, -4), (92, 3)), shake=.018 * abs(j))
    return step
def p7c():
    ice.heaven(z=-3.4, seed=7, near=-6); q = quetz.Quetz(); v = View(26, 0); eyel((-1.4, -1.5, 4.0), 40, (1, .92, .8), 1.4, (30, 0, -30)); b = bits(40, 5)
    def step(f):
        w = fl(math.sin((f - 92) * .20 + .6)); Q(q, f, .0, .2, 0, hd=-90, p=2, s=.40, hs=1.25, wing=w, np_=52, hp=-30, hy=8 * math.sin(f * .15), hip=74, knee=-14, jaw=6, lid=.2, smile=.5, r=10 * math.sin((f - 92) * .10), brow=1)
        for o, x, y, z, r in b: yy = (y + 1.6 + .14 * (f - 92) * (1 + r)) % 5.0 - 1.6; o.location = (x * 1.3, yy, z * .8 - .6); o.scale = (r * .10, r * 2.4, r * .10)
        v(f, tk(f, (92, (.05, -2.3, 3.55)), (122, (.0, -1.5, 4.35))), tk(f, (92, (0, -.10, .72)), (122, (0, -.05, .75))), 24, roll=tk(f, (92, -8), (122, 10)))
    return step
def p7d():
    ice.heaven(z=-2.4, seed=9, near=-5); q = quetz.Quetz(); v = View(32, 0); eyel((.8, -2.8, 2.2), 30, (1, .92, .8), 1.2, (60, 0, 16)); b = bits(44, 8); sunball((-9, 30, 7.5), 6)
    def step(f):
        w = fl(math.sin((f - 122) * .20), .6, .6); tn = tk(f, (124, 0), (131, 1)); sh = tk(f, (133, 0), (138, 1, 'b'), (146, 1), (150, 0)); Q(q, f, -.72, .5, .10 + .05 * math.sin(f * .2), hd=-28, p=-2, s=.42, hs=1.35, wing=w, np_=40 - 14 * tn, hp=-24 + 26 * tn, hy=-20 * tn, hr=-12 * sh, hip=72, knee=-20, jaw=tk(f, (122, 6), (132, 2), (137, 6, 'b'), (148, 3)), lid=(tk(f, (122, .2), (134, .45)), tk(f, (122, .2), (134, .25), (143, .25), (145, .98, 'l'), (149, .25))), smile=.4 + .5 * sh, brow=(1 + 1.6 * sh, .4), r=-8, gy=-8 * tn)
        for o, x, y, z, r in b: xx = (x + 2.4 - .15 * (f - 122) * (1 + r)) % 5.4 - 2.7; o.location = (xx, y + 2.4, z); o.scale = (r * 2.4, r * .10, r * .10)
        pos, lk = aim(q, f, tk(f, (122, 2.8), (136, 1.75), (157, 1.55)), .15, .08, .22, .02, -.14); v(f, pos, lk, 33, roll=tk(f, (122, 4), (157, -3)))
    return step


# ---------------------------------------------------------------- 8 landing
def lux(q):
    c = props.juice(q.hd['bill'], (.86, 0, .055), 2.0); mk = props.sleepmask(q.head, (.13, 0, .285), 1.55, (0, R(-24), 0)); return c, mk
def p8a():
    ice.heaven(z=-2.2, seed=11, near=-5); q = quetz.Quetz(); lux(q); v = View(31, 0); eyel((-.9, -2.8, 2.0), 30, (1, .92, .8), 1.2, (62, 0, -20)); b = bits(34, 6); sunball((9, 32, 7), 6)
    def step(f):
        w = dict(glide=1 - .15 * (1 + math.sin(f * .12)), spread=.15 * (1 + math.sin(f * .12))); Q(q, f, .35, .55, .05 * math.sin(f * .1), hd=-128, p=0, s=.42, hs=1.35, wing=w, np_=36, hp=-32, hy=tk(f, (0, 4), (20, 16)), hip=74, knee=-16, jaw=2, lid=tk(f, (0, .62), (18, .72), (43, .60)), smile=.9, brow=.6, r=6 * math.sin(f * .07), idle=.4)
        for o, x, y, z, r in b: xx = (x + 2.4 + .08 * f * (1 + r)) % 5.4 - 2.7; o.location = (xx, y + 2.6, z - .4); o.scale = (r * 2.0, r * .10, r * .10)
        pos, lk = aim(q, f, tk(f, (0, 2.6), (43, 2.05)), -.35, .22, .55, .14, -.14); v(f, pos, lk, 32, roll=tk(f, (0, -3), (43, 3)))
    return step
def p8b():
    ice.heaven(z=-3.0, seed=11, near=-6); q = quetz.Quetz(); c, mk = lux(q); v = View(36, 0); eyel((-.9, -2.8, 2.4), 30, (1, .92, .8), 1.2, (62, 0, -20)); b = bits(30, 6); dr = pbr('sweat', '#bfeaff', rough=.04, spec=1); sw = [sphere(f'mv_sw{k}', (0, 0, -9), (.022, .022, .032), dr, None, 16) for k in range(2)]
    def step(f):
        a = tk(f, (74, 0), (80, 1)); lk = tk(f, (80, 0), (84, 1, 'b')); bk = tk(f, (89, 0), (92, 1, 'b')); Q(q, f, .20, .50, .02 * math.sin(f * .1), hd=-128, p=0, s=.46, hs=1.35, wing=dict(glide=1), np_=36, hp=-30 + 8 * lk - 8 * bk, hy=tk(f, (43, 6), (62, 14), (80, 8), (92, 26)), hip=74, knee=-16, jaw=tk(f, (43, 2), (72, 2), (82, 0), (90, 3), (93, 15)), lid=(tk(f, (43, .66), (66, .66), (72, .25), (81, .1), (84, -.5, 'b')), tk(f, (43, .66), (76, .6), (81, .1), (84, -.5, 'b'))), smile=.9 * (1 - tk(f, (76, 0), (84, 1))), brow=tk(f, (60, .6), (82, 2.6)), ba=-18 * lk, gp=26 * lk * (1 - bk), gy=0, ew=1 + .16 * lk, idle=.4, hr=2.0 * math.sin(f * 2.4) * lk, cr=0)
        t = max(0, f - 85); c.location = (.86, -.0032 * t * t, .055 + .010 * t * (t < 60) - .0040 * t * t * (t > 3)); c.rotation_euler = (R(9 * t), 0, 0)
        for k, s_ in enumerate(sw): p = W(q.head, (.02, (.16 if k else -.16), .22)); t = max(0, f - 82 - 3 * k); s_.location = (p.x, p.y - .06, p.z - .010 * t) if t > 0 else (0, 0, -9)
        for o, x, y, z, r in b: xx = (x + 2.4 + .08 * f * (1 + r)) % 5.4 - 2.7; o.location = (xx, y + 2.8, z - .4); o.scale = (r * 2.0, r * .10, r * .10)
        pos, lk = aim(q, f, tk(f, (43, 1.75), (76, 1.50), (84, 1.28), (95, 1.18)), -.20, .14, tk(f, (43, .50), (84, .28)), .04, -.02); v(f, pos, lk, 34)
    return step
TIE = float(os.environ.get('TIE', 60)); HP, CZ, CD, FY, FP = [float(os.environ.get(k, d)) for k, d in (('HP', -14), ('CZ', -.08), ('CD', .92), ('FY', 0), ('FP', 0))]; GY, GP = float(os.environ.get('GY', 30)), float(os.environ.get('GP', 0))                                    # the stuck stare at the viewer
ROW = [(.62, 1.05), (1.02, 1.30), (1.46, 1.52), (1.92, 1.76)]
def crowd():
    fb_ = ice.slab('floeb', 1.0, (), 5); fb_.location = (1.50, 1.62, 0); return [penguin.Penguin(f'g{k}', C, furn=(1, .55, .45, .4)[k]) for k, C in enumerate(('hero', 'q1', 'q2', 'q3'))], [props.suitcase(f'mv_cs{k}', s=1.12) for k in range(4)]
def p8e(): return p8c(True)                                                                         # the stare: same moment, camera right in front of his stuck face
def p8c(face=False):
    ds, cs = crowd(); r_ = [(.56, .55)] + [(a - .06, b - .25) for a, b in ROW[1:]]; [setattr(c[0], 'location', (a + .27, b - .03, 0)) for c, (a, b) in zip(cs, r_)]
    st, o, fm = home('ice', R0=.95); q = quetz.Quetz(); v = View(29, 0); eyel((-.8, -2.6, 1.6), 10, (1, .95, .85), .8, (62, 0, -20)); HIT = (109, 116, 123); XX = (2.55, 1.75, .98); sp = [drops(f'd{k}', 44, (x, .55, WL), t, .085, .045, .020, 22, k + 2) for k, (t, x) in enumerate(zip(HIT, XX))]; pf = [Puff(f'sp{k}', 14, (x, .5, WL), t, .10, .4, '#ffffff', up=.3, life=12, seed=k) for k, (t, x) in enumerate(zip(HIT, XX))]; sn = Puff('sn', 12, (-.42, .40, .0), 130, .07, .5, '#ffffff', up=.18, life=10); cr = crumbs('cr', 26, (-.42, .25, .02), 130, .055, .030, .011); s1 = Stars('st', 7, 130, .035, .3, 12, '#ffe36a', 2)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); j = hit(f, 130, 1, 16, .9); o.location.z = z + .03 * j; o.rotation_euler = (0, R(2 * j), 0); K = [(95, 4.6, 3.3), (109, 2.75, .0)]
        if f < 109: t = (f - 95) / 14; x, zz = 4.4 - 1.65 * t, 3.4 * (1 - t ** 1.6) + .02; an = 30 + 26 * t; ro = f * 3
        elif f < 130:
            k = sum(f >= t for t in HIT) - 1; t0 = HIT[k]; t1 = (HIT + (130,))[k + 1]; xs = (2.75, 1.95, 1.18, .42); t = (f - t0) / (t1 - t0); x = xs[k] + (xs[k + 1] - xs[k]) * t; zz = (.55, .46, .72)[k] * 4 * t * (1 - t); an = (-26, 200, 60)[k] * 0 + (-20 + 60 * t if k != 2 else -20 + 104 * t); ro = (360 * t if k == 1 else 0)
        else: x, zz, an, ro = .42, 0, 84 + 7 * j, 0
        if f < 130: w = dict(up=.5 + .5 * math.sin(f * 1.4), spread=.5 - .5 * math.sin(f * 1.4)) if f < 109 else dict(up=.6, spread=.4) if (f // 3) % 2 else dict(down=.7, spread=.3)
        else: w = dict(up=.35 + .3 * j, spread=.65 - .3 * j)
        S = .30
        if f < 130: Q(q, f, x, .45, zz - .25, roll3=(0, an + ro * 1.0, 180), s=S, hs=1.35, wing=w, np_=30, hp=-20, hip=60 + 20 * math.sin(f), knee=-30, jaw=24, lid=-.5, ew=1.2, ba=-18, brow=2, idle=1); c_ = W(q.body, (0, 0, 0)); q.root.location = q.root.location + (Vector((x + .15, .45, max(.10, zz + .30))) - c_)
        else: Q(q, f, .30, .42, 0, roll3=(0, 62 + 5 * j, 180), s=S, hs=1.35, wing=w, np_=44, hp=-68 if face else HP, hip=(50 + 14 * math.sin(f * .5) + 20 * j, 34 - 14 * math.sin(f * .5)), knee=-30, jaw=0, lid=max(tk(f, (130, .98), (138, .98), (141, .42)), blink(f, 149)), gy=FY if face else GY, gp=FP if face else GP, cr=0, ba=0, brow=0, idle=.6, tie=TIE); g = W(q.hd['bill'], (1.55, 0, -.05)); q.root.location = q.root.location + (Vector((-.42, .28, -.10)) - g)
        for k, (a_, b_) in enumerate(r_): P(ds[k], f, a_, b_, 0, hd=-100, hy=tk(f, (109, 34), (130, -14), (145, -10 - 10 * (k > 0))), hp=tk(f, (109, -14), (130, 2)), lid=(.05, .0, .5, .2)[k], jaw=tk(f, (128, 2), (131, 14), (142, (1, 12, 2, 5)[k])), fl=14, fr=14, sq=.10 * j, seed=k + 3)
        [a(f if f < 133 else 999) for a in sp + pf]; sn(f + 14 * face); cr(f + 14 * face); h = W(q.head, (.1, 0, .2)); s1(f if not face else 999, (h.x, h.y - .1, h.z + .1)); fx = tk(f, (95, 4.0), (109, 2.45, 'l'), (130, .22, 'l'), (134, .06)); fz = tk(f, (95, 2.6), (102, 1.55), (109, .75), (130, .70), (134, .64))
        if face:
            c = W(q.head, (.22, 0, .04)); a = tk(f, (134, 0), (157, 1)); v(f, (c.x - CD + .30 * a, c.y - .20 + .16 * a, max(.10, c.z + CZ)), (c.x, c.y, c.z - .03), 29, shake=.010 * abs(hit(f, 134, 1, 6, 1.5))); return
        v(f, (fx + .05, tk(f, (95, -4.8), (109, -4.4), (130, -3.7), (134, -3.3)), fz + .12), (fx, 0, fz), 29, shake=.018 * sum(abs(hit(f, t, 1, 7, 1.5)) for t in HIT + (130,)))
    return step
def p8d():
    st, o, fm = home(); q = quetz.Quetz(); ds, cs = crowd(); t = hold(ds[0], None); v = View(35, 0); eyel((-.7, -1.4, .9), 5, (1, .95, .85), .6, (60, 0, -28))
    def step(f):
        st(f - 189 + 0); z, rx, ry = ice.bob(f - 189, .5); o.location.z = z; g = tk(f, (174, 0), (186, 1, 'in')); Q(q, f, .30, .42, 0, roll3=(0, 62, 180), s=.30, hs=1.35, wing=dict(up=.35, spread=.65), np_=44, hp=HP, hip=(50 + 24 * math.sin(f * .62), 34 - 24 * math.sin(f * .62)), knee=-30, jaw=0, lid=max(.30, blink(f, 158)), gy=GY, gp=GP, cr=0, ba=0, brow=0, idle=.6, tie=TIE); b = W(q.hd['bill'], (1.55, 0, -.05)); q.root.location = q.root.location + (Vector((-.42 - 2.6 * g, .28, -.10 - .8 * g)) - b)
        s_ = tk(f, (164, 0), (181, 1)); d = ds[0]; e = tk(f, (180, 0), (188, 1)); x0, y0 = .56, .55; m_ = lambda a, b_: a + (b_ - a) * e
        look_ = tk(f, (145, 0), (150, 1), (157, 1), (163, 0)); pose0(d, f - 189, z=z, x=x0 + (-.06 - x0) * s_, y=y0 + (0 - y0) * s_, hd=m_(-100 - 14 * s_, -62), hy=m_(tk(f, (145, -10), (150, -62), (157, -62), (163, 14)), 0), hp=m_(tk(f, (150, 10), (163, -2)), -3), fr=m_(14, 145), fl=m_(12, 26), fb=(0, m_(0, 14)), fs=(0, m_(0, 10)), lid=m_(tk(f, (145, .3), (150, .0), (158, .0), (163, .55)), .26), smile=m_(0, .45), jaw=m_(1, 3), brow=(m_(0, .8), m_(.2, 1.8)), walk=(f - 164) / 3.4 if 164 < f < 181 else None, amp=16, cp=-5 * e, np_=-4 * e, gy=m_(0, -14), idle=1); t.scale = (max(Z, 1.25 * tk(f, (178, 0), (184, 1))),) * 3; upright(t, 6 * math.sin((f - 189) * .3))
        cs[0][0].location = (.83 + (CASE[0][0] - .83) * s_, .50 + (CASE[0][1] - .50) * s_, z + abs(.05 * math.sin((f - 164) * .9)) * (164 < f < 181)); cs[0][0].rotation_euler = (0, 0, R(CASE[1]))
        for k in (1, 2, 3):
            a, b_ = ROW[k][0] - .06, ROW[k][1] - .25; mv = tk(f, (168 + 3 * k, 0), (180 + 3 * k, 1)); out = tk(f, (181, 0), (188, 1, 'in')); a += -.20 * mv + 3.0 * out; b_ += -.08 * mv; P(ds[k], f, a, b_, z, hd=-104, hy=tk(f, (145 + k, -20), (150 + k, -52), (158 + k, -46), (166, 0)), walk=(f - 168 - 3 * k) / 3.2 if 168 + 3 * k < f < 180 + 3 * k else None, lid=(.0, .5, .2)[k - 1], jaw=(12, 2, 5)[k - 1], ba=(-14, 10, 0)[k - 1], fl=14, seed=k + 3); c = cs[k][0]; c.location = (a + .27, b_ - .03, z); c.rotation_euler = (0, 0, R(9))
        u = tk(f, (157, .06), (166, .30), (187, 1)); A, B = (Vector((.16, -2.85, .86)), Vector((.13, 0, .70))), (Vector((.03, -1.28, .42)), Vector((.030, 0, .400))); lens = 29 + 6 * u; anim_cam = (A[0].lerp(B[0], u), A[1].lerp(B[1], u)); v(f, anim_cam[0], anim_cam[1], lens, hand=1 - u)
    return step
