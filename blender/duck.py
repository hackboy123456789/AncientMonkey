"""The duck (a mallard), his grown-up Spinosaurus form, the giant crocodile, the giant fish, and small props.
All face +x. Same green head, white ring and brown chest in every form, so he is always the same guy."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import *
import look2
from look2 import C3, mix, ss, vmat, raw, paint, scale_mat, lid_ang
from look3 import coat, blades, eyeball3, irimat

GREEN, GREEN2, RING, CHEST, CHEST2 = C3('#12804f'), C3('#0d4f4a'), C3('#f4f1e6'), C3('#7a3a22'), C3('#55271a')
GREY, PALE, BACK, BLACK, BLUE = C3('#b9bbb8'), C3('#e2e0d8'), C3('#857868'), C3('#22242b'), C3('#2f62d8')
BILL, BILL2, ORNG, ORNG2 = C3('#f2b21f'), C3('#c9821a'), C3('#f0801f'), C3('#c4560f')
MOUTH, CREAM, IVORY = C3('#9c2c40'), C3('#ead9ab'), '#f6efd8'


def skinm(): return vmat('heroskin', rough=.55, spec=.3, sheen=.1, fine=.10, fscale=420)
def hornm(): return vmat('hornv', rough=.36, spec=.5, fine=.08, fscale=260)
def scalym(): return vmat('scalyv', rough=.48, spec=.38, fine=.55, fscale=120)


def fin(name, parent, base, height, n, colfn, mat=None, nv=16, per=8, thick=.006, wave=.01, lean=0.0, sgn=1, spine=None, scallop=.07):
    """Skin stretched between n bony spines. base(u) -> Vector on the back, height(u); colfn(u, v)."""
    V_, F_, C_ = [], [], []; nu = (n - 1) * per
    P = lambda u, v: base(u) + Vector((lean * height(u) * v, wave * math.sin(u * 9 + v * 2) * v, sgn * height(u) * v))
    for i in range(nu + 1):
        u = i / nu; f = abs(math.sin(i / per * math.pi))
        for j in range(nv + 1):
            v = j / nv; V_.append(tuple(P(u, v * (1 - scallop * f)) + Vector((0, 0, 0)))); C_.append(np.array(colfn(u, v)) * (1 - .10 * f))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j; F_.append((a, a + 1, a + nv + 2, a + nv + 1))
    m = raw(name, V_, F_, C_, mat or vmat('finv', rough=.42, spec=.35, trans=.25), parent)
    if spine:
        for k in range(n):
            u = k / (n - 1); pts = [tuple(P(u, v)) for v in (0, .2, .4, .6, .8, 1.02)]
            t = tube(f'{name}_sp{k}', pts, [spine * w for w in (1.5, 1.2, 1.0, .85, .7, .35)], vmat('finv', rough=.42, spec=.35, trans=.25), parent, 8, side=(0, 1, 0))
            paint(t, lambda p, u=u: np.array(colfn(u, min(1, abs(p.z - base(u).z) / max(height(u), 1e-4)))) * .62 + .10)
    return m


def sailcol(u, v):
    """Built like the blue patch on a mallard's wing: grey-brown foot, white line, blue band, white line, dark edge."""
    c = mix(CHEST, BACK, ss(.0, .25, v)); c = mix(c, C3('#17191f'), ss(.30, .33, v)); c = mix(c, RING, ss(.35, .365, v)); c = mix(c, mix(BLUE, C3('#7a3fd0'), .5 + .5 * math.sin(u * 7)), ss(.41, .43, v))
    c = mix(c, C3('#19b3a6'), .45 * ss(.55, .7, v) * ss(.8, .7, v)); c = mix(c, RING, ss(.78, .795, v)); c = mix(c, C3('#17191f'), ss(.84, .855, v)); return c


