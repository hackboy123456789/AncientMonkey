"""All camera shots of the goat Short. Frames inside a clip are counted from the start of its SCENE, so they match the spoken words."""
import bpy, math, random
from rcore import *
import goat, river, jungle2, look2, anim
from look2 import C3, mix, ss, vmat, raw, paint
from jungle2 import M
from anim import *
from gact import goat as G, rex as X, grow
CL = [('g1a', 'g1_tail', 0, 46), ('g1b', 'g1_tail', 46, 75), ('g1c', 'g1_tail', 75, 120), ('g2a', 'g2_beard', 0, 39), ('g2b', 'g2_beard', 39, 78), ('g2c', 'g2_beard', 78, 112), ('g2d', 'g2_beard', 112, 141), ('g2e', 'g2_beard', 141, 180),
 ('g3a', 'g3_horns', 0, 53), ('g3b', 'g3_horns', 53, 111), ('g3c', 'g3_horns', 111, 146), ('g4a', 'g4_table', 0, 32), ('g4b', 'g4_table', 32, 96), ('g4c', 'g4_table', 96, 132), ('g5a', 'g5_teeth', 0, 43), ('g5b', 'g5_teeth', 43, 103), ('g5c', 'g5_teeth', 103, 130), ('g5d', 'g5_teeth', 130, 176),
 ('g6a', 'g6_frill', 0, 40), ('g6b', 'g6_frill', 40, 99), ('g6c', 'g6_frill', 99, 139), ('g6d', 'g6_frill', 139, 173), ('g7a', 'g7_crunch', 0, 34), ('g7b', 'g7_crunch', 34, 61), ('g7n', 'g7_crunch', 61, 87), ('g7c', 'g7_crunch', 87, 134), ('g7m', 'g7_crunch', 134, 163), ('g7d', 'g7_crunch', 163, 224), ('g7e', 'g7_crunch', 224, 270),
 ('g8a', 'g8_rock', 0, 30), ('g8b', 'g8_rock', 30, 51), ('g8c', 'g8_rock', 51, 98), ('g8d', 'g8_rock', 98, 127), ('g8f', 'g8_rock', 127, 183), ('g8e', 'g8_rock', 183, 207)]
EYE = [None, 1, .036]                                                                                    # object the camera dives into, its side, its size
ARCS = dict(g1a=.22, g1c=.45, g2a=.35, g2b=-.62, g2c=.40, g2e=-.50, g3a=-.30, g3b=.60, g3c=-.75, g4a=.30, g4b=.28, g4c=-.35, g5a=-.35, g5b=.75, g5c=-.60, g6a=.45, g6b=-.55, g6c=.40, g6d=.35, g7a=-.42, g7b=.30, g7n=.45, g7c=-1.0, g7d=.22, g7e=-.60, g8a=.35, g8b=.25, g8c=.35, g8d=-.75, g8f=-.28, g8e=.30)
def V2(a, b, u): return tuple(p + (q - p) * u for p, q in zip(a, b))
def stage(mood='noon', **k): k = dict(dict(land=True, clear=1.6, plants=.7), **k); return river.make(mood, **k)
def upd(): bpy.context.view_layer.update()
def W(o, p=(0, 0, 0)): upd(); return o.matrix_world @ Vector(p)
def lock(o, target, at=(0, 0, 0)):
    """Move o's root so that the local point `at` of pivot p sits on target. o = (root, pivot)."""
    r, p = o; d = Vector(target) - W(p, at); r.location = r.location + d
def off(h, x, y, z): return (h[0] + x, h[1] + y, h[2] + z)


def longtail(name, A, B, r0, r1):
    """The T. rex tail as one long noodle: shape key 'taut' pulls it from curve A to curve B."""
    n, m = 90, 22
    def ring(pts):
        P = catmull(pts, 14); L = [0.0]
        for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
        out, up = [], Vector((0, 0, 1)); Q = []
        for i in range(n + 1):
            s = L[-1] * (i / n) ** 1.25; k = max(1, next((j for j, l in enumerate(L) if l >= s - 1e-6), len(L) - 1)); u = (s - L[k - 1]) / max(1e-6, L[k] - L[k - 1]); Q.append(P[k - 1].lerp(P[k], u))
        for i, p in enumerate(Q):
            t = (Q[min(n, i + 1)] - Q[max(0, i - 1)]).normalized(); sd = t.cross(up); sd = sd.normalized() if sd.length > .1 else Vector((1, 0, 0)); v = sd.cross(t).normalized(); r = r0 + (r1 - r0) * (i / n) ** 1.7
            out += [p + (sd * math.cos(a) + v * math.sin(a)) * r for a in [j / m * math.tau for j in range(m)]]
        return out
    VA, VB = ring(A), ring(B); C_ = []
    for i in range(n + 1):
        w = math.sin(i * .95 + .6 * math.sin(i * .37)) * .5 + .5
        for j in range(m): up = math.sin(j / m * math.tau); c = mix(goat.RX1, goat.RX3, ss(.1, -.4, up) * .7); c = mix(c, goat.RX2, ss(.55, .8, w) * ss(-.35, .1, up) * .9); C_.append(mix(c, goat.RXB, ss(-.45, -.8, up)))
    F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]; o = raw(name, [tuple(v) for v in VA], F_, C_, goat.rexhide(), None); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='taut'); k.slider_max = 1.6; k.slider_min = -1
    for v, q in zip(VB, k.data): q.co = v
    EXTRA.append((k, 'value')); return k


class Puff:
    """Cartoon dust: soft balls that pop out and shrink."""
    def __init__(s, name, n, at, f0, r=.10, spread=.35, col='#e9dcc0', up=.25, life=16, seed=1):
        g = random.Random(seed); m = pbr('puff' + col, col, rough=1, spec=.05); s.o = []; s.f0, s.life, s.at = f0, life, at
        for i in range(n): a = i / n * math.tau + g.uniform(-.3, .3); q = sphere(f'fx_{name}{i}', (0, 0, -9), (1, 1, 1), m, None, 16); q.visible_shadow = False; s.o.append((q, math.cos(a) * spread * g.uniform(.6, 1.2), math.sin(a) * spread * g.uniform(.6, 1.2), up * g.uniform(.2, 1), r * g.uniform(.6, 1.3)))
    def __call__(s, f, at=None):
        t = (f - s.f0) / s.life; a = at or s.at
        for q, x, y, z, r in s.o:
            if not 0 <= t < 1: q.scale = (1e-5,) * 3; q.location.z = -9; continue
            e = 1 - (1 - t) ** 3; q.location = (a[0] + x * e, a[1] + y * e, a[2] + z * e + r * .3); q.scale = (r * min(1, t * 5) * (1 - t) ** .7,) * 3


def fly(q, f, t0, p, v, g=.006, spin=(0, 0, 0), floor=.0, r0=(0, 0, 0)):
    """Thrown object: flies from p with speed v, bounces once, lies still."""
    k = max(0, f - t0); z = p[2] + v[2] * k - .5 * g * k * k; T = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * (p[2] - floor)))) / g; k2 = min(k, T)
    if k > T: b = min(1, (k - T) / 9); z = floor + .10 * math.sin(math.pi * b) * (1 if b < 1 else 0); k2 = T + 3 * b
    q.location = (p[0] + v[0] * k2, p[1] + v[1] * k2, z); q.rotation_euler = [R(a + b * k2) for a, b in zip(r0, spin)]


def leafprop(name, par=None, L=.16, w=.055):
    m = M(); m.leaf(Vector((0, 0, 0)), Vector((1, 0, .12)), Vector((0, 0, 1)), L, w, C3('#4f9a3a'), C3('#a8d65c'), droop=.15); o = m.obj(name, vmat('leafv', rough=.55, spec=.25, trans=.12)); o.parent = par; return o
def tufts(name, pts, h=.42):
    """Tall ferns that can be cut one by one."""
    src = []
    for k in range(4):
        m = M(); g = random.Random(k)
        for i in range(26): b = g.uniform(0, 6.28); c = mix(C3('#4f8f34'), C3('#b7cf58'), g.random()); m.leaf(Vector((g.gauss(0, .05), g.gauss(0, .05), 0)), Vector((math.cos(b) * .30, math.sin(b) * .30, 1)), Vector((math.cos(b), math.sin(b), 0)), h * g.uniform(.7, 1.15), .040, c * .8, c, droop=.22)
        o = m.obj(f'src_tu{k}', vmat('leafv', rough=.55, spec=.25, trans=.12)); jungle2.hide(o); src.append(o)
    out = []
    for i, (x, y, z) in enumerate(pts): o = inst(src[i % 4], f'mv_{name}{i}', (x, y, z), (0, 0, i * 2.4), 1.0); o.hide_render = o.hide_viewport = False; out.append(o)
    return out
def biglog(par=None, L=1.3, r=.10):
    """Two halves of a trunk, bright wood at the break."""
    out = []; rng = random.Random(3)
    for sd in (1, -1):
        e = empty(f'log{sd}', (0, 0, 0), par); n, m = 24, 30; V_, F_, C_ = [], [], []
        for i in range(n + 1):
            for j in range(m):
                a = j / m * math.tau; t = i / n; jag = (.10 * abs(math.sin(a * 3.5 + sd)) + .05 * rng.random()) * (i == 0) * r * 8; q = r * (1 + .10 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 5))) + .06 * abs(math.sin(a * 8))); V_.append((math.cos(a) * q, sd * (t * L * .5 - jag * .25 + (.02 if i else 0)), math.sin(a) * q)); C_.append(C3('#f0cf96') if i < 2 else mix(C3('#a07a52'), C3('#6a4a30'), rng.random() * .6 + .2))
        F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [tuple(range(m)), tuple(range(n * m, n * m + m))]; raw(f'log_m{sd}', V_, F_, C_, vmat('logv', rough=.85, spec=.15, fine=.6, fscale=60), e); out.append(e)
    return out


