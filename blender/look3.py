"""Third-generation cast: fine rounded feathers, shiny neck, painted face, deeper-set eyes, brow + crest, real arm-wings,
lean raptor body (follows the tail as it grows), rebuilt Protoceratops. Same pivots and names as look2."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import *
import look2, pcast2
from look2 import C3, mix, ss, vmat, raw, paint, cap, eyeball, scale_mat, lid_ang, Rex2, MOUTH_C
from pcast import PigeonRaptor


def irimat():
    """Pigeon-neck shine: green face-on, purple at grazing angles, over the painted colour."""
    m = bpy.data.materials.get('iri')
    if m: return m
    m = vmat('iri', rough=.38, spec=.5, sheen=.1); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new
    at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45
    hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.1; L(at.outputs['Color'], hs.inputs['Color'])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .15; mr.inputs['From Max'].default_value = .8; mr.inputs['To Min'].default_value = .5; mr.inputs['To Max'].default_value = .70
    L(lw.outputs['Facing'], mr.inputs['Value']); L(mr.outputs[0], hs.inputs['Hue']); L(hs.outputs[0], b.inputs['Base Color']); b.inputs['Metallic'].default_value = .25
    return m


def eyeball3(name, par, r, sd, iris, lidmat, ring):
    """look2 eyeball with a slimmer lid shell and a coloured skin ring."""
    g, lid = eyeball(name, par, r, sd, iris, lidmat)
    d = Vector((math.cos(R(50)), math.sin(R(50)) * sd, .03)).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
    a = R(66); tube(name + '_ring', [tuple((d * math.cos(a) + (u * math.cos(q) + w * math.sin(q)) * math.sin(a)) * r * 1.02) for q in [k / 36 * math.tau for k in range(37)]], [r * .085] * 37, ring, par, 8)
    return g, lid


def coat(name, objs, parent, colfn, flow, L=0.034, W=0.02, gap=0.0125, lift=11, curl=0.12, keep=None, seed=1, tip=0.30, mat=None, edge=0.0):
    """Cover the meshes objs (all in parent's space, no own transform) with overlapping pointed feathers.
    flow: vector or function(point) -> vector the feathers lie along; colfn(point) -> linear rgb; tip: how much lighter the ends get."""
    rng = random.Random(seed); T = []
    for o in objs:
        me = o.data; me.calc_loop_triangles()
        vs = [v.co.copy() for v in me.vertices]; ns = [v.normal.copy() for v in me.vertices]
        for t in me.loop_triangles:
            T.append((t.area, *[vs[i] for i in t.vertices], *[ns[i] for i in t.vertices]))
    cum = np.cumsum([t[0] for t in T]); n = int(cum[-1] / (gap * gap) * 5)
    grid = {}; V_, F_, C_ = [], [], []
    for k in np.searchsorted(cum, np.sort(np.array([rng.random() for _ in range(n)])) * cum[-1])[np.random.RandomState(seed).permutation(n)]:
        _, a, b, c, na, nb, nc = T[min(k, len(T) - 1)]
        u, v = rng.random(), rng.random()
        if u + v > 1: u, v = 1 - u, 1 - v
        p = a + (b - a) * u + (c - a) * v
        if keep and not keep(p): continue
        g = (int(p.x // gap), int(p.y // gap), int(p.z // gap))
        if any((q - p).length_squared < gap * gap for i in (-1, 0, 1) for j in (-1, 0, 1) for m in (-1, 0, 1) for q in grid.get((g[0] + i, g[1] + j, g[2] + m), ())):
            continue
        grid.setdefault(g, []).append(p)
        nn = (na + (nb - na) * u + (nc - na) * v).normalized()
        d = Vector(flow(p) if callable(flow) else flow); d = d - nn * d.dot(nn)
        if d.length < 1e-3: continue
        d.normalize(); d = (d + nn.cross(d) * rng.uniform(-.2, .2)).normalized(); s = nn.cross(d)
        l, w, li = L * rng.uniform(.85, 1.15), W * rng.uniform(.9, 1.1), math.tan(R(lift * rng.uniform(.7, 1.35)))
        at = lambda t, y, h=0.0: tuple(p + d * (t * l) + s * (y * w) + nn * (0.0012 + li * t * l - (t * l) ** 2 / (2 * curl) * 1.0 + h * w))
        i0 = len(V_)
        P9 = ((-.1, .30), (.22, .47), (.50, .52), (.74, .43), (.90, .25))            # rounded feather, 5 rows + tip
        for t_, w_ in P9: V_ += [at(t_, -w_, -.06), at(t_, 0, .10), at(t_, w_, -.06)]
        V_.append(at(1.0, 0, 0))
        for r_ in range(4):
            q = i0 + 3 * r_; F_ += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4)]
        F_ += [(i0 + 12, i0 + 13, i0 + 15), (i0 + 13, i0 + 14, i0 + 15)]
        base = np.array(colfn(p)) * rng.uniform(.92, 1.08)
        lt = lambda t: base * (0.68 + 0.38 * t) + (1 - base) * tip * .8 * max(0, t - .35) ** 1.3
        for t_, _w in P9:
            c_ = lt(t_); e_ = c_ * (1 - edge * ss(.4, .9, t_)); C_ += [e_, c_ * .93, e_]
        C_.append(lt(1) * (1 - edge))
    return raw(name, V_, F_, C_, mat or vmat('featherv', rough=.78, spec=.18, sheen=.12), parent)


def blades(name, parent, specs, mat=None, flat=.16):
    """Big flight feathers: specs = [(root, dir, up, L, W, colfn(t))]. Cambered, rounded tip, pale shaft."""
    V_, F_, C_ = [], [], []; nt, ns = 10, 6
    for root, d, up, L, W, cf in specs:
        d = Vector(d).normalized(); up = Vector(up); up = (up - d * up.dot(d)).normalized(); s = up.cross(d); root = Vector(root); i0 = len(V_)
        for i in range(nt + 1):
            t = i / nt; w = W * (.32 + .68 * ss(0, .45, t)) * math.sqrt(max(0.0, 1 - max(0, (t - .72) / .28) ** 2)) + .0004
            for j in range(ns + 1):
                y = j / ns * 2 - 1
                V_.append(tuple(root + d * (L * t) + s * (y * w / 2) + up * (W * (flat * (1 - y * y)) - L * .10 * t * t)))
                c = np.array(cf(t)); C_.append(c * (1.0 - .16 * abs(y)) if j != ns // 2 else c * .75 + .16)
        for i in range(nt):
            for j in range(ns):
                a = i0 + i * (ns + 1) + j; F_.append((a, a + 1, a + ns + 2, a + ns + 1))
    return raw(name, V_, F_, C_, mat or vmat('featherv', rough=.78, spec=.18, sheen=.12), parent)




class Pigeon3(PigeonRaptor):
    def __init__(self, name='pr', loc=(0, 0, 0), heading=0):
        self.name = name
        GREY, PALE, DARK, HEAD = C3('#8a93a3'), C3('#c9cdd2'), C3('#454c5c'), C3('#4f5d74')
        GREEN, PURP, BLACK, TEAL, RUST = C3('#1f8a62'), C3('#7f5590'), C3('#23262f'), C3('#1d7f8c'), C3('#c9713a')
        CREAM, CHAR = C3('#dcd3c0'), C3('#3d3b47')
        SK = vmat('heroskin', rough=.55, spec=.3, sheen=.1, fine=.10, fscale=420)
        LEG = vmat('heroleg', rough=.5, spec=.35, fine=.35, fscale=170)
        CLAW = pbr(name + '_claw', '#241f1f', rough=.28, spec=.6)
        IV = pbr(name + '_tooth', '#f3ecd6', rough=.3, spec=.5)
        MOUTH = pbr(name + '_mouth', '#7c1f33', rough=.45); TONG = pbr(name + '_tongue', '#e88795', rough=.38, spec=.45)
        self.root = empty(name, loc, rot=(0, 0, R(heading)))
        self.size = empty(name + '_size', (0, 0, 0), self.root)
        self.body = b = empty(name + '_body', (0, 0, 0.17), self.size)

        # ---- one colour field over torso + neck, so nothing looks like a scarf
        def field(p):
            """p in body space"""
            c = mix(GREY, PALE, ss(.02, -.09, p.z) * .8)
            c = mix(c, DARK, ss(.10, .16, p.z) * ss(.09, .0, p.x) * .25)
            nk = ss(.055, .115, p.x + p.z * .55 - .02)
            c = mix(c, PURP, nk * ss(.0, .06, p.z) * .85)
            c = mix(c, GREEN, ss(.085, .135, p.z + .10 * (p.x - .1)) * ss(.04, .09, p.x))
            return mix(c, HEAD, ss(.178, .205, p.z) * ss(.05, .1, p.x))
        tor = limb(name + '_torso', [(-0.185, 0, 0.034), (-0.12, 0, 0.026), (-0.03, 0, 0.026), (0.055, 0, 0.034), (0.108, 0, 0.066), (0.135, 0, 0.10)],
                   [(0.028, 0.024), (0.076, 0.068), (0.108, 0.101), (0.112, 0.112), (0.088, 0.088), (0.060, 0.060)], SK, b, seg=40)
        paint(tor, field)
        coat(name + '_coat_body', [tor], b, field, lambda p: (-1, 0, -.75 if p.x > .02 else -.18), L=.030, W=.0135, gap=.0082, lift=7, curl=.13, seed=2, edge=.16)
        self.lean = [tor, bpy.data.objects[name + '_coat_body']]

        # ---- wings: shield on the outside of the flank, two dark bars, long primaries
        self.wings = []
        for sd in (1, -1):
            w = empty(f'{name}_wing{sd}', (0.03, 0.085 * sd, 0.07), b)
            core = sphere(w.name + '_m', (0, 0, 0), (0.092, 0.017, 0.047), SK, w, 24)
            for v in core.data.vertices:
                x, y, z = v.co; v.co = (x - .040, y + sd * (.045 - .9 * (x + .01) ** 2 - 2.6 * z * z), z - .016 - .10 * x)
            core.data.update()
            def wc(p):
                bar = max(ss(.009, .004, abs(p.x + .066 + .25 * (p.z + .02))), ss(.009, .004, abs(p.x + .102 + .25 * (p.z + .02)))) * ss(.02, .0, p.z)
                return mix(mix(GREY, DARK, .22 + .2 * ss(-.03, .03, p.z)), BLACK, bar)
            paint(core, wc)
            coat(w.name + '_cov', [core], w, wc, (-1, 0, -.12), L=.028, W=.0135, gap=.0080, lift=6, curl=.2, seed=5 + sd, edge=.22)
            sp = []
            for k in range(7):
                u = k / 6; a = R(-9 + 22 * u)
                sp.append(((-.078 + .008 * k, sd * (.037 - .0016 * k), -.032 + .009 * k), (-math.cos(a), -.10 * sd, math.sin(a) * .55 - .10), (0, sd, .05), .112 - .009 * k, .024,
                           lambda t, k=k: mix(mix(GREY, DARK, .75), BLACK, ss(.35, .9, t) * .8)))
            blades(w.name + '_prim', w, sp)
            self.wings.append(w)

        # ---- tail fan
        self.fan = empty(name + '_fan', (-0.12, 0, 0.04), b)
        sp = []
        for k in sorted(range(-4, 5), key=lambda q: -abs(q)):
            a = R(6.5 * k)
            sp.append(((-.045, .004 * k, -.004 + .0008 * (4 - abs(k))), (-math.cos(a), math.sin(a), -.16), (0, 0, 1), .128 - .002 * abs(k), .030,
                       lambda t: mix(mix(GREY, DARK, .35), BLACK, ss(.66, .74, t)) if t < .93 else mix(BLACK, PALE, ss(.93, 1, t) * .7)))
        blades(name + '_fan_m', self.fan, sp)

        # ---- long stiff raptor tail, three segments
        self.tail = empty(name + '_tail', (-0.12, 0, 0.04), b); self.tail_segs = []
        par = self.tail
        prof = [(0.0, 0.055, 0.058), (0.1, 0.044, 0.044), (0.2, 0.034, 0.031), (0.3, 0.026, 0.024), (0.4, 0.019, 0.018), (0.5, 0.012, 0.012), (0.57, 0.004, 0.004)]
        for i in range(3):
            if i:
                e = empty(f'{self.tail.name}_s{i}', (-0.2, 0, 0), par); self.tail_segs.append(e); par = e
            q = prof[2 * i:2 * i + 3]
            tc = lambda p, i=i: mix(mix(GREY, PALE, ss(.0, -.03, p.z) * .6), DARK, .75 * ss(.35, .65, math.sin((p.x - .2 * i) * 78) * .5 + .5) * ss(-.03, .01, p.z))
            m_ = limb(f'{self.tail.name}_m{i}', [(-(r_[0] - 0.2 * i) + (0.02 if k == 0 else 0), 0, 0.0) for k, r_ in enumerate(q)], [(r_[1], r_[2]) for r_ in q], SK, par, seg=24)
            paint(m_, tc); coat(f'{self.tail.name}_c{i}', [m_], par, tc, (-1, 0, 0), L=.030 - .005 * i, W=.0125 - .002 * i, gap=.0078 - .0012 * i, lift=6, curl=.4, seed=20 + i)
            sp = []
            for k in range(8):
                xx = .012 + .024 * k + .2 * i
                if .14 < xx < .585:
                    for sd in (1, -1):
                        r_ = np.interp(xx, [q_[0] for q_ in prof], [q_[1] for q_ in prof])
                        sp.append(((-(xx - .2 * i), r_ * .55 * sd, 0), (-1, (.62 - .5 * (xx - .14)) * sd, 0), (0, 0, 1), .075 + .02 * ss(.3, .55, xx), .017,
                                   lambda t: mix(mix(GREY, DARK, .5), BLACK, ss(.6, .75, t) * .8)))
            if sp: blades(f'{self.tail.name}_f{i}', par, sp)
        self.tail.scale = (0.001, 1, 1)

        # ---- neck + head
        self.neck = empty(name + '_neckr', (0.11, 0, 0.07), b)
        off = Vector((.11, 0, .07)); nf = lambda p: field(p + off)
        nk = limb(name + '_neckm', [(-.035, 0, -.03), (0, 0, 0), (0.035, 0, 0.06), (0.05, 0, 0.112)], [(.062, .062), (0.063, 0.062), (0.045, 0.045), (0.041, 0.040)], SK, self.neck, seg=40)
        paint(nk, nf)
        coat(name + '_coat_neck', [nk], self.neck, nf, lambda p: (-.35 if p.x < .03 else .1, 0, -1), L=.036, W=.0088, gap=.0066, lift=8, curl=.14, seed=9, keep=lambda p: p.z < .118, tip=.12, mat=irimat())
        self.lean_n = [nk, bpy.data.objects[name + '_coat_neck']]
        self.head = h = empty(name + '_head', (0.055, 0, 0.13), self.neck)
        def hc(p):
            c = mix(HEAD, GREY, ss(-.005, -.045, p.z) * .6)
            c = mix(c, HEAD * .55, ss(.018, .048, p.z) * .55)
            return mix(c, TEAL, ss(-.018, -.05, p.z + .35 * p.x) * .8)
        paint(sphere(name + '_skull', (0, 0, 0), (0.06, 0.052, 0.054), SK, h, 40), hc)
        sk_ = bpy.data.objects[name + '_skull']
        for v in sk_.data.vertices:                                                              # one smooth head: forehead rolls into the beak base
            x, y, z = v.co
            if x > 0: v.co = (x * 1.14, y * (1 - 2.2 * x), z * (1 - 3.4 * x) - .16 * x)
        paint(sk_, hc)
        coat(name + '_coat_head', [sk_], h, hc, (-1, 0, -.35), L=.016, W=.0062, gap=.0044, lift=5, curl=.2, seed=12, tip=.10,
             keep=lambda p: p.x < .030 and not (p.x > -.018 and abs(p.y) > .026 and p.z > -.006))
        if 0: fc = sphere(name + '_face', (0, 0, 0), (.036, .034, .031), SK, h, 32); fc.location = (.030, 0, -.008); paint(fc, lambda p: hc(p + Vector((.03, 0, -.008))))

        # ---- beak with a real mouth line, pale cere, nostrils
        self.beak = bk = empty(name + '_beakr', (0.05, 0, -0.008), h)
        bc = lambda p: mix(C3('#8a7078'), C3('#2f2b33'), ss(0, .05, p.x))
        paint(limb(bk.name + '_m', [(-.006, 0, .003), (.022, 0, .002), (.043, 0, -.004), (.058, 0, -.0135)], [(.0175, .0125), (.0135, .0095), (.0085, .0066), (.0018, .0018)], SK, bk, seg=22), bc)
        paint(limb(bk.name + '_lo', [(-.006, 0, -.011), (.022, 0, -.0115), (.045, 0, -.0125)], [(.0145, .0065), (.0105, .005), (.002, .0016)], SK, bk, seg=18), lambda p: bc(p) * .8)
        CE = pbr(name + '_cere2', '#efe9df', rough=.65)
        for sd in (1, -1):
            sphere(f'{bk.name}_cere{sd}', (.008, .0058 * sd, .0125), (.0125, .0082, .0068), CE, bk, 18, rot=(0, R(14), 0))

        # ---- toothy snout: deep upper jaw, lower jaw, dark mouth, tongue, uneven ivory teeth
        self.snout = sn = empty(name + '_snout', (0.03, 0, -0.012), h)
        up_ = [(-.012, .010, .045, .036), (.030, .011, .036, .029), (.066, .006, .028, .0225), (.096, .001, .0225, .0185), (.116, -.004, .012, .011)]
        def snc(p):
            if p.z < -.012 and abs(p.y) < .016: return MOUTH_C
            c = mix(HEAD, HEAD * .55, ss(.010, .030, p.z + .10 * p.x))
            c = mix(c, HEAD * .45, ss(.25, .75, math.sin(p.x * 210 + abs(p.y) * 60) * .5 + .5) * ss(.004, .016, p.z) * .8)
            c = mix(c, CREAM, ss(.002, -.012, p.z) * .85)
            return mix(c, C3('#9c5a48'), ss(.040, .115, p.x) * ss(-.010, .006, p.z) * .55)
        paint(limb(sn.name + '_up', [(x, 0, z) for x, z, _, _ in up_], [(a, c_) for _, _, a, c_ in up_], SK, sn, seg=30),
              snc)
        self.jaw = jw = empty(name + '_jaw', (0.0, 0, -0.012), sn)
        paint(limb(jw.name + '_m', [(-.012, 0, -.006), (.05, 0, -.008), (.10, 0, -.007), (.112, 0, -.006)], [(.034, .017), (.022, .0125), (.0135, .009), (.006, .005)], SK, jw, seg=26),
              lambda p: mix(mix(HEAD, GREY, .6), CREAM, ss(-.004, -.015, p.z) * .95) if p.z < .003 else MOUTH_C)
        sphere(jw.name + '_in', (.045, 0, .001), (.058, .0225, .0042), MOUTH, jw, 20)
        sphere(sn.name + '_gum', (.05, 0, -.0125), (.058, .024, .004), MOUTH, sn, 20)
        tg = limb(jw.name + '_tongue', [(.0, 0, .004), (.045, 0, .0075), (.082, 0, .006)], [(.013, .004), (.0125, .0042), (.007, .003)], TONG, jw, seg=16)
        rng = random.Random(4)
        for sd in (1, -1):
            sphere(f'{sn.name}_nos{sd}', (.103, .0125 * sd, .0075), (.0045, .003, .0032), CLAW, sn, 12)
            for k in range(8):
                x = .018 + .0122 * k; y = float(np.interp(x, [u[0] for u in up_], [u[2] for u in up_])) * .80
                l = (.015, .021, .0165, .024, .018, .0205, .0155, .013)[k] * rng.uniform(.92, 1.08)
                cone(f'{sn.name}_t{sd}{k}', .0054, 0.0004, l, (x, y * 1.07 * sd, -.0065), IV, sn, 10, rot=(R(180 - 9 * sd), R(rng.uniform(-6, 6)), 0))
                if k < 7:
                    cone(f'{jw.name}_t{sd}{k}', .0034, 0.0003, l * .62, (x + .006, y * .80 * sd, -.002), IV, jw, 8, rot=(R(-8 * sd), 0, 0))
        # raptor only: feathered cheeks, brow ridges and a swept-back crest (they grow with the snout)
        for sd in (1, -1):
            br = limb(f'{sn.name}_brow{sd}', [(-.040, .040 * sd, .049), (-.016, .043 * sd, .0535), (.006, .035 * sd, .0445), (.030, .021 * sd, .031)], [(.004, .003), (.0085, .0050), (.0085, .0055), (.004, .004)], SK, sn, seg=14)
            paint(br, lambda p: mix(HEAD * .75, HEAD * .45, ss(-.02, .02, p.x)))
        sp = []
        for k in range(9):
            u = k / 8; y = (.5 - ((k * 5) % 9) / 8) * .040; ln = .058 + .030 * (1 - abs(y) / .02 * .5)
            sp.append(((-.046 - .018 * abs(u - .5), y, .050 + .008 * (1 - abs(y) / .02)), (-1, y * 9, .62 - .25 * (k % 3)), (.4, 0, 1), ln, .0125, lambda t: mix(mix(HEAD, TEAL, ss(.1, .5, t)), RUST, ss(.72, .86, t))))
        blades(sn.name + '_crest', sn, sp, flat=.05)
        self.snout.scale = (0.001,) * 3

        # ---- eyes
        self.eyes, self.gaze, self.lids = [], [], []
        LID = pbr(name + '_lidm', '#46536a', rough=.55, spec=.3)
        for sd in (1, -1):
            e = empty(f'{name}_eye{sd}', (0.013, 0.0345 * sd, 0.0205), h); e.scale = (1.35,) * 3
            g, lid = eyeball3(e.name, e, .0208, sd, '#e8791c', LID, pbr(name + '_eyering', '#c65a52', rough=.6, spec=.3))
            self.gaze.append(g); self.lids.append(lid); self.eyes.append(e)

        # ---- raptor arms: smooth forearm, feathered shoulder, five separate quill feathers, clawed hand
        self.arms = []
        for sd in (1, -1):
            a = empty(f'{name}_arm{sd}', (0.09, 0.07 * sd, 0.03), b)
            m_ = limb(a.name + '_m', [(-.02, -.012 * sd, .012), (0, 0, 0), (0.05, 0.01 * sd, -0.04), (0.105, 0.015 * sd, -0.05)], [.030, .027, .0185, .0125], SK, a, seg=26)
            ac = lambda p: mix(GREY, mix(HEAD, DARK, .4), ss(.0, .08, p.x)); paint(m_, ac)
            coat(a.name + '_c', [m_], a, ac, (1, 0, -.7), L=.022, W=.0095, gap=.0060, lift=7, curl=.1, seed=30 + sd, keep=lambda p: p.x < .100 and (p.x < .012 or p.z > -.030 - .22 * p.x), edge=.15)
            for k in range(5):
                q = blades(f'{a.name}_q{k}', a, [((.008, 0, .024), (-.55, .10 * sd, -1), (0, sd, .1), .098 - .005 * k, .031, lambda t: mix(mix(mix(GREY, DARK, .55), PALE, ss(.34, .40, t) * ss(.58, .52, t) * .9), mix(TEAL, BLACK, .45), ss(.62, .72, t)))], flat=.05)
                q.location = (0.02 + 0.02 * k, 0.012 * sd, -0.042 - 0.004 * k)
            sphere(a.name + '_palm', (.108, .015 * sd, -.051), (.016, .013, .011), SK, a, 18); paint(bpy.data.objects[a.name + '_palm'], lambda p: mix(HEAD, PALE, .25))
            for k, dy in enumerate((-.0115, 0.0, .0115)):
                y = .015 * sd + dy; f_ = limb(f'{a.name}_fg{k}', [(.110, .015 * sd + dy * .6, -.051), (.126, y, -.055), (.137, y, -.063)], [.0066, .0058, .0050], SK, a, seg=12); paint(f_, lambda p: mix(HEAD, PALE, .25))
                path = curve_pts((.135, y, -.061), (.150, y, -.088), bend=(.012, 0, .006), n=8)
                tube(f'{a.name}_c{k}', [tuple(p) for p in path], [.0048 * (1 - i / 7.6) + .0004 for i in range(8)], CLAW, a, seg=10)
            a.scale = (0.001,) * 3; self.arms.append(a)

        # ---- legs: shaggy thigh, ringed shin, chunky knuckled toes with claws
        self.legs, self.sickles = {}, []
        self.stance = empty(name + '_stance', (0, 0, 0.17), self.size)
        PK, PK2 = C3('#d8606c'), C3('#a93f50')
        for sd in (1, -1):
            piv = empty(f'{name}_leg{sd}', (0.0, 0.04 * sd, -0.06), self.stance)
            thc = lambda p: mix(mix(GREY, PALE, .35), GREY, ss(-.05, .02, p.z)) * np.array([1.05, 1.0, .93])
            th = limb(piv.name + '_th', [(-.004, 0, .03), (0.004, 0, -.005), (0.010, 0, -0.040)], [(0.052, 0.046), (0.049, 0.043), (0.024, 0.024)], SK, piv, seg=24); paint(th, thc)
            coat(piv.name + '_thc', [th], piv, thc, (-.25, 0, -1), L=.028, W=.0115, gap=.0074, lift=10, curl=.1, seed=40 + sd, edge=.12)
            n = 15; pts = [Vector((.010, 0, -.034)).lerp(Vector((-.004, 0, -.072)), i / 7) if i < 8 else Vector((-.004, 0, -.072)).lerp(Vector((0, 0, -.106)), (i - 7) / 7) for i in range(n)]
            sh = tube(piv.name + '_sh', pts, [(.0125 + (.0022 if abs(i - 7) < 2 else 0)) * (1.06 if i % 2 else .94) for i in range(n)], LEG, piv, seg=16)
            paint(sh, lambda p: mix(PK, PK2, .55 * (math.sin(p.z * 1150) * .5 + .5)))
            ft = empty(piv.name + '_ft', (0.0, 0, -0.108), piv)
            sphere(ft.name + '_pad', (.002, 0, .001), (.016, .0145, .0095), LEG, ft, 18); paint(bpy.data.objects[ft.name + '_pad'], lambda p: PK)
            for k, (a_, l) in enumerate(((-0.52, .040), (0.0, .047), (0.52, .040), (math.pi, .026))):
                D_ = Vector((math.cos(a_), math.sin(a_), 0)); P_ = [D_ * (l * u) + Vector((0, 0, z)) for u, z in ((0, .003), (.3, .0035), (.52, .001), (.78, .0015), (1.0, -.0015))]
                t_ = limb(f'{ft.name}_toe{k}', [tuple(q) for q in P_], [.0092, .0076, .0082, .0066, .0056], LEG, ft, seg=14)
                paint(t_, lambda p, D_=D_: mix(PK, PK2, .5 * (math.sin(p.dot(D_) * 900) * .5 + .5) * ss(-.004, .004, p.z)))
                e_ = P_[-1]; path = [e_ + D_ * (.016 * u) + Vector((0, 0, .003 * math.sin(math.pi * u) - .0035 * u)) for u in (-.15, .15, .4, .7, 1)]
                tube(f'{ft.name}_cl{k}', path, [.0046, .0044, .0036, .002, .0004], CLAW, ft, seg=10)
            sk = empty(ft.name + '_sickle', (0.008, 0.010 * sd, 0.005), ft)
            sphere(sk.name + '_k', (.001, 0, .002), (.0095, .0075, .0085), LEG, sk, 14); paint(bpy.data.objects[sk.name + '_k'], lambda p: PK)
            path = curve_pts((.002, 0, .004), (.030, 0, .034), bend=(.017, 0, -.010), n=12)
            tube(sk.name + '_m', [tuple(p) for p in path], [.0078 * (1 - (i / 11.3) ** 1.25) + .0005 for i in range(12)], CLAW, sk, seg=14, side=(0, 1, 0))
            sk.scale = (0.001,) * 3; self.sickles.append(sk); self.legs[sd] = (piv, ft)

        def lean(p):
            t = ss(.03, -.12, p.x); lo = ss(.04, -.06, p.z)
            return Vector((p.x * 1.0, p.y * (1 - .14 - .10 * t), p.z + lo * (.018 + .030 * t)))
        def slim(p):
            k = ss(-.01, .05, p.z) * .13; cx = .035 + .015 * ss(.06, .112, p.z)
            return Vector((cx + (p.x - cx) * (1 - k), p.y * (1 - k), p.z))
        for obs, fn in ((self.lean, lean), (self.lean_n, slim)):
            for o in obs:
                o.shape_key_add(name='Basis'); kb = o.shape_key_add(name='raptor')
                for v, q in zip(o.data.vertices, kb.data): q.co = fn(v.co)
                d = kb.driver_add('value').driver; d.type = 'SUM'; vr = d.variables.new(); vr.type = 'TRANSFORMS'
                vr.targets[0].id = self.tail; vr.targets[0].transform_type = 'SCALE_X'; vr.targets[0].transform_space = 'LOCAL_SPACE'

    def lid(self, f, v, ip='BEZIER'):
        for o in self.lids:
            key(o, 'rotation_euler', f, (0, R(float(lid_ang(v))), 0), ip)


MOUTH_C = C3('#7c1f33')




class Proto3(pcast2.PlushProto):
    """Same rig. Broad scalloped frill with eye-spots, cheek horns, hooked beak, brow bumps, pale belly, toes."""
    def __init__(self, name='proto', *a, **k):
        super().__init__(name, *a, **k); D = bpy.data.objects; h, b = self.head, self.body
        for o in list(h.children) + list(b.children):
            if o.type == 'MESH' and any(q in o.name for q in ('_frill', '_muzzle', '_beak', '_skull', '_torso', '_sp', '_tail')): D.remove(o, do_unlink=True)
        HM = vmat('protohide', rough=.62, spec=.3, fine=.35, fscale=90); SKN = scale_mat(name + '_hide3', '#c98a4c', cells=62)
        for piv in self.legs.values():
            for o in piv.children:
                if o.name.endswith('_m'): o.data.materials[0] = SKN
        T1, T2, CR, RD, DK = C3('#c98a4c'), C3('#8a5430'), C3('#ecd9ae'), C3('#d2502f'), C3('#3a2a24')
        limb(name + '_torso', [(-.27, 0, .0), (-.12, 0, .035), (.06, 0, .035), (.18, 0, .01), (.25, 0, .02)], [(.11, .11), (.168, .16), (.172, .158), (.125, .12), (.08, .08)], SKN, b, seg=32)
        limb(name + '_tail', [(-.24, 0, 0), (-.38, 0, -.025), (-.52, 0, -.075), (-.62, 0, -.10)], [(.095, .09), (.066, .07), (.036, .04), (.008, .008)], SKN, b, seg=20)
        QM = pbr(name + '_quill', '#5e3a22', rough=.5)
        for q in range(9):
            x = -.50 + .034 * q; cone(f'{name}_quill{q}', .006, .0008, .085, (x, 0, .035 + .012 * q * .5 + (.0 if q < 6 else .05)), QM, b, 6, rot=(0, R(-38), 0))
        def face(p):
            c = mix(T1, T2, ss(.03, .09, p.z)); c = mix(c, CR, ss(-.015, -.06, p.z)); return mix(c, RD, ss(.05, .03, abs(p.x - .06)) * ss(.05, .09, abs(p.y)) * ss(-.02, .01, p.z) * .7)
        paint(limb(name + '_skull', [(-.06, 0, .025), (.04, 0, .018), (.13, 0, -.012), (.20, 0, -.035), (.235, 0, -.045)], [(.085, .085), (.108, .098), (.074, .078), (.042, .058), (.026, .042)], HM, h, seg=36), face)
        BK = vmat('protobeak', rough=.35, spec=.5); bkc = lambda p: mix(C3('#75604c'), DK, ss(.22, .28, p.x))
        paint(limb(name + '_beak', [(.205, 0, -.022), (.245, 0, -.030), (.270, 0, -.058), (.268, 0, -.088)], [(.034, .034), (.028, .028), (.016, .019), (.002, .003)], BK, h, seg=18), bkc)
        paint(limb(name + '_beaklo', [(.17, 0, -.078), (.22, 0, -.088), (.250, 0, -.082)], [(.034, .016), (.024, .013), (.006, .005)], BK, h, seg=16), bkc)
        NO = pbr(name + '_no', '#17130f', rough=.4)
        for sd in (1, -1):
            sphere(f'{name}_nos{sd}', (.205, .034 * sd, -.012), (.010, .005, .007), NO, h, 12)
            paint(limb(f'{name}_jugal{sd}', [(.040, .060 * sd, -.030), (.028, .105 * sd, -.058), (.004, .150 * sd, -.080)], [(.040, .036), (.026, .022), (.003, .003)], HM, h, seg=14), lambda p: mix(T1, CR, ss(.10, .16, abs(p.y))))
            for q in range(3): paint(sphere(f'{name}_br{sd}{q}', (.075 + .022 * q, (.066 - .006 * q) * sd, .070 - .012 * q), (.014, .010, .007), HM, h, 14), lambda p: T2)
        # frill: curved shield, scalloped rim, ribs, painted eye-spots
        V_, F_, C_ = [], [], []; nu, nv = 150, 34
        for side in (0, 1):
            for j in range(nv + 1):
                t = j / nv
                for i in range(nu + 1):
                    a = R(-28 + 236 * i / nu); sc = 1 + .045 * abs(math.sin(a * 6.5)) * ss(.8, 1, t); r_ = (.05 + .195 * t) * sc
                    y, z = math.cos(a) * r_ * 1.10, math.sin(a) * r_ * 1.02; x = -.02 - .13 * t * (.35 + .65 * max(0, math.sin(a))) + .05 * (y / .22) ** 2 * -1.0 + .008 * math.sin(a * 13) * t
                    V_.append((x - .014 * side * (1 - .7 * t), y, z + .045))
                    e = math.exp(-(((abs(y) - .115) / .040) ** 2 + ((z - .10) / .048) ** 2)); e2 = math.exp(-(((abs(y) - .115) / .017) ** 2 + ((z - .10) / .022) ** 2))
                    c = mix(mix(T1, RD, ss(.25, .75, t)), CR, ss(.86, .97, t)); c = mix(c, C3('#f1c55a'), min(1, 1.5 * e)); c = mix(c, C3('#26505c'), min(1, 1.7 * e2)); C_.append(c * (.92 + .10 * math.sin(a * 13)) if not side else T2)
        W_ = nu + 1; S_ = W_ * (nv + 1)
        for j in range(nv):
            for i in range(nu):
                q = j * W_ + i; F_ += [(q, q + 1, q + W_ + 1, q + W_), (S_ + q, S_ + q + W_, S_ + q + W_ + 1, S_ + q + 1)]
        for i in range(nu): q = nv * W_ + i; F_.append((q, q + 1, S_ + q + 1, S_ + q))
        raw(name + '_frill', V_, F_, C_, vmat('protofrill', rough=.6, spec=.3, fine=.3, fscale=110), h)
        for piv in self.legs.values():
            for q, dy in enumerate((-.03, 0, .03)): sphere(f'{piv.name}_toe{q}', (.088, dy, -.224), (.018, .013, .012), NO, piv, 10)


class Rex3(Rex2):
    """Rex2 with fine scales, dark tiger stripes over the back, a pale throat and rusty brow ridges."""
    def __init__(self, name='lurker', *a, **k):
        super().__init__(name, *a, **k); M1 = scale_mat(name + '_hide3', '#6b8a3a', cells=30); M2 = scale_mat(name + '_dark3', '#37502a', cells=30); BR = scale_mat(name + '_brow3', '#a8552f', cells=60)
        nt = M1.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket
        tc, wv, rp, sp, up, mu, mx = N('ShaderNodeTexCoord'), N('ShaderNodeTexWave'), N('ShaderNodeValToRGB'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMath'), N('ShaderNodeMix')
        wv.inputs['Scale'].default_value = 2.6; wv.inputs['Distortion'].default_value = 5.0; wv.inputs['Detail Scale'].default_value = 1.4; L(tc.outputs['Object'], wv.inputs['Vector'])
        rp.color_ramp.elements[0].position = .58; rp.color_ramp.elements[1].position = .74; L(wv.outputs['Fac'], rp.inputs['Fac'])
        ge = N('ShaderNodeNewGeometry'); L(ge.outputs['Normal'], sp.inputs[0]); up.inputs['From Min'].default_value = -.1; up.inputs['From Max'].default_value = .45; L(sp.outputs['Z'], up.inputs['Value'])
        mu.operation = 'MULTIPLY'; L(rp.outputs['Color'], mu.inputs[0]); L(up.outputs[0], mu.inputs[1])
        mx.data_type = 'RGBA'; mx.inputs[7].default_value = lin('#2c4023'); L(mu.outputs[0], mx.inputs[0]); L(src, mx.inputs[6]); L(mx.outputs[2], b.inputs['Base Color'])
        for o in [self.root] + list(self.root.children_recursive):
            if o.type != 'MESH': continue
            for i, m in enumerate(o.data.materials):
                if m and m.name == name + '_coat': o.data.materials[i] = M1
                elif m and m.name == name + '_coat2': o.data.materials[i] = BR if '_ridge' in o.name else M2
