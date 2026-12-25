from clips_head import *


# ---------------------------------------------------------------- 1 the ice
def home(mood='ice', R0=.95, bites=(), **k):
    st = ice.sea(mood, **k); o = ice.slab('floe', R0, bites, 1); fm = ice.foam('fm', R0); return st, o, fm
CASE = ((.262, -.03, 0), 9)
def pose0(d, f, **k): P(d, f, **{**dict(x=-.06, y=0, hd=-62, np_=-4, hp=-3, hy=0, hr=0, fl=26, fr=128, fs=(0, 10), fb=(0, 14), jaw=3, lid=.26, smile=.45, brow=(.8, 1.8), ba=0, cp=-5, gy=-14, gp=0), **k})
def hold(d, par, sd=-1):
    """Ticket in the tip of a flipper."""
    t = props.ticket(par=d.flip[sd][1], s=1.25); t.location = (.030, .060 * sd, -.195); return t
def cam0(v, f, u=0.0): v(f, (.03 - .02 * u, -1.28 + .06 * u, .42 - .02 * u), (.030 + .02 * u, 0, .400 - .012 * u), 35)
def upright(t, yaw):
    """Keeps the ticket straight for the reader."""
    upd(); m = t.parent.matrix_world.to_3x3().normalized().inverted() @ Matrix.Rotation(R(yaw), 3, 'Z'); t.rotation_euler = m.to_euler()
def p1a():
    st, o, fm = home(); d = penguin.Penguin(); c, l = props.suitcase(s=1.12); c.location, c.rotation_euler = CASE[0], (0, 0, R(CASE[1])); t = hold(d, None); v = View(35, 6, d.head); eyel((-.7, -1.4, .9), 5, (1, .95, .85), .6, (60, 0, -28)); m = mosa.Mosa(); pf = Puff('sn', 12, (-.06, -.02, .01), 1, .05, .30, '#ffffff', up=.10, life=12)
    def step(f):
        st(f); pf(f); er = tk(f, (17, 0), (27, 1, 'out'), (47, 1), (54, 0, 'in')); swim(m, f, .70, 3.35, -1.75 + 1.40 * er + .015 * math.sin(f * .2), hd=-100, p=-12, s=1.0, wag=3, jaw=0, lid=max(tk(f, (17, .3), (30, .25), (40, .5)), blink(f, 37)), ba=20, gy=-8); z, rx, ry = ice.bob(f, .5); o.location.z = z; hop = max(0, math.sin((f - 1) * .55)) * math.exp(-f * .13) * .075; wv = tk(f, (38, 0), (43, 1), (54, 1), (58, .6)); wk = blink(f, 47)
        pose0(d, f, z=z + hop, hy=tk(f, (10, 0), (16, -16), (26, -16), (34, 8), (44, 0)), hp=-3 + tk(f, (12, 0), (20, -9), (34, -9), (42, 2)), hr=tk(f, (10, 0), (17, -7), (36, -4), (44, 11)) + 3 * math.sin(f * .45) * tk(f, (4, 0), (12, 1)), r=3.5 * math.sin(f * .42) * tk(f, (3, 0), (10, 1)), sq=.05 * math.sin(f * .55) * math.exp(-f * .12), fr=128 + 10 * wv + 9 * wv * math.sin(f * .9), fb=(0, 14 + 10 * wv * math.sin(f * .9 - .6)), fl=tk(f, (10, 26), (17, 70, 'b'), (27, 74), (34, 26)), fs=(tk(f, (10, 0), (17, 52, 'b'), (27, 56), (34, 0)), 10), lid=(max(.26, wk), .26 - .1 * wv), smile=.45 + .5 * wv, brow=(.8 + .8 * wv, 1.8), jaw=3 + 9 * wv, tie=8 * hit(f, 18, 1, 12, 1.2), bob=.006 * math.sin(f * .42))
        c.location.z = z + abs(hit(f, 2, .03, 9, .9)); upright(t, 6 * math.sin(f * .3)); u = tk(f, (0, 0), (14, .26), (38, .78), (58, 1.12)); sx = .10 * math.sin(f * .11) * tk(f, (0, 0), (12, 1)); v(f, (.03 - .03 * u + sx, -1.28 + .33 * u, .42 + .04 * u), (.030 - .035 * u, 0, .400 + .055 * u), 35, shake=.006 * abs(hit(f, 5, 1, 7, 1.3)))
    return step