# ---------------------------------------------------------------- 1 the tail
MO = Vector((.268, -.325, .432))                                                                           # his mouth, heading -50
TA = [tuple(MO + Vector((-.05, .06, .004))), tuple(MO), (.345, -.375, .30), (.43, -.33, .10), (.56, -.10, .055), (.66, .35, .055), (.52, 1.0, .07), (.50, 1.8, .12), (.62, 2.8, .55), (.74, 3.6, 1.35), (.84, 3.95, 1.74)]
TB = [tuple(MO + Vector((-.05, .06, .004))), tuple(MO), (.335, -.345, .40), (.42, -.24, .36), (.50, -.02, .32), (.56, .40, .29), (.56, 1.05, .30), (.55, 1.9, .42), (.64, 2.8, .80), (.75, 3.6, 1.42), (.84, 3.95, 1.74)]
def tailset(): S = stage('noon', plants=.8); d = goat.Goat(); r = goat.Rex(); r.tail.scale = (Z,) * 3; k = longtail('fx_tail', TA, TB, .0135, .36); return d, r, k
def giant1(r, f, **k): X(r, f, 1.62, 4.2, 0, s=2.6, hd=20, **k); r.tail.scale = (Z,) * 3
def g1a():
    d, r, k = tailset(); goat.sign('mv_sign', 'DO NOT\nFEED', (-.20, .62, 0), 10, 1.12); v = View(34, 5, d.head)
    def st(f):
        sl = [hit(f, a, 1, 9, .9) for a in (3, 13, 28, 37)]; k.value = tk(f, (0, .15), (3, .10), (6, .75, 'out'), (12, .25), (16, .9, 'out'), (26, .30), (31, 1.15, 'out'), (36, .75), (40, 1.2, 'out'), (46, 1.0)); ch = f / 7.0
        giant1(r, f, walk=None); G(d, f, 0, 0, 0, hd=-50, p=-2 * sum(sl), sq=.05 * sum(sl), np_=-4 + 5 * sl[2], hp=tk(f, (0, 2), (6, -7), (12, 2), (16, -7), (26, 3), (31, -10, 'b'), (46, -2)), hy=tk(f, (0, 4), (22, 10), (46, -4)), jaw=3 + 7 * max(0, sum(sl)), chew=ch if f < 27 else None, cheek=(tk(f, (0, .75), (6, 1.05), (12, .8), (16, 1.15), (26, .9), (31, 1.35, 'e'), (46, 1.2)),) * 2, lid=tk(f, (0, .15), (20, .25), (27, -.45, 'b'), (46, -.35)), gy=tk(f, (0, 0), (18, 0), (22, -14), (34, -14), (38, 10)), gp=tk(f, (0, 4), (26, 4), (30, 14)), ears=tk(f, (0, 4), (27, 6), (31, 34, 'b'), (46, 20)), brow=tk(f, (0, .2), (27, .2), (30, 1)), tw=26 * math.sin(f * 1.1), legs=(0, 0, 0, 0))
        v(f, tk(f, (0, (.34, -1.06, .47)), (26, (.36, -.98, .47)), (31, (.40, -.92, .46), 'out'), (46, (.46, -.86, .45))), tk(f, (0, (.165, -.2, .395)), (31, (.20, -.2, .41)), (46, (.27, -.2, .37))), tk(f, (0, 33), (31, 35)), shake=.006 * abs(sl[2]))
    return st
def g1b():
    d, r, k = tailset(); v = View(30, 7, None)
    def st(f):
        k.value = 1 + .22 * math.sin(f * .9) * tk(f, (46, 1), (75, .2)); giant1(r, f, hy=tk(f, (46, 0), (66, -4), (75, -30)), ny=tk(f, (62, 0), (75, -26)), jaw=4); G(d, f, hd=-50, cheek=(1.2, 1.2), lid=-.3, gy=16)
        v(f, tk(f, (46, (.50, -.90, .45), 'l'), (57, (1.05, -.70, .62)), (75, (.55, -.95, 1.05))), tk(f, (46, (.31, -.2, .36)), (55, (.58, .55, .24)), (64, (.62, 2.6, .85)), (75, (1.45, 4.1, 2.10))), tk(f, (46, 34), (58, 27), (75, 27)), roll=tk(f, (46, 0), (57, 5), (75, 0)))
    return st
def g1c():
    d, r, k = tailset(); v = View(24, 9, None)
    def st(f):
        j = hit(f, 96, 1, 16, 1.4); k.value = 1.1 + .15 * math.sin(f * .5); giant1(r, f, ny=tk(f, (75, -28), (88, -48)), hy=tk(f, (75, -30), (90, -56, 'b')), np_=tk(f, (84, 0), (102, 30)), hp=tk(f, (75, 0), (90, 6), (102, 4)), jaw=tk(f, (75, 4), (92, 5), (97, 30, 'b'), (112, 20)) + 2 * j, lid=tk(f, (75, .3), (84, .95), (88, .95), (92, .12, 'b'), (120, .42)), look=tk(f, (90, 0), (96, -8)), lp=8, al=12 * j, ar=12 * j)
        G(d, f, hd=-50 + tk(f, (90, 0), (100, 8)), cheek=(1.2 + .1 * math.sin(f), 1.2), lid=tk(f, (75, -.2), (96, -.6)), ew=tk(f, (96, 1), (99, 1.12, 'b')), ny=tk(f, (84, 0), (98, 46)), hy=tk(f, (84, 0), (98, 50, 'b')), ears=tk(f, (92, 10), (98, -25)), jaw=3, tw=0)
        v(f, tk(f, (75, (-.55, -2.35, .40)), (96, (-.44, -2.10, .34)), (120, (-.40, -1.98, .30))), tk(f, (75, (.62, 1.6, .98)), (92, (.72, 1.6, 1.12)), (120, (.86, 1.6, 1.16))), tk(f, (75, 33), (120, 34)), shake=.012 * abs(j))
    return st


# ---------------------------------------------------------------- 2 the bite
def rexset(mood='shade', y=2.6, **k): stage(mood, clear=2.2, **k); return goat.Rex()
def g2a():
    r = rexset(); X(r, 0, 0, 2.6, s=2.6, hd=-78); H = W(r.head); v = View(27, 6, r.head)
    def st(f):
        j = hit(f, 32, 1, 12, 1.5); X(r, f, 0, 2.6, s=2.6, hd=-78, np_=tk(f, (0, 0), (26, -10), (32, 12, 'in'), (39, 6)), hp=tk(f, (0, 2), (26, -16), (32, 6, 'in'), (39, 2)), jaw=tk(f, (0, 12), (10, 22), (26, 52), (29, 54), (32, -1, 'in'), (39, 1)), lid=tk(f, (0, .2), (26, -.1), (32, .7), (39, .5)), al=tk(f, (10, 0), (26, 30), (32, -10)), ar=tk(f, (10, 0), (26, 30), (32, -10)))
        v(f, tk(f, (0, off(H, .55, -2.55, -.55)), (26, off(H, .38, -1.95, -.42)), (32, off(H, .36, -2.02, -.40), 'in'), (39, off(H, .36, -2.10, -.38))), off(H, .12, -.35, -.12), tk(f, (0, 26), (26, 25), (32, 29, 'out')), shake=.055 * abs(j), roll=tk(f, (0, -3), (26, 4), (32, 0)))
    return st
def g2b():
    r = rexset(); X(r, 0, 0, 2.6, s=2.6, hd=-52); H = W(r.head); L = biglog(None, 2.6, .17); v = View(27, 7, r.head); wd = vmat('logchip', rough=.8); wd = pbr('chip', '#e9c489', rough=.8); sp = [Splash('ch', 60, wd, H, 55, .10, .10, .030, .008, floor=-5, life=26), Splash('ci', 30, wd, H, 48, .05, .06, .02, .008, floor=-5, seed=4, life=26)]
    def st(f):
        a, b = hit(f, 48, .5, 7, 1.6), hit(f, 55, 1, 14, 1.4); X(r, f, 0, 2.6, s=2.6, hd=-52, np_=tk(f, (39, 4), (54, 0), (57, 8)), hp=tk(f, (39, 4), (50, -4), (55, 6, 'in'), (78, 0)), hy=6 * math.sin(f * .9) * tk(f, (44, 0), (50, 1), (54, 1), (56, 0)), hr=5 * math.sin(f * 1.3) * tk(f, (44, 0), (50, 1), (54, 1), (56, 0)), jaw=tk(f, (39, 25), (47, 23), (54, 20), (56, 0, 'in'), (62, 2), (66, 13), (70, 1), (74, 11), (78, 2)), lid=tk(f, (39, .1), (48, .5), (54, .75), (57, .1), (66, .55)), al=16 * b + 14, ar=16 * b + 14)
        upd(); c = r.head.matrix_world @ Vector((.215, 0, -.075)); q = r.head.matrix_world.to_euler()
        for e, sd in zip(L, (1, -1)):
            if f < 55: e.location = c; e.rotation_euler = q
            else: fly(e, f, 55, tuple(st.c), (.050 * sd, .012, .075), .010, (3 * sd, 6 * sd, 3 * sd), -3, st.q)
        if f < 55: st.c = c.copy(); st.q = [math.degrees(z_) for z_ in q]
        [s(f, c) if f < 56 else s(f) for s in sp]
        v(f, tk(f, (39, off(H, .20, -2.75, -.15)), (54, off(H, .28, -2.35, -.20)), (57, off(H, .28, -2.75, -.20), 'out'), (78, off(H, .55, -2.45, -.25))), off(H, .35, -.45, -.10), tk(f, (39, 27), (54, 29), (57, 26, 'out')), shake=.05 * abs(b) + .02 * abs(a))
    st.c = Vector((0, 0, 0)); st.q = [0, 0, 0]; return st
def g2set(): r = rexset(); d = goat.Goat(); return r, d
def g2c():
    r, d = g2set(); v = View(36, 4, d.head)
    def st(f):
        X(r, f, .35, 2.0, s=2.6, hd=-96, jaw=12 + 4 * math.sin(f * .2)); br = .5 + .5 * math.sin((f - 78) * .30)
        G(d, f, hd=-62, np_=tk(f, (78, 0), (92, -6)), hp=tk(f, (78, 0), (88, 14), (93, 14), (97, -8, 'b')), beard=-34 * br + 10 * math.sin(f * 1.7) * br, ears=(8 - 26 * br, 8 - 26 * br), gp=tk(f, (84, 0), (88, 26), (94, 26), (97, 0)), lid=tk(f, (78, .1), (90, .35), (97, .55), (112, .5)), jaw=3, brow=tk(f, (94, 0), (98, 1, 'b')), ba=0, legs=(0, 0, 0, 0))
        v(f, tk(f, (78, (.52, -1.32, .33)), (112, (.42, -1.02, .37))), tk(f, (78, (.16, -.2, .42)), (112, (.17, -.2, .415))), tk(f, (78, 34), (112, 38)))
    return st