# ------------------------------------------------------------------ head (shared by both forms)
def head(name, par, snout=0.0, jaw=4.0, both=False):
    """snout 0: duck bill. >0: crocodile snout of that length factor (1 = 'mostly face'). Returns dict of pivots."""
    SK, HR = skinm(), hornm(); out = {}
    h = par
    sk = sphere(name + '_skull', (0, 0, 0), (.056, .048, .051), SK, h, 40)
    for v in sk.data.vertices:
        x, y, z = v.co
        if x > 0: v.co = (x * 1.08, y * (1 - 2.6 * x), z * (1 - 3.0 * x) - .20 * x)
        elif z < 0: v.co = (x, y * (1 - 1.2 * z), z)                                               # round cheeks
    hc = lambda p: mix(mix(GREEN, GREEN2, ss(.0, .045, p.z)), C3('#3a2a78'), .45 * ss(-.012, -.05, p.x) * ss(-.03, .02, p.z))
    paint(sk, hc)
    coat(name + '_hc', [sk], h, hc, (-1, 0, -.35), L=.0165, W=.0064, gap=.0043, lift=5, curl=.2, seed=12, tip=.10, mat=irimat(), keep=lambda p: p.x < .040 and not (p.x > -.016 and abs(p.y) > .027 and p.z > -.010))
    NO = pbr('nostril', '#2a1a10', rough=.5)
    if not snout or both:
        bk = empty(name + '_bill', (.043, 0, -.013), h); lo = empty(name + '_billlo', (0, 0, -.006), bk); lo.rotation_euler = (0, R(jaw), 0)
        up = limb(name + '_bup', [(-.012, 0, .008), (.016, 0, .003), (.045, 0, -.007), (.074, 0, -.0065), (.088, 0, -.003)], [(.0225, .0165), (.0205, .0108), (.0245, .0066), (.0275, .0056), (.0200, .0044)], HR, bk, seg=36)
        bc = lambda p: mix(mix(BILL, C3('#ffd45c'), ss(.02, .07, p.x) * .5), BILL2, ss(-.001, -.010, p.z + .11 * p.x) * .6)
        paint(up, lambda p: C3('#3a3226') if p.x > .083 and abs(p.y) < .0085 and p.z > -.006 else bc(p))
        paint(limb(name + '_blo', [(-.010, 0, -.002), (.020, 0, -.004), (.050, 0, -.0095), (.078, 0, -.008)], [(.0185, .006), (.0170, .0050), (.0215, .0040), (.0190, .0032)], HR, lo, seg=30), lambda p: mix(BILL2, ORNG, .5) if p.z < -.002 - .09 * p.x else MOUTH)
        for sd in (1, -1): sphere(f'{name}_nos{sd}', (.026, .0092 * sd, .0085), (.0058, .0021, .0026), NO, bk, 14, rot=(0, R(16), 0))
        out['bill'], out['billjaw'] = bk, lo
        if not snout: out['jaw'] = lo
    if snout:
        L_ = .30 * snout; sn = empty(name + '_snout', (.030, 0, -.010), h); q = lambda x: x * L_ / .30
        up_ = [(-.014, .010, .046, .038), (.040, .010, .034, .028), (.110, .003, .0235, .0185), (.185, -.001, .0185, .0150), (.225, .001, .0195, .0155), (.262, .002, .0265, .0185), (.292, -.003, .0180, .0130)]
        lo_ = [(-.014, -.010, .042, .019), (.040, -.012, .031, .0145), (.110, -.012, .0205, .0110), (.185, -.013, .0160, .0095), (.225, -.014, .0180, .0100), (.262, -.014, .0235, .0110), (.284, -.012, .0140, .0080)]
        def uc(p):
            x = p.x / L_ * .30
            if p.z < -.007 + (.004 if x > .2 else 0) and abs(p.y) < .7 * np.interp(x, [r[0] for r in up_], [r[2] for r in up_]): return MOUTH
            c = mix(GREEN, BILL, ss(.012, .062, x + .5 * abs(p.y))); c = mix(c, mix(BILL2, GREEN2, .5), ss(.006, .020, p.z + .05 * x) * ss(.5, .75, noise.noise(Vector((x * 60, p.y * 90, 3))) * .5 + .62) * .75)
            c = mix(c, C3('#b86a18'), .55 * ss(.45, .9, math.sin(x * 155) * .5 + .5) * ss(.0, .012, p.z)); return mix(c, CREAM, ss(.000, -.010, p.z) * .55)
        up = limb(name + '_sup', [(q(x), 0, z) for x, z, _, _ in up_], [(a, c) for _, _, a, c in up_], scalym(), sn, seg=34, n_per=8); paint(up, uc)
        jw = empty(name + '_jaw', (0, 0, -.012), sn); jw.rotation_euler = (0, R(jaw), 0)
        paint(limb(name + '_slo', [(q(x), 0, z) for x, z, _, _ in lo_], [(a, c) for _, _, a, c in lo_], scalym(), jw, seg=30, n_per=8), lambda p: MOUTH if p.z > -.006 and abs(p.y) < .02 else mix(mix(BILL, CREAM, ss(-.008, -.022, p.z) * .8), GREEN, ss(.05, .01, p.x / L_ * .30)))
        TG = pbr('tonguep', '#ef8d99', rough=.35, spec=.5); limb(name + '_tong', [(q(.01), 0, -.001), (q(.10), 0, -.001), (q(.17), 0, -.003)], [(.018, .005), (.013, .0045), (.008, .003)], TG, jw, seg=18)
        IV = pbr('toothiv', IVORY, rough=.28, spec=.55); rng = random.Random(3)
        X = [r[0] for r in up_]
        for sd in (1, -1):
            for k in range(13):                                                                    # straight cones, longest in the round tip
                x = .040 + .0192 * k; y = float(np.interp(x, X, [r[2] for r in up_])) * .84; z = float(np.interp(x, X, [r[1] - r[3] for r in up_])); big = 1.0 + .75 * math.exp(-((x - .258) / .022) ** 2) + .35 * math.exp(-((x - .10) / .03) ** 2)
                ln = .0175 * big * rng.uniform(.88, 1.1); cone(f'{name}_tu{sd}{k}', .0047 * big ** .6, .0005, ln, (q(x), y * sd, z + .0085), IV, sn, 12, rot=(R(180 - 12 * sd), R(rng.uniform(-5, 5)), 0))
                x2 = x + .0096
                if x2 < .272:
                    y2 = float(np.interp(x2, [r[0] for r in lo_], [r[2] for r in lo_])) * .86; big = 1 + .6 * math.exp(-((x2 - .262) / .02) ** 2); cone(f'{name}_tl{sd}{k}', .0040 * big ** .6, .0004, .0145 * big * rng.uniform(.88, 1.1), (q(x2), y2 * sd, float(np.interp(x2, [r[0] for r in lo_], [r[1] + r[3] for r in lo_])) - .0045), IV, jw, 10, rot=(R(-14 * sd), 0, 0))
            sphere(f'{name}_nos{sd}', (q(.128), .0150 * sd, .0155), (.0075, .0030, .0036), NO, sn, 14, rot=(R(-25 * sd), 0, 0))
        out['snout'], out['jaw'] = sn, jw; CO, CW = pbr('tcone', '#ff6a13', rough=.4, spec=.4), pbr('tconew', '#fbfbf6', rough=.5); out['cones'] = []          # the traffic-cone gag, hidden until asked for
        for sd in (1, -1):
            for k in range(6):
                x = .075 + .036 * k; e = empty(f'{name}_tc{sd}{k}', (q(x), float(np.interp(x, [r[0] for r in lo_], [r[2] for r in lo_])) * .80 * sd, -.001), jw); e.scale = (.001,) * 3; h_ = .040
                box(e.name + 'b', (.024, .024, .003), (0, 0, .0015), CO, e); cone(e.name + 'c', .0095, .0022, h_, (0, 0, .002), CO, e, 18); cone(e.name + 'w', .0073, .0052, h_ * .26, (0, 0, .002 + h_ * .36), CW, e, 18); out['cones'].append(e)
    LID = pbr(name + '_lidm', '#0f5a3f', rough=.5, spec=.35); out['gaze'], out['lids'], out['eyes'] = [], [], []
    for sd in (1, -1):
        e = empty(f'{name}_eye{sd}', (.0130, .0325 * sd, .0190), h); e.scale = (1.28,) * 3
        g, lid = eyeball3(e.name, e, .0208, sd, '#a3561b', LID, pbr(name + '_eyering', '#0b3a2c', rough=.5, spec=.35)); out['gaze'].append(g); out['lids'].append(lid); out['eyes'].append(e)
    return out


class Look:
    """Small helpers both forms share."""
    def lid(s, v, w=None):
        for o, k in zip(s.hd['lids'], (v, v if w is None else w)): o.rotation_euler = (0, R(float(lid_ang(k))), 0)
    def look(s, yaw=0, pitch=0, cross=0):
        for g, sd in zip(s.hd['gaze'], (1, -1)): g.rotation_euler = (0, R(pitch), R(yaw - cross * sd))
    def pose(s, neck=(0, 0, 0), head=(0, 0, 0)):
        s.neck.rotation_euler = [R(a) for a in neck]; s.head.rotation_euler = [R(a) for a in head]


