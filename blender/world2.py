"""The one valley of the hamster Short (meadow, broad leafy trees, forest to look down on), the light that can move from day to evening, and the small cast:
baby dinosaurs, leaf, tooth, two houses, six elephants, sun disc."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, noise
from rcore import *
import river, jungle2, sculpt
from look2 import C3, mix, ss, vmat, raw, paint, cap
from jungle2 import M
from sculpt import melt, eye, upd, scales
from anim import EXTRA
G = Vector((3.1, .3, 0))                     # here he grows
HEAD0 = -35                                  # heading of the giant
T0 = G + Vector((3.85, -1.55, 0))            # the tree with the good leaves (right in front of his mouth)
QUICK = bool(os.environ.get('QUICK'))
FREE = [(-2.2, 4.4, 4.6), (9.2, -2.4, 6.5), (11.5, -5.5, 4.0)]      # room for the giant's tail and for his head at the end

lane = lambda y: G.x + (.5 - G.x) * ss(G.y, 16, y)      # the giant ball rolls away here: no trees
def ginkgo(name, seed, h=5.0, crown=1.25, leaf=None, n=2600, parts=False):
    """Broad leafy tree: forked trunk and a crown of leaf balls. parts: returns (trunk, [leaf balls]) as own objects."""
    rng = random.Random(seed); m = M(); B1, B2 = C3('#8a6242'), C3('#553823'); top = h - crown * .9; pt = [Vector((.10 * math.sin(k * .9 + seed), .10 * math.cos(k * .7 + seed), top * k / 7 - .1)) for k in range(8)]; m.tube(pt, [h * .030 * (1.5 - .75 * k / 7) * (1.25 if k == 0 else 1) for k in range(8)], [mix(B2, B1, (k % 2) * .5 + .3) for k in range(8)], 14); balls = [(Vector((0, 0, h - crown * .55)), crown * .72)]
    for i in range(7): a = i / 7 * math.tau + rng.uniform(-.3, .3); balls.append((Vector((math.cos(a) * crown * .72, math.sin(a) * crown * .72, h - crown * rng.uniform(.75, 1.25))), crown * rng.uniform(.42, .56)))
    for c, r in balls: m.tube([pt[-1] - Vector((0, 0, .15)), (pt[-1] + c) / 2 + Vector((0, 0, -.05)), c], [h * .012, h * .008, h * .004], [B2] * 3, 8)
    out = []; g1, g2, g3 = C3('#2f7a34'), C3('#7cc04a'), C3('#c8e070')
    for k, (c, r) in enumerate(balls):
        w = M() if parts else m; o_ = c if parts else Vector((0, 0, 0)); q = int(n * (r / crown) ** 2 / 2.2)
        for _ in range(q):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.15, 1))).normalized(); p = c + d * r * rng.uniform(.55, 1.05) - o_; u = .5 + .5 * d.z; col = mix(mix(g1, g2, u * .9 + rng.uniform(-.15, .25)), g3, .45 * ss(.7, 1, u) * rng.random()); s_ = rng.uniform(.8, 1.25) * h * .040
            w.leaf(p, d + Vector((rng.uniform(-.7, .7), rng.uniform(-.7, .7), -.5)), Vector((d.x, d.y, d.z + .6)), s_, s_ * .85, col, droop=.15)
        if parts: ob = w.obj(f'mv_{name}_b{k}', leaf); e = empty(f'{name}_e{k}', c); ob.parent = e; out.append((e, c, r))
    t = m.obj(('con_' if not parts else 'con_') + name, leaf); return (t, out) if parts else t

def grass(H, at, n=2600, spread=1.6, hole=.0, seed=5, tall=1.0):
    """More thick grass and flowers around a spot."""
    rng = random.Random(seed); m = M(); G1, G2 = C3('#6fa03c'), C3('#a8cc5a'); FL = [C3(c) for c in ('#f7f3e6', '#f2c13a', '#e0628f')]
    for i in range(n if not QUICK else n // 4):
        a, r = rng.uniform(0, math.tau), hole + abs(rng.gauss(0, spread)); x, y = at[0] + math.cos(a) * r, at[1] + math.sin(a) * r; z = H(x, y); g = mix(G1, G2, rng.random()); h = rng.uniform(.045, .11) * tall
        for _ in range(5): b = rng.uniform(0, 6.28); m.leaf(Vector((x + rng.gauss(0, .025), y + rng.gauss(0, .025), z - .006)), Vector((math.cos(b) * .42, math.sin(b) * .42, 1)), Vector((math.cos(b), math.sin(b), 0)), h * rng.uniform(.7, 1.2), .014, g * rng.uniform(.85, 1.1), mix(g, G2, .6), droop=.25)
        if i % 22 == 0:
            t = Vector((x, y, z + h * 1.5)); m.tube([Vector((x, y, z)), t], [.0025, .002], [G1] * 2, 4); c = FL[i // 22 % 3]
            for k in range(6): b = k / 6 * 6.28; m.leaf(t, Vector((math.cos(b), math.sin(b), .35)), Vector((0, 0, 1)), .026, .021, c * .95, c)
            m.leaf(t + Vector((0, 0, .003)), Vector((0, .3, 1)), Vector((0, 1, 0)), .010, .013, C3('#e0a020'))
    m.obj(f'ground_m{seed}', vmat('leafv', rough=.55, spec=.25, trans=.12))

def valley(mood='noon', eat=False, near=True):
    """Same place for every scene. Tree tops end at about 5 so that the grown giant looks over them. Returns (ground, eatable leaf balls)."""
    river.HOLE[:] = []; H = river.make(mood, land=True, near=-26, clear=1.6, plants=.7, trees=False, hills=True, flowers=1.0); leaf = vmat('leafv', rough=.55, spec=.25, trans=.12); rng = random.Random(11); hd = lambda o: jungle2.hide(o)
    src = [hd(ginkgo(f'src_g{i}', 3 + i, 4.9 - .35 * i, 1.25 + .1 * i, leaf, 1900 if not QUICK else 500)) for i in range(3)]; pal = [hd(jungle2.palm(f'src_p{i}', 70 + i, 6.2 + i, leaf)) for i in range(2)]; con = [hd(jungle2.conifer(f'src_c{i}', 50 + i, 13 + 3 * i, leaf, .22, 12, 6)) for i in range(2)]; fr = [hd(jungle2.fernbush(f'src_f{i}', 90 + i, leaf)) for i in range(2)]; tf = [hd(jungle2.treefern(f'src_t{i}', 80 + i, 1.0 + .5 * i, leaf)) for i in range(2)]
    done = [(G.x, G.y, 2.6), (.2, 1.0, 2.2), (T0.x, T0.y, 1.6), (1.4, 2.6, 1.9)] + FREE
    def put(kind, src_, n, box_, s0, s1, gap, ok=lambda x, y: True):
        c = 0
        for _ in range(n * 25):
            if c >= n: break
            x, y = rng.uniform(box_[0], box_[1]), rng.uniform(box_[2], box_[3])
            if not ok(x, y) or any((x - a) ** 2 + (y - b) ** 2 < (gap + g) ** 2 * .25 for a, b, g in done): continue
            done.append((x, y, gap)); o = inst(src_[c % len(src_)], f'{kind}{c}_{int(box_[2])}', (x, y, H(x, y) - .03), (rng.uniform(-.04, .04), rng.uniform(-.04, .04), rng.uniform(0, 6.28)), rng.uniform(s0, s1)); o.hide_render = False; o.hide_viewport = False; o.visible_shadow = y < 9; c += 1
    path = lambda x, y: abs(x - .55 * math.sin(y * .45 + 1) - .1) > 1.1 + .02 * y and not (y < 34 and abs(x - lane(y)) < 3.3)
    k = .45 if QUICK else 1
    put('conA', src, int(16 * k), (-8, 13, 3.6, 13), .75, 1.08, 2.3, lambda x, y: path(x, y)); put('conB', src, int(46 * k), (-24, 34, 12, 40), .85, 1.12, 2.3, path); put('conC', con, int(60 * k), (-46, 60, 26, 74), .28, .42, 2.0, path)
    put('palA', pal, int(12 * k), (-9, 14, 2.8, 15), .52, .74, 1.7, path); put('palB', pal, int(26 * k), (-24, 34, 13, 40), .55, .80, 2.2, path); put('conS', src, 5, (-7, -3.6, -2.5, 3.4), .8, 1.0, 2.0); put('conT', src, 6, (7.0, 13, -3.0, 3.5), .85, 1.05, 2.1)
    put('frA', fr, int(60 * k), (-6, 11, 1.0, 12), .35, .8, .7, path); put('frB', fr, int(60 * k), (-16, 24, 10, 30), .8, 1.5, 1.2, path); put('tfA', tf, int(18 * k), (-7, 12, 2.4, 14), .55, 1.0, 1.1, path)
    grass(H, G, 2600, 1.9, 0, 5); grass(H, (G.x + 2, -4.5), 3000, 3.4, 0, 7); grass(H, (G.x + 5, -11), 2200, 4.5, 0, 8, 1.6); grass(H, (.2, .8), 1300, 1.8, 0, 6)
    t, balls = ginkgo('eat', 21, 5.6, 1.30, leaf, 3400 if not QUICK else 900, parts=True); t.location = T0; [setattr(e, 'location', e.location + T0) for e, c, r in balls]; balls = [(e, c + T0, r) for e, c, r in balls]; return H, balls

class Light:
    """Moves the whole light from one mood to another. Sky and air colours live in ramps, so they are set before each picture is rendered (crun calls apply)."""
    def __init__(s): s.u = {}; s.S = bpy.data.objects['keysun']; s.F = bpy.data.objects['fillsun']; s.k = 0
    def key(s, f, a, *steps):
        """key(f, 'noon', ('gold', .4), ('sunset', .2)): starts at noon, goes 40 % to gold, then 20 % to sunset."""
        s.u[f] = (a, steps)
    def apply(s, f):
        if f not in s.u: return
        flat = lambda m: np.array([*m['key'][:3], *lin(m['key'][3])[:3], m['fill'][0], *lin(m['fill'][1])[:3], m['expo'], *[v for z, c in m['sky'] for v in ((z + .1) / 1.1, *lin(c)[:3])]]); one = lambda n: flat({**river.MOOD[n], 'sky': (river.MOOD[n]['sky'] + [(river.MOOD[n]['sky'][-1][0] + .08, river.MOOD[n]['sky'][-1][1])])[:6]})
        a, steps = s.u[f]; v = one(a)
        for b, u in steps: v = v + (one(b) - v) * u
        sc = bpy.context.scene; s.S.rotation_euler = (R(90 - v[1]), 0, R(v[0])); s.S.data.energy = v[2]; s.S.data.color = v[3:6]; s.F.data.energy = v[6]; s.F.data.color = v[7:10]; sc.view_settings.exposure = v[10]; sky = v[11:].reshape(-1, 4)
        for t in list(bpy.data.worlds) + list(bpy.data.materials):
            nt = t.node_tree
            if not nt: continue
            for n in nt.nodes:
                if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 5 and (isinstance(t, bpy.types.World) or nt.nodes.get('fogmix')):
                    for el_, q in zip(n.color_ramp.elements, SKY5(sky)): el_.position = q[0]; el_.color = (*q[1:], 1)
def SKY5(k):
    """Six colour stops -> the five stops of the noon ramp."""
    z = [(q + .1) / 1.1 for q in (-.10, .03, .18, .45, .90)]; return [(a, *[float(np.interp(a, k[:, 0], k[:, c])) for c in (1, 2, 3)]) for a in z]

class Baby:
    """Little round long-neck, faces +x, about .8 long, feet on z=0."""
    def __init__(s, name, col='#58b8e0', col2='#fff0c8', iris=('#6a3a1c', '#1d0d06')):
        s.root = empty(name); s.body = b = empty(name + '_b', (0, 0, .20), s.root); SK = scales('babyskin', big=40, small=110, rough=.45, bump=.25, coat=.12, dark=.9); c1, c2 = C3(col), C3(col2)
        p = [limb('q', [(.16, 0, .04), (.02, 0, .0), (-.14, 0, -.02), (-.28, 0, -.03), (-.42, 0, .0)], [(.10, .10), (.150, .145), (.105, .105), (.045, .045), (.006, .006)], None, None, seg=26), limb('q', [(.10, 0, .05), (.20, 0, .16), (.24, 0, .28)], [(.085, .085), (.060, .060), (.056, .056)], None, None, seg=20, up=(1, 0, 0))]
        for sd in (1, -1): p += [limb('q', [(x, .075 * sd, -.02), (x, .085 * sd, -.12), (x + .005, .085 * sd, -.195)], [(.055, .05), (.045, .045), (.050, .050)], None, None, seg=14, up=(1, 0, 0)) for x in (.09, -.09)]
        for q in p: q.data.materials.clear()
        upd(); o = melt(name + '_s', p, .012, 6, SK, b); cc = lambda q: mix(mix(c2, c1, ss(-.09, .0, q.z + .02 * noise.noise(q * 12))), c1 * .55, ss(.1, .45, noise.noise(q * 9)) * ss(.0, .08, q.z) * .8); paint(o, cc); h = s.head = empty(name + '_h', (.25, 0, .30), b); q = [sphere('q', (.02, 0, .03), (.095, .09, .085), None, None, 28), sphere('q', (.10, 0, .010), (.070, .062, .048), None, None, 24)]
        for w in q: w.data.materials.clear()
        upd(); o = melt(name + '_hd', q, .008, 5, SK, h); paint(o, lambda q: mix(c2, c1, ss(-.01, .03, q.z + .01 * noise.noise(q * 20)))); s.eyes = []
        for sd in (1, -1): e = eye(f'{name}_e{sd}', h, .032, sd, iris, col, '#1c1a22', turn=44, pup=26); e['root'].location = (.058, .052 * sd, .070); s.eyes.append(e); sphere(f'{name}_n{sd}', (.165, .016 * sd, .026), (.006, .004, .005), pbr('nostril', '#140a18', rough=.45), h, 10)
        s.jaw = empty(name + '_j', (.05, 0, -.018), h); j = sphere(name + '_jm', (.045, 0, -.010), (.065, .050, .018), SK, s.jaw, 22); paint(j, lambda q: c2 if q.z < .002 else C3('#8a2236')); sphere(name + '_mo', (.09, 0, -.020), (.050, .044, .012), pbr('mouth4', '#8a2236', rough=.35, spec=.5), h, 18)
    def __call__(s, f, at, rot=(0, 0, 0), sc=1.0, jaw=20, lid=0, hp=0, hy=0, sq=0):
        s.root.location = at; s.root.rotation_euler = [R(a) for a in rot]; s.root.scale = (sc * (1 + sq * .4), sc * (1 + sq * .4), sc * (1 - sq)); s.head.rotation_euler = (0, R(hp), R(hy)); s.jaw.rotation_euler = (0, R(jaw), 0); [sculpt.setlid(e, lid, .1) for e in s.eyes]

def oneleaf(name='mv_leaf', s=.26):
    """Fan-shaped ginkgo leaf, lies flat, stem to -x."""
    e = empty(name); V_, F_, C_ = [(0, 0, 0)], [], [C3('#8fbf3a')]; n = 40
    for i in range(n + 1): a = R(-68 + 136 * i / n); r = s * (1 + .05 * math.sin(i * 1.7)) * (.72 if abs(i - n / 2) < 1.6 else 1); V_.append((math.cos(a) * r, math.sin(a) * r, .10 * s * math.cos(a * 2.2) - .02)); C_.append(mix(C3('#5fae3a'), C3('#e8d84a'), .35 + .4 * (i % 2)))
    F_ = [(0, i + 1, i + 2) for i in range(n)]; o = raw(name + '_m', V_, F_, C_, vmat('leafv'), e); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .006; tube(name + '_s', [(0, 0, 0), (-s * .5, .02, .01), (-s * .85, .0, .04)], [.009, .007, .006], pbr('stem', '#8a9a3a', rough=.5), e, 8); return e

def tooth(name='mv_tooth', s=.13):
    e = empty(name); o = limb(name + '_m', [(0, 0, -s * .55), (0, 0, -.1 * s), (.05 * s, 0, .4 * s), (.18 * s, 0, .95 * s)], [(.20 * s, .17 * s), (.27 * s, .23 * s), (.18 * s, .16 * s), (.012 * s, .01 * s)], vmat('tooth5', rough=.18, spec=.6, trans=.10, fine=.2, fscale=40), e, seg=26, n_per=9); paint(o, lambda p: mix(C3('#d9a066'), C3('#fff4dc'), ss(-.45 * s, .1 * s, p.z))); return e

def house(name, wall='#f4a259', roof='#c8452e', s=1.0):
    """Toy house, 1.5 wide and 1.65 high at s=1, door to -y."""
    e = empty('mv_' + name); rp = 0; q = lambda nm, size, at, col, r=.03: bev(box(f'{e.name}_{nm}', size, at, pbr('hs' + col, col, rough=.45, spec=.35), e), r)
    q('w', (1.36, 1.2, 1.0), (0, 0, .5), wall, .05); V_ = [(-.80, -.72, .98), (.80, -.72, .98), (.80, .72, .98), (-.80, .72, .98), (-.80, 0, 1.62), (.80, 0, 1.62)]; V2 = [(.0, 0, 0)] and [(-.80, -.72, .98), (.80, -.72, .98), (0, -.72, 1.62), (-.80, .72, .98), (.80, .72, .98), (0, .72, 1.62)]; o = raw(e.name + '_r', V2, [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4)], [C3(roof)] * 6, vmat('roof', rough=.55, spec=.25), e, smooth=False); o.data.polygons.foreach_set('use_smooth', [False] * 5); bev(o, .03)
    q('d', (.30, .06, .52), (0, -.61, .27), '#7a4a2c'); sphere(e.name + '_k', (.09, -.655, .27), (.022,) * 3, pbr('gold', '#ffc83a', rough=.16, metal=.95), e, 12)
    for x in (-.42, .42): q(f'f{x}', (.32, .05, .32), (x, -.60, .58), '#fff6e4'); q(f'g{x}', (.25, .06, .25), (x, -.605, .58), '#8fd8f0', .01); q(f'c{x}', (.025, .07, .25), (x, -.61, .58), '#fff6e4', .004); q(f'e{x}', (.25, .07, .025), (x, -.61, .58), '#fff6e4', .004)
    sphere(e.name + '_rw', (0, -.70, 1.24), (.12, .03, .12), pbr('hs#8fd8f0', '#8fd8f0', rough=.2), e, 20); q('ch', (.18, .18, .42), (.42, .25, 1.42), '#a84a38'); return e
def bev(o, w, seg=3): m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)) if w > .01 else None; return o

def elephant(name, s=1.0):
    """Round grey elephant, faces +x, .95 high at s=1. One mesh to copy."""
    e = empty('mv_' + name); GR = C3('#b9bfd0'); p = [sphere('q', (-.08, 0, .56), (.44, .33, .34), None, None, 32), sphere('q', (.36, 0, .70), (.24, .23, .24), None, None, 28), limb('q', [(.50, 0, .68), (.66, 0, .52), (.69, 0, .32), (.76, 0, .20), (.86, 0, .22)], [(.115, .11), (.085, .08), (.066, .062), (.054, .05), (.045, .042)], None, None, seg=18, up=(0, 1, 0)), limb('q', [(-.48, 0, .62), (-.57, 0, .48), (-.59, 0, .34)], [(.03, .03), (.02, .02), (.026, .026)], None, None, seg=10, up=(1, 0, 0))]
    for sd in (1, -1): p += [limb('q', [(x, .17 * sd, .45), (x, .18 * sd, .20), (x, .18 * sd, .0)], [(.13, .12), (.105, .10), (.115, .11)], None, None, seg=18, up=(1, 0, 0)) for x in (.16, -.30)]; p.append(sphere('q', (.27, .27 * sd, .72), (.045, .20, .22), None, None, 24, rot=(R(14 * sd), 0, R(-28 * sd))))
    for q in p: q.data.materials.clear()
    upd(); o = melt(e.name + '_m', p, .017, 5, scales('elep', big=26, small=90, rough=.6, spec=.25, bump=.35, coat=.03, dark=.8), e); paint(o, lambda q: mix(GR, C3('#f2b8b8'), ss(.20, .30, abs(q.y)) * ss(.16, .24, q.x) * ss(.5, .6, q.z) * .45) * (1 + .12 * noise.noise(q * 8)))
    for sd in (1, -1):
        sphere(f'{e.name}_e{sd}', (.535, .125 * sd, .80), (.030, .026, .034), pbr('eyek', '#120d0c', rough=.08, spec=.9), e, 14); sphere(f'{e.name}_h{sd}', (.560, .118 * sd, .812), (.008,) * 3, emission('eye_hl4', '#ffffff', 3.0), e, 8); q = limb(f'{e.name}_t{sd}', [(.50, .085 * sd, .58), (.60, .105 * sd, .47), (.71, .105 * sd, .47)], [(.030, .030), (.024, .024), (.004, .004)], pbr('ivory', '#fff4dc', rough=.3), e, seg=12)
    e.scale = (s,) * 3; return e
def copytree(e, name):
    n = empty('mv_' + name)
    for c in e.children: o = c.copy(); bpy.context.scene.collection.objects.link(o); o.name = f'mv_{name}_{c.name}'; o.parent = n
    return n

def sundisc(name='mv_sund', r=1.0):
    e = empty(name); n = 64; m = emission('sund_nofog', '#ffd27a', 3.2); o = raw(name + '_m', [(0, 0, 0)] + [(math.cos(i / n * math.tau) * r, 0, math.sin(i / n * math.tau) * r) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [(1, 1, 1)] * (n + 1), m, e); o.visible_shadow = False
    g = river.glow('sunglow', '#ffb060', 1.6); V_, F_, C_ = [], [], []; k = 10
    for i in range(k + 1):
        for j in range(n): a = j / n * math.tau; q = r * (1 + 2.2 * i / k); V_.append((math.cos(a) * q, .05, math.sin(a) * q)); v = .55 * (1 - i / k) ** 2.2; C_.append((v,) * 3)
    F_ = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)]; o = raw(name + '_g', V_, F_, C_, g, e); o.visible_shadow = False; return e