def g2d():
    r, d = g2set(); v = View(26, 8, d.head)
    def st(f):
        X(r, f, .55, 2.35, s=2.6, hd=-104, np_=20, hp=22, jaw=tk(f, (112, 8), (126, 26), (141, 14)), look=0); G(d, f, hd=-80, hp=tk(f, (112, 0), (124, 4)), lid=tk(f, (112, .3), (121, .1), (125, .5), (141, .55)) + blink(f, 119), jaw=2, chew=(f - 112) / 9 if f < 124 else None, cheek=(.5, .5), brow=tk(f, (122, 0), (126, .8)), idle=.6, legs=(0, 0, 0, 0))
        v(f, tk(f, (112, (-.05, -2.05, .22)), (126, (.02, -1.62, .28)), (141, (.05, -1.42, .32))), tk(f, (112, (.12, .2, 1.05)), (126, (.10, 0, .74)), (141, (.10, 0, .66))), tk(f, (112, 22), (141, 27)))
    return st
def g2e():
    r, d = g2set(); v = View(26, 8, None)
    def st(f):
        l = math.sin((f - 141) * 1.15) * tk(f, (141, .4), (146, 1), (170, 1)); X(r, f, .55, 2.6, s=2.6, hd=-100, p=-6 + 3 * l, bob=.02 * l, np_=tk(f, (141, 10), (150, 0), (164, 12)), hp=tk(f, (141, 10), (150, 2), (164, 20)) + 5 * l, jaw=26 + 12 * l, lid=tk(f, (141, .5), (148, 1), (163, .9), (168, .3)), al=30 + 22 * l, ar=30 - 22 * l, look=0)
        G(d, f, -.24, -.35, 0, hd=-62, hy=tk(f, (141, 24), (152, 20), (158, -10)), hp=2, lid=tk(f, (141, .45), (158, .55)), gy=tk(f, (150, 14), (154, -18), (164, 0)), jaw=2, brow=.6, ears=(2, 12), cheek=(.2, .2), legs=(0, 0, 0, 0))
        v(f, tk(f, (141, (-.12, -2.30, .42)), (180, (-.02, -1.78, .42))), tk(f, (141, (.10, .6, 1.12)), (180, (.10, .6, 1.10))), tk(f, (141, 26), (180, 28)), shake=.004 * abs(l))
    return st


# ---------------------------------------------------------------- 3 the horns
def g3a():
    stage('morning'); d = goat.Goat(); v = View(32, 5, d.head); sp = Splash('sp', 26, emission('spark_nofog', '#fff0b0', 3), (0, 0, 0), 43, .012, .016, .006, .0006, floor=-9, life=14)
    def st(f):
        h = pumps(f, Z, (13, .38), (22, .62), (38, 1.12)); j = hit(f, 13, .8, 8, 1.3) + hit(f, 22, .6, 8, 1.3) + hit(f, 38, 1.1, 10, 1.2); n = pumps(f, Z, (45, 1.0)); G(d, f, hd=-64, sq=.10 * j, np_=tk(f, (0, 0), (9, 12), (14, -8, 'b'), (34, 10), (39, -10, 'b')), hp=tk(f, (0, 0), (9, 14), (14, -6), (35, 14), (39, -4, 'b')), lid=tk(f, (0, .2), (9, .8), (13, -.6), (30, -.1), (34, .8), (38, -.6), (46, -.4), (50, .5)), gp=tk(f, (13, 0), (16, -24), (32, -24), (41, -26), (45, 14), (49, 0)), cr=tk(f, (44, 0), (46, 24), (49, 24), (51, 0)), ears=tk(f, (9, 4), (13, 40, 'b'), (30, 10), (38, 44, 'b')), brow=tk(f, (12, 0), (14, 1)), jaw=tk(f, (9, 2), (14, 16), (24, 4), (38, 20), (48, 5)), legs=(0, 0, 0, 0)); grow(d.hd, horns=h, nose=n)
        sp(f, W(d.hd['nose'])); v(f, tk(f, (0, (.40, -1.25, .50)), (12, (.38, -1.15, .52)), (24, (.42, -1.20, .60)), (38, (.42, -1.36, .66), 'out'), (53, (.36, -1.20, .64))), tk(f, (0, (.12, -.2, .44)), (22, (.11, -.2, .54)), (38, (.12, -.2, .63), 'out'), (53, (.14, -.2, .60))), 31, shake=.010 * abs(j))
    return st
def stuck(d, f, x, y, hd, t, wob=0, **k):
    """t 0 standing .. 1 horns in the ground, back legs in the air."""
    p = 62 * t; G(d, f, x, y, 0, hd=hd, p=p, np_=30 * t, hp=38 * t + wob, legs=(tk(t, (0, 0), (1, -52)),) * 2 + (tk(t, (0, 0), (1, -70)),) * 2, idle=1 - .8 * min(1, t), **k)
    if t > .02:
        upd(); z = min((o.matrix_world @ Vector((-.10 * .2, 0, .19))).z for o in d.hd['horns']); d.root.location.z = tk(t, (0, 0), (.45, .0), (1, -z - .075)) if t < 1 else -z - .075
def g3b():
    stage('morning'); d = goat.Goat(); v = View(28, 7, None); soil = pbr('soil', '#7a5a36', rough=1); sp = Splash('so', 46, soil, (0, 0, 0), 99, .030, .030, .016, .0045, life=26); pf = Puff('pa', 20, (0, 0, 0), 99, .034, .24, '#c9a878')
    def st(f):
        s = math.sin((f - 60) * .33) * tk(f, (58, 0), (66, 1), (88, 1.4), (92, 0)); t = tk(f, (84, 0), (91, .10), (99, 1, 'in')); j = hit(f, 99, 1, 14, 1.3); stuck(d, f, -.30, 0, -18, t, wob=4 * j, lid=tk(f, (53, .2), (62, -.3), (86, -.2), (92, -.7), (102, .3)), jaw=tk(f, (60, 3), (74, 8), (92, 22), (99, 2)), ears=tk(f, (60, 6), (92, 50), (100, -10)), hr=16 * s, r=5 * s, ny=8 * s, brow=.6, ew=tk(f, (88, 1), (93, 1.15), (102, 1)), tw=30 * math.sin(f * .9)); grow(d.hd, horns=1.12, nose=1)
        if t < .1: d.head.rotation_euler.y += R(tk(f, (56, 0), (70, 24), (80, 10), (90, 30)))
        a = tuple(W(d.hd['horns'][0], (0, 0, .2)) * .5 + W(d.hd['horns'][1], (0, 0, .2)) * .5); sp(f, (a[0], a[1], .01)); pf(f, (a[0], a[1], .02))
        v(f, tk(f, (53, (.50, -1.42, .52)), (84, (.34, -1.52, .50)), (99, (.34, -1.62, .40)), (111, (.34, -1.42, .34))), tk(f, (53, (-.02, 0, .55)), (84, (-.0, 0, .50)), (99, (-.0, 0, .38))), tk(f, (53, 32), (99, 31)), shake=.030 * abs(j), roll=4 * s)
    return st
def g3c():
    stage('morning'); d = goat.Goat(); v = View(30, 6, d.head); CR = [goat.car(f'mv_cr{k}', c, None, 1.7) for k, c in enumerate(('#e23b2e', '#f2c12e'))]; CP = lambda t: Vector(tk(t, (108, (.35, 9.0, 0)), (124, (.50, 3.4, 0), 'l'), (137, (.62, -1.5, 0), 'l')))
    def st(f):
        for k, c in enumerate(CR): p, q = CP(f - 2.4 * k), CP(f - 2.4 * k + .5); d_ = q - p; c.location = (p.x, p.y, .03 + .018 * abs(math.sin(f * 1.3 + k))); c.rotation_euler = (0, R(2 * math.sin(f * 1.3 + k)), math.atan2(d_.y, d_.x) if d_.length > 1e-4 else R(-88)); c.scale = (1.7 if p.y > -1.45 else 1e-4,) * 3
        b = math.sin(f * .8) * math.exp(-max(0, f - 120) / 14) if f > 116 else 0; stuck(d, f, -.16, .10, 24, 1, wob=5 * b, lid=tk(f, (111, .1), (118, .5), (132, .45)) + blink(f, 124), gy=tk(f, (111, 0), (118, 16)), jaw=3, ears=(-4, 8), tw=30 * math.sin(f * .7), r=3 * b); grow(d.hd, horns=1.12, nose=1)
        for n, sd in enumerate((1, -1)): pv, kn, ft = d.legs[(0, sd)]; pv.rotation_euler.y = R(-62 + 26 * math.sin(f * .75 + math.pi * n)); kn.rotation_euler.y = R(30 + 24 * math.sin(f * .75 + 1 + math.pi * n))
        v(f, tk(f, (111, (.20, -1.62, .20)), (146, (.10, -1.22, .18))), tk(f, (111, (.0, .1, .40)), (146, (.0, .1, .36))), 35)
    return st


# ---------------------------------------------------------------- 4 heavy
SWH, SWC = 64, Vector((.12, .95, .46))
def swset():
    """Seesaw: long plank on a trunk, five cars at the far end."""
    WD = vmat('plankv', rough=.75, spec=.2, fine=.5, fscale=40); piv = empty('mv_piv', tuple(SWC), rot=(0, 0, R(SWH))); pl = empty('mv_plk', (0, 0, 0), piv); b = goat.bev(box('mv_plank', (3.5, .62, .07), (0, 0, .0), WD, pl), .02); paint(b, lambda p: mix(C3('#c9965a'), C3('#96633a'), .5 + .5 * math.sin(p.y * 40)))
    paint(goat.bev(box('mv_plat', (.95, 1.15, .06), (1.35, 0, .045), WD, pl), .02), lambda p: C3('#b07a45')); lg = tube('fx_trunk', [(0, -.55, -.24), (0, .55, -.24)], [.22, .22], WD, piv, 40); paint(lg, lambda p: mix(C3('#7a5a3e'), C3('#e0bd85'), ss(.545, .55, abs(p.y))))
    cs = [goat.car(f'mv_car{k}', c, None, 1.95) for k, c in enumerate(goat.CARS)]; return piv, pl, cs
SLOT = [(1.35, -.36, .075), (1.35, 0, .075), (1.35, .36, .075), (1.35, -.18, .345), (1.35, .18, .345)]
def onplank(p, a):
    v = Vector(p); v.rotate(__import__('mathutils').Euler((0, R(a), 0))); v.rotate(__import__('mathutils').Euler((0, 0, R(SWH)))); return SWC + v