def webfoot(name, par, size=1.0, claws=False):
    """Orange webbed foot: three toes with skin between them, one small toe behind."""
    LEG = vmat('heroleg', rough=.5, spec=.35, fine=.35, fscale=170); ft = empty(name, (0, 0, 0), par); s = size
    A, LN = (-.58, 0, .58), (.056, .062, .056); tip = [Vector((math.cos(a) * l * s, math.sin(a) * l * s, .002 * s)) for a, l in zip(A, LN)]
    paint(sphere(name + '_pad', (0, 0, .004 * s), (.013 * s, .012 * s, .008 * s), LEG, ft, 18), lambda p: ORNG)
    for k, t in enumerate(tip + [Vector((-.022 * s, 0, .002 * s))]):
        o = limb(f'{name}_t{k}', [(0, 0, .005 * s), tuple(t * .5 + Vector((0, 0, .0035 * s))), tuple(t)], [.0066 * s, .0058 * s, .0040 * s], LEG, ft, seg=12); paint(o, lambda p, t=t: mix(ORNG, ORNG2, .45 * (math.sin(p.dot(t.normalized()) * 700 / s) * .5 + .5)))
        D_ = t.normalized(); tube(f'{name}_n{k}', [tuple(t + D_ * (.010 * s * u) + Vector((0, 0, .002 * s * math.sin(3 * u)))) for u in (-.3, .2, .6, 1)], [.0036 * s, .0032 * s, .002 * s, .0004 * s], pbr('nail', '#2a211b', rough=.3, spec=.5), ft, 8)
    V_, F_, C_ = [], [], []
    for a, b in ((0, 1), (1, 2)):
        i0 = len(V_); n = 10; m = 6
        for i in range(n + 1):
            u = i / n; d = tip[a].lerp(tip[b], u); d = d * (1 - .20 * math.sin(math.pi * u))
            for j in range(m + 1): v = j / m; V_.append(tuple(d * v + Vector((0, 0, (.0045 - .002 * v + .002 * math.sin(math.pi * u) * v) * s)))); C_.append(mix(ORNG2, ORNG, .35 + .5 * v))
        F_ += [(i0 + i * (m + 1) + j, i0 + i * (m + 1) + j + 1, i0 + (i + 1) * (m + 1) + j + 1, i0 + (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
    raw(name + '_web', V_, F_, C_, LEG, ft); return ft


# ------------------------------------------------------------------ small duck, may already own a snout / tail / sail
class Duck(Look):
    def __init__(s, name='dk', loc=(0, 0, 0), heading=0, snout=0.0, tail=0.0, sail=0.0, jaw=4.0, scale=1.0, both=False):
        SK = skinm(); s.name = name; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, .145), s.root)
        def field(p):
            c = mix(GREY, PALE, ss(-.01, -.07, p.z)); c = mix(c, BACK, ss(.045, .085, p.z) * ss(.09, .03, p.x)); c = mix(c, c * .86, ss(.3, .8, math.sin((p.x + .4 * p.z) * 330) * .5 + .5) * ss(-.05, .0, p.z) * .7)
            c = mix(c, BLACK, ss(-.135, -.165, p.x)); c = mix(c, CHEST, ss(.050, .078, p.x + .30 * p.z)); n = p.z - .25 * (p.x - .11)
            c = mix(c, CHEST2, ss(.050, .075, n) * ss(.06, .09, p.x)); c = mix(c, RING, ss(.094, .098, n) * ss(.05, .08, p.x)); return mix(c, mix(GREEN, GREEN2, .3), ss(.110, .114, n) * ss(.05, .08, p.x))
        s.field = field
        tor = limb(name + '_torso', [(-.215, 0, .062), (-.165, 0, .034), (-.08, 0, .010), (.02, 0, .004), (.095, 0, .022), (.128, 0, .062)], [(.018, .016), (.062, .050), (.104, .083), (.112, .094), (.088, .080), (.056, .054)], SK, b, seg=44); paint(tor, field)
        coat(name + '_bc', [tor], b, field, lambda p: (-1, 0, -.75 if p.x > .05 else -.12), L=.029, W=.0135, gap=.0080, lift=7, curl=.13, seed=2, edge=.14)
        # wings: brown-grey with the blue patch
        s.wings = []
        for sd in (1, -1):
            w = empty(f'{name}_wing{sd}', (.035, .085 * sd, .050), b); core = sphere(w.name + '_m', (0, 0, 0), (.100, .017, .046), SK, w, 24)
            for v in core.data.vertices: x, y, z = v.co; v.co = (x - .050, y + sd * (.042 - .9 * (x + .01) ** 2 - 2.6 * z * z), z - .012 - .02 * x)
            core.data.update()
            def wc(p):
                u = p.x + .25 * p.z; c = mix(BACK, GREY, ss(.0, -.035, p.z) * .55); k = ss(.004, -.004, p.z + .004)
                c = mix(c, RING, k * ss(.032, .029, abs(u + .100))); return mix(c, BLUE, k * ss(.024, .021, abs(u + .100)))
            paint(core, wc); coat(w.name + '_cov', [core], w, wc, (-1, 0, -.05), L=.027, W=.0135, gap=.0078, lift=6, curl=.2, seed=5 + sd, edge=.18)
            blades(w.name + '_prim', w, [((-.095 + .008 * k, sd * (.034 - .0016 * k), -.026 + .009 * k), (-1, -.16 * sd, .10 + .05 * k), (0, sd, .05), .098 - .007 * k, .022, lambda t, k=k: mix(mix(BACK, BLACK, .35), BLACK, ss(.3, .9, t) * .7)) for k in range(6)]); s.wings.append(w)
        # rump: white fan + the two famous curls
        s.fan = empty(name + '_fan', (-.195, 0, .058), b)
        if not tail or both:
            blades(name + '_fan_m', s.fan, [((-.005, .004 * k, -.002 * abs(k)), (-math.cos(R(9 * k)), math.sin(R(9 * k)), .22), (0, 0, 1), .085 - .004 * abs(k), .024, lambda t: mix(PALE, GREY, t * .5)) for k in sorted(range(-4, 5), key=lambda q: -abs(q))])
            for sd in (1, -1):
                a0 = [(-.004 - .030 * math.sin(a), .010 * sd, .012 + .022 - .024 * math.cos(a)) for a in [i / 15 * R(300) for i in range(16)]]
                paint(tube(f'{name}_curl{sd}', a0, [(.0055 * (1 - i / 17), .0030 * (1 - i / 20)) for i in range(16)], SK, s.fan, 10, side=(0, 1, 0)), lambda p: BLACK)
        # neck + head
        s.neck = empty(name + '_neck', (.108, 0, .052), b); off = Vector((.108, 0, .052)); nf = lambda p: field(p + off)
        nk = limb(name + '_neckm', [(-.030, 0, -.035), (.004, 0, .000), (.026, 0, .055), (.030, 0, .110)], [(.058, .058), (.056, .055), (.038, .038), (.037, .036)], SK, s.neck, seg=40, n_per=9); paint(nk, nf)
        coat(name + '_nc', [nk], s.neck, nf, lambda p: (-.30 if p.x < .02 else .1, 0, -1), L=.026, W=.0085, gap=.0058, lift=7, curl=.14, seed=9, keep=lambda p: p.z < .118, tip=.10, mat=irimat())
        s.head = empty(name + '_head', (.040, 0, .138), s.neck); s.hd = head(name, s.head, snout, jaw, both); s.bz = .145
        # legs
        s.legs = {}
        for sd in (1, -1):
            pv = empty(f'{name}_leg{sd}', (-.005, .045 * sd, .098), s.root); th = limb(pv.name + '_th', [(0, 0, .015), (0, 0, -.018), (.002, 0, -.038)], [(.040, .034), (.034, .029), (.015, .014)], SK, pv, seg=22); tc = lambda p: mix(GREY, PALE, .5); paint(th, tc)
            coat(pv.name + '_tc', [th], pv, tc, (-.25, 0, -1), L=.022, W=.010, gap=.0068, lift=9, curl=.1, seed=40 + sd, edge=.12)
            LEG = vmat('heroleg', rough=.5, spec=.35, fine=.35, fscale=170); paint(tube(pv.name + '_sh', [(.002, 0, -.030 - .0052 * i) for i in range(13)], [.0098 * (1.07 if i % 2 else .95) for i in range(13)], LEG, pv, 14), lambda p: mix(ORNG, ORNG2, .4 * (math.sin(p.z * 1100) * .5 + .5)))
            ft = webfoot(pv.name + '_ft', pv, 1.12); ft.location = (.004, 0, -.097); s.legs[sd] = (pv, ft)
        if tail: s.tail = paddle(name, b, (-.17, 0, .035), .46 * tail, .058, .11)
        if sail:
            zb = lambda x: .004 + float(np.interp(x, (-.18, -.08, .02, .10), (.080, .088, .092, .082)))
            s.sail = empty(name + '_sail', (0, 0, 0), b); fin(name + '_sail_m', s.sail, lambda u: Vector((-.165 + .255 * u, 0, zb(-.165 + .255 * u) - .012)), lambda u: .185 * sail * (.30 + .70 * math.sin(math.pi * min(1, max(0, (u + .10) / 1.16))) ** .8), 11, sailcol, spine=.0036, lean=-.06, wave=.004)


def paddle(name, par, loc, L, r, H):
    """Long deep tail: thin tall fin above and below, striped."""
    t = empty(name + '_tail', loc, par); SM = scalym(); z = lambda x: -.05 * math.sin(math.pi * x / L) * L * 1.2 + .10 * L * (x / L) ** 2
    pts = [(-L * u, 0, z(L * u)) for u in (0, .2, .45, .7, 1)]; stripe = lambda x: ss(.35, .6, math.sin(x / L * 34) * .5 + .5)
    paint(limb(name + '_tailm', [(.04, 0, .0)] + pts, [(r * 1.05, r * 1.05)] + [(r * a, r * c) for a, c in ((.95, 1), (.66, .78), (.40, .52), (.24, .32), (.07, .09))], SM, t, seg=26), lambda p: mix(mix(GREY, PALE, ss(.0, -.03, p.z - z(-p.x))), mix(BLACK, GREEN2, .4), max(.75 * stripe(-p.x), ss(.02, -.03, p.x + .03) * ss(.05, .0, -p.x) * .8) * ss(-.03, .01, p.z - z(-p.x))))
    col = lambda u, v: mix(mix(mix(GREEN2, C3('#19a08f'), u), BLACK, .55 * stripe(u * L)), mix(BLUE, RING, .15), ss(.62, .70, v) * ss(.95, .88, v)) if v < .95 else BLACK
    h = lambda u: H * (.10 + .90 * math.sin(math.pi * min(1, .08 + .86 * u)) ** 1.1) * (1 if u < .97 else .7)
    fin(name + '_tft', t, lambda u: Vector((-L * (.05 + .95 * u), 0, z(L * (.05 + .95 * u)))), h, 17, col, spine=.0028 * L / .46, lean=-.35, wave=.02 * L, scallop=.05); fin(name + '_tfb', t, lambda u: Vector((-L * (.12 + .88 * u), 0, z(L * (.12 + .88 * u)))), lambda u: h(u) * .72, 15, col, spine=.0024 * L / .46, lean=-.35, wave=.02 * L, sgn=-1, scallop=.05)
    return t


# ------------------------------------------------------------------ the giant: one unit is about five metres
class Spino(Look):
    def __init__(s, name='sp', loc=(0, 0, 0), heading=0, jaw=4.0, scale=1.0):
        SK, SM = skinm(), scalym(); s.name = name; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, .50), s.root)
        def field(p):
            c = mix(GREY, PALE, ss(-.02, -.18, p.z)); c = mix(c, BACK, ss(.05, .18, p.z) * .9); c = mix(c, c * .80, ss(.35, .75, math.sin(p.x * 34 + 2.2 * math.sin(p.z * 9)) * .5 + .5) * ss(-.1, .08, p.z)); c = mix(c, CHEST, ss(.36, .50, p.x + .25 * p.z))
            n = p.x * .75 + p.z * .66; c = mix(c, CHEST2, ss(.62, .70, n)); c = mix(c, RING, ss(.725, .735, n)); return mix(c, mix(GREEN, GREEN2, .3), ss(.785, .795, n))
        tor = limb(name + '_torso', [(-.46, 0, .02), (-.22, 0, .02), (.05, 0, .0), (.32, 0, .0), (.54, 0, .06), (.70, 0, .19), (.79, 0, .36), (.86, 0, .50)], [(.10, .125), (.165, .195), (.205, .235), (.190, .215), (.135, .155), (.095, .105), (.072, .078), (.062, .064)], SK, b, seg=48, n_per=8); paint(tor, field)
        coat(name + '_bc', [tor], b, field, lambda p: (-1, 0, -.35) if p.x < .5 else (-.6, 0, -1), L=.072, W=.034, gap=.0195, lift=6, curl=.35, seed=2, edge=.16, keep=lambda p: p.x < .85)
        s.neck = empty(name + '_neck', (.84, 0, .47), b); s.head = empty(name + '_head', (.045, 0, .085), s.neck); s.head.scale = (1.72,) * 3; s.hd = head(name, s.head, 1.0, jaw); s.bz = .50
        s.tail = paddle(name, b, (-.42, 0, .02), 1.40, .135, .27)
        zb = lambda x: float(np.interp(x, (-.46, -.22, .05, .32, .54), (.13, .20, .225, .205, .205)))
        fin(name + '_sail_m', b, lambda u: Vector((-.40 + .90 * u, 0, zb(-.40 + .90 * u) - .03)), lambda u: .50 * (.22 + .78 * math.sin(math.pi * min(1, max(0, (u + .08) / 1.13))) ** .75), 15, sailcol, spine=.0105, lean=-.05, wave=.016, per=10, nv=26)
        LEG = vmat('heroleg', rough=.5, spec=.35, fine=.35, fscale=170); s.legs, s.arms = {}, []
        for sd in (1, -1):
            pv = empty(f'{name}_leg{sd}', (-.16, .125 * sd, .47), s.root); fw = .10 * sd; tc = lambda p: mix(GREY, BACK, .35)
            th = limb(pv.name + '_th', [(0, 0, .04), (.05, .02 * sd, -.10), (.07, .02 * sd, -.21)], [(.105, .125), (.090, .100), (.048, .050)], SK, pv, seg=26); paint(th, tc); coat(pv.name + '_tc', [th], pv, tc, (-.3, 0, -1), L=.065, W=.030, gap=.019, lift=7, curl=.3, seed=40 + sd, edge=.12)
            paint(limb(pv.name + '_sh', [(.07, .02 * sd, -.19), (-.01, .02 * sd, -.33), (.02, .02 * sd, -.44)], [.046, .034, .031], LEG, pv, seg=20), lambda p: mix(ORNG, ORNG2, .5 * (math.sin(p.z * 210) * .5 + .5)))
            ft = webfoot(pv.name + '_ft', pv, 3.6); ft.location = (.03, .02 * sd, -.462); s.legs[sd] = (pv, ft)
            a = empty(f'{name}_arm{sd}', (.44, .125 * sd, .02), b); m = limb(a.name + '_m', [(-.03, -.02 * sd, .03), (.0, .01 * sd, -.05), (.03, .03 * sd, -.17), (.11, .03 * sd, -.25)], [.062, .058, .040, .030], SK, a, seg=22); ac = lambda p: mix(CHEST, BACK, ss(-.02, -.12, p.z)); paint(m, ac)
            coat(a.name + '_c', [m], a, ac, (.2, 0, -1), L=.050, W=.022, gap=.015, lift=7, curl=.3, seed=30 + sd, edge=.15, keep=lambda p: p.z > -.20)
            blades(a.name + '_q', a, [((.0 + .016 * k, .035 * sd, -.05 - .032 * k), (-.75, .25 * sd, -.75), (0, sd, .1), .19 - .012 * k, .052, lambda t: mix(mix(mix(BACK, BLACK, .3), RING, ss(.44, .47, t)), BLUE, ss(.52, .55, t)) if t < .84 else (RING if t < .92 else BLACK)) for k in range(6)], flat=.08)
            for k, dy in enumerate((-.026, 0, .026)):
                y = .03 * sd + dy; paint(limb(f'{a.name}_f{k}', [(.10, .03 * sd + dy * .5, -.245), (.155, y, -.272), (.185, y, -.300)], [.0185, .0165, .0145], LEG, a, seg=12), lambda p: mix(ORNG, ORNG2, .4 * (math.sin(p.x * 260) * .5 + .5)))
                tube(f'{a.name}_n{k}', [tuple(p) for p in curve_pts((.180, y, -.295), (.205, y, -.385), bend=(.030, 0, .012), n=9)], [.0145 * (1 - i / 8.6) + .0008 for i in range(9)], pbr('nail', '#2a211b', rough=.3, spec=.5), a, 12, side=(0, 1, 0))
            s.arms.append(a)