def p1b():
    st, o, fm = home(R0=1.75, clear=6, seed=8, floes=10); d = penguin.Penguin(); c, l = props.suitcase(s=1.12); c.location = (-1.02, .10, 0); v = View(33, 5.6, d.head); pf = Puff('sn', 14, (.30, 0, .03), 95, .07, .30, '#ffffff', up=.16, life=15); cr = crumbs('cr', 24, (.32, 0, .05), 95, .040, .030, .016)
    X_ = lambda f: tk(f, (58, -.86), (84, -.10, 'l'), (95, .30, 'l'), (112, .98, 'out'))
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .5); o.location.z = z; air = tk(f, (83, 0), (95, 1, 'l')); hgt = .30 * math.sin(math.pi * air) if 0 < air < 1 else 0; dn = tk(f, (84, 0), (94, 1)); fl_ = 74 + 62 * math.sin(f * (1.15 if f < 84 else 2.2)); x = X_(f); j = hit(f, 95, 1, 9, 1.5); up = tk(f, (100, 0), (110, 1))
        P(d, f, x + .19 * dn * 0, 0, z + hgt + .118 * dn * (1 if f >= 94 else ss(84, 94, f)), roll3=(0, 86 * dn, 6 * math.sin(f * .6) * (f > 95)), walk=f / 3.1 if f < 84 else None, amp=26, legs=None if f < 84 else (-30 + 20 * math.sin(f), -30 - 20 * math.sin(f)), np_=tk(f, (58, 6), (84, -14), (95, -50), (103, -34)), hp=tk(f, (58, 0), (84, -14), (95, -30), (103, -26)), fl=fl_ if f < 95 else 88 + 20 * j, cp=-10 * dn, sq=.16 * abs(j), jaw=tk(f, (58, 12), (84, 26), (95, 34, 'l'), (99, 4)), lid=tk(f, (58, .05), (92, -.4), (95, .98, 'l'), (100, .98), (106, .45)), ba=tk(f, (58, 14), (84, 16), (95, -16), (106, -12)), brow=1, gp=tk(f, (58, 0), (84, -14), (100, 0)), gy=tk(f, (100, 0), (108, -34)), smile=.1, tail=30 * math.sin(f * 1.1))
        pf(f); cr(f); cx = x + .10 + .10 * dn; v(f, (cx + .14, -1.72, .34 + .10 * dn), (cx, 0, .34 - .10 * dn), 34, shake=.010 * abs(j))
    return step
def p1c():
    b = ((68, .40, .46),); st, o, fm = home(R0=1.05); o2 = ice.slab('floe2', 1.05, b, 1); sw = swap((o, 0), (o2, 137)); d = penguin.Penguin(); m = mosa.Mosa(); v = View(33, 6, d.head); c, l = props.suitcase(s=1.12); c.location = (-.40, .10, 0); c.rotation_euler = (0, 0, R(-14)); B = (.30, .78, .02); sp, cr = drops('dr', 60, B, 136, .085, .045, .020, 28), crumbs('cr', 26, B, 137, .07, .03, .035); pf = Puff('mist', 14, B, 136, .16, .5, '#ffffff', up=.4, life=18)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); j = hit(f, 137, 1, 14, .9); z += .022 * j; sw(f, z, 2.2 * j, 0); rise = tk(f, (118, 0), (133, 1), (137, .82, 'in'), (147, -1.2)); q = tk(f, (124, 0), (133, 1), (137, 0, 'in')); a = tk(f, (137, 0), (143, 1), )
        swim(m, f, .42, 3.02 - .10 * q, -1.18 + .78 * rise, hd=-94, p=tk(f, (118, -18), (133, -12), (137, -6, 'in'), (149, -12)), s=1.0, wag=4, jaw=36 * q, hp=-22 * q, lid=.1, ba=18)
        tn = tk(f, (141, 0), (152, 1)); bk = tk(f, (153, 0), (157, 1)); P(d, f, -.10, -.12, z + .01 * abs(j), hd=-80 + 34 * tn, legs=None, sq=.10 * abs(hit(f, 113, 1, 8, 1.2)) + .10 * max(0, j) + .10 * tk(f, (112, 1), (118, 0)), hy=118 * tn * (1 - bk) + 10 * bk, hp=tk(f, (112, 14), (122, 4), (137, -6), (152, -4)), np_=tk(f, (112, 12), (122, 0)), gy=(18 * tn) * (1 - bk), gp=0, lid=tk(f, (112, .5), (120, .35), (130, .35), (138, -.2, 'b'), (152, -.2), (157, -.55)), jaw=tk(f, (112, 2), (137, 3), (141, 12), (153, 8), (158, 20)), ew=1 + .22 * bk, brow=tk(f, (112, 0), (138, 2), (157, 2.6)), ba=-14, fl=tk(f, (112, 40), (122, 14), (138, 44, 'b'), (150, 20), (157, 46)), smile=0, tie=10 * j)
        sp(f); cr(f); pf(f); c.location.z = z + .05 * abs(hit(f, 137, 1, 12, 1.0)); fall = tk(f, (155, 0), (163, 1, 'in')); v(f, (.10 + .05 * tn, -1.72 + .15 * tn - .1 * fall, .82 - .62 * fall), (.10, .1, .34 - .18 * fall), 33, shake=.014 * abs(j) + .004 * q)
    return step