def cars(cs, f, a, t0=None):
    for i, (c, q) in enumerate(zip(cs, SLOT)):
        if t0 is None or f < t0: c.location = onplank(q, a); c.rotation_euler = (0, R(a), R(SWH + 90 + (6 if i % 2 else -5)))
        else: k = f - t0; p = onplank(q, 14); c.location = p + Vector((.012 * (i - 2) * k, .010 * k, (.30 + .03 * ((i * 3) % 5)) * k - .5 * .009 * k * k)); c.rotation_euler = (R(k * (9 + 2 * i)), R(k * 7 * (-1) ** i), R(SWH + 90 + k * 5))
def g4a():
    stage('noon', clear=2.4); piv, pl, cs = swset(); d = goat.Goat(); v = View(27, 8, None)
    def st(f):
        j = hit(f, 17, 1, 11, 1.2); a = 15 + 2.0 * math.sin(f * .35) - 1.5 * j; pl.rotation_euler = (0, R(a), 0); q = pumps(f, 1.0, (17, 1.45)); p = onplank((-1.40, 0, .035), a); cars(cs, f, a)
        G(d, f, *p, hd=SWH + 180, p=-a, s=q ** .55, bs=(q ** .35, q, q ** .45), sq=.16 * j, hy=tk(f, (0, 40), (14, 30), (24, 44)), ny=20, hp=6, lid=tk(f, (0, .1), (10, .5), (16, -.6), (32, -.2)), ears=tk(f, (12, 0), (17, 44, 'b'), (30, 10)), jaw=tk(f, (12, 3), (17, 20), (30, 6)), cheek=(.6 * (f > 17),) * 2, gy=tk(f, (4, 0), (10, 20)), legs=(0, 0, 0, 0)); grow(d.hd, horns=1.12, nose=1)
        v(f, tk(f, (0, (.10, -2.60, 1.32)), (32, (-.10, -2.15, 1.30))), tk(f, (0, (.0, .5, .86)), (32, (-.16, .3, 1.02))), tk(f, (0, 24), (32, 26)), shake=.014 * abs(j))
    return st
def g4b():
    stage('noon', clear=2.4); piv, pl, cs = swset(); d = goat.Goat(); g = goat.Big(frill=False); v = View(27, 9, None); pf = [Puff('pa', 16, (-.65, -.1, .05), 78, .14, .75), Puff('pb', 14, (-.6, -.12, .9), 46, .16, .45, '#fff6e4')]
    def st(f):
        J = [hit(f, a, 1, 12, 1.2) for a in (35, 46, 58, 78)]; a = tk(f, (32, 15), (46, 14), (58, 9), (66, 7), (78, -14, 'in'), (84, -12), (96, -13)) + 2 * J[1]; pl.rotation_euler = (0, R(a), 0); p = onplank((-1.40, 0, .035), a); cars(cs, f, a, 78); big = f >= 46; S = pumps(f, .40, (46, .66), (58, .92)); q = pumps(f, 1.45, (35, 2.1))
        G(d, f, *p, hd=SWH + 180, p=-a, s=(q ** .55 if not big else Z), bs=(q ** .35, q ** .9, q ** .45), sq=.14 * J[0], hy=44, ny=20, lid=-.3, ears=30 * J[0] + 10, cheek=(1, 1), legs=(0, 0, 0, 0)); grow(d.hd, horns=1.12, nose=1)
        G(g, f, *p, hd=SWH + 180, p=-a * .8, s=S if big else Z, sq=.10 * (J[1] + J[2]) + .06 * J[3], hy=tk(f, (46, 34), (70, 30), (80, -6), (88, 38)), ny=tk(f, (46, 22), (96, 26)), hp=tk(f, (46, 4), (74, 6), (79, -16), (88, 4)), lid=tk(f, (46, -.4), (56, .2), (59, -.5), (70, .35), (79, -.4), (90, .5)), ears=26 * (J[1] + J[2]) + 6, jaw=tk(f, (46, 14), (54, 3), (59, 14), (68, 3)), brow=.6, legs=(0, 0, 0, 0)); grow(g.hd, horns=1, nose=1, beak=Z)
        [s(f) for s in pf]; j = sum(abs(x) for x in J)
        v(f, tk(f, (32, (-.20, -2.45, 1.35)), (46, (-.20, -3.1, 1.35), 'out'), (62, (.10, -3.6, 1.30)), (78, (.15, -4.0, 1.20)), (96, (.05, -3.6, 1.05))), tk(f, (32, (-.14, .3, 1.02)), (62, (-.05, .3, 1.02)), (72, (-.10, .3, .98)), (78, (-.24, .3, .98)), (86, (-.24, .3, 1.45)), (96, (-.26, .3, 1.15))), tk(f, (32, 26), (96, 27)), shake=.020 * j)
    return st
def g4c():
    stage('noon', clear=2.4); g = goat.Big(frill=False); v = View(27, 9, None); pal = empty('mv_pal'); WD = vmat('plankv', rough=.75, spec=.2, fine=.5, fscale=40); cs = [goat.car(f'mv_car{k}', c, pal, 1.42) for k, c in enumerate(goat.CARS)]
    for k in range(5): paint(goat.bev(box(f'mv_pl{k}', (.13, 1.30, .03), (-.30 + .15 * k, 0, .035), WD, pal), .008), lambda p: C3('#c9965a'))
    for y in (-.5, 0, .5): paint(box(f'mv_pk{y}', (.75, .07, .05), (0, y, 0), WD, pal), lambda p: C3('#96633a'))
    for c, (x, y, z) in zip(cs, ((0, -.38, .05), (0, 0, .05), (0, .38, .05), (0, -.19, .275), (0, .19, .275))): c.location = (x, y, z)
    bc = empty('mv_beacon', (-.004, 0, .078), g.head); cone('mv_bcb', .020, .018, .008, (0, 0, 0), pbr('bcb', '#222222', rough=.5), bc, 24); lp = emission('beac_nofog', '#ff8a1a', 5); sphere('mv_bcl', (0, 0, .016), (.015, .015, .017), pbr('bcl', '#ff7a10', rough=.2, spec=.6, emit='#ff7a10', emit_s=2.5), bc, 24); hl = empty('mv_halo', (0, 0, .016), bc); hm = river.glow('halo', '#ffb050', 3); n = 40; river.noshadow(raw('mv_halom', [(0, 0, 0)] + [(0, math.cos(a) * .10, math.sin(a) * .10) for a in [k / n * math.tau for k in range(n)]], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], [(.7,) * 3] + [(0,) * 3] * n, hm, hl))
    def st(f):
        b = max(0, math.sin((f - 96) / 12 * math.tau - .6)); u = f - 96; y = -.55 + .020 * u; G(g, f, -.55 - .016 * u, .55 + .010 * u, 0, hd=-46, walk=-u / 9, amp=13, hp=24, np_=0, hy=0, hr=2 * math.sin(f * .5), lid=tk(f, (96, .55), (106, .5)), gy=tk(f, (96, -22), (110, -22), (114, 24), (128, 24)), jaw=3, chew=u / 14, brow=.2, ears=(6, 6), s=.92, idle=.3); grow(g.hd, horns=1, nose=1, beak=Z)
        a = W(g.hd['horns'][0], (.05, 0, .19)); c = W(g.hd['horns'][1], (.05, 0, .19)); m = (a + c) / 2; pal.location = (m.x, m.y, max(a.z, c.z) + .03); pal.rotation_euler = (R(1.5 * math.sin(f * .5)), 0, R(-46)); hl.scale = (max(Z, b * 1.4),) * 3
        v(f, tk(f, (96, (.62, -2.85, .74)), (132, (.25, -3.0, .78))), tk(f, (96, (.30, 0, .98)), (132, (-.10, 0, 1.0))), 27)
    return st


# ---------------------------------------------------------------- 5 teeth
def g5a():
    H = stage('gold', clear=2.4); g = goat.Big(frill=False); v = View(30, 6, g.head); src = [bpy.data.objects[f'src_f{k}'] for k in range(3)]; lf = leafprop('mv_nib', g.hd['jaw'], .062, .022); lf.location = (.120, 0, .0)
    for k, (x, y, s) in enumerate(((1.15, -.75, 1.25), (1.55, -.1, 1.6), (.95, .9, 1.7), (1.9, .8, 1.9), (-1.6, .9, 1.6))): o = inst(src[k % 3], f'mv_bush{k}', (x, y, H(x, y)), (0, 0, k), s); o.hide_render = o.hide_viewport = False
    def st(f):
        G(g, f, 0, .35, 0, hd=-62, np_=6, hp=tk(f, (0, 10), (18, 6), (30, 2)), hy=tk(f, (0, 12), (22, 12), (28, -10)), jaw=2 + 3 * abs(math.sin(f * .9)) * (f < 24), lid=tk(f, (0, .5), (22, .4), (28, .1), (36, .55)) + blink(f, 26), gy=tk(f, (0, 10), (24, 10), (28, -8)), ears=tk(f, (24, 6), (30, -18)), brow=tk(f, (24, 0), (30, .5)), ba=tk(f, (24, 0), (30, -20)), beard=6 * math.sin(f * .9)); grow(g.hd, horns=1, nose=1, beak=Z); lf.scale = (max(Z, tk(f, (4, 1), (20, .12))),) * 3
        v(f, tk(f, (0, (.55, -3.35, .72)), (26, (.62, -2.60, .74)), (43, (.60, -2.35, .74))), tk(f, (0, (.42, -.5, .80)), (43, (.52, -.6, .82))), 29)
    return st
def g5b():
    stage('gold', clear=2.4); g = goat.Big(frill=False); T = goat.battery(g); v = View(40, 7, g.head); G(g, 0, 0, .35, 0, hd=-52, jaw=30); H = W(g.hd['jaw'], (.07, 0, .01))
    def st(f):
        sn = max(0, math.sin((f - 85) * .9)) * (84 < f < 99); G(g, f, 0, .35, 0, hd=-52, hp=tk(f, (43, 0), (50, -10)), jaw=tk(f, (43, 4), (49, 36, 'b'), (84, 36), (86, 30)) - 24 * sn, lid=tk(f, (43, .3), (50, -.4), (86, .3)), ears=20, idle=.3); grow(g.hd, horns=1, nose=1, beak=Z)
        for o, t in T: k = 47 + 28 * t; o.scale = (max(.001, ease('e', min(1, max(0, (f - k) / 7)))),) * 3
        v(f, tk(f, (43, off(H, .55, -1.76, .06)), (52, off(H, .34, -1.24, .05)), (80, off(H, .10, -1.00, -.06), 'l'), (103, off(H, .20, -1.22, .0))), tk(f, (43, off(H, -.12, .1, .06)), (52, off(H, -.02, .05, -.075)), (103, off(H, -.02, .05, -.06))), tk(f, (43, 34), (52, 42), (103, 40)), shake=.004 * sn)
    return st