# ------------------------------------------------------------------ giant crocodile
def jawmesh(name, st, up, mat, par, colfn, bumps=.0, seg=30):
    """One jaw: rounded outside, flat inside. st = [(x, half width, thickness, z of the flat side)], up=+1 upper jaw, -1 lower."""
    xs = [s[0] for s in st]; n = 70; V_, F_, C_ = [], [], []; m = seg + 12
    for i in range(n + 1):
        t = i / n; x = xs[0] + (xs[-1] - xs[0]) * t; w, h, z = [float(np.interp(x, xs, [s[k] for s in st])) for k in (1, 2, 3)]; e = math.sqrt(max(0, 1 - max(0, (t - .93) / .07) ** 2)); w *= .15 + .85 * e; h *= .25 + .75 * e
        for j in range(seg):
            a = j / (seg - 1) * math.pi; y, zz = math.cos(a) * w, math.sin(a) ** .8 * h; b = bumps * max(0, noise.noise(Vector((x * 13, y * 15, up)))) * math.sin(a); V_.append((x, y, z + up * (zz + b))); C_.append(colfn(x, y / max(w, 1e-4), math.sin(a), False))
        for j in range(12): y = -w + 2 * w * (j + 1) / 13; V_.append((x, y * .97, z + up * h * .16 * (1 - (y / w) ** 2))); C_.append(colfn(x, y / w, 0, True))
    F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [tuple(range(m)), tuple(n * m + j for j in range(m))]
    o = raw(name, V_, F_, C_, mat, par); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def tint(o, fn):
    """Vertex colours of a finished mesh from its own points."""
    me = o.data; at = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for v, c in zip(me.vertices, at.data): c.color = (*fn(v.co), 1)


