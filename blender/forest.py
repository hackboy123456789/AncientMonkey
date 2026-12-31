"""The one place of the fox Short: a warm old forest with a lane. Two identical big trees stand on the lane (TA and TC): the film starts between them, so the end meets the start.
trunk(a, z) and Branch give the surfaces the fox walks on."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, noise, Matrix
from rcore import *
import river, jungle2, world2, sculpt
from look2 import C3, mix, ss, vmat, raw, paint
from jungle2 import M
from anim import EXTRA
QUICK = world2.QUICK
LANE = lambda y: 2.1 + .12 * math.sin(y * .45 + 1)
TA = Vector((0, 0, 0)); TC = Vector((0, 34.0, 0))
TOP = 25.0
rad = lambda z: .56 + .50 * math.exp(-max(0, z) / .38) + .05 * math.exp(-((z - 3.2) / .5) ** 2) - .016 * max(0, z - 3)
def bark(a, z): return .030 * abs(math.sin(a * 9 + 1.6 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * .7))) * 2)) + .035 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, z * 1.3))) + .10 * math.exp(-max(0, z) / .3) * math.cos(a * 5 + .8)
def trunk(a, z, off=0.0):
    """Point on the bark and the direction out of it. a in degrees (0 = right side in the picture, -90 = towards the lens)."""
    n = Vector((math.cos(R(a)), math.sin(R(a)), 0)); return n * (rad(z) + bark(R(a), z) + off) + Vector((0, 0, z)), n
X0, XL = .55, 5.3
class Branch:
    z0 = staticmethod(lambda x: 3.30 + .10 * (x - .6) + .045 * math.sin(2.1 * x)); y0 = staticmethod(lambda x: .06 * math.sin(1.3 * x) * min(1, x - .5)); rb = staticmethod(lambda x: .062 + .17 * math.exp(-(x - .5) / .75))
    @staticmethod
    def g(x): u = max(0, (x - .6) / 2.4); return u ** 1.7 if u < 1 else 1 + 1.7 * (u - 1)
    @classmethod
    def c(s, x, b=0): return Vector((x, s.y0(x), s.z0(x) - b * s.g(x)))
    @classmethod
    def at(s, x, b=0, th=0, sg=1, off=0.0):
        """Place on the branch: th = turn around it in degrees (180 = hanging below), sg = 1 looks outwards, -1 looks to the trunk. Returns (point, forward, up)."""
        t = (s.c(x + .05, b) - s.c(x - .05, b)).normalized(); n = t.cross(Vector((0, 1, 0))).normalized() * -1; n = n if n.z > 0 else -n; e = Vector((0, 1, 0)); up = (n * math.cos(R(th)) + e * math.sin(R(th))).normalized(); return s.c(x, b) + up * (s.rb(x) + off), t * sg, up
def bigtree(name, at, leaf, keyed=True):
    B1, B2, B3 = C3('#a8957f'), C3('#5f5046'), C3('#84a05a'); na, nz_ = (150, 190) if not QUICK else (80, 90); V_, C_ = [], []
    zs = [TOP * (j / nz_) ** 1.55 - .15 for j in range(nz_ + 1)]
    for z in zs:
        for i in range(na):
            a = i / na * math.tau; k = bark(a, z); r = rad(z) + k; V_.append((math.cos(a) * r, math.sin(a) * r, z)); n = noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, z * 2.2))); c = mix(B2, B1, ss(-.01, .045, k + .02 * n)); C_.append(mix(c, B3, .55 * ss(.15, .55, n + .5 * math.exp(-max(0, z) / .5) - .1)) * (1 + .10 * noise.noise(Vector((a * 14, z * 9, 3)))))
    o = raw(name + '_trunk', V_, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nz_) for i in range(na)], C_, vmat('bark6', rough=.85, spec=.15, fine=.5, fscale=26), None); o.location = at; o['mv'] = 0
    rng = random.Random(5); g1, g2, g3 = C3('#2f7a34'), C3('#7cc04a'), C3('#cfe070'); q = 1 if not QUICK else .3
    def clump(m, c, r, n, s=.17):
        for _ in range(int(n * q)): d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.15, 1))).normalized(); p = c + d * r * rng.uniform(.5, 1.05); u = .5 + .5 * d.z; m.leaf(p, d + Vector((rng.uniform(-.7, .7), rng.uniform(-.7, .7), -.5)), Vector((d.x, d.y, d.z + .6)), s * rng.uniform(.8, 1.25), s * .8, mix(mix(g1, g2, u * .9 + rng.uniform(-.15, .25)), g3, .45 * ss(.7, 1, u) * rng.random()), droop=.15)
    # the branch he lives on
    m = M(); nx, na = 90, 18
    for i in range(nx + 1):
        x = X0 - .25 + (XL - X0 + .25) * i / nx; c = Branch.c(max(x, .5)); c.x = x; r = Branch.rb(max(.45, x)) * (1 - ss(XL - .5, XL, x) * .8)
        for j in range(na): a = j / na * math.tau; k = 1 + .10 * noise.noise(Vector((x * 5, math.cos(a) * 1.5, math.sin(a) * 1.5))); m.v.append((x, c.y + math.cos(a) * r * k, c.z + math.sin(a) * r * k)); m.c.append(mix(B2, B1, .5 + .9 * noise.noise(Vector((x * 9, a * 2, 1)))) if math.sin(a) < .5 else mix(B1, B3, .35 + .6 * noise.noise(Vector((x * 4, a, 7)))))
    m.f += [(i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na) for i in range(nx) for j in range(na)]
    for x, dy, dz, r, n in ((4.65, .05, .30, .42, 300), (5.05, -.25, .12, .40, 260), (4.95, .45, .20, .42, 260), (5.45, .1, .10, .38, 230), (4.35, .55, .42, .30, 150)):
        c = Branch.c(min(x, XL)) + Vector((max(0, x - XL), dy, dz)); m.tube([Branch.c(min(x, XL) - .35), (Branch.c(min(x, XL) - .1) + c) / 2, c], [.03, .02, .01], [B2] * 3, 7); clump(m, c, r, n, .15)
    for i in range(1, 16, 2):                                                                            # little leaves along it, only on the far side, never on top where he walks
        x = 1.2 + i * .20; sd = 1 if i % 2 else -.35; c = Branch.c(x); p = c + Vector((0, sd * (Branch.rb(x) + .02), -.03 if sd < 0 else .02)); [m.leaf(p, Vector((rng.uniform(-.4, .8), sd * 1.0, rng.uniform(-.9, .1 if sd > 0 else -.4))), Vector((0, 0, 1)), rng.uniform(.10, .16), .085, mix(g1, g2, rng.random()), droop=.2) for _ in range(3 if sd > 0 else 1)]
    nb = nx * na; br = m.obj(name + '_branch', leaf); br.data.materials.append(vmat('bark6b', rough=.85, spec=.15)); br.data.polygons.foreach_set('material_index', [1 if i < nb else 0 for i in range(len(br.data.polygons))]); br.location = at; br['mv'] = 1; sk = None
    if keyed: br.shape_key_add(name='b'); sk = br.shape_key_add(name='bend'); co = np.empty(len(br.data.vertices) * 3, 'f'); br.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); co[:, 2] -= np.array([Branch.g(x) for x in co[:, 0]]); sk.data.foreach_set('co', co.ravel()); sk.slider_min = -2; sk.slider_max = 3; EXTRA.append((sk, 'value'))
    # crown: big arms and leaf clouds high up
    m = M()
    for i in range(14):
        a = R(35 + i * 47); z = 5.6 + (.72 * i if i < 9 else .72 * 9 + 2.3 * (i - 9)); L = 3.2 + .8 * math.sin(i * 2.1); d = Vector((math.cos(a), math.sin(a), .35)); p = Vector((0, 0, z)); m.tube([p, p + d * L * .5 + Vector((0, 0, -.1)), p + d * L], [.20, .12, .04], [mix(B1, B2, .5)] * 3, 10)
        for t, r in ((.55, .75), (.85, 1.0), (1.1, .8)): clump(m, p + d * L * t + Vector((rng.uniform(-.5, .5), rng.uniform(-.5, .5), .2)), r, 520 * r, .24)
    o = m.obj(name + '_crown', leaf); o.location = at; return br, sk

def beetle(name='mv_bug'):
    """Fat shiny beetle, faces +x, about .3 long."""
    e = empty(name); m = vmat('bugshell', rough=.18, spec=.7); o = sphere(name + '_b', (-.02, 0, .085), (.125, .095, .080), m, e, 36); paint(o, lambda p: mix(C3('#7a2fd0'), C3('#28c0b0'), ss(-.2, .8, p.z)) * (.25 if abs(p.y) < .035 and p.z > 0 else 1)); o = sphere(name + '_h', (.115, 0, .070), (.055, .058, .048), m, e, 24); paint(o, lambda p: C3('#34205a')); K = pbr('buglegs', '#1d1428', rough=.4); s = []
    for sd in (1, -1):
        sphere(f'{name}_e{sd}', (.150, .034 * sd, .100), (.024,) * 3, pbr('bugeye', '#ffffff', rough=.1), e, 16); sphere(f'{name}_p{sd}', (.170, .036 * sd, .104), (.011,) * 3, K, e, 10); tube(f'{name}_a{sd}', [(.15, .02 * sd, .11), (.20, .05 * sd, .17), (.25, .09 * sd, .16)], [.006, .005, .008], K, e, 6)
        for i in range(3): q = empty(f'{name}_l{sd}{i}', (.06 - .07 * i, .07 * sd, .06), e); tube(q.name + '_m', [(0, 0, 0), (.0, .06 * sd, .03), (.0, .10 * sd, -.055)], [.011, .009, .006], K, q, 6); s.append((q, sd, i))
    def go(f, at, hd=0, sc=1.0, sq=0): e.location = at; e.rotation_euler = (0, 0, R(hd)); e.scale = (sc, sc, sc * (1 - sq)); [setattr(q, 'rotation_euler', (0, 0, R(24 * math.sin(f * .9 + i * 2.1 + (sd > 0) * 3)))) for q, sd, i in s]
    go.root = e; return go

def build():
    river.HOLE[:] = []; river.FLAT[0] = True; river.PX[0] = LANE; H = river.make('forest', land=True, near=-26, clear=1.6, plants=.7, trees=False, hills=True, flowers=.7); leaf = vmat('leafv', rough=.55, spec=.25, trans=.12); rng = random.Random(11); hd = lambda o: jungle2.hide(o)
    src = [hd(world2.ginkgo(f'src_g{i}', 3 + i, 6.2 - .5 * i, 1.6 + .1 * i, leaf, 2200 if not QUICK else 500)) for i in range(3)]; pal = [hd(jungle2.palm(f'src_p{i}', 70 + i, 6.2 + i, leaf)) for i in range(2)]; con = [hd(jungle2.conifer(f'src_c{i}', 50 + i, 14 + 3 * i, leaf, .30, 13, 7)) for i in range(2)]; fr = [hd(jungle2.fernbush(f'src_f{i}', 90 + i, leaf)) for i in range(3)]; tf = [hd(jungle2.treefern(f'src_t{i}', 80 + i, 1.0 + .5 * i, leaf)) for i in range(2)]
    done = [(t.x + dx, t.y + dy, g) for t in (TA, TC) for dx, dy, g in ((0, 0, 3.0), (2.6, -.4, 4.4), (1.8, -4.5, 4.2), (4.6, 1.5, 2.6), (4.8, -1.5, 2.6), (1.5, -7.5, 4.0), (-1.2, -3.6, 4.2), (4.4, -5.0, 3.4))]
    def put(kind, src_, n, bx, s0, s1, gap, ok=lambda x, y: True):
        c = 0
        for _ in range(n * 25):
            if c >= n: break
            x, y = rng.uniform(*bx[:2]), rng.uniform(*bx[2:])
            if not ok(x, y) or any((x - a) ** 2 + (y - b) ** 2 < (gap + g) ** 2 * .25 for a, b, g in done): continue
            done.append((x, y, gap)); o = inst(src_[c % len(src_)], f'{kind}{c}_{int(bx[2])}', (x, y, H(x, y) - .03), (rng.uniform(-.04, .04), rng.uniform(-.04, .04), rng.uniform(0, 6.28)), rng.uniform(s0, s1)); o.hide_render = False; o.hide_viewport = False; c += 1
    k = 1; side = lambda w: (lambda x, y: abs(x - LANE(y)) > w and not (2.5 < y < 27 and 0 < x - LANE(y) < 5.6))
    put('conA', con, int(110 * k), (-13, 17, 3, 72), .55, .9, 2.4, side(4.2)); put('conB', src, int(95 * k), (-10, 14, 3, 72), .8, 1.15, 2.2, side(3.2)); put('conC', con, int(110 * k), (-34, 38, 20, 95), .8, 1.2, 2.6, side(4.5)); put('palA', pal, int(26 * k), (-8, 12, 3, 66), .55, .85, 1.7, side(2.7)); put('conS', src, 7, (-9, -3.2, -9, 3), .8, 1.1, 2.2); put('conT', src, 6, (7.2, 12, -9, 3), .8, 1.1, 2.2)
    put('tfA', tf, int(40 * k), (-7, 11, 2, 48), .6, 1.1, 1.0, side(1.9)); put('frA', fr, int(150 * k), (-6, 10, 1.4, 48), .4, .9, .6, side(1.45)); put('frB', fr, int(40 * k), (-7, 9, -9, 1.5), .4, .8, .7, side(3.0)); put('frC', fr, int(80 * k), (-18, 22, 8, 56), .9, 1.6, 1.1, side(3.0))
    for t in (TA, TC):
        for sd in (-1, 1): [world2.grass(H, (t.x + 2.1 + sd * 2.0, t.y - 1 - 3.2 * j), 900, 1.0, 0, int(50 + j * 2 + (sd > 0) + t.y)) for j in range(3)]
        world2.grass(H, (t.x + .2, t.y - .3), 700, .55, .75, int(70 + t.y), 1.2)
    for j in range(9): [world2.grass(H, (2.1 + sd * 1.45, 6 + 3.1 * j), 600, .8, 0, 100 + j * 2 + (sd > 0)) for sd in (-1, 1)]
    a = bigtree('oakA', TA, leaf); c = bigtree('oakC', TC, leaf, False); return H, a, c