def g5c():
    stage('gold', clear=2.4); g = goat.Big(frill=False); goat.battery(g); v = View(33, 5, g.head); G(g, 0, 0, .35, 0, hd=-58); H = W(g.head)
    def st(f):
        q = pumps(f, Z, (108, 1.0)); j = hit(f, 108, 1, 9, 1.4); c = max(0, math.sin((f - 114) * 1.05)) * (114 < f < 124); G(g, f, 0, .35, 0, hd=-58, hp=tk(f, (103, 4), (107, 10), (110, -8, 'b'), (120, 2)), jaw=2 + 20 * c + 10 * max(0, j), lid=tk(f, (103, .3), (107, .9), (110, -.6), (118, -.2), (126, .5)), cr=tk(f, (108, 0), (111, 26), (120, 26), (124, 0)), gp=tk(f, (108, 0), (111, 14), (122, 14), (125, 0)), sq=.03 * j, ears=30 * max(0, j) + 6, brow=tk(f, (107, 0), (110, 1))); grow(g.hd, horns=1, nose=1, beak=q)
        v(f, tk(f, (103, off(H, .55, -1.95, .0)), (107, off(H, .50, -1.75, .0)), (110, off(H, .52, -2.05, .0), 'out'), (130, off(H, .40, -1.80, .02))), off(H, .13, -.25, -.0), 31, shake=.018 * abs(j))
    return st
def g5d():
    H = stage('gold', clear=2.6, flowers=.3); g = goat.Big(frill=False); goat.battery(g); v = View(25, 10, g.head); rr = random.Random(6); pts = [(x + rr.gauss(0, .06), y + rr.gauss(0, .06), H(x, y)) for y in [2.4 - .24 * i for i in range(26)] for x in [-1.5 + .27 * k for k in range(12)]]; T = tufts('tuf', pts, .40); cl = pbr('clip', '#9ccc4e', rough=.7); sp = [Splash(f'cl{k}', 26, cl, (0, 0, 0), 130 + 6 * k, .062, .035, .017, .006, seed=k, life=18, floor=-.1) for k in range(8)]
    def st(f):
        u = f - 130; y = 1.9 - .070 * u; vb = math.sin(f * 2.6); G(g, f, .0, y, 0, hd=-90, walk=u / 4.2, amp=22, np_=24, hp=20 + 1.5 * vb, hy=5 * math.sin(f * .3), jaw=9 + 9 * vb, lid=tk(f, (130, -.4), (150, -.3), (157, -.7, 'b')), cr=tk(f, (148, 0), (155, 14)), ew=tk(f, (152, 1), (157, 1.16, 'e')), ears=30 + 8 * vb, brow=1, idle=.3); grow(g.hd, horns=1, nose=1, beak=1); ym = y - 1.45
        for (x, yy, z), o in zip(pts, T): c = ss(ym - .10, ym + .10, yy) if abs(x) < .55 else 0; o.scale = (1, 1, 1 - .86 * c)
        for k, s in enumerate(sp): s(f, (0, 1.9 - .070 * (s.f0 - 130) - 1.40, .22))
        v(f, (1.05 - .012 * u, y - 2.75 + .010 * u, 2.05 - .012 * u), (.10, y - .55, .62), 25, shake=.006 * abs(vb), roll=2 * math.sin(f * .2))
    return st


# ---------------------------------------------------------------- 6 the frill
def g6a():
    stage('dusk', clear=2.6); g = goat.Big(frill=False); r = goat.Rex(); v = View(26, 9, None)
    def st(f):
        G(g, f, 0, 0, 0, hd=-62, np_=10, hp=14, chew=f / 9, jaw=3, lid=.5, gy=tk(f, (26, 0), (31, 24)), ears=(6, tk(f, (22, 6), (27, 40, 'b'))), brow=.2); grow(g.hd, horns=1, nose=1, beak=1)
        X(r, f, tk(f, (0, 1.30), (36, .80)), tk(f, (0, 1.95), (36, 1.0)), 0, s=1.9, hd=-110, walk=tk(f, (0, 0, 'l'), (30, 2.0, 'l')), amp=14, np_=tk(f, (0, -6), (22, 0), (34, 24)), hp=tk(f, (0, 4), (34, 20)), jaw=tk(f, (0, 6), (18, 10), (32, 40)), lid=tk(f, (0, .3), (30, .05)), al=20, ar=20, lp=12)
        v(f, tk(f, (0, (-.30, -4.3, .80)), (40, (-.10, -3.5, .85))), tk(f, (0, (.25, 0, 1.0)), (40, (.35, 0, 1.12))), tk(f, (0, 25), (40, 26)))
    return st
def g6b():
    stage('dusk', clear=2.6); g = goat.Big(frill=False); r = goat.Rex(); v = View(27, 9, None); G(g, 0, 0, 0, 0, hd=-62, np_=10, hp=14); H = W(g.head); st_ = pbr('dustb', '#e8d9b8', rough=1); sp = Splash('sb', 30, emission('spark_nofog', '#fff0b0', 3), (0, 0, 0), 76, .05, .05, .013, .004, floor=-9, life=14)
    def st(f):
        a, b, c = pumps(f, Z, (52, .45)), pumps(f, 0, (60, .35)), pumps(f, 0, (68, .20)); q = a + b + c; j = sum(hit(f, t, 1, 9, 1.3) for t in (52, 60, 68)); k = hit(f, 77, 1, 16, 1.2); G(g, f, 0, 0, 0, hd=-62, np_=10 - 4 * j, hp=tk(f, (40, 14), (52, 10), (70, 2)) + 5 * k, lid=tk(f, (40, .4), (50, .8), (53, -.5), (74, -.2), (78, 1), (82, -.5), (92, .4)), ears=24 * abs(j) + 4, jaw=3 + 8 * abs(j), brow=tk(f, (50, 0), (53, 1)), sq=.05 * j, gp=tk(f, (52, 0), (56, -20), (72, -20), (80, 0)), chew=f / 9 if f < 50 else None); grow(g.hd, horns=1, nose=1, beak=1, frill=(min(1.1, q), min(1.1, .25 + .75 * q)) if f > 48 else Z)
        X(r, f, tk(f, (77, .80), (84, 1.0), (99, 1.15)), tk(f, (40, 1.0), (72, 1.10), (77, .83, 'in'), (84, 1.35, 'out')), 0, s=1.9, hd=-110, np_=tk(f, (40, 24), (70, 8), (77, 30, 'in'), (82, -16, 'out')), hp=tk(f, (40, 20), (70, 4), (77, 22, 'in'), (82, -26, 'out'), (99, -8)), hr=20 * k, jaw=tk(f, (40, 40), (72, 48), (77, 14, 'in'), (82, 30), (99, 12)), lid=tk(f, (40, .05), (76, 0), (78, 1), (88, 1), (92, .3)), al=tk(f, (76, 20), (80, 70)), ar=tk(f, (76, 20), (80, 70)), look=12 * math.sin(f * .8) * (f > 86))
        sp(f, off(H, -.05, .10, .80)); v(f, tk(f, (40, off(H, -.15, -2.35, .10)), (52, off(H, .0, -2.2, .12)), (68, off(H, .05, -3.2, .30), 'out'), (99, off(H, .10, -3.0, .30))), tk(f, (40, off(H, .02, 0, .12)), (68, off(H, .06, 0, .45)), (99, off(H, .10, 0, .52))), 28, shake=.016 * abs(j) + .04 * abs(k))
    return st
