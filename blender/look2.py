"""Second-generation cast. Real overlapping leaf-shaped feathers (geometry, one merged mesh per body part), smooth painted
head, round eyes with spherical iris caps, built mouth, chunky scaled feet. Same pivots, names and API as pcast.PigeonRaptor."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import empty, sphere, cone, limb, tube, curve_pts, pbr, emission, key, R, lin, mesh_obj
import pcast, pcast2
from pcast import PigeonRaptor

C3 = lambda h: np.array(lin(h)[:3])
mix = lambda a, b, t: a + (b - a) * t
def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
def vmat(name, rough=0.7, spec=0.25, sheen=0.0, fine=0.0, fscale=300.0, trans=0.0):
    """Principled, colour from the mesh attribute 'Col'; optional fine bump."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Subsurface Weight'].default_value = trans
    b.inputs['Subsurface Radius'].default_value = (0.02, 0.02, 0.02)
    if fine:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); bp = nt.nodes.new('ShaderNodeBump')
        nz.inputs['Scale'].default_value = fscale; bp.inputs['Strength'].default_value = fine; bp.inputs['Distance'].default_value = 0.002
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def scale_mat(name, col, *_, cells=26.0, **__):
    """Reptile hide: polygon scales with darker cracks, soft light belly (from the surface normal), slight mottling."""
    m = pbr(name, col, rough=0.62, spec=0.35)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new
    if any(n.type == 'TEX_VORONOI' for n in nt.nodes):
        return m
    tc, vo, vc, nz = N('ShaderNodeTexCoord'), N('ShaderNodeTexVoronoi'), N('ShaderNodeTexVoronoi'), N('ShaderNodeTexNoise')
    vo.feature = 'DISTANCE_TO_EDGE'
    for v in (vo, vc):
        v.inputs['Scale'].default_value = cells; L(tc.outputs['Object'], v.inputs['Vector'])
    nz.inputs['Scale'].default_value = 5.0; L(tc.outputs['Object'], nz.inputs['Vector'])
    c = C3(col)
    r1 = N('ShaderNodeValToRGB'); r1.color_ramp.elements[0].position = 0.0; r1.color_ramp.elements[1].position = 0.075
    r1.color_ramp.elements[0].color = (.62, .62, .62, 1); r1.color_ramp.elements[1].color = (1, 1, 1, 1); L(vo.outputs['Distance'], r1.inputs['Fac'])
    r2 = N('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = 0.35; r2.color_ramp.elements[1].position = 0.65
    r2.color_ramp.elements[0].color = (*(c * 0.72), 1); r2.color_ramp.elements[1].color = (*np.minimum(c * 1.2, 1), 1); L(nz.outputs['Fac'], r2.inputs['Fac'])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    L(r2.outputs['Color'], mx.inputs[6]); L(r1.outputs['Color'], mx.inputs[7]); ge, sp, bl = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'); L(ge.outputs['Normal'], sp.inputs[0])       # light belly
    bl.inputs['From Min'].default_value = -.05; bl.inputs['From Max'].default_value = -.75; L(sp.outputs['Z'], bl.inputs['Value'])
    mb = N('ShaderNodeMix'); mb.data_type = 'RGBA'; ml = N('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs[0].default_value = 1.0; ml.inputs[6].default_value = lin('#d9cba0'); L(r1.outputs['Color'], ml.inputs[7])
    L(bl.outputs[0], mb.inputs[0]); L(mx.outputs[2], mb.inputs[6]); L(ml.outputs[2], mb.inputs[7]); L(mb.outputs[2], b.inputs['Base Color'])
    cr = N('ShaderNodeMath'); cr.operation = 'MINIMUM'; cr.inputs[1].default_value = 0.12; L(vo.outputs['Distance'], cr.inputs[0])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.05
    L(cr.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def paint(o, fn):
    """Per-vertex colour (object space) into 'Col'."""
    me = o.data
    at = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.array([(*np.clip(fn(v.co), 0, 1), 1.0) for v in me.vertices], 'f').ravel())
    return o


def raw(name, V_, F_, C_, mat, parent, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_)
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    c = np.ones((len(V_), 4), 'f'); c[:, :3] = np.clip(np.array(C_), 0, 1); at.data.foreach_set('color', c.ravel())
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    return o


# ------------------------------------------------------------------ feathers
def coat(name, objs, parent, colfn, flow, L=0.034, W=0.02, gap=0.0125, lift=11, curl=0.12, keep=None, seed=1, tip=0.30, mat=None):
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
        V_ += [at(-.1, -.3, -.05), at(-.1, 0, .06), at(-.1, .3, -.05), at(.4, -.52, -.05), at(.4, 0, .12), at(.4, .52, -.05), at(.74, -.36, -.04), at(.74, 0, .1), at(.74, .36, -.04), at(1.0, 0, 0)]
        F_ += [[i0 + j for j in q] for q in ((0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7), (6, 7, 9), (7, 8, 9))]
        base = np.array(colfn(p)) * rng.uniform(.93, 1.07)
        lt = lambda t: base * (0.70 + 0.36 * t) + (1 - base) * tip * max(0, t - .35) ** 1.3
        C_ += [lt(0)] * 3 + [lt(.42)] * 3 + [lt(.75)] * 3 + [lt(1)]
    return raw(name, V_, F_, C_, mat or vmat('featherv', rough=.78, spec=.18, sheen=.12), parent)


def blades(name, parent, specs, mat=None):
    """Big flight feathers: specs = [(root, dir, up, L, W, colfn(t))]. Cambered, rounded tip, pale shaft."""
    V_, F_, C_ = [], [], []; nt, ns = 10, 6
    for root, d, up, L, W, cf in specs:
        d = Vector(d).normalized(); up = Vector(up); up = (up - d * up.dot(d)).normalized(); s = up.cross(d); root = Vector(root); i0 = len(V_)
        for i in range(nt + 1):
            t = i / nt; w = W * (.32 + .68 * ss(0, .45, t)) * math.sqrt(max(0.0, 1 - max(0, (t - .72) / .28) ** 2)) + .0004
            for j in range(ns + 1):
                y = j / ns * 2 - 1
                V_.append(tuple(root + d * (L * t) + s * (y * w / 2) + up * (W * (.16 * (1 - y * y)) - L * .10 * t * t)))
                c = np.array(cf(t)); C_.append(c * (1.0 - .16 * abs(y)) if j != ns // 2 else c * .75 + .16)
        for i in range(nt):
            for j in range(ns):
                a = i0 + i * (ns + 1) + j; F_.append((a, a + 1, a + ns + 2, a + ns + 1))
    return raw(name, V_, F_, C_, mat or vmat('featherv', rough=.78, spec=.18, sheen=.12), parent)


# ------------------------------------------------------------------ eye
def cap(name, r, dirv, ang, mat, parent, seg=28, rings=7):
    """Piece of a sphere: all points within ang degrees of dirv."""
    d = Vector(dirv).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
    V_ = [tuple(d * r)]; F_ = []
    for i in range(1, rings + 1):
        a = R(ang) * i / rings
        V_ += [tuple((d * math.cos(a) + (u * math.cos(b) + w * math.sin(b)) * math.sin(a)) * r) for b in [k / seg * math.tau for k in range(seg)]]
    F_ += [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    for i in range(rings - 1):
        F_ += [(1 + i * seg + k, 1 + (i + 1) * seg + k, 1 + (i + 1) * seg + (k + 1) % seg, 1 + i * seg + (k + 1) % seg) for k in range(seg)]
    o = raw(name, V_, F_, [(1, 1, 1)] * len(V_), mat, parent); return o


def eyeball(name, par, r, sd, iris, lidmat, turn=50, up=2):
    """White ball, iris + pupil + glint caps on their own pivot name_g (rotate it to look around), socket shell and lid name_lid."""
    W = pbr('eye_white2', '#f7f5ee', rough=.16, spec=.6); IR = pbr(name.split('_eye')[0] + '_iris2', iris, rough=.25, spec=.5)
    PU = pbr('eye_pupil2', '#0b0807', rough=.08, spec=.8)
    sphere(name + '_w', (0, 0, 0), (r,) * 3, W, par, 36)
    g = empty(name + '_g', (0, 0, 0), par)
    d = Vector((math.cos(R(turn)), math.sin(R(turn)) * sd, math.tan(R(up))))
    rim = pbr(name.split('_eye')[0] + '_irisrim', '#3a2110', rough=.3)
    cap(name + '_ir', r * 1.008, d, 37, rim, g); cap(name + '_i', r * 1.014, d, 34, IR, g); cap(name + '_p', r * 1.022, d, 18.5, PU, g)
    cap(name + '_h', r * 1.034, d + Vector((.10, -.16 * sd, .33)), 6.0, emission('eye_hl2', '#ffffff', 2.2), g, 14, 3)
    cap(name + '_soc', r * 1.075, (-.55, -.8 * sd, -.34), 82, lidmat, par)
    hinge = empty(name + '_hinge', (0, 0, 0), par, rot=(0, 0, R(turn * sd)))                       # half shell that slides over the ball: lid_ang() -> rotation y
    lid = cap(name + '_lid', r * 1.055, (0, 0, 1), 91, lidmat, hinge, 40, 14)
    tube(name + '_lidrim', [(math.cos(a) * r * 1.048, math.sin(a) * r * 1.048, 0) for a in [k / 40 * math.tau for k in range(41)]], [r * .05] * 41, lidmat, lid, 8)
    lid.rotation_euler = (0, R(-10), 0)
    return g, lid


def lid_ang(v):
    """0 wide .. 0.5 rest .. 1 shut -> degrees the lid is rolled forward"""
    return np.interp(v, (0, .5, 1), (-58, -20, 80))


# ------------------------------------------------------------------ hero
class Pigeon2(PigeonRaptor):
    def __init__(self, name='pr', loc=(0, 0, 0), heading=0):
        self.name = name
        GREY, PALE, DARK, HEAD = C3('#8c909b'), C3('#b9bbc0'), C3('#4d525e'), C3('#5d6472')
        GREEN, PURP, BLACK = C3('#2f7f63'), C3('#7d5a8c'), C3('#2b2e36')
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
        tor = limb(name + '_torso', [(-0.185, 0, 0.03), (-0.12, 0, 0.022), (-0.02, 0, 0.03), (0.08, 0, 0.05), (0.13, 0, 0.09)],
                   [(0.03, 0.026), (0.088, 0.082), (0.122, 0.115), (0.112, 0.106), (0.07, 0.07)], SK, b, seg=36)
        paint(tor, field)
        coat(name + '_coat_body', [tor], b, field, lambda p: (-1, 0, -.55 if p.x > .02 else -.18), L=.036, W=.021, gap=.0125, lift=9, curl=.13, seed=2)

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
            coat(w.name + '_cov', [core], w, wc, (-1, 0, -.12), L=.032, W=.019, gap=.0112, lift=7, curl=.2, seed=5 + sd)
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
            paint(m_, tc); coat(f'{self.tail.name}_c{i}', [m_], par, tc, (-1, 0, 0), L=.036 - .006 * i, W=.019 - .003 * i, gap=.0112 - .002 * i, lift=8, curl=.4, seed=20 + i)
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
        nk = limb(name + '_neckm', [(-.035, 0, -.03), (0, 0, 0), (0.035, 0, 0.06), (0.05, 0, 0.112)], [(.066, .064), (0.069, 0.067), (0.050, 0.049), (0.043, 0.042)], SK, self.neck, seg=40)
        paint(nk, nf)
        coat(name + '_coat_neck', [nk], self.neck, nf, lambda p: (-.35 if p.x < .03 else .1, 0, -1), L=.036, W=.019, gap=.0112, lift=10, curl=.14, seed=9, keep=lambda p: p.z < .104, tip=.22)
        self.head = h = empty(name + '_head', (0.055, 0, 0.13), self.neck)
        hc = lambda p: mix(mix(HEAD, GREY, ss(-.01, -.05, p.z) * .45), GREEN, ss(-.03, -.055, p.z + .25 * p.x) * .7)
        paint(sphere(name + '_skull', (0, 0, 0), (0.06, 0.052, 0.054), SK, h, 40), hc)
        sk_ = bpy.data.objects[name + '_skull']
        for v in sk_.data.vertices:                                                              # one smooth head: forehead rolls into the beak base
            x, y, z = v.co
            if x > 0: v.co = (x * 1.14, y * (1 - 2.2 * x), z * (1 - 3.4 * x) - .16 * x)
        paint(sk_, hc)
        if 0: fc = sphere(name + '_face', (0, 0, 0), (.036, .034, .031), SK, h, 32); fc.location = (.030, 0, -.008); paint(fc, lambda p: hc(p + Vector((.03, 0, -.008))))

        # ---- beak with a real mouth line, pale cere, nostrils
        self.beak = bk = empty(name + '_beakr', (0.05, 0, -0.008), h)
        bc = lambda p: mix(C3('#6b5f66'), C3('#2f2b33'), ss(0, .05, p.x))
        paint(limb(bk.name + '_m', [(-.006, 0, .003), (.022, 0, .002), (.043, 0, -.004), (.058, 0, -.0135)], [(.0175, .0125), (.0135, .0095), (.0085, .0066), (.0018, .0018)], SK, bk, seg=22), bc)
        paint(limb(bk.name + '_lo', [(-.006, 0, -.011), (.022, 0, -.0115), (.045, 0, -.0125)], [(.0145, .0065), (.0105, .005), (.002, .0016)], SK, bk, seg=18), lambda p: bc(p) * .8)
        CE = pbr(name + '_cere2', '#efe9df', rough=.65)
        for sd in (1, -1):
            sphere(f'{bk.name}_cere{sd}', (.008, .0058 * sd, .0125), (.0125, .0082, .0068), CE, bk, 18, rot=(0, R(14), 0))

        # ---- toothy snout: deep upper jaw, lower jaw, dark mouth, tongue, uneven ivory teeth
        self.snout = sn = empty(name + '_snout', (0.03, 0, -0.012), h)
        up_ = [(-.012, .012, .043, .034), (.035, .010, .034, .026), (.075, .004, .026, .020), (.104, -.001, .019, .0145), (.119, -.004, .009, .008)]
        paint(limb(sn.name + '_up', [(x, 0, z) for x, z, _, _ in up_], [(a, c_) for _, _, a, c_ in up_], SK, sn, seg=30),
              lambda p: mix(mix(HEAD, GREY, ss(.0, .05, p.x) * .5), CHAR, ss(.055, .11, p.x) * ss(-.012, .012, p.z)) if p.z > -.010 else MOUTH_C)
        self.jaw = jw = empty(name + '_jaw', (0.0, 0, -0.012), sn)
        paint(limb(jw.name + '_m', [(-.012, 0, -.006), (.05, 0, -.008), (.10, 0, -.007), (.112, 0, -.006)], [(.034, .017), (.022, .0125), (.0135, .009), (.006, .005)], SK, jw, seg=26),
              lambda p: mix(mix(HEAD, CHAR, ss(.05, .11, p.x) * .8), CREAM, ss(-.012, -.020, p.z) * .8) if p.z < .003 else MOUTH_C)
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
        self.snout.scale = (0.001,) * 3

        # ---- eyes
        self.eyes, self.gaze, self.lids = [], [], []
        LID = pbr(name + '_lidm', '#5d6472', rough=.55, spec=.3)
        for sd in (1, -1):
            e = empty(f'{name}_eye{sd}', (0.014, 0.042 * sd, 0.022), h); e.scale = (1.35,) * 3
            g, lid = eyeball(e.name, e, .0245, sd, '#e07a1e', LID)
            self.gaze.append(g); self.lids.append(lid); self.eyes.append(e)

        # ---- raptor arms: smooth forearm, feathered shoulder, five separate quill feathers, clawed hand
        self.arms = []
        for sd in (1, -1):
            a = empty(f'{name}_arm{sd}', (0.09, 0.07 * sd, 0.03), b)
            m_ = limb(a.name + '_m', [(-.02, -.012 * sd, .012), (0, 0, 0), (0.05, 0.01 * sd, -0.04), (0.105, 0.015 * sd, -0.05)], [.026, .023, .0155, .0115], SK, a, seg=26)
            ac = lambda p: mix(GREY, mix(HEAD, PALE, .25), ss(.02, .08, p.x)); paint(m_, ac)
            coat(a.name + '_c', [m_], a, ac, (1, 0, -.7), L=.026, W=.015, gap=.009, lift=8, curl=.1, seed=30 + sd, keep=lambda p: p.x < .018)
            for k in range(5):
                q = blades(f'{a.name}_q{k}', a, [((.008, 0, .024), (-.55, .10 * sd, -1), (0, sd, .1), .078 - .003 * k, .023, lambda t: mix(mix(GREY, DARK, .45), PALE, .55 * ss(.5, 1, t)))])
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
            th = limb(piv.name + '_th', [(-.004, 0, .03), (0.004, 0, -.005), (0.010, 0, -0.040)], [0.046, 0.044, 0.024], SK, piv, seg=24); paint(th, thc)
            coat(piv.name + '_thc', [th], piv, thc, (-.25, 0, -1), L=.032, W=.018, gap=.0105, lift=16, curl=.1, seed=40 + sd)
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
            tube(sk.name + '_m', [tuple(p) for p in path], [.0078 * (1 - (i / 11.3) ** 1.25) + .0005 for i in range(12)], CLAW, sk, seg=14)
            sk.scale = (0.001,) * 3; self.sickles.append(sk); self.legs[sd] = (piv, ft)

    def lid(self, f, v, ip='BEZIER'):
        for o in self.lids:
            key(o, 'rotation_euler', f, (0, R(float(lid_ang(v))), 0), ip)


MOUTH_C = C3('#7c1f33')


# ------------------------------------------------------------------ co-stars get hide, real eyes, no thorn tufts
def _eye2(name, par, loc, sd, r, iris, lidmat, look_side=1.0):
    e = empty(name, loc, par); eyeball(name, e, r, sd, iris, lidmat); return e


pcast2._feather = scale_mat
pcast2._eye = _eye2
pcast2._tufts = lambda *a, **k: None


class Rex2(pcast2.PlushRex):
    """Same rig; proper long skull, brow ridges instead of a slab, nostrils, big uneven teeth, back stripes that follow the body."""
    def __init__(self, name='lurker', *a, **k):
        super().__init__(name, *a, **k); D = bpy.data.objects; h, jw = self.head, self.jaw
        for o in list(h.children) + list(jw.children) + list(self.body.children):
            if any(q in o.name for q in ('_tu', '_tl', '_brow', '_muzzle', '_jawm', '_tongue', '_stripe', '_bel')) and o.type == 'MESH':
                D.remove(o, do_unlink=True)
        C1, C2 = scale_mat(name + '_coat', '#5f7440'), scale_mat(name + '_coat2', '#3f5030')
        IV = pbr(name + '_tooth', '#f3ecd6', rough=.3, spec=.5); MO = pbr(name + '_mo2', '#6d1c2c', rough=.45); TG = pbr(name + '_tg2', '#de7f8c', rough=.4); NO = pbr(name + '_no', '#17130f', rough=.4)
        limb(name + '_mz', [(-.02, 0, .0), (.10, 0, .012), (.21, 0, .0), (.31, 0, -.022), (.345, 0, -.035)], [(.125, .10), (.102, .078), (.084, .062), (.066, .046), (.03, .024)], C1, h, seg=36)
        limb(name + '_jm', [(-.04, 0, .01), (.08, 0, -.012), (.20, 0, -.012), (.30, 0, -.004), (.325, 0, .0)], [(.10, .055), (.084, .042), (.066, .034), (.045, .026), (.02, .014)], C1, jw, seg=30)
        sphere(name + '_mi', (.13, 0, .014), (.16, .064, .012), MO, jw, 20); sphere(name + '_mu', (.15, 0, -.052), (.17, .068, .012), MO, h, 20)
        limb(name + '_tg', [(.0, 0, .024), (.12, 0, .032), (.24, 0, .026)], [(.036, .010), (.036, .011), (.018, .007)], TG, jw, seg=18)
        rng = random.Random(3)
        for sd in (1, -1):
            sphere(f'{name}_nos{sd}', (.318, .032 * sd, .004), (.012, .008, .008), NO, h, 14)
            for q in range(5):
                sphere(f'{name}_ridge{sd}{q}', (.075 + .045 * q, .050 * sd - .003 * q * sd, .082 - .014 * q), (.026, .017, .013), C2, h, 14)
            for q in range(9):
                x = .075 + .028 * q; y = float(np.interp(x, (.0, .10, .21, .31, .345), (.125, .102, .084, .066, .03))) * .90; l = (.036, .052, .040, .060, .044, .054, .038, .034, .026)[q]
                cone(f'{name}_uu{sd}{q}', .0125, .001, l, (x, y * sd, -.036 - .002 * q), IV, h, 12, rot=(R(180 - 8 * sd), R(rng.uniform(-6, 6)), 0))
                if q < 8: cone(f'{name}_ll{sd}{q}', .0095, .001, l * .62, (x + .012, y * .80 * sd, .012), IV, jw, 10, rot=(R(-8 * sd), 0, 0))
        for q in range(6):
            sphere(f'{name}_bs{q}', (-.26 + .085 * q, 0, .115 + .018 * q), (.017, .13 + .012 * q, .105), C2, self.body, 18, rot=(0, R(-12), 0))