class Croc:
    """Head 1.25 long, hinge at the origin of .head, faces +x. gape in degrees (upper jaw takes most of it)."""
    def __init__(s, name='cr', loc=(0, 0, 0), heading=0, gape=30, scale=1.0, lower=6, teeth=1.0, wide=1.0):
        HD = vmat('crochide', rough=.42, spec=.5, fine=.9, fscale=36); IN = vmat('crocmouth', rough=.30, spec=.55, fine=.2, fscale=30); IV = vmat('crocivory2', rough=.26, spec=.6, fine=.15, fscale=60); GM = pbr('crocgum', '#b8505c', rough=.3, spec=.6); I1, I2, I3 = C3('#fff6df'), C3('#e9cf94'), C3('#b98f55')
        O1, O2, O3 = C3('#5d6b3a'), C3('#38442a'), C3('#cfc08c'); PINK, PINK2 = C3('#d9808a'), C3('#a93c4e')
        s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale, scale * wide, scale); s.head = h = empty(name + '_head', (0, 0, 0), s.root); s.upper = u = empty(name + '_upper', (0, 0, .02), h); s.lower = lo = empty(name + '_lower', (0, 0, -.02), h)
        u.rotation_euler = (0, R(-gape), 0); lo.rotation_euler = (0, R(lower), 0)
        def cu(x, y, a, inn):
            if inn: return mix(PINK, PINK2, min(1, ss(.45, .0, x) * .7 + .55 * ss(.35, .95, abs(math.sin(x * 26 + 2.2 * abs(y))))))
            c = mix(O1, O2, ss(-.1, .4, noise.noise(Vector((x * 7, y * 2.2, a * 3)))) * .8 + .2 * a); return mix(c, O3, ss(.42, .10, a) * .85)
        def cl(x, y, a, inn): return mix(PINK, PINK2, ss(.5, 0, x)) if inn else mix(O3, O1, ss(.75, .30, a) * .7)
        su = [(-.12, .30, .23, 0), (.12, .29, .235, 0), (.30, .225, .17, .0), (.55, .165, .115, 0), (.80, .140, .095, .0), (1.02, .150, .105, 0), (1.14, .165, .115, 0), (1.25, .130, .085, 0)]
        sl = [(-.12, .29, .15, 0), (.12, .28, .15, 0), (.30, .215, .115, 0), (.55, .155, .085, 0), (.80, .128, .070, 0), (1.02, .135, .075, 0), (1.12, .145, .080, 0), (1.21, .105, .055, 0)]
        jawmesh(name + '_up', su, 1, HD, u, cu, .030); jawmesh(name + '_lo', sl, -1, HD, lo, cl, .008)
        limb(name + '_tongue', [(-.05, 0, .01), (.35, 0, .035), (.75, 0, .030), (.92, 0, .020)], [(.17, .035), (.125, .040), (.085, .030), (.045, .016)], pbr('croctongue', '#e58d95', rough=.28, spec=.55), lo, seg=26); sphere(name + '_throat', (-.02, 0, .0), (.10, .25, .20), pbr('throat', '#4a0f1c', rough=.5), h, 24)
        rng = random.Random(5)
        for st, sg, par, nn in ((su, 1, u, 11), (sl, -1, lo, 10)):
            X = [q[0] for q in st]
            for sd in (1, -1):
                for k in range(nn):
                    x = .20 + (st[-1][0] - .24) * k / (nn - 1); y = float(np.interp(x, X, [q[1] for q in st])) * (.90 if x < st[-1][0] - .06 else .55); big = (.62 + .46 * k / (nn - 1) + .9 * math.exp(-((x - 1.10) / .06) ** 2) + .75 * math.exp(-((x - .42) / .06) ** 2)) * rng.uniform(.75, 1.15); ln = .098 * big * teeth; big *= teeth * 1.12
                    pts = [(0, 0, sg * .02), (0, 0, -sg * ln * .35), (.004, -.004 * sd, -sg * ln * .7), (.012, -.012 * sd, -sg * ln)]; tube(f'{name}_t{sg}{sd}{k}', [(x + p[0], y * sd + p[1], p[2]) for p in pts], [.021 * big ** .55, .019 * big ** .55, .012 * big ** .55, .0012], IV, par, 14, side=(0, 1, 0)); tint(bpy.data.objects[f'{name}_t{sg}{sd}{k}'], lambda p, z0=-sg * ln, w=random.Random(k * 7 + sd): mix(mix(I3, I2, ss(-.10, .12, p.z / z0)), I1, ss(.10, .52, p.z / z0))); sphere(f'{name}_g{sg}{sd}{k}', (x, y * sd, sg * .010), (.027 * big ** .5, .025 * big ** .5, .017), GM, par, 14)
        for sd in (1, -1):                                                                          # eye towers, slit pupils, heavy angry brow
            sphere(f'{name}_tow{sd}', (.10, .155 * sd, .205), (.115, .080, .075), pbr('crocbrow', '#4a5630', rough=.45, spec=.45), u, 24); e = empty(f'{name}_eye{sd}', (.135, .185 * sd, .240), u); sphere(e.name + '_w', (0, 0, 0), (.060,) * 3, pbr('croceye', '#f1c232', rough=.10, spec=.8, emit='#f1a512', emit_s=.35), e, 30)
            d = Vector((.86, .50 * sd, .10)); look2.cap(e.name + '_p', .0612, d, 23, pbr('crocpup', '#0a0806', rough=.08, spec=.8), e).scale = (1, 1, 1); p_ = bpy.data.objects[e.name + '_p']
            for v in p_.data.vertices: q = v.co.normalized(); t = q - d.normalized() * q.dot(d.normalized()); side = Vector((-d.y, d.x, 0)).normalized(); v.co = (d.normalized() * q.dot(d.normalized()) + t - side * t.dot(side) * .62).normalized() * .0614
            look2.cap(e.name + '_g', .0630, d + Vector((.0, -.1 * sd, .38)), 7, emission('eye_hl2', '#ffffff', 2.2), e, 14, 3); lid = look2.cap(e.name + '_lid', .0650, (-.35, .1 * sd, .95), 72, pbr('crocbrow', '#4a5630', rough=.45, spec=.45), e, 32, 10)
            sphere(f'{name}_nos{sd}', (1.17, .055 * sd, .105), (.045, .036, .032), pbr('crocbrow', '#4a5630', rough=.45, spec=.45), u, 18); sphere(f'{name}_noh{sd}', (1.185, .060 * sd, .128), (.020, .015, .012), pbr('nostril', '#2a1a10', rough=.5), u, 14)
        s.body = empty(name + '_bd', (0, 0, 0), s.root); s.eyes = [bpy.data.objects[f'{name}_eye{q}'] for q in (1, -1)]; s.brow = [bpy.data.objects[f'{name}_eye{q}_lid'] for q in (1, -1)]; BM = scale_mat('crocbody', '#56633a', cells=11)                                                                  # long back with two rows of plates
        prof = [(-.05, .27, .20), (-.5, .36, .27), (-1.1, .42, .30), (-1.8, .36, .27), (-2.5, .22, .20), (-3.3, .10, .14), (-4.1, .02, .04)]; limb(name + '_trunk', [(x, 0, -.04) for x, _, _ in prof], [(a, c) for _, a, c in prof], BM, s.body, seg=34, n_per=8)
        for k in range(34):
            x = -.30 - .108 * k; w, z = [float(np.interp(-x, [-q[0] for q in prof], [q[j] for q in prof])) for j in (1, 2)]
            for sd in ((1, -1) if x > -2.7 else (0,)):
                hh = .085 * (1 if sd else 1.5) * min(1, .5 + k / 12); o = cone(f'{name}_pl{k}{sd}', .050, .004, hh, (x, w * .30 * sd, -.05 + z * (.95 if sd else 1.0)), pbr('crocplate', '#3b4529', rough=.5, spec=.4), s.body, 8, rot=(R(-10 * sd), R(-28), 0)); o.scale = (1.25, .5, 1)