def g6c():
    stage('dusk', clear=2.6); g = goat.Big(); v = View(30, 8, g.head); m = river.glow('sig', '#8ff6ff', 2.6); S = []; G(g, 0, 0, 0, 0, hd=-80); H = W(g.head)
    for k in range(5):
        V_, C_ = [], []; n = 60
        for i in range(n + 1):
            a = R(-62 + 124 * i / n)
            for q, c in ((.97, 0), (1, .75), (1.03, 0)): V_.append((math.sin(a) * q, 0, math.cos(a) * q)); C_.append((c * math.sin(math.pi * i / n) ** .5,) * 3)
        S.append(river.noshadow(raw(f'fx_sig{k}', V_, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n) for j in (0, 1)], C_, m, None)))
    led = sphere('mv_led', (.012, 0, .062), (.0085,) * 3, pbr('led', '#ff2a1a', rough=.2, emit='#ff2a1a', emit_s=5), g.hd['nose'], 18)
    def st(f):
        hy = tk(f, (99, 0), (107, 34), (112, 34), (120, -34), (127, -34), (134, 0)); st_ = round(hy / 6) * 6 * .6 + hy * .4; G(g, f, 0, 0, 0, hd=-80, hy=st_, ny=st_ * .4, hp=tk(f, (99, 0), (110, -10), (120, -10), (134, 2)), lid=tk(f, (99, .3), (108, .55), (124, .5), (130, .1)), gy=-st_ * .4, jaw=2, ears=(12, 12), brow=.4, idle=.2); grow(g.hd, horns=1, nose=1, beak=1, frill=1); led.scale = (1.6,) * 3 if (f // 4) % 2 else (.8,) * 3
        c = W(g.hd['frill'])
        for k, o in enumerate(S): t = ((f + 5 * k) % 25) / 25; rr = 2.2 - 1.45 * t; o.location = (c.x + st_ * .006, c.y - .5 - 1.0 * (1 - t), c.z + .05); o.scale = (rr,) * 3 if f > 100 else (Z,) * 3
        v(f, tk(f, (99, off(H, .55, -3.3, -.05)), (139, off(H, .20, -2.85, .0))), off(H, .02, 0, .26), 27)
    return st
def g6d():
    stage('dusk', clear=2.6); bpy.data.objects['keysun'].data.energy *= .35; bpy.data.objects['fillsun'].data.energy *= .45; g = goat.Big(); r = goat.Rex(); v = View(30, 8, g.head); G(g, 0, 0, 0, 0, hd=-86); H = W(g.head); EYE[:] = [r.gaze[0], 1, .036]; al = bpy.data.lights.new('eyel', 'AREA'); al.energy = 9; al.size = .5; al.color = (1, .8, .45); ao = bpy.data.objects.new('eyel', al); bpy.context.scene.collection.objects.link(ao); ao.location = off(H, 1.1, -.9, .9); ao.rotation_euler = (R(55), 0, R(20))
    def st(f):
        hy = tk(f, (139, 0), (143, 32), (147, 32), (152, -30), (157, -30), (161, 0)); G(g, f, 0, 0, 0, hd=-86, hy=hy, ny=hy * .3, lid=tk(f, (139, .2), (158, .2), (163, .5)), gy=hy * .6, jaw=2, ears=(8, 8), brow=.4, ba=-10, idle=.3); grow(g.hd, horns=1, nose=1, beak=1, frill=1); X(r, f, 1.05, tk(f, (139, 1.25), (166, .62)), 0, s=1.35, hd=-108, np_=8, hp=8, jaw=5, lid=tk(f, (150, 1), (155, 1), (158, .02, 'b')), look=-10, idle=.4)
        v(f, tk(f, (139, off(H, .15, -3.0, .05)), (173, off(H, .32, -2.7, .14))), tk(f, (139, off(H, .05, 0, .24)), (160, off(H, .28, .2, .30))), 28)
    return st


# ---------------------------------------------------------------- 7 the crunch
def biteset(t=(0, 0, 0)):
    """Goat faces the lens, T. rex comes in from the right around the frill. Returns the T. rex root position whose mouth closes on the horn."""
    stage('storm', clear=2.8); g = goat.Big(); r = goat.Rex(); G(g, 0, 0, 0, 0, hd=-84, idle=0); g.hd['frill'].scale = (1,) * 3; tip = W(g.hd['horns'][0], (.03, 0, .150)); X(r, 0, 0, 0, 0, s=1.35, hd=172, np_=16, hp=12, jaw=20, idle=0); m = W(r.head, (.225, 0, -.075)); return g, r, tip - m, tip
def rexbite(r, f, at, u, hd=172, **k):
    """u 0 outside .. 1 on the horn"""
    X(r, f, at.x + 1.15 * (1 - u), at.y + .45 * (1 - u), at.z, s=1.35, hd=hd, **k)
def g7a():
    g, r, at, tip = biteset(); EYE[:] = [r.gaze[0], 1, .036]; v = View(27, 9, None); G(g, 0, hd=-84); H = W(g.head)
    def st(f):
        G(g, f, 0, 0, 0, hd=-84, hy=tk(f, (8, 0), (16, -10)), hp=2, lid=tk(f, (0, .5), (20, .45), (27, .1)), gy=tk(f, (18, 0), (25, 30, 'b')), jaw=2, chew=f / 9, ears=(tk(f, (18, 6), (24, 34, 'b')), 6), brow=.2); u = tk(f, (0, .10), (34, .80)); rexbite(r, f, at, u, np_=tk(f, (0, 4), (34, 8)), hp=tk(f, (0, 0), (34, 0)), jaw=tk(f, (0, 6), (14, 8), (32, 50)), lid=tk(f, (0, .05), (34, .0)), al=30 + 10 * math.sin(f * .7), ar=30 - 10 * math.sin(f * .7), look=0)
        v(f, tk(f, (0, off(H, .45, -2.9, .20)), (34, off(H, .28, -2.75, .22))), tk(f, (0, off(H, .55, 0, .38)), (34, off(H, .22, 0, .32))), 26)
    return st
def g7b():
    g, r, at, tip = biteset(); v = View(27, 9, None); G(g, 0, hd=-84); H = W(g.head); hc = pbr('hchip', '#fff0cc', rough=.5, emit='#ffe9bd', emit_s=.35); sp = [Splash('hc', 70, hc, tip, 38, .055, .075, .012, .006, floor=-1, life=24), Splash('hd', 20, emission('spark_nofog', '#fff0b0', 3), tip, 38, .03, .11, .016, .003, floor=-1, life=9, seed=5)]; pc = empty('mv_pc'); goat.horn('mv_pcm', pc, .40, .040, bend=(.18, 0, 0))
    def st(f):
        j = hit(f, 38, 1, 15, 1.3); on = f < 39; rexbite(r, f, at, tk(f, (34, .80), (38, 1.0, 'in'), (43, 1.0), (50, .72)), np_=tk(f, (34, 8), (38, 16, 'in'), (48, 2)), hp=tk(f, (34, 0), (38, 12, 'in'), (48, -14)), hr=12 * j, jaw=tk(f, (34, 50), (38, 9, 'in'), (61, 10)), lid=tk(f, (36, 0), (38, .9), (48, .4)), al=30, ar=30)
        G(g, f, 0, 0, 0, hd=-84, hy=tk(f, (34, -10), (38, 8, 'in'), (46, -14), (54, 0)), hr=tk(f, (36, 0), (38, 12, 'in'), (43, -14), (54, 0)), hp=6 * j, lid=tk(f, (34, .1), (37, 1), (42, 1), (45, -.7, 'b')), ew=tk(f, (43, 1), (46, 1.22, 'b')), jaw=tk(f, (37, 2), (45, 24, 'b'), (61, 14)), ears=tk(f, (36, 34), (45, -30, 'b')), brow=1, ba=-16, gy=tk(f, (45, 0), (52, 22)), gp=tk(f, (45, 0), (52, -26)), sq=.05 * j); grow(g.hd, horns=(1 if on else Z, 1), stump=(Z if on else 1, Z), nose=1, beak=1, frill=1)
        upd(); m = r.head.matrix_world; pc.location = m @ Vector((.235, -.10, -.070)); pc.rotation_euler = (R(-90), R(20), R(60)); pc.scale = (Z if on else 1,) * 3; [s(f) for s in sp]
        v(f, tk(f, (34, off(H, .28, -2.72, .22)), (38, off(H, .26, -2.35, .28), 'in'), (61, off(H, .22, -2.55, .24))), tk(f, (34, off(H, .22, 0, .32)), (61, off(H, .16, 0, .30))), tk(f, (34, 26), (38, 30, 'in'), (61, 28)), shake=.075 * abs(j), roll=tk(f, (36, 0), (38, 6), (52, 0)))
    return st
def g7n():
    g, r, at, tip = biteset(); v = View(30, 6, g.head); G(g, 0, hd=-84); H = W(g.head); pc = empty('mv_pc'); goat.horn('mv_pcm', pc, .40, .040, bend=(.18, 0, 0))
    def st(f):
        G(g, f, 0, 0, 0, hd=-84, hy=tk(f, (61, 6), (74, -4), (79, 0)), hp=tk(f, (61, 6), (76, 8), (80, 0)), lid=tk(f, (61, -.5), (74, .0), (78, .9), (82, .55)), gp=tk(f, (61, -30), (75, -30), (80, 0)), gy=tk(f, (61, 14), (75, 16), (80, 0)), cr=tk(f, (61, 12), (75, 12), (80, 0)), jaw=tk(f, (61, 12), (72, 5)), ears=(-26, -20), brow=.9, ba=-14, idle=.5); grow(g.hd, horns=(Z, 1), stump=(1, Z), nose=1, beak=1, frill=1)
        k = math.sin(f * .95); rexbite(r, f, at, .72, hd=188, np_=2, hp=-10 + 3 * k, hr=8, jaw=15, lid=.62, look=18, al=95 + 16 * k, ar=20, idle=.5); m = r.head.matrix_world.copy(); upd(); m = r.head.matrix_world; pc.location = m @ Vector((.27 + .012 * k, .16, -.12)); pc.rotation_euler = (R(70), R(10 + 8 * k), R(170))
        v(f, tk(f, (61, off(H, .15, -2.25, .30)), (87, off(H, .20, -1.95, .22))), tk(f, (61, off(H, .20, 0, .30)), (87, off(H, .18, 0, .24))), tk(f, (61, 28), (87, 29)))
    return st
def dig(sg=(.62, -.50)):
    """Dig spot in the jungle: the skull pops out of a dirt heap while a brush sweeps it clean. up(f) moves everything."""
    stage('evening', clear=2.4); g = goat.Big('sk'); X0, Y0 = -1.10, .90; G(g, 0, X0, Y0, .22, hd=-42, idle=0, hp=4); goat.bones(g); grow(g.hd, horns=(Z, 1), stump=(1, Z), nose=1, beak=1, frill=1); z1 = .22 - W(g.head).z + .47; G(g, 0, X0, Y0, z1, hd=-42, idle=0, hp=4); H = W(g.head).copy()
    EA = vmat('heapv', rough=.95, spec=.05, fine=.8, fscale=30); hp_ = sphere('mv_heap', (H.x - .05, H.y + .10, -.02), (1, 1, 1), EA, None, 72)
    for v_ in hp_.data.vertices: n = noise.noise(v_.co * 3.1) * .16 + noise.noise(v_.co * 9) * .07; v_.co *= 1 + n
    paint(hp_, lambda p: mix(C3('#5c4634'), C3('#a08463'), ss(-.5, .6, noise.noise(p * 7) + .5 * noise.noise(p * 25)))); rr = random.Random(4)
    for i in range(26): a_ = rr.uniform(0, math.tau); q = rr.uniform(.66, 1.0); r_ = rr.uniform(.018, .05); o = sphere(f'dg_r{i}', (H.x + q * math.cos(a_), H.y + .8 * q * math.sin(a_), r_ * .4 + .02), (r_, r_ * .8, r_ * .7), pbr(f'dgr{i % 3}', ('#7a5636', '#94704a', '#8a8378')[i % 3], rough=.95), None, 14)
    P = [(H.x - .85, H.y - .62), (H.x + .95, H.y - .62), (H.x + 1.05, H.y + .85), (H.x - .95, H.y + .85)]; SW = pbr('dgstring', '#f4efe2', rough=.8); PW = pbr('dgpeg', '#c9965a', rough=.8)
    for i, (x, y) in enumerate(P):
        cone(f'dg_p{i}', .016, .018, .34, (x, y, .15), PW, None, 14); x2, y2 = P[(i + 1) % 4]; tube(f'dg_s{i}', [(x + (x2 - x) * t, y + (y2 - y) * t, .27 - .05 * math.sin(math.pi * t)) for t in [k / 12 for k in range(13)]], [.0055] * 13, SW, None, 8)
        raw(f'dg_f{i}', [(x, y, .33), (x + .17, y - .01, .385), (x, y, .44)], [(0, 1, 2)], [C3('#ff7a1f')] * 3, vmat('dgflag', rough=.7), None); cone(f'dg_q{i}', .006, .006, .16, (x, y, .38), PW, None, 8)
    goat.sign('mv_sign', 'NOM NOM\nVICTIM', (H.x + sg[0], H.y + sg[1], -.10), 6, 1.36); paint(bpy.data.objects['mv_sign_bd'], lambda p: mix(C3('#f0d29a'), C3('#d9ae6a'), .5 + .5 * math.sin(p.z * 60 + 2 * math.sin(p.x * 9)))); spot('dgsp', (H.x + .5, H.y - 3.4, 2.6), (H.x + .2, H.y, .4), '#ffe9cc', 230, 40, .8, .6)
    goat.collar('mcol', empty('mcole', (H.x + .22, H.y - .56, .07), rot=(0, 0, R(-70))), (0, 0, 0), (.10, .09), (0, R(0), 0), bell=.045, th=.026)
    br = empty('mv_brush'); tube('mv_bh', [(0, 0, .10), (0, .0, .24), (0, 0, .46)], [.020, .026, .016], pbr('brred', '#e23b2e', rough=.35), br, 18); goat.bev(box('mv_bf', (.12, .04, .07), (0, 0, .085), pbr('chrome', '#d9dde2', rough=.2, metal=.9), br), .008); bs = box('mv_bb', (.115, .034, .13), (0, 0, -.005), pbr('brist', '#f0dcae', rough=.9), br)
    F = [Puff(f'd{k}', 18, (H.x, H.y - .30, .12), t, .050, .60, '#8f6a45', up=.42, seed=k + 2) for k, t in enumerate((96, 111))] + [Puff(f'b{k}', 7, (0, 0, 0), t, .022, .16, '#c9a878', up=.10, life=9, seed=k + 8) for k, t in enumerate((119, 126, 133, 140))]
    def up(f):
        z = tk(f, (87, -.62), (95, -.60), (99, -.30, 'b'), (109, -.31), (114, 0, 'b')) + .012 * math.sin(f * 2.1) * (f < 96); G(g, f, X0, Y0, z1 + z, hd=-42, idle=0, hp=4); grow(g.hd, horns=(Z, 1), stump=(1, Z), nose=1, beak=1, frill=1); k = tk(f, (87, 1), (95, 1), (99, .84), (109, .84), (115, .52), (163, .50)); w = .02 * math.sin(f * 2.1) * (f < 96); hp_.scale = ((.80 + w) * (1.25 - .25 * k), .62 * (1.25 - .25 * k), .60 * k)
        t = math.sin(f * .62); x = H.x + .16 + .15 * t; far = tk(f, (87, 0), (96, 0), (98, .5), (102, 0), (110, 0), (112, .6), (118, 0), (142, 0), (150, 1.3), (154, 2.4)); br.location = (x + far * .5, H.y - tk(f, (87, .40), (110, .44), (118, .30)), tk(f, (87, .56), (96, .52), (102, .44), (110, .44), (118, H.z + .20), (142, H.z + .16)) + .02 * abs(math.cos(f * .62)) + far * .6); br.rotation_euler = (R(-28), R(26 * math.cos(f * .62)), R(8))
        for p in F[:2]: p(f)
        for p in F[2:]: p(f, (H.x + .16, H.y - .34, H.z + .10))
    return g, H, up
def g7c():
    g, H, up = dig(); v = View(28, 8, None); fo = empty('mv_foc', (H.x + .1, H.y - .2, .4)); v.c.cam.data.dof.focus_object = fo
    def st(f): up(f); j = hit(f, 97, 1, 9, 1.3) + hit(f, 112, 1, 10, 1.3); v(f, tk(f, (87, off(H, .45, -2.75, .10)), (110, off(H, .30, -2.45, .22), 'l'), (134, off(H, .16, -1.95, .38), 'l')), tk(f, (87, off(H, .12, 0, .02)), (134, off(H, .12, 0, .08))), tk(f, (87, 26), (134, 27)), shake=.016 * abs(j), hand=.5)
    return st
def g7m():
    g, H, up = dig((1.15, 1.0)); v = View(34, 5, None); up(150); s = W(g.hd['stumps'][0], (.01, 0, .09)); v.c.cam.data.dof.focus_object = g.hd['stumps'][0]; m = river.glow('ringm', '#ffd23a', 3); n = 60; rg = river.noshadow(raw('fx_ring', [(math.cos(a) * q, 0, math.sin(a) * q) for q in (.90, 1.0) for a in [k / n * math.tau for k in range(n)]], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], [(.95,) * 3] * (2 * n), m, None))
    def st(f): up(f); rg.location = off(s, .02, -.16, .05); rg.scale = (max(Z, .21 * pumps(f, Z, (146, 1.0))),) * 3; v(f, tk(f, (134, off(s, .55, -1.55, .30)), (163, off(s, .05, -1.02, .22))), tk(f, (134, off(s, .10, 0, -.05)), (163, off(s, .02, 0, .02))), tk(f, (134, 32), (163, 36)), hand=.6)
    return st
