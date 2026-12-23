"""Misty Cretaceous forest: tall red-barked conifers with drooping fern-like branches, ringed palms, tree ferns, pinnate ferns,
flowering shrubs, reeds, pale stream, soft brown earth with moss patches, puddles and leaf litter. Everything is a merged mesh, instanced."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
import rcore, rcast
from rcore import sun, sun_vec, grade, world as sky, fill, inst, R, lin, displace_mesh, mesh_obj
from look2 import vmat, raw, C3, mix, ss

FOG = '#c3d6bd'


class M:
    """Growing vertex/face/colour lists."""
    def __init__(s): s.v, s.f, s.c = [], [], []
    def leaf(s, p, d, n, l, w, col, tipc=None, fold=.12, droop=.0):
        """Pointed leaflet: folded kite."""
        d = d.normalized(); sd = d.cross(n).normalized(); n = sd.cross(d); i = len(s.v)
        s.v += [tuple(p), tuple(p + d * l * .4 + sd * w / 2 + n * w * fold), tuple(p + d * l * .42), tuple(p + d * l * .4 - sd * w / 2 + n * w * fold), tuple(p + d * l - n * l * droop)]
        s.f += [(i, i + 1, i + 2), (i, i + 2, i + 3), (i + 1, i + 4, i + 2), (i + 2, i + 4, i + 3)]
        t = col if tipc is None else tipc
        s.c += [col * .82, col, col * .86, col, t]
    def tube(s, pts, rad, cols, seg=8):
        i0 = len(s.v); n = len(pts)
        for k, p in enumerate(pts):
            t = (pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)]).normalized(); u = t.orthogonal().normalized() if abs(t.z) < .95 else (Vector((1, 0, 0)) - t * t.x).normalized(); w = t.cross(u)
            for j in range(seg):
                a = j / seg * math.tau; s.v.append(tuple(p + (u * math.cos(a) + w * math.sin(a)) * rad[k])); s.c.append(cols[k] * (1 + .10 * math.sin(a * 3 + k)))
        for k in range(n - 1):
            for j in range(seg):
                a, b = i0 + k * seg + j, i0 + k * seg + (j + 1) % seg; s.f.append((a, b, b + seg, a + seg))
    def frond(s, p, d, L, w, rng, col, tip, pairs=16, arch=.35, lw=.24, twist=0.0, droop=.15):
        """Feather-like leaf: arching rachis with paired leaflets, longest a third of the way out."""
        d = d.normalized(); side = Vector((-d.y, d.x, 0)); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        h = Vector((d.x, d.y, 0)); hl = max(h.length, 1e-4); h = h / hl
        P = lambda t: p + d * (L * t) - Vector((0, 0, 1)) * (arch * L * t * t) - h * (.12 * arch * L * t * t)
        pts = [P(t) for t in np.linspace(0, 1, 7)]
        s.tube(pts, [L * .012 * (1.05 - t) + .001 for t in np.linspace(0, 1, 7)], [mix(C3('#6d5a34'), col, t) for t in np.linspace(.2, 1, 7)], 4)
        for k in range(pairs):
            t = .10 + .89 * k / (pairs - 1); q = P(t); T_ = (P(min(1, t + .02)) - P(t - .02)).normalized(); up = side.cross(T_); up = up if up.z > 0 else -up
            prof = (ss(.0, .32, t) * .75 + .25) * (1 - .86 * ss(.35, 1.0, t))
            for sg in (1, -1):
                l = w * prof * rng.uniform(.9, 1.08); cc = mix(col, tip, .35 + .65 * t) * rng.uniform(.88, 1.12)
                s.leaf(q, side * sg + T_ * (.42 + .5 * t) - Vector((0, 0, droop)), up, l, max(l * lw, w * .07), cc, mix(cc, tip, .5), droop=.10)
        s.leaf(P(.99), T_, up, w * .22, w * .07, tip)
    def obj(s, name, mat):
        o = raw(name, s.v, s.f, s.c, mat, None); return o


def hide(o):
    o.hide_render = True; o.hide_viewport = True; return o


def conifer(name, seed, h=15.0, leaf=None, low=.17, wh=25, pairs=15):
    rng = random.Random(seed); m = M(); B1, B2 = C3('#8a5238'), C3('#5e3a2a'); G, T_ = C3('#4c8045'), C3('#8fb560')
    lean = Vector((rng.uniform(-.02, .02), rng.uniform(-.02, .02), 1)); r0 = h * .019
    n = 26; seg = 26; i0 = len(m.v)                                                                # fluted trunk, bark streaks painted per rib
    for k in range(n + 1):
        t = k / n; r = r0 * (1.0 - .88 * t) * (1 + .7 * math.exp(-t * 26)); c = lean * (h * t - .3)
        for j in range(seg):
            a = j / seg * math.tau; rib = math.sin(a * 6 + seed + .8 * math.sin(t * 9)) * .5 + .5
            m.v.append((c.x + math.cos(a) * r * (1 + .06 * rib), c.y + math.sin(a) * r * (1 + .06 * rib), c.z)); m.c.append(mix(B2, B1, rib * .75 + .25 * noise.noise(Vector((a * 2, t * 12, seed)))) )
    for k in range(n):
        for j in range(seg):
            a, b = i0 + k * seg + j, i0 + k * seg + (j + 1) % seg; m.f.append((a, b, b + seg, a + seg))
    for i in range(wh):
        t = low + (.99 - low) * (i / (wh - 1)) ** .95; L = h * .25 * (1 - t) ** .72 + .25; z = h * t - .3; nb = 6 if i < wh - 3 else 5
        for k in range(nb):
            a = (k + .5 * (i % 2)) / nb * math.tau + rng.uniform(-.25, .25); l = L * rng.uniform(.8, 1.12)
            d = Vector((math.cos(a), math.sin(a), rng.uniform(.10, .26) + .35 * max(0, t - .7)))
            m.frond(lean * z, d, l, l * .30, rng, G, T_, pairs=pairs, arch=.34, lw=.27 * 15 / pairs, droop=.34)
    return hide(m.obj(name, leaf))


def palm(name, seed, h=7.0, leaf=None):
    rng = random.Random(seed); m = M(); A, B = C3('#a57d4e'), C3('#6e4c2d'); lx, ly = rng.uniform(-.07, .07) * h, rng.uniform(-.07, .07) * h; n = 74
    P = lambda t: Vector((lx * t * t, ly * t * t, h * t - .2)); w = [(.5 + .5 * ((k % 3) / 2)) for k in range(n)]
    m.tube([P(k / (n - 1)) for k in range(n)], [h * .018 * (1.15 - .4 * k / n) * (.90 + .15 * w[k]) for k in range(n)], [mix(B, A, w[k]) for k in range(n)], 14)
    for i in range(20):
        a = i / 20 * math.tau * 2.0 + rng.uniform(-.15, .15); e = rng.uniform(.05, 1.0)
        m.frond(P(1), Vector((math.cos(a), math.sin(a), e)), h * .40 * rng.uniform(.85, 1.1), h * .125, rng, C3('#4d8a3c'), C3('#a6c95c'), pairs=24, arch=.50, lw=.16, droop=.5)
    return hide(m.obj(name, leaf))


def treefern(name, seed, h=1.5, leaf=None):
    rng = random.Random(seed); m = M(); n = 22; pts = [Vector((.05 * math.sin(k * .2), 0, h * k / n - .1)) for k in range(n + 1)]
    m.tube(pts, [.075 * (1.2 - .35 * k / n) * (1.08 if k % 2 else .94) for k in range(n + 1)], [mix(C3('#3f2a1c'), C3('#6b4a30'), k % 2) for k in range(n + 1)], 12)
    for i in range(15):
        a = i / 15 * math.tau * 2 + rng.uniform(-.1, .1); m.frond(pts[-1], Vector((math.cos(a), math.sin(a), rng.uniform(.25, .8))), rng.uniform(1.0, 1.35), .36, rng, C3('#4f9040'), C3('#a3cf62'), pairs=20, arch=.48, lw=.25, droop=.25)
    return hide(m.obj(name, leaf))


def fernbush(name, seed, leaf=None):
    rng = random.Random(seed); m = M()
    for i in range(11):
        a = i / 11 * math.tau * 2 + rng.uniform(-.2, .2); m.frond(Vector((0, 0, .02)), Vector((math.cos(a), math.sin(a), rng.uniform(.45, 1.1))), rng.uniform(.72, 1.05), .27, rng, C3('#4a8f3e'), C3('#9fd062'), pairs=19, arch=.52, lw=.27, droop=.15)
    return hide(m.obj(name, leaf))


def shrub(name, seed, leaf=None, flowers=True):
    rng = random.Random(seed); m = M(); tips = []
    def grow(p, d, l, r, k):
        q = p + d * l; m.tube([p, p + d * l * .5 + Vector((rng.uniform(-.02, .02), rng.uniform(-.02, .02), 0)), q], [r, r * .85, r * .7], [C3('#6a5140')] * 3, 7)
        if k == 0: tips.append((q, d)); return
        for _ in range(3 if k > 1 else 4):
            e = (d + Vector((rng.uniform(-.8, .8), rng.uniform(-.8, .8), rng.uniform(-.15, .5)))).normalized(); grow(q, e, l * rng.uniform(.62, .82), r * .62, k - 1); tips.append((q, e))
    grow(Vector((0, 0, -.05)), Vector((.05, .02, 1)), .42, .042, 3)
    for p, d in tips:
        for _ in range(13):
            o = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.2, .8))).normalized(); q = p + o * rng.uniform(.0, .13); c = mix(C3('#2f6b34'), C3('#6fae4c'), rng.random())
            m.leaf(q, o + Vector((0, 0, -.25)), Vector((rng.uniform(-.4, .4), rng.uniform(-.4, .4), 1)), rng.uniform(.075, .11), .045, c)
        if flowers and rng.random() < .16:
            for j in range(7):
                a = j / 7 * math.tau; m.leaf(p + d * .1, Vector((math.cos(a), math.sin(a), .9)), Vector((-math.cos(a), -math.sin(a), 1)), .10, .042, C3('#f3e2dc'), C3('#fbf3ee'), droop=-.1)
    return hide(m.obj(name, leaf))


def boulder(name, seed, mat):
    import bmesh
    rng = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts:
        n = noise.noise(v.co * 1.1 + Vector((seed * 3.1, 0, 0))) * .34 + noise.noise(v.co * 2.7 + Vector((0, seed, 0))) * .10
        v.co *= 1 + n; v.co.z *= .68
    o = mesh_obj(name, bm, mat, None); from look2 import paint
    paint(o, lambda p: mix(mix(C3('#8b8474'), C3('#6b6558'), noise.noise(p * 3) * .5 + .5), C3('#7f9a4d'), ss(.15, .5, p.z + .35 * noise.noise(p * 2.2))))
    return hide(o)


SUN = dict(az=40, el=40, e=4.6, col='#fff0d2', fe=1.6, fcol='#e6f2dc', shaft='#eef2ae', expo=.50)          # the day; a scene may change it before the set is built


def make(ws=1.0, seed=8):
    """ws: world scale (plants grow with the hero after the growth spurt so the framing stays lush)."""
    sc = bpy.context.scene; rng = random.Random(seed)
    az, el = SUN['az'], SUN['el']
    sky2()
    s = sun(az, el, SUN['e'], SUN['col'], 5.0); fill(az + 180, 28, SUN['fe'], SUN['fcol'])
    old = rcast.terrain(seed=6, flat_r=12, amp=2.0)                                                # same heights as before near the hero, so all acting still lands on the floor
    H0 = lambda x, y: rcast.ground_z(old, x, y)
    off = Vector((3.3, 9.1, 0)); fbm = lambda x, y, f, o=3: noise.fractal(Vector((x * f, y * f, 0)) + off, 1.0, 2.0, o)
    rs = lambda a: (8.6 + 1.5 * math.sin(2 * a + 1.0) + .8 * math.sin(5 * a)) * (1 + .18 * (ws - 1)); WL = -.10
    def height(x, y):
        r = math.hypot(x, y); a = math.atan2(y, x); z = H0(x, y)
        if r < 4.5: return z
        c = rs(a); k = ss(4.5, 7.0, r); base = mix(z, .10 + .10 * fbm(x, y, .4), k)
        base += max(0, r - c - 2.2) * .035 + ss(c + 2, c + 9, r) * .5 * (fbm(x, y, .13) + .4)
        return base - .55 * math.exp(-((r - c) / 1.25) ** 4)
    na, nr = 260, 170; V_, F_, C_ = [], [], []; BR, BR2, SAND, MOSS, GRS = C3('#7d6248'), C3('#5a4432'), C3('#97805f'), C3('#77804a'), C3('#7d9a55')
    for i in range(nr + 1):
        r = .004 + 9.0 * (i / nr) * .62 + 150 * max(0, (i / nr - .42) / .58) ** 3.1
        for j in range(na):
            a = j / na * math.tau; x, y = r * math.cos(a), r * math.sin(a); V_.append((x, y, height(x, y)))
            q = .6 * fbm(x, y, 1.1 / ws ** .5) + .7 * fbm(x + 9, y, 3.0 / ws ** .5, 2) ; q2 = fbm(x + 40, y, .55 / ws ** .5); q3 = fbm(x, y + 70, 4.5, 2); c = mix(BR2, BR, ss(-.45, .35, q)); c = mix(c, SAND, ss(.1, .7, q2) * .55)
            c = mix(c, MOSS, ss(.18, .5, fbm(x - 20, y + 5, .8 / ws ** .5) + .10 * q3 + .03 * r / ws) * .75); d = r - rs(a)
            c = mix(c, GRS, ss(1.8, 3.5, d)); c = mix(c, SAND, .6 * math.exp(-((abs(d) - 1.5) / .4) ** 2)); C_.append(c * (1 + .07 * q3))
    for i in range(nr):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na; F_.append((a, b, b + na, a + na))
    F_.append(tuple(range(na)))
    bpy.data.objects.remove(old, do_unlink=True); rcast._BVH.clear()
    ter = raw('terrain2', V_, F_, C_, vmat('ground_v', rough=.92, spec=.12, fine=.5, fscale=34), None)
    gz = lambda x, y: rcast.ground_z(ter, x, y)
    wm = rcore.pbr('streamw', '#a9c2b4', rough=.16, spec=.6); nt = wm.node_tree; tc, nz, bp, mp = [nt.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'Bump', 'Mapping')]
    mp.inputs['Scale'].default_value = (1.2, 5, 1); nz.inputs['Scale'].default_value = 1.6; bp.inputs['Strength'].default_value = .22
    for a_, b_ in ((tc.outputs['Object'], mp.inputs['Vector']), (mp.outputs['Vector'], nz.inputs['Vector']), (nz.outputs['Fac'], bp.inputs['Height']), (bp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])): nt.links.new(a_, b_)
    V_, F_ = [], []
    for j in range(160):
        a = j / 160 * math.tau; c = rs(a); V_ += [(math.cos(a) * (c + e), math.sin(a) * (c + e), WL) for e in (-2.1, 2.1)]
        k = j * 2; k2 = (j + 1) % 160 * 2; F_.append((k, k2, k2 + 1, k + 1))
    raw('ground_stream', V_, F_, [(1, 1, 1)] * len(V_), wm, None)

    leaf = vmat('leafv', rough=.55, spec=.25, trans=.12)
    con = [conifer(f'src_con{i}', 50 + i, 15 + 2 * i, leaf) for i in range(4)]; young = [conifer(f'src_yng{i}', 60 + i, 8 + 1.5 * i, leaf, .07, 17, 11) for i in range(3)]; far = [conifer(f'src_far{i}', 64 + i, 15 + 2 * i, leaf, .14, 15, 8) for i in range(3)]; pal = [palm(f'src_pal{i}', 70 + i, 6.2 + i, leaf) for i in range(3)]
    tfn = [treefern(f'src_tf{i}', 80 + i, 1.0 + .45 * i, leaf) for i in range(3)]; frn = [fernbush(f'src_fr{i}', 90 + i, leaf) for i in range(4)]
    shr = [shrub(f'src_sh{i}', 95 + i, leaf, i != 1) for i in range(3)]; rockm = vmat('rockv', rough=.85, spec=.2, fine=.4, fscale=22); bld = [boulder(f'src_bo{i}', 20 + i, rockm) for i in range(4)]
    placed = []
    def scatter(nm, src, n, r0, r1, s0, s1, gap, dz=0.0, wet=False):
        k = 0
        for _ in range(n * 25):
            if k >= n: break
            a = rng.uniform(0, math.tau); r = math.sqrt(rng.uniform(r0 * r0, r1 * r1)); x, y = r * math.cos(a), r * math.sin(a); d = abs(r - rs(a))
            if d < (1.2 if not wet else 1.0) or (wet and d > 2.1): continue
            if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (gap + q[2]) ** 2 * .25 for q in placed): continue
            placed.append((x, y, gap)); o = inst(src[k % len(src)], f'{nm}{k}', (x, y, gz(x, y) + dz), (rng.uniform(-.03, .03), rng.uniform(-.03, .03), rng.uniform(0, math.tau)), rng.uniform(s0, s1)); o.hide_render = False; o.hide_viewport = False; sd_ = Vector(sun_vec(az, el)).to_2d().normalized(); al = x * sd_.x + y * sd_.y; o.visible_shadow = r0 < 9.5 and not (nm in ('tree', 'palm') and al > 0 and abs(x * sd_.y - y * sd_.x) < 3.4 * q)      # sun path to the hero stays open; k += 1
    near = 1.9 * (1 + .55 * (ws - 1)); q = ws ** .75
    scatter('tree', con, 13, 5.0 * q, 7.4 * q, .75, 1.0, 2.7); scatter('treey', young, 60, 10.4, 21, .7, 1.25, 1.9); scatter('tree1', far, 60, 10.5, 24, .6, 1.05, 2.2); scatter('tree2', far, 110, 20, 52, .8, 1.35, 2.8)
    scatter('palm', pal, 7, 4.2 * q, 7.0 * q, .65, .9, 2.4); scatter('palm1', pal, 34, 10.5, 28, .8, 1.2, 2.2)
    scatter('cyc', tfn, 18, 3.2 * q, 6.8 * q, .75 * q, 1.1 * q, 1.6); scatter('cyc1', tfn, 60, 10.4, 24, 1.0, 1.8, 1.4)
    scatter('shrub', shr, 15, 2.9 * q, 6.6 * q, .75 * q, 1.2 * q, 1.2); scatter('shrub1', shr, 34, 10.4, 19, 1.3, 2.4, 1.2); scatter('rock', bld, 16, 2.4 * q, 7 * q, .10 * q, .34 * q, .7, -.03); scatter('rock1', bld, 26, 6, 13, .15, .5, .5, -.05, True)
    scatter('fern', frn, 210, near, 7.0 * q, .42 * q, .95 * q, .33 * q); scatter('fern1', frn, 330, 10.3, 21, .9, 1.8, .6)

    m = M(); lit = M(); LC = [C3(c) for c in ('#b9853f', '#8d6429', '#d3a552', '#7c6a2f')]                                       # one mesh each: grass + reeds, leaf litter + twigs, pebbles
    for i in range(int(210)):
        a = rng.uniform(0, math.tau); r = .55 + 6.0 * q * rng.random() ** .8; x, y = r * math.cos(a), r * math.sin(a); z = gz(x, y); g = mix(C3('#5f8f35'), C3('#a4c257'), rng.random())
        if abs(r - rs(a)) < 1.4: continue
        for _ in range(9):
            b = rng.uniform(0, math.tau); m.leaf(Vector((x + rng.gauss(0, .018), y + rng.gauss(0, .018), z - .004)), Vector((math.cos(b) * .35, math.sin(b) * .35, 1)), Vector((math.cos(b), math.sin(b), 0)), rng.uniform(.04, .11) * q, .008 * q, g, droop=.15)
    for i in range(420):
        a = rng.uniform(0, math.tau); d = rng.choice((-1, 1)) * rng.uniform(1.25, 1.9); r = rs(a) + d
        if noise.noise(Vector((a * 3, 0, 5))) < .0: continue
        x, y = r * math.cos(a), r * math.sin(a)
        for _ in range(4):
            b = rng.uniform(0, math.tau); m.leaf(Vector((x + rng.gauss(0, .05), y + rng.gauss(0, .05), gz(x, y) - .02)), Vector((math.cos(b) * .16, math.sin(b) * .16, 1)), Vector((math.cos(b), math.sin(b), 0)), rng.uniform(.4, .95), .022, mix(C3('#5f9440'), C3('#b2c867'), rng.random()), droop=.05)
    m.obj('ground_grass', leaf)
    for i in range(620):
        a = rng.uniform(0, math.tau); r = 6.4 * rng.random() ** .6; x, y = r * math.cos(a), r * math.sin(a); b = rng.uniform(0, math.tau)
        lit.leaf(Vector((x, y, gz(x, y) + .003)), Vector((math.cos(b), math.sin(b), rng.uniform(0, .12))), Vector((rng.uniform(-.25, .25), rng.uniform(-.25, .25), 1)), rng.uniform(.018, .042) * ws ** .5, .012 * ws ** .5, LC[i % 4] * .9, fold=.07)
    for i in range(34):
        a = rng.uniform(0, math.tau); r = .6 + 5 * rng.random(); x, y = r * math.cos(a), r * math.sin(a); b = rng.uniform(0, math.tau); l = rng.uniform(.06, .2) * q; D = Vector((math.cos(b), math.sin(b), 0)); p = Vector((x, y, gz(x, y) + .006))
        lit.tube([p, p + D * l * .5 + Vector((0, 0, .008)), p + D * l], [.006, .005, .003], [C3('#6d4c30')] * 3, 6)
    lit.obj('ground_litter', leaf)
    st = M()
    for i in range(170):
        a = rng.uniform(0, math.tau); r = .5 + 6 * rng.random() ** .7; x, y = r * math.cos(a), r * math.sin(a); z = gz(x, y); e = rng.uniform(.006, .026) * q; c = mix(C3('#a8977c'), C3('#6f6250'), rng.random()); i0 = len(st.v); ph = rng.uniform(0, 6)
        for k, (zz, rr) in enumerate(((-.2, 1.0), (.25, 1.0), (.55, .72), (.68, .3))):
            for j in range(9):
                t = j / 9 * math.tau; w = rr * (1 + .16 * math.sin(2 * t + ph)); st.v.append((x + math.cos(t) * e * w * 1.2, y + math.sin(t) * e * w, z + e * zz)); st.c.append(c * (.85 + .1 * k))
        for k in range(3):
            for j in range(9): st.f.append((i0 + k * 9 + j, i0 + k * 9 + (j + 1) % 9, i0 + (k + 1) * 9 + (j + 1) % 9, i0 + (k + 1) * 9 + j))
        st.f.append(tuple(i0 + 27 + j for j in range(9)))
    st.obj('ground_pebbles', rockm)
    for k, (a, r, e) in enumerate(((R(-95), 1.7, .30), (R(20), 2.3, .42), (R(140), 1.9, .34), (R(-20), 3.2, .5))):               # puddles
        x, y = r * q * math.cos(a), r * q * math.sin(a); V_ = []
        for u in (.0, .55, 1.0):
            for j in range(40):
                t = j / 40 * math.tau; w = e * q * u * (1 + .16 * math.sin(2 * t + k) + .10 * math.sin(5 * t + 2 * k)); px, py = x + math.cos(t) * w * 1.35, y + math.sin(t) * w * .8; V_.append((px, py, gz(px, py) + .004 + .003 * (1 - u)))
        raw(f'ground_puddle{k}', V_, [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(2) for j in range(40)], [(1, 1, 1)] * 120, wm, None)
    sm = bpy.data.materials.new('shaft_nofog'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new          # soft light shafts through the trees
    at, em, tr, ad, ou = [N('ShaderNode' + k_) for k_ in ('Attribute', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial')]; at.attribute_name = 'Col'; em.inputs['Color'].default_value = lin(SUN['shaft']); em.inputs['Strength'].default_value = 1.15
    L(at.outputs['Fac'], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); L(em.outputs[0], ad.inputs[2]); L(ad.outputs[0], ou.inputs[0]); sm.surface_render_method = 'BLENDED'; sm.use_transparent_shadow = True
    sv = Vector(sun_vec(az, el))
    for i in range(16):
        a = i / 16 * math.tau + rng.uniform(-.15, .15); r = rng.uniform(7.2, 11.5); p = Vector((math.cos(a) * r, math.sin(a) * r, 0)); wd = Vector((-math.sin(a), math.cos(a), 0)) * rng.uniform(.35, .9); V_, C_ = [], []
        up_ = Vector((wd.normalized() * sv.dot(wd.normalized()) * .9)) + Vector((0, 0, sv.z))
        for v_ in range(9):
            for u in range(7):
                t, e = v_ / 8, u / 3 - 1; V_.append(tuple(p + up_ * (12 * t) + wd * e * (1 + .5 * t))); k_ = .52 * max(0, 1 - e * e) ** 1.5 * ss(.0, .22, t); C_.append((k_,) * 3)
        o = raw(f'ground_shaft{i}', V_, [(v_ * 7 + u, v_ * 7 + u + 1, v_ * 7 + u + 8, v_ * 7 + u + 7) for v_ in range(8) for u in range(6)], C_, sm, None); o.visible_shadow = False
    sc['fog'] = (4.6 * ws ** .6, 27.0, .90)
    look_nodes()
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.view_settings.exposure = SUN['expo']
    return ter


SKY = [(-.10, '#94a77a'), (.04, '#aabd86'), (.20, '#b0c592'), (.36, '#b0cbb0'), (.55, '#8fbccb'), (.85, '#6fa6cc')]        # his air: warm yellow-green mist low, small soft blue patch up high


def sky_ramp(nt, z_out):
    """Colour of the air in a view direction (z of the unit vector) - shared by the sky and the fog, so trees melt into it."""
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.10; mr.inputs['From Max'].default_value = 1.0
    nt.links.new(z_out, mr.inputs['Value']); rp = nt.nodes.new('ShaderNodeValToRGB'); rcore.set_ramp(rp.color_ramp, [((z + .1) / 1.1, c) for z, c in SKY]); nt.links.new(mr.outputs[0], rp.inputs['Fac'])
    return rp.outputs['Color']


def sky2():
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    tc, sp, bg, out = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeBackground'), N('ShaderNodeOutputWorld')
    L(tc.outputs['Generated'], sp.inputs[0]); col = sky_ramp(nt, sp.outputs['Z'])
    mp, nz, rp, mx, up, mu = N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeValToRGB'), N('ShaderNodeMix'), N('ShaderNodeMapRange'), N('ShaderNodeMath')      # soft wispy clouds
    mp.inputs['Scale'].default_value = (1.0, 1.0, 5.5); nz.inputs['Scale'].default_value = 2.1; nz.inputs['Detail'].default_value = 6; L(tc.outputs['Generated'], mp.inputs['Vector']); L(mp.outputs['Vector'], nz.inputs['Vector'])
    rp.color_ramp.elements[0].position = .44; rp.color_ramp.elements[1].position = .70; L(nz.outputs['Fac'], rp.inputs['Fac'])
    up.inputs['From Min'].default_value = .12; up.inputs['From Max'].default_value = .45; L(sp.outputs['Z'], up.inputs['Value']); mu.operation = 'MULTIPLY'; L(rp.outputs['Color'], mu.inputs[0]); L(up.outputs[0], mu.inputs[1])
    mx.data_type = 'RGBA'; mx.inputs[7].default_value = lin('#fbf6e4'); L(mu.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); L(mx.outputs[2], bg.inputs['Color']); L(bg.outputs[0], out.inputs[0])


def look_nodes():
    """Fog lives in the materials (clean edges on thin leaves); the compositor only does a light grade and glow."""
    sc = bpy.context.scene; sc.render.film_transparent = False; sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    rl, g, hs, out = N('CompositorNodeRLayers'), N('CompositorNodeGlare'), N('CompositorNodeHueSat'), N('CompositorNodeComposite')
    g.glare_type = 'FOG_GLOW'; g.quality = 'MEDIUM'; g.threshold = 1.0; g.size = 7; g.mix = -.88; hs.inputs['Saturation'].default_value = 1.02
    L(rl.outputs['Image'], g.inputs[0]); L(g.outputs[0], hs.inputs['Image']); L(hs.outputs[0], out.inputs[0])


def fogify():
    """Blend every material towards the colour of the air with distance. Call once, after the whole shot is built."""
    st, dep, amt = bpy.context.scene['fog']
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.endswith('_nofog') or m.node_tree.nodes.get('fogmix'): continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out is None or not out.inputs[0].links: continue
        src = out.inputs[0].links[0].from_socket; N, L = nt.nodes.new, nt.links.new
        cd, mr, em, ms, ge, sp, ng, lp, mu = [N('ShaderNode' + k) for k in ('CameraData', 'MapRange', 'Emission', 'MixShader', 'NewGeometry', 'SeparateXYZ', 'Math', 'LightPath', 'Math')]; ms.name = 'fogmix'
        mr.interpolation_type = 'SMOOTHERSTEP' if False else 'LINEAR'; mr.inputs['From Min'].default_value = st; mr.inputs['From Max'].default_value = st + dep
        ex = N('ShaderNodeMath'); ex.operation = 'POWER'; ex.inputs[1].default_value = .82                 # fast at first, then levels off, like haze
        L(cd.outputs['View Distance'], mr.inputs['Value']); L(mr.outputs[0], ex.inputs[0]); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = amt; L(ex.outputs[0], mu.inputs[0])
        L(ge.outputs['Incoming'], sp.inputs[0]); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1; L(sp.outputs['Z'], ng.inputs[0]); L(sky_ramp(nt, ng.outputs[0]), em.inputs['Color'])
        L(mu.outputs[0], ms.inputs[0]); L(src, ms.inputs[1]); L(em.outputs[0], ms.inputs[2]); L(ms.outputs[0], out.inputs[0])