# ------------------------------------------------------------------ fish as long as a car (a giant coelacanth)
class Fish:
    def __init__(s, name='fi', loc=(0, 0, 0), heading=0, scale=1.0, fine=1):
        B1, B2, W_ = C3('#3f6f8f'), C3('#1f3f5f'), C3('#cfe0dc'); HM = vmat('fishskin', rough=.30, spec=.6, fine=.5, fscale=60); FM = vmat('finv', rough=.42, spec=.35, trans=.25)
        s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; pr = [(-.95, .02, .16), (-.70, .06, .19), (-.35, .13, .25), (.05, .18, .30), (.40, .19, .29), (.66, .15, .22), (.82, .09, .13)]
        def col(p):
            c = mix(B1, B2, ss(-.05, .2, p.z)); c = mix(c, W_, ss(-.06, -.24, p.z) * .8); sc = math.sin(p.x * 62 + (int(p.z * 24 + 40) % 2) * math.pi) * math.sin(p.z * 75); c = mix(c, c * 1.35, ss(.1, .8, sc) * ss(.45, .35, p.x) * .7)
            k = noise.cell(Vector((p.x * 7, p.z * 8, 2 if p.y > 0 else 5))); d = noise.noise(Vector((p.x * 9, p.y * 6, p.z * 10))); return mix(c, W_, ss(.30, .38, d) * .75)
        paint(limb(name + '_b', [(x, 0, 0) for x, _, _ in pr], [(a, c) for _, a, c in pr], HM, s.root, seg=56 * fine, n_per=14 * fine), col)
        fc = lambda u, v: mix(mix(B1, B2, .4), C3('#e2a13a'), ss(.55, 1, v) * .8)
        def pf(nm, loc, rot, L, W):
            e = empty(f'{name}_{nm}', loc, s.root, rot=[R(a) for a in rot]); paint(limb(e.name + '_l', [(0, 0, 0), (0, 0, L * .30), (0, 0, L * .5)], [(.030, W * .28), (.026, W * .24), (.010, W * .10)], HM, e, seg=14), lambda p: mix(B1, B2, .4))
            V_, F_, C_ = [(0, 0, L * .2)], [], [fc(0, 0)]; n = 26
            for i in range(n + 1): a = R(-62 + 124 * i / n); r = L * (.62 + .38 * math.cos(a * .9)) * (1 - .05 * (i % 2)); V_ += [(W * math.sin(a) * r / L * .55, .004 * math.sin(i * 2), L * .2 + r * .5 * math.cos(a)), (W * math.sin(a) * r / L * 1.05, .010 * math.sin(i * 2), L * .2 + r * math.cos(a))]; C_ += [fc(0, .5), fc(0, 1)]
            for i in range(n): q = 1 + 2 * i; F_ += [(0, q, q + 2), (q, q + 1, q + 3, q + 2)]
            raw(e.name + '_m', V_, F_, C_, FM, e); return e
        pf('d1', (.12, 0, .26), (0, -28, 0), .26, .26); pf('d2', (-.42, 0, .20), (0, -38, 0), .26, .22); pf('an', (-.45, 0, -.18), (0, -142, 0), .25, .22); pf('tail', (-.82, 0, 0), (0, -90, 0), .34, .44)
        s.fins = [pf(f'pc{sd}', (.38, .15 * sd, -.12), (-118 * sd, -30, 0), .32, .24) for sd in (1, -1)] + [pf(f'pv{sd}', (-.05, .10 * sd, -.24), (-140 * sd, -30, 0), .24, .20) for sd in (1, -1)]
        s.mouth = limb(name + '_lip', [(.70, .115, -.075), (.80, .07, -.060), (.865, 0, -.050), (.80, -.07, -.060), (.70, -.115, -.075)], [.017] * 5, pbr('fishlip', '#d9a5a0', rough=.35, spec=.5), s.root, seg=12)
        for sd in (1, -1):
            e = empty(f'{name}_eye{sd}', (.60, .135 * sd, .075), s.root); g, l = look2.eyeball(e.name, e, .062, sd, '#e7b53a', pbr('fishlid', '#2d5571', rough=.35, spec=.5), turn=62); l.rotation_euler = (0, R(float(lid_ang(.42))), 0); sphere(f'{name}_gill{sd}', (.33, .165 * sd, -.02), (.10, .035, .17), HM, s.root, 24); paint(bpy.data.objects[f'{name}_gill{sd}'], lambda p: mix(B1, B2, .3 + .5 * ss(.0, -.09, p.x)))


# ------------------------------------------------------------------ props
def ring(name, par, loc, R_=.14, r=.040, rot=(0, 0, 0)):
    """Striped rubber ring."""
    V_, F_, C_ = [], [], []; n, m = 96, 24
    for i in range(n):
        a = i / n * math.tau; c = C3('#e8372c') if (i * 8 // n) % 2 else C3('#fbf7ee')
        for j in range(m): b = j / m * math.tau; V_.append(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b))); C_.append(c)
    F_ = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
    o = raw(name, V_, F_, C_, vmat('rubber', rough=.22, spec=.6), par); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o