# ---------------------------------------------------------------- 2 the mosasaur
def p2a():
    S = 2.2; st = ice.under(surf=S); fl = ice.slab('floe', .52, ((35, .20, .16), (200, .18, .14)), 1, th=.2); fl.location = (-.05, .15, S + .085); m = mosa.Mosa(); b = props.bus(); b.scale = (.60,) * 3; v = View(27, 0); cr = [sphere(f'fx_cc{i}', (0, 0, -90), (1, 1, 1), pbr('icebit', '#f2faff', rough=.5, spec=.4), None, 12) for i in range(26)]; g = random.Random(4); cd = [(g.uniform(-.14, .14), g.uniform(-.14, .14), g.uniform(.010, .030), g.uniform(0, 34)) for _ in cr]; tr = Trail('bt', 26, lambda f: (tk(f, (28, 3.4), (48, 1.35, 'out')), 3.4, .55), 28, 58, .03, .3, .05)
    def step(f):
        st(f); ch = abs(math.sin(f * .62)); w = tk(f, (24, 0), (38, 1)); swim(m, f, .55, .95, .92 + .05 * math.sin(f * .1), hd=-128, p=-14, s=.60, wag=11, jaw=5 + 13 * ch * (f < 30) + 3 * w, hp=-10 + 5 * ch, lid=tk(f, (0, .35), (26, .35), (34, -.1), (56, .05)), gy=tk(f, (28, 0), (36, 30)), gp=tk(f, (0, -12), (28, 0)), ba=12, hy=tk(f, (30, 0), (42, 16)))
        fl.location.z = S + .085 + .02 * math.sin(f * .15); h = W(m.jaw, (.9, 0, -.05))
        for o, (x, y, r, t) in zip(cr, cd): k = (f - t) % 34; o.location = (h.x + x, h.y + y, h.z - .012 * k - .0006 * k * k) if f >= t else (0, 0, -90); o.scale = (r,) * 3
        bx = tk(f, (28, 4.6), (46, 2.15, 'out')); b.location = (bx, 2.55 + (bx - 2.15) * 1.28, .10 + .05 * math.sin(f * .2)); b.rotation_euler = (0, R(-3 + 2 * math.sin(f * .2)), R(-128)); tr.at = lambda t: (tk(t, (28, 3.9), (46, 1.5, 'out')), 2.2, 1.0); tr(f, S)
        v(f, tk(f, (0, (-.35, -2.2, .78)), (24, (-.40, -2.35, .74)), (42, (-.75, -4.1, .50)), (60, (-.80, -4.3, .50))), tk(f, (0, (-.05, .2, 1.36)), (24, (-.05, .2, 1.30)), (42, (.45, .9, 1.06)), (60, (.45, .9, 1.04))), tk(f, (0, 30), (42, 27)))
    return step
