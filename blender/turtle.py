"""The turtle, his grown-up Ankylosaurus form, props and the cave that is a mouth. All face +x. The same guy in every form:
green skin, sleepy eyes, red ear patch, orange shell plates and a blue striped nightcap."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise, Matrix
from rcore import *
import goat
from look2 import C3, mix, ss, vmat, raw, paint, cap, scale_mat
from goat import bev, txt

# villain: brick red, so that the green hero stands out against him
goat.RX1, goat.RX2, goat.RX3, goat.RXB, goat.RXR = C3('#a8433a'), C3('#4a1a26'), C3('#d07a5e'), C3('#f0dcb4'), C3('#2f2436')
PAL = dict(
 hero=dict(skin='#55b25a', dark='#24703f', light='#9ad66e', belly='#f3dc7c', ear='#e5432e', plate='#cf6f24', plate2='#7a3312', ring='#f6cf7e', bone='#e9d3a0', iris='#f2a71c', lid='#3c8a46', nail='#efe0b8'),
 nb=dict(skin='#8a6cc4', dark='#4a3478', light='#b99be4', belly='#f2cfe0', ear='#f2b632', plate='#2f9c96', plate2='#14504f', ring='#bfeee0', bone='#d8e2cc', iris='#5fc96a', lid='#65499c', nail='#e8e2d0'))
def bez(p0, p1, p2, p3, t): u = 1 - t; return Vector(p0) * u ** 3 + Vector(p1) * 3 * u * u * t + Vector(p2) * 3 * u * t * t + Vector(p3) * t ** 3


def hide(name, cells, rough=.52, spec=.38, bump=.5):
    """Painted skin with round pebble scales."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = vmat(name, rough=rough, spec=spec, trans=.04); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE')
    tc, vo, rp, mx, mr, bp = [N('ShaderNode' + k) for k in ('TexCoord', 'TexVoronoi', 'ValToRGB', 'Mix', 'MapRange', 'Bump')]; vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = cells; L(tc.outputs['Object'], vo.inputs['Vector'])
    rp.color_ramp.elements[0].color = (.70, .70, .70, 1); rp.color_ramp.elements[1].position = .14; L(vo.outputs['Distance'], rp.inputs['Fac']); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(at.outputs['Color'], mx.inputs[6]); L(rp.outputs['Color'], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    mr.inputs['From Max'].default_value = .22; L(vo.outputs['Distance'], mr.inputs['Value']); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .30 / cells; L(mr.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
def platem(): return vmat('platev', rough=.40, spec=.5, fine=.35, fscale=90)


def eye(name, par, r, sd, C, turn=50):
    """White ball, warm iris, big round pupil, skin lid and, over it, a roller shutter made of bone. Returns gaze pivot, lid, shutter."""
    W = pbr('eye_white2', '#f7f5ee', rough=.16, spec=.6); IR = pbr(name + '_iris', C['iris'], rough=.22, spec=.5); RM = pbr('t_rim', '#5a2a10', rough=.3); PU = pbr('eye_pupil2', '#0b0807', rough=.08, spec=.8); LID = pbr(name + '_lidc', C['lid'], rough=.55, spec=.3)
    sphere(name + '_w', (0, 0, 0), (r,) * 3, W, par, 40); g = empty(name + '_g', (0, 0, 0), par); d = Vector((math.cos(R(turn)), math.sin(R(turn)) * sd, .03)).normalized()
    cap(name + '_ir', r * 1.008, d, 41, RM, g, 40, 9); cap(name + '_i', r * 1.014, d, 37, IR, g, 40, 9); cap(name + '_p', r * 1.022, d, 23, PU, g, 32, 6); h = Vector((0, 0, 1)).cross(d).normalized(); v = d.cross(h); HL = emission('eye_hl2', '#ffffff', 2.2)
    cap(name + '_h', r * 1.036, d - h * .24 * sd + v * .28, 8, HL, g, 16, 3); cap(name + '_h2', r * 1.034, d + h * .22 * sd - v * .20, 3.6, HL, g, 12, 3)
    cap(name + '_soc', r * 1.09, (-.55, -.8 * sd, -.34), 84, LID, par); hinge = empty(name + '_hinge', (0, 0, 0), par, rot=(0, 0, R(turn * sd))); lid = cap(name + '_lid', r * 1.06, (0, 0, 1), 91, LID, hinge, 44, 14)
    tube(name + '_lash', [(math.cos(a) * r * 1.055, math.sin(a) * r * 1.055, 0) for a in [k / 40 * math.tau for k in range(41)]], [r * .065] * 41, pbr(name + '_lash', C['dark'], rough=.5), lid, 8)
    a = R(68); u = d.orthogonal().normalized(); w = d.cross(u); tube(name + '_ring', [tuple((d * math.cos(a) + (u * math.cos(q) + w * math.sin(q)) * math.sin(a)) * r * 1.02) for q in [k / 36 * math.tau for k in range(37)]], [r * .11] * 37, LID, par, 8)
    # bone shutter: seven slats like a garage door, with a handle
    sh = empty(name + '_shut', (0, 0, 0), lid); V_, F_, C_ = [], [], []; nu, nv = 40, 56; bo, bd = C3(C['bone']), C3(C['plate2'])
    for i in range(nv + 1):
        t = i / nv; el = R(90 - 92 * t); s_ = (t * 7) % 1.0; bulge = .055 * (math.sin(math.pi * s_) ** .5) + (.05 if t > .965 else 0)
        for j in range(nu + 1): az = R(-84 + 168 * j / nu); q = r * (1.12 + bulge); V_.append((math.cos(el) * math.cos(az) * q, math.cos(el) * math.sin(az) * q, math.sin(el) * q)); C_.append(mix(bd, bo, ss(.0, .22, min(s_, 1 - s_))) * (.92 + .16 * noise.noise(Vector((az * 3, t * 9, sd)))))
    F_ = [(i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j) for i in range(nv) for j in range(nu)]; raw(name + '_shm', V_, F_, C_, platem(), sh); tube(name + '_hd', [tuple(Vector((math.cos(R(a)) * r * (1.20 + .10 * math.sin(math.pi * k / 8)), math.sin(R(a)) * r * 1.20, r * .16))) for k, a in enumerate(np.linspace(-14, 14, 9))], [r * .05] * 9, pbr('shandle', '#4a3a30', rough=.35, metal=.6), sh, 8)
    return g, lid, sh


def scute(name, C, seed=0, keel=1.0, n=40, m=12):
    """One bone plate, unit size, keel along x, lying on z=0. Same look as the turtle's shell plates."""
    A, B, Rg = C3(C['plate']), C3(C['plate2']), C3(C['ring']); V_, F_, C_ = [], [], []
    for i in range(m + 1):
        r = i / m
        for k in range(n):
            a = k / n * math.tau; w = 1 + .05 * noise.noise(Vector((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, 3))) + .06 * math.cos(4 * a); x, y = math.cos(a) * r * w, math.sin(a) * r * w
            z = .42 * max(0, 1 - r ** 3.2) ** .7 + keel * .62 * math.exp(-(y / .20) ** 2) * max(0, 1 - r * r) * (.55 - .45 * x) - (.22 if i == m else 0); V_.append((x, y, z)); s_ = .5 + .5 * math.cos(r * 21); c = mix(A, B, ss(.62, .98, r)); c = mix(c, Rg, .55 * s_ ** 3 * ss(.25, .45, r) * ss(.95, .8, r)); c = mix(c, Rg, .75 * math.exp(-(y / .13) ** 2) * ss(.9, .5, r)); C_.append(c * (1 + .14 * noise.noise(Vector((x * 6, y * 6, seed)))))
    F_ = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(m) for k in range(n)]; o = raw(name, V_, F_, C_, platem(), None); o.hide_render = o.hide_viewport = True; return o


class Plates:
    """Bone plates that can pop out one after another. add(parent, point, normal, forward, length, width, height)."""
    def __init__(s, name, C): s.name, s.src, s.o = name, [scute(f'src_{name}{k}', C, k, (1, 1, .4)[k]) for k in range(3)], []
    def add(s, par, p, n, fw=(1, 0, 0), L=.05, W=None, H=None, kind=0, grp=0):
        n = Vector(n).normalized(); x = Vector(fw); x = (x - n * x.dot(n)).normalized(); y = n.cross(x); W = W or L * .8; H = H or L * .7; o = inst(s.src[kind], f'mv_{s.name}{len(s.o)}', tuple(p), Matrix((x, y, n)).transposed().to_euler(), 1.0, par); o.hide_render = o.hide_viewport = False; s.o.append((o, L, W, H, grp)); return o
    def set(s, k):
        """k: number, or function (index, group) -> 0..1.2"""
        for i, (o, L, W, H, g) in enumerate(s.o): v = max(.001, k(i, g) if callable(k) else k); o.scale = (L * v, W * v, H * v)


def nightcap(name, par, at, s, rot=(0, 0, 0), droop=1.0):
    """Blue and white, long tip with a pompom. Returns base and tip pivots."""
    b = empty(name, at, par, rot=rot); b.scale = (s,) * 3; M_ = vmat('knit', rough=.85, spec=.12, sheen=.3, fine=.5, fscale=130); BL, WH = C3('#2d6fd2'), C3('#f4f4f6')
    P1 = [(0, 0, 0), (-.05, 0, .45), (-.25, 0, .85), (-.62, 0, 1.0)]; o = limb(name + '_a', P1, [(1.0, 1.0), (.82, .84), (.58, .60), (.40, .40)], M_, b, seg=40, n_per=10, up=(1, 0, 0)); L_ = lambda p: math.hypot(p.x * 1.1, p.z)
    paint(o, lambda p: BL if math.sin(L_(p) * 15) > 0 else WH); br = tube(name + '_brim', [(math.cos(a), math.sin(a), 0) for a in [k / 48 * math.tau for k in range(49)]], [.20] * 49, M_, b, 14, side=(0, 0, 1)); paint(br, lambda p: WH * (.92 + .10 * math.sin(math.atan2(p.y, p.x) * 40)))
    t = empty(name + '_tip', (-.55, 0, .98), b); o2 = limb(name + '_b', [(.06, 0, .0), (-.30, 0, -.02), (-.66, 0, -.28), (-.82, 0, -.66)], [(.42, .42), (.33, .33), (.22, .22), (.12, .12)], M_, t, seg=32, n_per=10); paint(o2, lambda p: BL if math.sin((p.x * -1.25 - p.z * .8) * 15 + 1.2) > 0 else WH)
    pm = sphere(name + '_pom', (-.84, 0, -.82), (.26,) * 3, M_, t, 28); rng = random.Random(2)
    for v in pm.data.vertices: v.co *= 1 + .16 * noise.noise(v.co * 22) + rng.uniform(-.03, .03)
    paint(pm, lambda p: WH); return b, t


def pillow(name, s=1.0, par=None):
    """Fat white pillow with blue piping. Flat on z=0, about .30 x .20."""
    e = empty(name, (0, 0, 0), par); e.scale = (s,) * 3; n = 44; V_, C_ = [], []; W, B = C3('#f7f3ea'), C3('#7fb2ea')
    for sg in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1; k = max(0, 1 - abs(u) ** 3.2) * max(0, 1 - abs(v) ** 3.2); pin = 1 - .16 * (1 - abs(u) ** 2) * abs(v) ** 6 - 0; pin2 = 1 - .16 * (1 - abs(v) ** 2) * abs(u) ** 6; h = .052 * k ** .42 * (1 + .10 * noise.noise(Vector((u * 2.4, v * 2.4, sg)))) - .010 * math.exp(-(u * u + v * v) * 6) * (sg > 0)
                V_.append((u * .155 * pin2, v * .105 * pin, .052 + sg * h)); C_.append(mix(W, B, .55 * (math.sin(u * 16) > .55)))
    q = n + 1; N_ = q * q; F_ = [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(n) for j in range(n)] + [(N_ + i * q + j, N_ + i * q + j + 1, N_ + (i + 1) * q + j + 1, N_ + (i + 1) * q + j) for i in range(n) for j in range(n)]
    raw(name + '_m', V_, F_, C_, vmat('cotton', rough=.8, spec=.15, sheen=.3, fine=.4, fscale=200), e); return e


# ------------------------------------------------------------------ head, shared by every form
def head(name, h, C, big=False, cells=96):
    """Round turtle face; big: wider, beaked, with corner horns and a mosaic of bone. Returns a dict of pivots."""
    SK = hide(f'hero_h{"b" if big else "s"}', cells); o = {}; S, D, L, Y, E = [C3(C[k]) for k in ('skin', 'dark', 'light', 'belly', 'ear')]
    def hc(p):
        c = mix(S, D, ss(.030, .060, p.z) * .55); c = mix(c, L, ss(.55, .75, noise.noise(p * 26) * .5 + .5) * .6); c = mix(c, Y, ss(-.016, -.030, p.z + .10 * max(0, p.x - .02)))
        e = Vector(((p.x + .034) / .030, (p.z + .006 - .25 * (p.x + .034)) / .015)); c = mix(c, E, ss(1.15, .85, e.length) * ss(.02, .03, abs(p.y)))                                          # red ear patch
        for z0, w in ((.022, .0050), (-.030, .0045)): c = mix(c, Y, ss(w, w * .55, abs(p.z - z0 - .30 * (p.x + .03))) * ss(-.004, -.018, p.x))
        return mix(c, Y, .55 * ss(.080, .105, p.x))
    k = 1.14 if big else 1.0; sk = sphere(name + '_skull', (0, 0, 0), (.080, .068 * k, .060), SK, h, 48); sk.data.transform(Matrix.Translation((.004, 0, .010))); paint(sk, hc)
    mz = limb(name + '_muz', [(.0, 0, -.002), (.045, 0, -.006), (.082, 0, -.014), (.106, 0, -.022)], [(.062 * k, .050), (.056 * k, .042), (.044 * k, .033), (.028 * k, .021)], SK, h, seg=44, n_per=9); paint(mz, hc)
    BK = vmat('beakv', rough=.32, spec=.55, fine=.12, fscale=120); bc = mix(C3(C['ring']), C3(C['plate']), .35); bk = o['beak'] = empty(name + '_beak', (.086, 0, -.016), h); b_ = limb(name + '_bku', [(-.010, 0, .004), (.010, 0, .001), (.024, 0, -.010), (.029, 0, -.026)], [(.0405 * k, .0300), (.0345 * k, .0255), (.0215 * k, .0170), (.0050, .0070)], BK, bk, seg=36, n_per=8); paint(b_, lambda p: mix(bc, C3(C['plate2']), ss(.012, .032, p.x) * .5) * (1 + .08 * math.sin(p.x * 500)))
    for sd in (1, -1): sphere(f'{name}_nos{sd}', (.108, .0125 * sd, -.0055), (.0042, .0036, .0032), pbr('nostril', '#2a1512', rough=.45), h, 14, rot=(0, R(30), R(24 * sd)))
    j = o['jaw'] = empty(name + '_jaw', (.006, 0, -.030), h); jl = [(-.020, 0, -.004), (.030, 0, -.0105), (.070, 0, -.0125), (.098, 0, -.0110)]; jr = [(.050 * k, .018), (.049 * k, .0155), (.037 * k, .0125), (.016 * k, .0075)]; MO = C3('#8d2838')
    jm = limb(name + '_jm', jl, jr, SK, j, seg=36, n_per=8); top = lambda p: p.z > np.interp(p.x, [q[0] for q in jl], [q[2] for q in jl]) + .0050; paint(jm, lambda p: MO if top(p) else mix(Y, C3(C['ring']), ss(.07, .09, p.x)))
    sphere(name + '_roof', (.046, 0, -.028), (.056, .038 * k, .006), pbr('g_mouth', '#8d2838', rough=.4), h, 24, rot=(0, R(9), 0)); tg = o['tongue'] = empty(name + '_tgp', (.008, 0, .002), j); limb(name + '_tg', [(.0, 0, .0), (.034, 0, .0), (.064, 0, -.003), (.076, 0, -.004)], [(.026, .006), (.027, .0065), (.021, .0055), (.010, .004)], pbr('tonguep', '#ef8d99', rough=.35, spec=.5), tg, seg=22)
    o['gaze'], o['lids'], o['eyes'], o['brows'], o['shut'] = [], [], [], [], []; r = .0300
    for sd in (1, -1):
        e = empty(f'{name}_eye{sd}', (.0360, .0395 * sd * k, .0315), h); g, lid, sh = eye(e.name, e, r, sd, C); o['gaze'].append(g); o['lids'].append(lid); o['eyes'].append(e); o['shut'].append(sh); sh.scale = (.001,) * 3
        w = empty(f'{name}_brow{sd}', (.047, .034 * sd * k, .057), h); o['brows'].append(w); br = limb(w.name + '_m', [(-.026, .012 * sd, -.006), (-.006, .009 * sd, .001), (.012, .0 * sd, .001), (.022, -.012 * sd, -.003)], [(.0040, .0040), (.0078, .0062), (.0074, .0058), (.0036, .0034)], SK, w, seg=16); paint(br, lambda p: D * .8)
    o['P'] = Plates(name + 'P', C); P = o['P']                                                              # mosaic on the skull
    for i, (x, y, z, L_) in enumerate(((-.030, 0, .067, .020), (-.004, .017, .070, .015), (-.004, -.017, .070, .015), (-.052, .026, .052, .017), (-.052, -.026, .052, .017), (.050, 0, .042, .013), (.072, .012, .026, .010), (.072, -.012, .026, .010), (-.062, 0, .044, .015))): p = Vector((x, y * k, z)); P.add(h, p - Vector((0, 0, .002)), (p - Vector((.004, 0, -.01))), L=L_, W=L_ * .95, H=L_ * .55, kind=2, grp=i)
    o['horns'] = []
    for sd in (1, -1):
        for n_, (at_, dr, L_, rr) in enumerate((((-.052, .052, .036), (-.62, .70, .38), .064, .021), ((-.040, .062, -.014), (-.45, .86, -.22), .050, .018))):
            e = empty(f'{name}_ch{sd}{n_}', (at_[0], at_[1] * sd * (1.05 if big else .92), at_[2]), h); d = Vector((dr[0], dr[1] * sd, dr[2])).normalized(); q = limb(e.name + '_m', [tuple(d * -.012), tuple(d * L_ * .35), tuple(d * L_ * .75 + Vector((-.006, 0, .004))), tuple(d * L_ + Vector((-.014, 0, .009)))], [(rr, rr * .85), (rr * .86, rr * .7), (rr * .45, rr * .38), (.002, .002)], platem(), e, seg=22, n_per=7)
            paint(q, lambda p, d=d, L_=L_: mix(C3(C['plate']), C3(C['ring']), ss(.1, .9, p.dot(d) / L_)) * (1 + .1 * math.sin(p.dot(d) * 700))); o['horns'].append(e); e.scale = (1,) * 3 if big else (.001,) * 3
    if big: P.set(1)
    else: P.set(0)
    return o


def shellmesh(name, par, C, ax=(.215, .180, .150)):
    """Domed turtle shell with raised plates, growth rings and yellow star lines; flared rim. z=0 is the rim line."""
    A, B, Rg = C3(C['plate']), C3(C['plate2']), C3(C['ring']); seeds = [(x, 0) for x in (-.74, -.37, .0, .37, .74)] + [(x, s_ * .52) for x in (-.56, -.18, .20, .58) for s_ in (1, -1)]; seeds = [Vector(q) for q in seeds]; nr, na = 80, 220; V_, F_, C_ = [], [], []
    for i in range(nr + 1):
        rr = i / nr
        for k in range(na):
            a = k / na * math.tau; ca, sa = math.cos(a), math.sin(a); u, v = rr * ca, rr * sa
            if rr < .84:
                ds = sorted(((Vector((u, v)) - q).length, n) for n, q in enumerate(seeds)); d1, d2 = ds[0][0], ds[1][0]; edge = min(d2 - d1, (.84 - rr) * 1.6); q = seeds[ds[0][1]]; an = math.atan2(v - q.y, u - q.x)
                star = ss(.55, .9, math.cos(an * 8) * .5 + .5) * ss(.03, .10, d1); ring = .5 + .5 * math.cos(d1 * 62)
            else:
                m = (a / math.tau * 24) % 1; edge = min(min(m, 1 - m) * .30, (rr - .84) * 1.6); star = ss(.35, .5, m) * ss(.65, .5, m); ring = .3
            g = ss(.0, .075, edge); c = mix(B * .55, mix(B, A, .55 + .45 * g), g); c = mix(c, Rg, star * g * .85); c = c * (1 - .18 * ring * g) * (1 + .12 * noise.noise(Vector((u * 9, v * 9, 1)))); h = .013 * g + .003 * ring * g
            el = min(1, rr / .90) ** 1.0; z = ax[2] * max(0, 1 - el ** 2.6) ** .62 if rr < .90 else -.018 * ((rr - .90) / .10); fl = 1 + (.10 * ((rr - .84) / .16) if rr > .84 else 0); n = Vector((u * .8, v * .8, .6 if rr < .84 else .3)).normalized(); p = Vector((u * ax[0] * fl, v * ax[1] * fl, z)) + n * h; V_.append(tuple(p)); C_.append(c)
    F_ = [(i * na + k, (i + 1) * na + k, (i + 1) * na + (k + 1) % na, i * na + (k + 1) % na) for i in range(nr) for k in range(na)]; b0 = len(V_)
    for rr, z in ((1.0, -.030), (.93, -.034)):                                                             # rounded lower lip
        for k in range(na): a = k / na * math.tau; V_.append((math.cos(a) * ax[0] * 1.09 * rr, math.sin(a) * ax[1] * 1.09 * rr, z)); C_.append(B)
    F_ += [((nr * na + k) if q == 0 else b0 + (q - 1) * na + k, b0 + q * na + k, b0 + q * na + (k + 1) % na, (nr * na + (k + 1) % na) if q == 0 else b0 + (q - 1) * na + (k + 1) % na) for q in range(2) for k in range(na)]
    o = raw(name, V_, F_, C_, platem(), par); return o


def leg(name, root, x, y, z, ln, A, SK, C, fr, sd, big):
    """Column leg with a knee and round toenails. Returns (hip, knee, foot)."""
    S, D, L, Y = [C3(C[k]) for k in ('skin', 'dark', 'light', 'belly')]; pv = empty(name, (x, y * sd, z), root); k_ = ln * .48; fc = lambda p: mix(mix(S, L, ss(.5, .8, noise.noise(p * (30 if not big else 9)) * .5 + .5) * .7), D, .45 * ss(.2, .6, noise.noise(p * (14 if not big else 5) + Vector((4, 1, 2)))))
    paint(limb(name + '_th', [(0, -.2 * A * sd, A * .7), (.0, 0, -k_ * .35), (0, 0, -k_ - A * .05)], [(A * 1.05, A * 1.0), (A * 1.0, A * .96), (A * .82, A * .80)], SK, pv, seg=30), fc); kn = empty(name + '_k', (0, 0, -k_), pv); q = ln - k_
    paint(limb(name + '_sh', [(0, 0, A * .2), (0, 0, -q * .4), (A * .06, 0, -q + A * .42)], [A * .84, A * .78, A * .92], SK, kn, seg=28), fc); ft = empty(name + '_ft', (A * .08, 0, -q), kn); paint(sphere(name + '_pad', (A * .10, 0, A * .30), (A * 1.08, A * 1.02, A * .34), SK, ft, 28), lambda p: mix(S, D, .5)); NL = pbr('nail' + C['nail'], C['nail'], rough=.3, spec=.5)
    for k in range(4 if fr else 3): a = R((-48 + 32 * k) if fr else (-36 + 36 * k)); sphere(f'{name}_n{k}', (A * .10 + math.cos(a) * A * 1.02, math.sin(a) * A * .96, A * .20), (A * .28, A * .24, A * .22), NL, ft, 16, rot=(0, R(16), a))
    return pv, kn, ft


class Turtle:
    """Small one, about .5 long. neck slides on x: tuck() pulls the head into the shell."""
    big = False
    def __init__(s, name='tt', loc=(0, 0, 0), heading=0, scale=1.0, C='hero', cap_=True):
        C = PAL[C]; s.C = C; SK = hide('hero_s', 88); s.name = name; s.bz = .118; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, s.bz), s.root); S, D, L, Y = [C3(C[k]) for k in ('skin', 'dark', 'light', 'belly')]
        s.shell = shellmesh(name + '_shell', b, C); pl = sphere(name + '_plas', (0, 0, -.022), (.200, .160, .040), vmat('plasv', rough=.5, spec=.35, fine=.3, fscale=80), b, 44); paint(pl, lambda p: mix(Y, C3(C['plate2']), .55 * ss(.016, .006, min(abs(p.y), abs(abs(p.x) - .07), abs(abs(p.x) - .145)))))
        sphere(name + '_hole', (.150, 0, .004), (.058, .092, .040), pbr('shellhole', '#1c0f0a', rough=1), b, 26); s.nx = .150
        s.neck = empty(name + '_neck', (s.nx, 0, .004), b); nk = limb(name + '_neckm', [(-.090, 0, -.004), (-.01, 0, .002), (.045, 0, .030), (.078, 0, .074)], [(.050, .040), (.044, .038), (.036, .036), (.036, .038)], SK, s.neck, seg=34, n_per=9)
        paint(nk, lambda p: mix(mix(S, Y, ss(.004, .0015, abs(((math.atan2(p.y, p.z - .02 - .5 * max(0, p.x)) * 5 / math.pi) % 1) - .5) * .02) * .9), D, .25 * ss(-.2, .4, noise.noise(p * 30)))); s.head = empty(name + '_head', (.092, 0, .100), s.neck); s.head.scale = (1.18,) * 3; s.hd = head(name, s.head, C)
        s.tail = empty(name + '_tail', (-.205, 0, -.012), b); paint(limb(name + '_tailm', [(.04, 0, .0), (-.02, 0, -.004), (-.062, 0, -.018), (-.090, 0, -.030)], [(.022, .018), (.017, .014), (.009, .008), (.002, .002)], SK, s.tail, seg=20), lambda p: mix(S, D, .3)); s.legs = {}
        for fr in (1, 0):
            for sd in (1, -1): s.legs[(fr, sd)] = leg(f'{name}_l{fr}{sd}', s.root, .125 if fr else -.130, .118, s.bz - .012, s.bz - .012, .040, SK, C, fr, sd, False)
        s.hip = {(fr, sd): ((.125 if fr else -.130), .118 * sd, -.012) for fr in (1, 0) for sd in (1, -1)}
        s.P = Plates(name + 'Q', C); rng = random.Random(4); P = s.P; g = 0                                  # bone plates on the skin: neck, legs, tail
        for i, (x, z, r_) in enumerate(((.012, .012, .040), (.040, .032, .037), (.062, .058, .036))):
            for a in (-62, -21, 21, 62): n = Vector((-.45 * (.3 + i * .25), math.sin(R(a)), math.cos(R(a)))); P.add(s.neck, Vector((x, 0, z)) + n * r_ * .93, n, (.8, 0, .55), .0145, .0125, .011, 0, g); g += 1
        for (fr, sd), (pv, kn, ft) in s.legs.items():
            for dx, dz, L_ in ((.012, -.012, .017), (-.016, -.030, .014), (.016, -.046, .013)): P.add(pv, (dx, .037 * sd, dz), (dx * 8, sd, .15), (0, 0, 1), L_, L_ * .85, L_ * .7, 0, g); g += 1
        for k in range(3): P.add(s.tail, (-.004 - .024 * k, 0, .012 - .010 * k), (-.2, 0, 1), (1, 0, 0), .013 - .002 * k, .010, .012, 0, g); g += 1
        P.set(0); s.cap = nightcap(name + '_ncap', s.head, (-.030, 0, .058), .046, (0, R(-20), 0)) if cap_ else None