# ------------------------------------------------------------------ bones: hang on the same pivots, so they move with him. shape key 'thick'
def skeleton(d, mat, big=False, thick=0.0, sail=1.0, tail=1.0, snout=.9):
    n = d.name; out = []; k_ = 1.0 if big else .33
    def bone(nm, pts, r, par, seg=10):
        o = tube(f'{n}_B{nm}', [tuple(p) for p in pts], [r * (1.35 if i in (0, len(pts) - 1) else .9) for i in range(len(pts))], mat, par, seg); o.shape_key_add(name='Basis'); kb = o.shape_key_add(name='thick'); me = o.data
        for v, q in zip(me.vertices, kb.data): q.co = v.co + v.normal * r * 1.35
        kb.value = thick; out.append(o); return o
    b = d.body; r0 = .021 * k_
    if big: sp = [(-.46, 0, .06), (-.22, 0, .12), (.05, 0, .12), (.32, 0, .11), (.54, 0, .14), (.70, 0, .24), (.79, 0, .38), (.88, 0, .53)]; ribs = [(x, .145, .20, .11) for x in np.linspace(-.10, .52, 9)]; L_, H_, tz, tx = 1.40, .50, .02, -.42
    else: sp = [(-.17, 0, .042), (-.08, 0, .050), (.02, 0, .050), (.10, 0, .058)]; ribs = [(x, .068, .060, .046) for x in np.linspace(-.075, .085, 8)]; L_, H_, tz, tx = .46 * tail, .185 * sail, .035, -.17
    cp = catmull(sp, 7); bone('spine', cp, r0 * 1.2, b, 12)
    for i, p in enumerate(cp[::2]): out.append(sphere(f'{n}_Bv{i}', tuple(p), (r0 * 1.1, r0 * 1.75, r0 * 1.75), mat, b, 12))
    for i, (x, ry, rz, z0) in enumerate(ribs):
        for sd in (1, -1): a_ = [R(80 - 150 * j / 9) for j in range(10)]; bone(f'rib{i}{sd}', [(x - .25 * rz * j / 9, math.cos(a) * ry * sd, z0 - rz * .95 + math.sin(a) * rz) for j, a in enumerate(a_)], r0 * .55, b, 8)
    if tail:
        zt = lambda x: -.05 * math.sin(math.pi * x / L_) * L_ * 1.2 + .10 * L_ * (x / L_) ** 2; m = 17
        for i in range(m):
            u = i / (m - 1); x = L_ * u; out.append(sphere(f'{n}_Bt{i}', (tx - x, 0, tz + zt(x)), (L_ / m * .40, r0 * (1.8 - 1.3 * u), r0 * (1.8 - 1.3 * u)), mat, b, 10)); h = (.27 if big else .11) * (.1 + .9 * math.sin(math.pi * min(1, .08 + .86 * u))) * .85
            if 1 < i < m - 1: bone(f'tn{i}', [(tx - x, 0, tz + zt(x)), (tx - x - h * .3, 0, tz + zt(x) + h)], r0 * .42, b, 7); bone(f'tc{i}', [(tx - x, 0, tz + zt(x)), (tx - x - h * .25, 0, tz + zt(x) - h * .7)], r0 * .38, b, 7)
    if sail:
        X = np.linspace(-.40, .50, 13) if big else np.linspace(-.165, .09, 10)
        for i, x in enumerate(X):
            u = i / (len(X) - 1); h = H_ * (.26 + .74 * math.sin(math.pi * min(1, max(0, (u + .09) / 1.14))) ** .78); z = float(np.interp(x, [p.x for p in cp], [p.z for p in cp])); bone(f'sl{i}', [(x, 0, z), (x - .02 * h, 0, z + h * .5), (x - .05 * h, 0, z + h)], r0 * .62, b, 8)
    if not big: bone('neck', catmull([(-.01, 0, .004), (.006, 0, .03), (.026, 0, .075), (.034, 0, .125)], 5), r0 * 1.1, d.neck, 10)
    h = d.head; sk = sphere(n + '_Bskull', (-.004, 0, .002), (.046, .036, .037), mat, h, 28); out.append(sk); q = .30 * snout; j = d.hd['jaw'] if 'snout' in d.hd else h
    out.append(limb(n + '_Bup', [(.02, 0, .0), (.07 + .1 * q, 0, -.002), (.03 + q * .75, 0, -.008), (.03 + q, 0, -.012)], [(.028, .019), (.017, .012), (.013, .009), (.015, .010)], mat, h, seg=18)); jj = empty(n + '_Bjaw', (.03, 0, -.022), h); d.bjaw = jj
    for sd in (1, -1): out.append(limb(f'{n}_Blo{sd}', [(-.03, .026 * sd, .0), (q * .35, .014 * sd, -.010), (q * .92, .006 * sd, -.010)], [(.005, .009), (.0045, .007), (.0065, .006)], mat, jj, seg=12)); out.append(sphere(f'{n}_Bso{sd}', (.012, .0275 * sd, .014), (.018, .012, .018), pbr('socket', '#1b120c', rough=1) if big else pbr('socketx_nofog', '#04203a', rough=1), h, 20))
    for sd in (1, -1):
        for i in range(11): x = .05 + (q - .04) * i / 10; out.append(cone(f'{n}_Bq{sd}{i}', .0036, .0004, .015 * (1.5 if i > 8 else 1), (x, .0125 * sd, -.010), mat, h, 8, rot=(R(180), 0, 0))); out.append(cone(f'{n}_Bw{sd}{i}', .0032, .0004, .012, (x - .02, .0095 * sd, -.006), mat, jj, 8))
    for sd, (pv, ft) in d.legs.items():
        P = [(0, 0, .04), (.07, .02 * sd, -.19), (-.01, .02 * sd, -.33), (.03, .02 * sd, -.45)] if big else [(0, 0, .01), (.004, 0, -.038), (.002, 0, -.094)]
        for i in range(len(P) - 1): bone(f'lg{sd}{i}', [Vector(P[i]).lerp(Vector(P[i + 1]), t) for t in (0, .15, .5, .85, 1)], r0 * (1.5 - .25 * i), pv, 12)
        for i, a in enumerate((-.58, 0, .58)): l_ = .22 if big else .060; bone(f'to{sd}{i}', [(0, 0, .004), (math.cos(a) * l_ * .5, math.sin(a) * l_ * .5, .006 * (3 if big else 1)), (math.cos(a) * l_, math.sin(a) * l_, .002)], r0 * .8, ft, 8)
    if big:
        for sd, a in zip((1, -1), d.arms): bone(f'ar{sd}', [(-.02, 0, .03), (0, .01 * sd, -.06), (.03, .03 * sd, -.17), (.11, .03 * sd, -.25)], r0 * 1.0, a, 10); [bone(f'fi{sd}{i}', [(.10, .03 * sd + dy * .5, -.245), (.17, .03 * sd + dy, -.29), (.20, .03 * sd + dy, -.38)], r0 * .6, a, 8) for i, dy in enumerate((-.03, 0, .03))]
    d.bones = out; d.thick = [o.data.shape_keys.key_blocks['thick'] for o in out if o.data.shape_keys]; return out


def flesh(d):
    """Every mesh of the living animal (not the bones)."""
    B = {o.name for o in getattr(d, 'bones', [])}; return [o for o in d.root.children_recursive if o.type == 'MESH' and o.name not in B]