def hero(g, f, *a, **k): G(g, f, *a, **k); grow(g.hd, horns=(Z, 1), stump=(1, Z), nose=1, beak=1, frill=1)
def flash(*T):
    S_, F_ = bpy.data.objects['keysun'].data, bpy.data.objects['fillsun'].data; EXTRA.extend([(S_, 'energy'), (F_, 'energy')]); a, b = S_.energy, F_.energy
    def go(f): k = sum(max(0, 1 - (f - t) / 7) * (1 if (f - t) not in (2, 3) else .3) for t in T if t <= f < t + 7); S_.energy = a * (1 + 2.2 * k); F_.energy = b * (1 + 2.6 * k)
    return go
def g7d():
    stage('storm', clear=2.8); g = goat.Big(); r = goat.Rex(); v = View(25, 10, None); fl = flash(196); pf = [Puff(f'p{k}', 14, (0, 0, 0), t, .055, .42, '#6b665a', up=.12, seed=k) for k, t in enumerate((174, 186, 198, 210))]; pc = empty('mv_pc'); goat.horn('mv_pcm', pc, .40, .040, bend=(.18, 0, 0))
    def st(f):
        fl(f); T = (174, 186, 198, 210); j = sum(hit(f, t, 1, 10, 1.4) for t in T); hd = tk(f, (163, 62), (168, 62), (174, 40), (180, 38), (186, 8), (192, 5), (198, -28), (204, -31), (210, -66), (224, -72)); stp = tk(f, (163, 0), (168, 0), (174, 1), (180, 1), (186, 2), (192, 2), (198, 3), (204, 3), (210, 4)); hero(g, f, .05, 1.0, 0, hd=hd, s=1.18, walk=stp, amp=14, sq=.03 * j, hy=tk(f, (163, 0), (170, -30), (212, -14), (224, 0)), hp=tk(f, (163, 8), (224, 12)), lid=tk(f, (163, .4), (224, .55)), ba=14, brow=-.4, jaw=2, ears=(-8, -8))
        k = math.sin(f * .95) * (f < 200); X(r, f, -.74, -.80, 0, s=.95, hd=66, np_=tk(f, (163, 2), (204, 0), (218, -8)), hp=tk(f, (163, 4), (206, 2), (218, -14)) + 2 * k, hy=tk(f, (163, 14), (200, 14), (212, -8)), jaw=tk(f, (163, 12), (200, 12), (210, 26)), al=60 + 10 * k, ar=60 - 10 * k); upd(); m = r.head.matrix_world
        if f < 203: pc.location = m @ Vector((.33, -.10, -.06)); pc.rotation_euler = (R(80), R(8 * k), R(150)); st.p = tuple(pc.location)
        else: fly(pc, f, 203, st.p, (.004, .002, .0), .006, (6, 3, 4), .04, (80, 0, 150))
        for q, t in zip(pf, T): q(f, (.05 + .5 * math.cos(R(hd)), 1.0 + .5 * math.sin(R(hd)), 0))
        v(f, tk(f, (163, (-.25, -3.05, .50)), (198, (-.05, -3.0, .40)), (224, (.10, -2.25, .28))), tk(f, (163, (-.10, .8, .92)), (198, (.12, .8, .95)), (224, (.0, .8, 1.02))), tk(f, (163, 24), (224, 24)), shake=.022 * abs(j))
    st.p = (0, 0, 0); return st