class Anky:
    """The same guy as an Ankylosaurus, about 3 units long, wide and low. tail = 4 pivots + handle + club."""
    big = True
    def __init__(s, name='ak', loc=(0, 0, 0), heading=0, scale=1.0, C='hero', cap_=True, handle=1.0, club=1.0):
        C = PAL[C]; s.C = C; SK = hide('hero_b' + ('' if C is PAL['hero'] else '2'), 20); s.name = name; s.bz = .50; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, s.bz), s.root); S, D, L, Y = [C3(C[k]) for k in ('skin', 'dark', 'light', 'belly')]
        AX = [(-.86, 0, -.03), (-.66, 0, .01), (-.36, 0, .035), (.0, 0, .035), (.34, 0, .0), (.58, 0, -.03), (.72, 0, -.03)]; RR = [(.21, .17), (.38, .25), (.52, .32), (.56, .335), (.48, .30), (.33, .23), (.21, .17)]; X_ = [q[0] for q in AX]
        zc = lambda x: float(np.interp(x, X_, [q[2] for q in AX])); ry = lambda x: float(np.interp(x, X_, [r[0] for r in RR])); rz = lambda x: float(np.interp(x, X_, [r[1] for r in RR]))
        def field(p): z = p.z - zc(p.x); c = mix(S, D, ss(.05, .24, z) * .75); c = mix(c, L, ss(.55, .75, noise.noise(p * 7) * .5 + .5) * ss(.3, .0, z) * .6); return mix(c, Y, ss(-.12, -.21, z + .03 * noise.noise(p * 8)))
        s.tor = tor = limb(name + '_torso', AX, RR, SK, b, seg=60, n_per=10); paint(tor, field); s.P = P = Plates(name + 'Q', C); g = 0
        for i, x in enumerate((.56, .40, .22, .03, -.17, -.37, -.56, -.74)):                                 # cross rows on the back, biggest in the middle
            nk_ = (3, 4, 5, 5, 5, 5, 4, 3)[i]
            for j in range(nk_):
                a = R((-1 + 2 * j / (nk_ - 1)) * (52, 56, 60, 62, 62, 60, 56, 50)[i]); y0, z0 = ry(x), rz(x); p = Vector((x, math.sin(a) * y0, zc(x) + math.cos(a) * z0)); n = Vector((.0, math.sin(a) / y0, math.cos(a) / z0)).normalized(); n.x = (ry(x - .05) - ry(x + .05)) * .9; L_ = (.100, .110, .122, .128, .128, .122, .108, .092)[i] * (1.0 if abs(j - (nk_ - 1) / 2) < 1 else .92); P.add(b, p - n.normalized() * .012, n, (1, 0, 0), L_, L_ * .84, L_ * .80, 0, i); g += 1
        s.side = []                                                                                         # flat triangular spikes along the flank
        for sd in (1, -1):
            for i, x in enumerate((.50, .30, .08, -.14, -.36, -.57, -.76)):
                a = R(84); y0, z0 = ry(x), rz(x); e = empty(f'{name}_sp{sd}{i}', (x, math.sin(a) * y0 * .97 * sd, zc(x) + math.cos(a) * z0), b); L_ = (.20, .24, .25, .25, .23, .20, .15)[i]; d = Vector((-.34, sd, .10)).normalized(); q = limb(e.name + '_m', [tuple(d * -.03), tuple(d * L_ * .35), tuple(d * L_ * .75), tuple(d * L_ + Vector((-.03, 0, .01)))], [(.088, .036), (.066, .030), (.030, .017), (.003, .003)], platem(), e, seg=26, n_per=7)
                paint(q, lambda p, d=d, L_=L_: mix(mix(C3(C['plate2']), C3(C['plate']), ss(-.1, .2, p.dot(d) / L_)), C3(C['ring']), ss(.3, 1.0, p.dot(d) / L_)) * (1 + .08 * math.sin(p.dot(d) * 160))); s.side.append(e)
        s.nx = .66; s.neck = empty(name + '_neck', (s.nx, 0, -.02), b); nkp = [(-.12, 0, -.01), (.04, 0, .02), (.17, 0, .07), (.25, 0, .10)]; nkm = limb(name + '_neckm', nkp, [(.21, .17), (.175, .15), (.155, .14), (.14, .13)], SK, s.neck, seg=38, n_per=8); paint(nkm, lambda p: mix(mix(S, D, ss(.06, .16, p.z) * .7), Y, ss(-.02, -.09, p.z - .3 * p.x)))
        for i, (x, z, r_) in enumerate(((.03, .02, (.182, .156)), (.155, .066, (.160, .146)))):              # two half rings of bone around the neck
            for a in (-78, -47, -16, 16, 47, 78): n = Vector((-.12, math.sin(R(a)) / r_[0], math.cos(R(a)) / r_[1])).normalized(); P.add(s.neck, Vector((x, math.sin(R(a)) * r_[0], z + math.cos(R(a)) * r_[1])) - n * .008, n, (1, 0, .3), .056, .048, .050, 0, 8 + i)
        s.head = empty(name + '_head', (.30, 0, .135), s.neck); s.head.scale = (3.05,) * 3; s.hd = head(name, s.head, C, True, 80); s.legs = {}; s.hip = {}
        for sh in s.hd['shut']: sh.scale = (1,) * 3
        for fr in (1, 0):
            for sd in (1, -1): x, z, y = (.42, -.10, .35) if fr else (-.46, -.07, .38); s.legs[(fr, sd)] = leg(f'{name}_l{fr}{sd}', s.root, x, y, s.bz + z, s.bz + z, .125 if fr else .145, SK, C, fr, sd, True); s.hip[(fr, sd)] = (x, y * sd, z)
        for (fr, sd), (pv, kn, ft) in s.legs.items():
            for dx, dz, L_ in ((.03, .02, .050), (-.05, -.07, .042), (.045, -.12, .040)): P.add(pv, (dx, (.120 if fr else .138) * sd, dz), (dx * 3, sd, .2), (0, 0, 1), L_, L_ * .85, L_ * .7, 0, 10)
        # tail: 4 bending parts, then the stiff handle with the club
        s.tl = []; par, x0, z0 = b, -.80, -.02; LEN = (.21, .20, .19, .18); RAD = [(.200, .165), (.160, .135), (.125, .108), (.098, .086), (.074, .066)]; tc = lambda p: mix(mix(S, D, ss(.01, .09, p.z) * .7), Y, ss(-.03, -.07, p.z))
        for i in range(4):
            e = empty(f'{name}_t{i}', (x0, 0, z0), par); s.tl.append(e); a_, b_ = RAD[i], RAD[i + 1]; paint(limb(f'{name}_tm{i}', [(.05, 0, 0), (-LEN[i] * .4, 0, 0), (-LEN[i] - .015, 0, 0)], [a_, tuple((p + q) / 2 for p, q in zip(a_, b_)), b_], SK, e, seg=34, n_per=6), tc); par, x0, z0 = e, -LEN[i], .0
            for a in (-40, 40): r_ = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2; n = Vector((-.1, math.sin(R(a)) / r_[0], math.cos(R(a)) / r_[1])).normalized(); P.add(e, Vector((-LEN[i] * .5, math.sin(R(a)) * r_[0], math.cos(R(a)) * r_[1])) - n * .006, n, (1, 0, 0), .064 - .008 * i, .050 - .006 * i, .055 - .007 * i, 0, 11 + i)
            for sd in (1, -1): d = Vector((-.4, sd, .05)).normalized(); L_ = .115 - .018 * i; q = limb(f'{name}_ts{i}{sd}', [tuple(Vector((-LEN[i] * .5, a_[0] * .82 * sd, 0)) + d * k_ * L_) for k_ in (-.2, .4, .8, 1.0)], [(.045 - .006 * i, .020), (.033 - .004 * i, .016), (.014, .009), (.002, .002)], platem(), e, seg=18); paint(q, lambda p, L_=L_, y0=a_[0]: mix(C3(C['plate']), C3(C['ring']), ss(.0, 1.0, (abs(p.y) - y0 * .82) / L_)))
        s.hdl = empty(name + '_hdl', (x0, 0, 0), par); s.tl.append(s.hdl); s.tip = empty(name + '_tiptail', (0, 0, 0), s.hdl); paint(limb(name + '_tipm', [(.04, 0, 0), (-.12, 0, -.005), (-.30, 0, .0), (-.46, 0, .02)], [(.074, .066), (.052, .046), (.026, .024), (.004, .004)], SK, s.tip, seg=26), tc)
        s.han = empty(name + '_han', (0, 0, 0), s.hdl); hm = limb(name + '_hanm', [(.04, 0, 0), (-.14, 0, 0), (-.32, 0, 0), (-.46, 0, 0)], [(.076, .068), (.066, .060), (.064, .058), (.072, .062)], SK, s.han, seg=34, n_per=10); BO = C3(C['bone'])
        paint(hm, lambda p: mix(mix(S, D, .5), mix(BO, S, .35), .5 + .5 * math.sin(p.x * 95))); s.club = empty(name + '_club', (-.47, 0, 0), s.han); A_, B_, G_ = C3(C['plate']), C3(C['plate2']), C3(C['ring'])
        for i, (p, r_) in enumerate((((-.110, .135, .0), (.205, .165, .125)), ((-.110, -.135, .0), (.205, .165, .125)), ((-.285, .062, .0), (.115, .090, .092)), ((-.285, -.062, .0), (.115, .090, .092)))):       # two big lobes, two small ones at the end
            q = sphere(f'{name}_cl{i}', p, r_, platem(), s.club, 48); [setattr(v, 'co', v.co * (1 + .07 * noise.noise(v.co * 11 + Vector((i, 0, 0))) + .05 * noise.noise(v.co * 26))) for v in q.data.vertices]; paint(q, lambda p, r_=r_: mix(mix(A_, B_, ss(.1, .55, noise.noise(p * 13) + .3)), G_, .75 * ss(.35, .95, p.z / r_[2]) * ss(-.1, .3, noise.noise(p * 30) + .25)))
        s.setclub(handle, club); s.tail = s.tl[0]; s.cap = nightcap(name + '_ncap', s.head, (-.026, 0, .066), .030, (0, R(-20), 0)) if cap_ else None
        P.set(1)
    def setclub(s, handle, club): v = max(.001, handle); s.han.scale = (v, max(.001, min(1, v * 1.3)), max(.001, min(1, v * 1.3))); s.tip.scale = (max(.001, 1 - v),) * 3 if v > .02 else (1, 1, 1); s.club.scale = (max(.001, club / max(.05, min(1, v))),) * 3
    def fat(s, k, z=1.0):
        """Great Belly: widen the trunk. Plates and spikes ride along without stretching."""
        s.body.scale.y = k; s.body.scale.z = z