# ------------------------------------------------------------------ frog scientist: lab coat, round glasses, a paper to throw
class Frog:
    def __init__(s, name, loc=(0, 0, 0), heading=0, col='#6fae3c', scale=1.0):
        SK = vmat('frogskin', rough=.35, spec=.5, fine=.3, fscale=90); G, G2, W_ = C3(col), C3(col) * .55, C3('#f0ecc8'); CT = pbr('labcoat', '#f7f7f4', rough=.8); s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, .10), s.root)
        fc = lambda p: mix(mix(G, W_, ss(-.01, -.045, p.z)), G2, ss(.35, .45, noise.noise(p * 38) + .1) * ss(.0, .02, p.z)); paint(limb(name + '_t', [(0, 0, -.05), (0, 0, .0), (.006, 0, .055)], [(.058, .052), (.064, .060), (.044, .044)], SK, b, seg=28, up=(1, 0, 0)), lambda p: mix(G, W_, ss(.01, .04, p.x)))
        V_, F_ = [], []; n = 40                                                                        # open coat, lapels
        for i, (z, r, o_) in enumerate(((.060, .052, 24), (.03, .066, 26), (-.02, .078, 30), (-.075, .092, 36))):
            for j in range(n + 1): a = R(o_ + (360 - 2 * o_) * j / n); V_.append((math.cos(a) * r * .95, math.sin(a) * r, z + .004 * math.sin(a * 7) * (i > 2)))
        F_ = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(3) for j in range(n)]; raw(name + '_coat', V_, F_, [(1, 1, 1)] * len(V_), CT, b)
        for sd in (1, -1): box(f'{name}_lap{sd}', (.004, .020, .040), (.050, .024 * sd, .038), CT, b, rot=(R(18 * sd), R(-18), R(20 * sd)))
        box(name + '_pen', (.004, .004, .022), (.058, -.040, .012), pbr('pen', '#d23a2e', rough=.4), b); s.head = h = empty(name + '_head', (.010, 0, .078), b)
        hd = sphere(name + '_h', (.008, 0, .014), (.062, .070, .040), SK, h, 36); paint(hd, fc); tube(name + '_lip', [(.008 + .0625 * math.cos(a), .0705 * math.sin(a), .008 - .010 * math.sin(abs(a)) ** 2) for a in [R(-88 + 176 * i / 24) for i in range(25)]], [.0022] * 25, pbr('froglip', '#2f4a1a', rough=.5), h, 8); s.mouth = sphere(name + '_mo', (.058, 0, .000), (.014, .030, .016), pbr('mouthd', '#5a1220', rough=.5), h, 20); s.mouth.scale = (.001,) * 3
        s.eyes = []; GL = pbr('specs', '#1a1a1c', rough=.25, spec=.6)
        for sd in (1, -1):
            e = empty(f'{name}_eye{sd}', (.018, .036 * sd, .050), h); g, l = look2.eyeball(e.name, e, .024, sd, '#e2b22c', pbr(name + '_lidm', col, rough=.4, spec=.5), turn=20); l.rotation_euler = (0, R(float(lid_ang(.35))), 0); s.eyes.append(e); rr = .027
            tube(e.name + '_gl', [(.022, math.cos(a) * rr, math.sin(a) * rr) for a in [i / 28 * math.tau for i in range(29)]], [.0024] * 29, GL, e, 8, rot=(0, 0, R(12 * sd)))
        tube(name + '_br', [(.043, -.010, .052), (.045, 0, .055), (.043, .010, .052)], [.0022] * 3, GL, h, 8); s.arms = []
        for sd in (1, -1):
            a = empty(f'{name}_arm{sd}', (.004, .056 * sd, .030), b); paint(limb(a.name + '_s', [(0, 0, 0), (.02, .010 * sd, -.030), (.052, .010 * sd, -.040)], [.021, .020, .018], vmat('coatv', rough=.8), a, seg=16), lambda p: C3('#f7f7f4')); paint(limb(a.name + '_h', [(.050, .010 * sd, -.040), (.070, .010 * sd, -.040)], [.0095, .0105], SK, a, seg=12), lambda p: G)
            for k in (-1, 0, 1): paint(limb(f'{a.name}_f{k}', [(.070, .010 * sd, -.040), (.088, .010 * sd + .013 * k, -.038)], [.0050, .0066], SK, a, seg=10), lambda p: G)
            s.arms.append(a); paint(limb(f'{name}_leg{sd}', [(0, .040 * sd, .060), (.030, .062 * sd, .040), (.004, .056 * sd, .010), (.050, .066 * sd, .006)], [.024, .019, .011, .012], SK, s.root, seg=16), lambda p: G)


def paper(name, txt, col, par=None, w=.16, h=.115):
    e = empty(name, (0, 0, 0), par); raw(name + '_p', [(x * w / 8 - w / 2, .006 * math.sin(x * .8), y * h / 4 - h / 2) for y in range(5) for x in range(9)], [(y * 9 + x, y * 9 + x + 1, y * 9 + x + 10, y * 9 + x + 9) for y in range(4) for x in range(8)], [(1, 1, 1)] * 45, pbr('sheet', '#fffdf4', rough=.8), e)
    import os
    for sd in (1, -1):
        cu = bpy.data.curves.new(name + f'_x{sd}', 'FONT'); cu.body = txt; cu.size = h * .66; cu.align_x = cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Inter-Black.otf'), check_existing=True); o = bpy.data.objects.new(cu.name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(pbr('ink' + col, col, rough=.6)); o.parent = e; o.location = (0, -.012 * sd, -.004); o.rotation_euler = (R(90), 0, 0 if sd > 0 else R(180))
    return e


def bigleg(name, loc):
    """One leg of a passing long-necked giant (they lived by the same rivers)."""
    e = empty(name, loc); limb(name + '_m', [(.20, 0, 9.0), (.10, 0, 4.0), (.04, 0, 2.2), (-.03, 0, 1.15), (0, 0, .32), (.02, 0, .10)], [(.85, .85), (.66, .66), (.48, .48), (.33, .34), (.31, .33), (.40, .42)], scale_mat('longneck', '#8a7a64', cells=7), e, seg=40, up=(1, 0, 0))
    for k in range(5): a = R(-130 + 20 * k * 1.0 + 0); sphere(f'{name}_n{k}', (.02 + math.cos(a) * .37, math.sin(a) * .37, .075), (.085, .085, .085), pbr('toenail', '#d9cba6', rough=.4, spec=.5), e, 20)
    return e


def captain(par, loc=(-.012, 0, .044), sc=1.25):
    hat = empty('hat', loc, par, rot=(0, R(-8), 0)); hat.scale = (sc,) * 3; W_ = pbr('hatw', '#fbfaf5', rough=.6); N_ = pbr('hatn', '#16264a', rough=.4); G_ = pbr('hatg', '#e8b530', rough=.25, metal=.8)
    cone('hat_b', .036, .037, .018, (0, 0, .004), N_, hat, 32); sphere('hat_t', (0, 0, .034), (.050, .050, .017), W_, hat, 32); cone('hat_b2', .0375, .0375, .003, (0, 0, .019), G_, hat, 32); sphere('hat_v', (.030, 0, .006), (.024, .030, .004), N_, hat, 24, (0, R(14), 0)); sphere('hat_a', (.038, 0, .024), (.004, .008, .008), G_, hat, 14); return hat