def g7e():
    stage('storm', clear=2.8); g = goat.Big(); v = View(25, 9, g.head); fl = flash(231, 250); pf = Puff('pa', 26, (.1, .2, 0), 231, .07, .75, '#6b665a', up=.16); sm = pbr('steam', '#eef3f5', rough=1, alpha=.15); ste = [(sphere(f'fx_st{i}', (0, 0, -9), (1, 1, 1), sm, None, 14), i) for i in range(14)]; [setattr(o, 'visible_shadow', False) for o, _ in ste]
    def st(f):
        fl(f); j = hit(f, 231, 1, 16, 1.2); hero(g, f, .0, .8, 0, hd=-72, s=1.2, sq=tk(f, (224, -.02), (228, -.06), (231, .06, 'in'), (240, 0)) + .02 * j, np_=tk(f, (224, 14), (229, -10), (231, 14, 'in'), (246, 6)), hp=tk(f, (224, 14), (229, -8), (231, 14, 'in'), (246, 6)), hy=tk(f, (224, 4), (270, -4)), lid=tk(f, (224, .5), (229, .1), (232, .5), (270, .52)), ba=14, brow=-.4, jaw=tk(f, (228, 2), (231, 8), (240, 2)), ears=(-6, -6), legs=(tk(f, (224, 0), (228, -26), (231, 0, 'in')), 0, 0, 0), knees=(tk(f, (224, 0), (228, 40), (231, 0, 'in')), 0, 0, 0)); pf(f)
        n = W(g.head, (.16, 0, -.02))
        for o, i in ste: sd = 1 if i % 2 else -1; t = f - 236 - (i // 2) * 1.6; on = 0 <= t < 14; o.location = (n.x + sd * (.06 + .035 * t) + .02 * t, n.y - .03 * t, n.z - .012 * t + .003 * t * t) if on else (0, 0, -9); o.scale = ((.03 + .012 * t) * (1 - t / 14) if on else 1e-5,) * 3
        v(f, tk(f, (224, (.70, -2.15, .16)), (231, (.62, -2.45, .16), 'in'), (270, (.25, -2.62, .24))), tk(f, (224, (.28, 0, .95)), (231, (.22, 0, 1.02)), (270, (.22, 0, 1.06))), tk(f, (224, 25), (270, 24)), shake=.05 * abs(j))
    return st


# ---------------------------------------------------------------- 8 the end
def watch(r):
    a = r.arms[0]; e = empty('mv_watch', (.050, .014, -.078), a, rot=(0, R(98), 0)); cone('mv_wb', .0225, .0225, .016, (0, 0, -.008), pbr('wband', '#7a2a1c', rough=.5), e, 24); f_ = cone('mv_wc', .026, .026, .012, (-.018, 0, 0), pbr('wgold', '#f2b632', rough=.2, metal=.85), e, 28, rot=(0, R(-90), 0)); cone('mv_wf', .021, .021, .002, (0, 0, .012), pbr('wface', '#ffffff', rough=.3, emit='#ffffff', emit_s=.35), f_, 28)
    for k, l in ((0, .015), (110, .011)): box(f'mv_wh{k}', (.003, l, .002), (math.sin(R(k)) * l * .4, math.cos(R(k)) * l * .4, .0155), pbr('ink', '#2a1a12', rough=.7), f_, rot=(0, 0, R(-k)))
def g8a():
    stage('red', clear=2.8); r = goat.Rex(); watch(r); g = goat.Big(); v = View(28, 8, r.head); X(r, 0, .05, .2, 0, s=1.3, hd=-66); H = W(r.head)
    def st(f):
        hero(g, f, -1.3, 3.2, 0, hd=-62, s=1.18, lid=.55, ba=14, brow=-.4, hp=6); X(r, f, .05, .2, 0, s=1.3, hd=-66, p=tk(f, (12, 0), (20, -5)), np_=tk(f, (0, -6), (10, 12), (19, 12), (23, -4, 'b')), hp=tk(f, (0, -4), (10, 26), (19, 26), (23, 0, 'b')), hy=tk(f, (0, 0), (10, 26), (19, 26), (23, 0)), al=tk(f, (3, 10), (9, 88, 'b'), (20, 88), (24, 40)), ar=tk(f, (20, 10), (24, 75, 'b')), jaw=tk(f, (0, 20), (8, 4), (20, 4), (23, 40, 'b')), lid=tk(f, (0, 0), (10, .35), (18, .3), (22, -.6, 'b')), look=tk(f, (20, 0), (24, 14)), legs=(0, 0))
        v(f, tk(f, (0, off(H, .45, -2.5, -.25)), (16, off(H, .40, -2.1, -.18)), (23, off(H, .40, -2.35, -.20), 'out'), (30, off(H, .40, -2.3, -.2))), off(H, .05, -.1, -.20), 27, shake=.02 * abs(hit(f, 22, 1, 8, 1.4)))
    return st
def g8b():
    stage('red', clear=2.8); r = goat.Rex(); g = goat.Big(); v = View(25, 10, None); pf = [Puff(f'p{k}', 12, (.65 + .07 * k, .3 + .55 * k, 0), 33 + 2 * k, .065, .30, '#9a8468', seed=k, life=14) for k in range(9)]
    def st(f):
        u = max(0, f - 31); d_ = .010 * u * u + .08 * u; X(r, f, .55 + .12 * d_, -.1 + d_, 0, s=1.3, hd=tk(f, (30, -60), (32, 78, 's')), walk=u / 2.6, amp=46, p=8, np_=-6, hp=-4, hy=14 * math.sin(f * .7), jaw=30, al=80 + 30 * math.sin(f * 1.6), ar=80 - 30 * math.sin(f * 1.6), twag=22 * math.sin(f * 1.2)); hero(g, f, -1.05, 1.25, 0, hd=-70, s=1.18, hy=tk(f, (32, -8), (42, 34)), ny=tk(f, (32, 0), (44, 20)), lid=.45, gy=tk(f, (30, 10), (38, 24)), ears=(10, 10), brow=.3, jaw=2)
        [q(f) for q in pf]; v(f, tk(f, (30, (.25, -3.4, .85)), (51, (.22, -3.0, .95))), tk(f, (30, (.12, 1, .95)), (51, (.20, 1, .95))), 24, shake=.012 * abs(math.sin(f)))
    return st
def g8c():
    stage('red', clear=2.6); g = goat.Big(); v = View(25, 9, g.head); tr = [o for o in bpy.data.objects if o.name.startswith(('pal', 'tf', 'fr', 'con')) and o.parent is None and not o.hide_render and o.location.y < 30]; rr = random.Random(3); lf = [(leafprop(f'fx_l{i}', None, .09, .035), rr.uniform(-1.6, 1.8), rr.uniform(-.9, 1.6), rr.uniform(.2, 2.6), rr.uniform(0, 14), rr.uniform(0, 6)) for i in range(26)]
    for o in tr: o['mv'] = 1
    r0 = [tuple(o.rotation_euler) for o in tr]
    def st(f):
        q = tk(f, (56, 0), (84, 1), (98, 1.05)); hero(g, f, 0, .7, 0, hd=-66, s=1.2, p=tk(f, (56, 0), (84, -9)), np_=tk(f, (51, 4), (84, -10)), hp=tk(f, (51, 4), (62, 0), (86, -14)), jaw=tk(f, (58, 3), (72, 32), (92, 36)), lid=tk(f, (51, .5), (66, .9), (88, 1)), bs=(1 + .03 * q, 1 + .20 * q, 1 + .10 * q), cheek=(q * .8,) * 2, ears=(20 * q, 20 * q), brow=-.2, ba=10, drop=0, legs=(0, 0, 0, 0)); m = W(g.head, (.15, 0, -.05))
        for i, (o, a) in enumerate(zip(tr, r0)): s = q * (.20 + .05 * math.sin(f * .6 + i)); o.rotation_euler = (a[0] + s * (.6 if o.location.y > 0 else -.6), a[1] - s * (1 if o.location.x > 0 else -1), a[2])
        for o, x, y, z, t0, ph in lf: u = max(0, min(1, (f - 60 - t0) / 20)); e = u * u; p = Vector((x, y - .6, z)).lerp(m, e); o.location = (p.x + .10 * math.sin(6 * u + ph) * (1 - u), p.y, p.z + .1 * math.cos(5 * u + ph) * (1 - u)); o.rotation_euler = (f * .3 + ph, f * .4, ph); o.scale = ((1 if 0 < u < .96 else Z),) * 3
        v(f, tk(f, (51, (.85, -3.7, .55)), (84, (.55, -3.0, .45)), (98, (.50, -2.8, .45))), tk(f, (51, (.25, 0, 1.0)), (84, (.24, 0, 1.18)), (98, (.24, 0, 1.22))), tk(f, (51, 24), (98, 25)), shake=.006 * q)
    return st
def g8d():
    stage('red', clear=2.6); g = goat.Big(); v = View(31, 6, g.head); hero(g, 0, 0, .7, 0, hd=-78, s=1.2); H = W(g.head); lf = leafprop('fx_one', None, .13, .05)
    def st(f):
        m = tk(f, (104, 0), (106, 1), (109, .8), (112, 0)); hero(g, f, 0, .7, 0, hd=-78, s=1.2, hp=tk(f, (98, -10), (104, -8), (106, 2), (114, 2)), jaw=2 + 13 * m, tongue=.15 * m, lid=tk(f, (98, .3), (104, .3), (106, .1), (111, .55)) + blink(f, 117), bs=(1, tk(f, (103, 1.18), (108, 1)), 1), cheek=(tk(f, (103, 1), (106, 0)),) * 2, gy=tk(f, (113, 0), (116, 22), (120, 22), (123, 0)), brow=tk(f, (104, 0), (108, .7)), ears=(tk(f, (104, 24), (110, -6)),) * 2, idle=.4)
        u = max(0, f - 108); lf.location = off(H, .42 + .12 * math.sin(u * .35), -.75, .78 - .050 * u); lf.rotation_euler = (.4 * math.sin(u * .35), .8 * math.sin(u * .35 + 1), u * .1)
        v(f, tk(f, (98, off(H, .15, -2.05, .06)), (104, off(H, .14, -1.90, .05)), (127, off(H, .10, -1.70, .05))), off(H, .03, 0, .10), 29, hand=.7)
    return st
def rockset(e0=1.0):
    stage('red', clear=2.8); g = goat.Big(); rk = goat.rock('mv_rock', 1.0); L_ = bpy.data.lights.new('rockl', 'SUN'); L_.color = (1, .45, .16); L_.angle = .3; o = bpy.data.objects.new('rockl', L_); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (R(-38), R(14), 0); EXTRA.append((L_, 'energy')); return g, rk, L_
def g8f():
    g, rk, L_ = rockset(); v = View(24, 11, None); d = Vector((-.45, -.30, .85)).normalized(); rk.rotation_mode = 'XYZ'; q = Vector((.42, .55, .75)).to_track_quat('Z', 'Y').to_euler()
    def st(f):
        t = tk(f, (127, 0), (183, 1, 'l')); w = t ** 1.5; p = Vector((14.0, 60, 48)).lerp(Vector((5.6, 30, 19.5)), w); rk.location = p; rk.rotation_euler = q; rk.scale = (1.5 + 8.2 * w,) * 3; L_.energy = 5.5 * w * (.85 + .15 * math.sin(f * 1.7)); hero(g, f, -.55, .5, 0, hd=-58, s=1.15, hy=tk(f, (127, 0), (140, 26)), ny=tk(f, (130, 0), (146, 14)), hp=tk(f, (127, 2), (140, -18)), np_=tk(f, (127, 0), (142, -16)), lid=tk(f, (127, .5), (136, -.3)), ears=(24, 24), jaw=tk(f, (134, 2), (146, 14)), brow=1)
        v(f, tk(f, (127, (.55, -3.6, .55)), (183, (.30, -3.1, .30))), tk(f, (127, (.15, 1, 1.15)), (150, (.35, 1, 1.75)), (183, (.38, 1, 1.85))), tk(f, (127, 24), (183, 21)), shake=.012 * w * abs(math.sin(f * 1.9)) + .010 * w)
    return st
def g8e():
    g, rk, L_ = rockset(); v = View(30, 7, g.head); hero(g, 0, 0, .7, 0, hd=-84, s=1.15); H = W(g.head); th = empty('mv_thr', (.045, 0, -.040), g.head); EYE[:] = [th, 1, .03]; sphere('mv_dark', (.030, 0, -.042), (.040, .036, .030), emission('mdark_nofog', '#000000', 0), g.head, 24)
    def st(f):
        rk.location.z = -90; L_.energy = 5.0 * (.85 + .15 * math.sin(f * 1.7)); lk = math.sin(max(0, min(1, (f - 184) / 9)) * math.pi); hero(g, f, 0, .7, 0, hd=-84, s=1.15, hp=tk(f, (183, -8), (194, -8), (200, -16)), jaw=tk(f, (183, 3), (186, 10), (192, 6), (200, 50, 'b')), tongue=.55 * lk, lid=tk(f, (183, .1), (188, .5), (197, .4)), ears=(10, 10), brow=tk(f, (183, 0), (188, .7)), idle=.3)
        v(f, tk(f, (183, off(H, .22, -2.3, .02)), (194, off(H, .10, -1.9, -.05))), off(H, .02, 0, .02), 29)
    return st