def p2b():
    st, o, fm = home(R0=.80, bites=((68, .30, .30), (150, .24, .20)), clear=6); d = penguin.Penguin(); t = hold(d, None, 1); m = mosa.Mosa(); v = View(33, 7, d.head); S = 1.55; ex, ey = .50, 1.02; w1 = river.ripples(1.1, 1.05, WL + .01, [(.9, .05), (1.25, .03)], '#ffffff', .7, .45, 6)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); o.location.z = z; r = tk(f, (58, -.95), (74, 0, 'out')); lk = tk(f, (92, 0), (98, 1)); swim(m, f, ex + 1.80 * S, ey + .28, -.02 + r + .015 * math.sin(f * .12), hd=180, s=S, wag=2, jaw=3 + 2 * math.sin(f * .3), lid=max(tk(f, (62, .25), (78, .15)), blink(f, 86)), gy=-14 - 10 * lk, gp=tk(f, (62, 0), (76, 22), (96, 30)), ba=4, p=-3)
        s_ = tk(f, (66, 0), (76, 1)); up = tk(f, (98, 0), (108, 1)); P(d, f, -.24, -.10, z, hd=-58 + 74 * s_ - 60 * up, hy=tk(f, (60, 20), (74, 20), (98, 14), (108, 0)), hp=tk(f, (62, 0), (74, -14), (98, -14), (108, -30)), np_=-6 * s_ - 10 * up, lid=tk(f, (60, .1), (70, -.45, 'b'), (98, -.3), (108, -.1)), jaw=tk(f, (62, 4), (72, 18), (88, 4), (100, 6), (112, 22)), ew=1 + .14 * s_, brow=2, ba=-14 * (1 - up), fl=tk(f, (72, 14), (82, 82, 'b'), (98, 84), (108, 20)), fs=(tk(f, (74, 0), (82, 40)), 0), fr=12 + 20 * s_, bob=.004 * math.sin(f * 2.2) * s_ * (1 - up), tail=8 * math.sin(f * 1.5)); upright(t, 14); w1.scale = (1 + .10 * math.sin(f * .2),) * 3
        v(f, tk(f, (60, (-.02, -1.75, .34)), (118, (-.10, -1.50, .36))), tk(f, (60, (.06, .3, .40)), (118, (.02, .3, .46))), 33)
    return step
def p2c():
    A = ((68, .30, .30), (150, .24, .20)); st, o, fm = home(R0=.80, bites=A, clear=6); o2 = ice.slab('floe2', .80, A + ((-4, .20, .24),), 1); sw = swap((o, 0), (o2, 142)); d = penguin.Penguin(); m = mosa.Mosa(); v = View(34, 7, d.head); B = (.66, -.03, 0); cr, sp = crumbs('cr', 26, B, 142, .035, .022, .018), drops('dr', 20, B, 143, .05, .03, .012, 20)
    def step(f):
        st(f); z, rx, ry = ice.bob(f, .6); j = hit(f, 142, 1, 10, 1.1); z += .010 * j; sw(f, z, 0, 1.6 * j); q = tk(f, (120, 0), (134, 1), (142, .05, 'in'), (145, .05)); inn = tk(f, (118, .55), (134, .04), (142, -.02), (146, .0), (153, .34)); mu = (4 * abs(math.sin(f * .9))) if f > 145 else 0
        swim(m, f, .40 + inn + 2.66 * .80 - .12, -.05, .05, hd=180, s=.80, wag=2, p=4, jaw=26 * q + mu, hp=-12 * q, lid=tk(f, (120, .2), (143, .55), (150, .1)), gy=-6, ba=tk(f, (120, 0), (146, -10)), low=tk(f, (144, .1), (150, .7)))
        P(d, f, -.10, -.02, z, hd=-40, hy=tk(f, (118, 20), (130, 26)), hp=tk(f, (118, 0), (134, 10), (146, 0)), lid=tk(f, (118, -.2), (140, -.35), (146, .1), (152, .35)), jaw=tk(f, (118, 4), (140, 14), (146, 3)), brow=2, ba=-14, fl=tk(f, (118, 16), (134, 40), (150, 14)), np_=-8, gy=6, sq=.08 * max(0, j), ew=1.08); sp(f); cr(f)
        v(f, tk(f, (118, (.24, -2.15, .48)), (161, (.28, -1.85, .42))), tk(f, (118, (.27, 0, .29)), (161, (.31, 0, .28))), 33, shake=.005 * abs(j))
    return step
