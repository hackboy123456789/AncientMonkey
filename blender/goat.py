"""The goat, his grown-up Triceratops form and small props. All face +x. The same face in every form: long ears, beard,
sideways goat pupils, red collar with a bell, caramel fur with a white blaze and dark socks."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import *
import look2
from look2 import C3, mix, ss, vmat, raw, paint, cap, scale_mat
from look3 import coat, blades

CAR, CAR2, WHITE, CREAM, SOCK = C3('#b8703a'), C3('#7d4522'), C3('#f6eedd'), C3('#e6cfa2'), C3('#2f2320')
PINK, MOUTH, TONG, HORN, HORN2 = C3('#e39a92'), C3('#8d2838'), C3('#ec7f90'), C3('#eadcb8'), C3('#4a3a2c')
TEAL, RUST, BEAK, BEAK2 = C3('#1f9e96'), C3('#a8391f'), C3('#4f463d'), C3('#25201c')
def skinm(): return vmat('heroskin', rough=.6, spec=.25, sheen=.1, fine=.10, fscale=420)
def furm(): return vmat('furv', rough=.72, spec=.22, sheen=.25)
def hornm(): return vmat('hornv', rough=.36, spec=.5, fine=.10, fscale=180)
def bez(p0, p1, p2, p3, t): u = 1 - t; return Vector(p0) * u ** 3 + Vector(p1) * 3 * u * u * t + Vector(p2) * 3 * u * t * t + Vector(p3) * t ** 3


def goateye(name, par, r, sd, turn=52):
    """White ball, gold iris, sideways bar pupil. Returns gaze pivot and lid."""
    W = pbr('eye_white2', '#f7f5ee', rough=.16, spec=.6); IR = pbr('g_iris', '#f0a51e', rough=.22, spec=.5); RM = pbr('g_rim', '#6b3410', rough=.3); PU = pbr('eye_pupil2', '#0b0807', rough=.08, spec=.8); LID = pbr('g_lid', '#8a4e28', rough=.6, spec=.25)
    sphere(name + '_w', (0, 0, 0), (r,) * 3, W, par, 40); g = empty(name + '_g', (0, 0, 0), par); d = Vector((math.cos(R(turn)), math.sin(R(turn)) * sd, .03)).normalized()
    cap(name + '_ir', r * 1.008, d, 42, RM, g, 40, 9); cap(name + '_i', r * 1.014, d, 38, IR, g, 40, 9); h = Vector((0, 0, 1)).cross(d).normalized(); v = d.cross(h)
    P = lambda a, b: tuple((d + h * math.tan(R(a)) + v * math.tan(R(b))).normalized() * r * 1.024); n = 40; ring = []
    for k in range(n):                                                                                  # rounded bar
        t = k / n * math.tau; c, s = math.cos(t), math.sin(t); ring.append((math.copysign(abs(c) ** .55, c) * 27, math.copysign(abs(s) ** .75, s) * 13.5))
    V_ = [P(0, 0)] + [P(a * q, b * q) for q in (.35, .7, 1) for a, b in ring]; F_ = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(2) for k in range(n)]
    raw(name + '_p', V_, F_, [(1, 1, 1)] * len(V_), PU, g); cap(name + '_h', r * 1.036, d + h * .30 * -sd + v * .30, 7.5, emission('eye_hl2', '#ffffff', 2.2), g, 16, 3); cap(name + '_h2', r * 1.034, d + h * .26 * sd - v * .22, 3.4, emission('eye_hl2', '#ffffff', 2.2), g, 12, 3)
    cap(name + '_soc', r * 1.08, (-.55, -.8 * sd, -.34), 82, LID, par); hinge = empty(name + '_hinge', (0, 0, 0), par, rot=(0, 0, R(turn * sd))); lid = cap(name + '_lid', r * 1.06, (0, 0, 1), 91, LID, hinge, 44, 14)
    tube(name + '_lash', [(math.cos(a) * r * 1.055, math.sin(a) * r * 1.055, 0) for a in [k / 40 * math.tau for k in range(41)]], [r * .06] * 41, pbr('g_lash', '#2a1a12', rough=.5), lid, 8)
    a = R(68); u = d.orthogonal().normalized(); w = d.cross(u); tube(name + '_ring', [tuple((d * math.cos(a) + (u * math.cos(q) + w * math.sin(q)) * math.sin(a)) * r * 1.02) for q in [k / 36 * math.tau for k in range(37)]], [r * .10] * 37, LID, par, 8)
    return g, lid


def horn(name, par, L, r, bend=(0, 0, 0), ridges=0, stump=False, seg=24):
    """Along local +z, curving by bend at the tip."""
    n = 34; pts, rad = [], []
    for i in range(n + 1):
        t = i / n * (.44 if stump else 1); q = Vector(bend) * t * t * L; pts.append(tuple(Vector((0, 0, L * t)) + q)); rr = r * (1 - t) ** .72 * (1 + .10 * math.exp(-t * 9)); rad.append(max(.0006, rr * (1 + ridges * .07 * math.sin(t * 70) * (1 - t))))
    o = tube(name, pts, rad, hornm(), par, seg, side=(0, 1, 0)); paint(o, lambda p: mix(mix(CAR2 * .8, HORN, ss(-.01, .10, p.z / L)), HORN2, ss(.55, .98, p.z / L)) * (1 - .14 * (math.sin(p.z / L * 60 + 3 * noise.noise(p * 40)) * .5 + .5)))
    if stump:
        t = .44; c = Vector(pts[-1]); rr = rad[-1]; V_ = [tuple(c - Vector((0, 0, rr * .3)))]; F_ = []; C_ = [C3('#7a3a2a')]; rng = random.Random(4); m = 28
        for ring, (q, h) in enumerate(((.5, -.15), (.99, .0), (1.04, -.4))):
            for k in range(m): a = k / m * math.tau; j = (.75 * abs(math.sin(a * 2.5 + 1)) + .5 * rng.random()) if ring == 1 else 0; V_.append(tuple(c + Vector((math.cos(a) * rr * q, math.sin(a) * rr * q, rr * (h + j))))); C_.append((C3('#c9836a'), C3('#fff3d8'), HORN * .9)[ring])
        F_ = [(0, 1 + k, 1 + (k + 1) % m) for k in range(m)] + [(1 + i * m + k, 1 + (i + 1) * m + k, 1 + (i + 1) * m + (k + 1) % m, 1 + i * m + (k + 1) % m) for i in range(2) for k in range(m)]; raw(name + '_brk', V_, F_, C_, hornm(), par)
    return o


def frillmesh(name, par, Rf=.30):
    """Round shield behind the head: solid bone, bowl-shaped, bony studs on the rim. Facing +x."""
    nu, nv = 300, 70; V_, F_, C_ = [], [], []; A = R(128)
    def P(a, v, back):
        rad = Rf * (.16 + .84 * v) * (1 + .10 * math.cos(a) + (.030 * abs(math.sin(a * 6.5)) if v > .97 else 0)); bowl = -.42 * Rf * v + .30 * Rf * v * v * v
        return Vector((bowl - (.055 * Rf * (1 - .55 * v) if back else 0), math.sin(a) * rad, math.cos(a) * rad))
    def col(a, v, back):
        n_ = noise.noise(Vector((math.sin(a) * 5, math.cos(a) * 5, v * 6))); c = mix(CAR2, CAR, ss(.0, .35, v)); c = mix(c, CREAM, ss(.44, .50, v + .02 * n_)); k = math.cos(a * 7.0) * .5 + .5; tri = ss(.0, .08, .60 + .30 * k - v) * ss(.50, .54, v); c = mix(c, RUST, tri)
        e = math.hypot((((a / A * 4.5 + .5) % 1) - .5) * 1.7, (v - .70) * 3.6); c = mix(c, TEAL, ss(.40, .33, e)); c = mix(c, C3('#12302f'), ss(.20, .15, e)); c = mix(c, SOCK, ss(.925, .945, v)); return c * (.95 if not back else .8) * (1 + .10 * n_)
    for b in (0, 1):
        for i in range(nu + 1):
            a = (i / nu * 2 - 1) * A
            for j in range(nv + 1): v = j / nv; V_.append(tuple(P(a, v, b))); C_.append(col(a, v, b))
    q = (nu + 1) * (nv + 1); W = nv + 1
    F_ += [(i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j) for i in range(nu) for j in range(nv)]; F_ += [(q + (i + 1) * W + j, q + (i + 1) * W + j + 1, q + i * W + j + 1, q + i * W + j) for i in range(nu) for j in range(nv)]
    F_ += [(i * W + nv, q + i * W + nv, q + (i + 1) * W + nv, (i + 1) * W + nv) for i in range(nu)] + [(j, j + 1, q + j + 1, q + j) for j in range(nv)] + [(nu * W + j + 1, nu * W + j, q + nu * W + j, q + nu * W + j + 1) for j in range(nv)]
    o = raw(name, V_, F_, C_, vmat('frillv', rough=.5, spec=.35, fine=.45, fscale=60), par); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for k in range(17):
        a = (k / 16 * 2 - 1) * A * .97; p = P(a, 1.0, 0); d = Vector((0, math.sin(a), math.cos(a))); h_ = .040 * Rf / .3; s = cone(f'{name}_s{k}', .026 * Rf / .3, .004 * Rf / .3, h_, tuple(p - d * .004 * Rf / .3 - Vector((.005 * Rf / .3, 0, 0))), hornm(), par, 22, rot=(-a, 0, 0)); s.scale = (.42, 1, 1); paint(s, lambda q_: mix(HORN, HORN2, ss(.0, 1.0, q_.z / h_) * .75))
    return o


# ------------------------------------------------------------------ head, shared by every form
def head(name, h, big=False):
    """Returns a dict of pivots. big: deeper snout, parrot beak, three horns, frill."""
    SK, FU = skinm(), furm(); o = {}; bl = lambda p: ss(.017, .010, abs(p.y) + .10 * max(0, .02 - p.x))
    def hc(p):
        c = mix(CAR, CAR2, ss(.030, .055, abs(p.y)) * .45 * ss(-.03, .02, p.z)); c = mix(c, WHITE, bl(p) * ss(-.01, .02, p.z + .35 * p.x)); c = mix(c, WHITE, ss(-.020, -.034, p.z + .24 * max(0, p.x - .04))); return mix(c, CREAM, .5 * ss(.10, .14, p.x) * ss(.0, .02, abs(p.y)))
    sk = sphere(name + '_skull', (0, 0, 0), (.066, .055, .058), SK, h, 40); sk.data.transform(__import__('mathutils').Matrix.Translation((.012, 0, .008))); paint(sk, hc)
    mz_ = [(.020, 0, -.002), (.066, 0, -.008), (.110, 0, -.019), (.144, 0, -.028), (.160, 0, -.032)]; mr = [(.046, .042), (.039, .035), (.0335, .029), (.031, .0255), (.020, .017)]
    if big: mz_ = [(.020, 0, -.002), (.070, 0, -.006), (.115, 0, -.018), (.150, 0, -.030), (.166, 0, -.036)]; mr = [(.048, .048), (.040, .042), (.033, .034), (.027, .027), (.018, .018)]
    mz = limb(name + '_muz', mz_, mr, SK, h, seg=38, n_per=9); paint(mz, lambda p: mix(hc(p), PINK, ss(.146, .156, p.x + .20 * p.z) * (0 if big else 1)))
    coat(name + '_hc', [sk, mz], h, hc, lambda p: (-1, 0, -.35) if p.x < .05 else (-1, 0, -.10), L=.019, W=.0050, gap=.0037, lift=6, curl=.12, seed=12, tip=.10, mat=FU, keep=lambda p: p.x < .140 - .2 * p.z and not (.004 < p.x < .066 and abs(p.y) > .026 and p.z > .002) and not (p.x > .02 and p.z < -.040 + .02 * (p.x > .06) and abs(p.y) < .024))
    NO = pbr('nostril', '#2a1512', rough=.45)
    if not big:
        for sd in (1, -1): sphere(f'{name}_nos{sd}', (.1600, .0135 * sd, -.0245), (.0045, .0062, .0040), NO, h, 16, rot=(R(28 * sd), R(-25), R(20 * sd)))
    else:
        for sd in (1, -1): sphere(f'{name}_nos{sd}', (.137, .0235 * sd, -.014), (.0080, .0040, .0060), NO, h, 16, rot=(0, R(20), R(-14 * sd)))
    # jaw with beard
    j = o['jaw'] = empty(name + '_jaw', (.022, 0, -.030), h); j.rotation_euler = (0, R(4), 0); jl = [(-.012, 0, -.004), (.040, 0, -.0105), (.085, 0, -.0205), (.116, 0, -.0245), (.130, 0, -.0245)]; jr = [(.036, .017), (.032, .0145), (.027, .0125), (.022, .0105), (.012, .007)]
    jm = limb(name + '_jm', jl, jr, SK, j, seg=32, n_per=8); top = lambda p: p.z > np.interp(p.x, [q[0] for q in jl], [q[2] for q in jl]) + .0045; paint(jm, lambda p: MOUTH if top(p) else WHITE)
    coat(name + '_jc', [jm], j, lambda p: WHITE, (-1, 0, -.6), L=.018, W=.006, gap=.0045, lift=6, curl=.12, seed=22, tip=.05, mat=FU, keep=lambda p: not top(p) and p.x < .120)
    mo = sphere(name + '_roof', (.080, 0, -.040), (.062, .026, .006), pbr('g_mouth', '#8d2838', rough=.4), h, 24, rot=(0, R(13), 0)); tg = empty(name + '_tgp', (.018, 0, .001), j); o['tongue'] = tg; TG = pbr('tonguep', '#ef8d99', rough=.35, spec=.5); limb(name + '_tg', [(.0, 0, -.002), (.045, 0, -.004), (.084, 0, -.015), (.098, 0, -.018)], [(.020, .005), (.021, .0060), (.018, .0052), (.010, .004)], TG, tg, seg=20)
    IV = pbr('toothiv', '#f6efd8', rough=.28, spec=.55)
    if not big:                                                                                           # two silly front teeth, below only, like a real goat
        for sd in (1, -1): box(f'{name}_ft{sd}', (.0045, .0098, .013), (.1195, .0054 * sd, -.0135), IV, j, rot=(0, R(16), 0)); bm = bpy.data.objects[f'{name}_ft{sd}'].modifiers.new('b', 'BEVEL'); bm.width = .002; bm.segments = 3
    b = o['beard'] = empty(name + '_beard', (.098, 0, -.032), j); rng = random.Random(5); S_ = []
    for k in range(46):
        a = rng.uniform(0, math.tau); q = rng.random() ** .5; x, y = math.cos(a) * .017 * q, math.sin(a) * .014 * q; S_.append(((x, y, .006), (-.18 + x * 5 + rng.uniform(-.1, .1), y * 9 + rng.uniform(-.12, .12), -1), (1, rng.uniform(-.6, .6), 0), .078 * (1 - .45 * q) * rng.uniform(.85, 1.1), .0085, lambda t: mix(CREAM, WHITE, t)))
    blades(name + '_beardm', b, S_, mat=FU, flat=.3)
    # ears, wide and floppy
    o['ears'] = []
    for sd in (1, -1):
        e = empty(f'{name}_ear{sd}', (-.012, .047 * sd, .030), h, rot=(0, 0, 0)); V_, F_, C_ = [], [], []; nu, nv = 22, 10
        for side in (0, 1):
            for i in range(nu + 1):
                u = i / nu; w = .030 * (math.sin(math.pi * min(1, u * .86 + .10)) ** .75) * (1 - .0 * u) + .003
                for k in range(nv + 1):
                    v = k / nv * 2 - 1; y = u * .118; z = -.030 * u * u - .004; cup = .016 * (v * v - .4) * math.sin(math.pi * min(1, u + .12)); V_.append((-(v * w) - .012 * u, sd * y, z + abs(v) * .002 + (0 if side else -.0025) + cup)); C_.append(mix(CAR2, CAR, .4 + .6 * abs(v)) if side else mix(PINK, WHITE, ss(.55, .9, abs(v))))
        q = (nu + 1) * (nv + 1); W = nv + 1; F_ = [(i * W + k, i * W + k + 1, (i + 1) * W + k + 1, (i + 1) * W + k) for i in range(nu) for k in range(nv)] + [(q + (i + 1) * W + k, q + (i + 1) * W + k + 1, q + i * W + k + 1, q + i * W + k) for i in range(nu) for k in range(nv)]
        em = raw(e.name + '_m', V_, F_, C_, SK, e); top_ = raw(e.name + '_s', V_[q:], F_[:nu * nv], C_[q:], SK, e); top_.hide_render = True
        coat(e.name + '_c', [top_], e, lambda p: mix(CAR2, CAR, .5 + .5 * noise.noise(p * 40)), (-.1, sd, -.3), L=.020, W=.0065, gap=.0050, lift=4, curl=.12, seed=31 + sd, tip=.10, mat=FU); o['ears'].append(e)
    # eyes + brows
    o['gaze'], o['lids'], o['eyes'], o['brows'] = [], [], [], []
    for sd in (1, -1):
        e = empty(f'{name}_eye{sd}', (.0340, .0345 * sd, .0245), h); g, lid = goateye(e.name, e, .0268, sd); o['gaze'].append(g); o['lids'].append(lid); o['eyes'].append(e)
        w = empty(f'{name}_brow{sd}', (.046, .034 * sd, .058), h); o['brows'].append(w); blades(w.name + '_m', w, [((-.004 + rng.uniform(-.003, .003), (.016 - .0036 * k) * sd, .0), (.25, -sd, .20 - .03 * k), (.6, 0, 1), .024, .0095, lambda t: mix(SOCK, CAR2, .35)) for k in range(9)], mat=FU, flat=.35)
    # chewing cheeks
    o['cheeks'] = []
    for sd in (1, -1): c = empty(f'{name}_chk{sd}', (.062, .027 * sd, -.020), h); s = sphere(c.name + '_m', (0, 0, 0), (.026, .020, .022), SK, c, 26); paint(s, lambda p: WHITE); coat(c.name + '_c', [s], c, lambda p: mix(CREAM, WHITE, .6), (-1, 0, -.2), L=.017, W=.006, gap=.0045, lift=6, curl=.12, seed=60 + sd, tip=.05, mat=FU); c.scale = (.001,) * 3; o['cheeks'].append(c)
    # hair between the horns
    o['mop'] = empty(name + '_mop', (-.004, 0, .060), h); blades(name + '_mopm', o['mop'], [((rng.uniform(-.018, .014), rng.uniform(-.016, .016), -.004), (rng.uniform(.3, 1.0), rng.uniform(-.55, .55), rng.uniform(.15, .8)), (0, 0, 1), rng.uniform(.034, .056), .0105, lambda t: mix(CAR, CREAM, t * .6)) for _ in range(34)], mat=FU, flat=.3)
    # horns: pivots along local z, tilted; small ones stay for the start
    L = .20; o['horns'], o['stumps'], o['nubs'] = [], [], []
    for sd in (1, -1):
        rt = (R(-17 * sd), R(38 if big else 22), 0); at_ = (.004, .027 * sd, .050)
        a = empty(f'{name}_hrn{sd}', at_, h, rot=rt); horn(a.name + '_m', a, L * (1.18 if big else 1), .0185 if big else .0165, bend=(.30, 0, .0) if big else (-.22, .10 * sd, 0), ridges=0 if big else 1); a.scale = (.001,) * 3; o['horns'].append(a)
        s = empty(f'{name}_stp{sd}', at_, h, rot=rt); horn(s.name + '_m', s, L * 1.18, .0185, bend=(.30, 0, 0), stump=True); s.scale = (.001,) * 3; o['stumps'].append(s)
        nb = empty(f'{name}_nub{sd}', at_, h, rot=rt); horn(nb.name + '_m', nb, .026, .0085); o['nubs'].append(nb)
    nh = o['nose'] = empty(name + '_nosehorn', (.108, 0, .004) if not big else (.112, 0, .010), h, rot=(0, R(16), 0)); horn(nh.name + '_m', nh, .058 if not big else .062, .0115 if not big else .0165, bend=(-.10, 0, 0) if not big else (.14, 0, 0)); nh.scale = (.001,) * 3
    # beak: over the front of the snout
    bk = o['beak'] = empty(name + '_beak', (.112, 0, -.022), h); bz = empty(name + '_beaklo', (.082, 0, -.018), j); o['beaklo'] = bz
    up = limb(name + '_bku', [(-.002, 0, .002), (.022, 0, .002), (.044, 0, -.006), (.058, 0, -.022), (.060, 0, -.040)], [(.0375, .0345), (.0335, .0305), (.0245, .0230), (.0140, .0140), (.0030, .0040)], hornm(), bk, seg=34, n_per=8); paint(up, lambda p: mix(mix(BEAK, C3('#8d7a5c'), ss(.02, -.004, p.x)), BEAK2, ss(.03, .06, p.x)) * (1 + .12 * math.sin(p.x * 420)))
    paint(limb(name + '_bkl', [(-.004, 0, -.004), (.018, 0, -.007), (.036, 0, -.005), (.045, 0, .002)], [(.0255, .0125), (.0215, .0115), (.0125, .0085), (.0030, .0030)], hornm(), bz, seg=28, n_per=8), lambda p: mix(BEAK, BEAK2, ss(.0, .04, p.x)))
    if not big: bk.scale = bz.scale = (.001,) * 3
    # frill
    f = o['frill'] = empty(name + '_frill', (-.030, 0, .012), h, rot=(0, R(-24), 0)); frillmesh(name + '_frillm', f, .235)
    if not big: f.scale = (.001,) * 3
    return o


def collar(name, par, at, r, rot, bell=.017, th=.010):
    c = empty(name, at, par, rot=rot); RED = pbr('collar', '#d3202a', rough=.45, spec=.4); GOLD = pbr('bell', '#f2b632', rough=.22, metal=.85); n = 48
    tube(name + '_m', [(math.cos(a) * r[0], math.sin(a) * r[1], 0) for a in [k / n * math.tau for k in range(n + 1)]], [(th * .45, th)] * (n + 1), RED, c, 10, side=(0, 0, 1)); b = empty(name + '_bell', (r[0] + th * .4, 0, -th * .8), c, rot=(0, -rot[1], 0)); B = bell
    limb(name + '_b', [(0, 0, 0), (0, 0, -B * .35), (0, 0, -B * 1.2), (0, 0, -B * 1.75)], [B * .25, B * .72, B * .92, B * 1.18], GOLD, b, seg=28); sphere(name + '_cl', (0, 0, -B * 1.85), (B * .36,) * 3, pbr('clap', '#5a3a12', rough=.4), b, 14); return b


def hoof(name, par, s):
    H = pbr('hoof', '#2a211d', rough=.35, spec=.5)
    for sd in (1, -1): limb(f'{name}_h{sd}', [(-.012 * s, .0068 * s * sd, .014 * s), (.002 * s, .0078 * s * sd, .008 * s), (.017 * s, .0060 * s * sd, .0045 * s)], [(.0092 * s, .014 * s), (.0095 * s, .0085 * s), (.0055 * s, .0045 * s)], H, par, seg=16)


class Goat:
    """Small goat. Legs: (front, side) -> (hip, knee, foot)."""
    big = False
    def __init__(s, name='gt', loc=(0, 0, 0), heading=0, scale=1.0):
        SK, FU = skinm(), furm(); s.name = name; s.bz = .285; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, s.bz), s.root)
        def field(p):
            c = mix(CAR, CAR2, ss(.05, .10, p.z) * .75); c = mix(c, WHITE, ss(-.030, -.062, p.z + .02 * noise.noise(p * 14))); k = noise.noise(Vector((p.x * 9 + 3, p.y * 9, p.z * 9))); return mix(c, WHITE, ss(.18, .30, k) * ss(.12, -.02, p.x) * ss(-.2, -.1, p.x))
        s.field = field; tor = limb(name + '_torso', [(-.205, 0, .012), (-.165, 0, .006), (-.07, 0, -.010), (.04, 0, -.012), (.125, 0, .004), (.175, 0, .030)], [(.030, .034), (.072, .076), (.098, .096), (.100, .100), (.078, .088), (.046, .052)], SK, b, seg=44, n_per=8); paint(tor, field)
        coat(name + '_bc', [tor], b, field, lambda p: (-1, 0, -.75 if abs(p.y) > .04 else -.25), L=.040, W=.0072, gap=.0058, lift=8, curl=.12, seed=2, tip=.12, mat=FU)
        s.neck = empty(name + '_neck', (.150, 0, .038), b); nf = lambda p: mix(mix(CAR, CAR2, ss(.0, -.04, p.x) * .6), WHITE, ss(.045, .065, p.x - .55 * p.z + .04)); nk = limb(name + '_neckm', [(-.036, 0, -.030), (.006, 0, .012), (.046, 0, .072), (.074, 0, .128)], [(.056, .062), (.049, .054), (.040, .044), (.039, .041)], SK, s.neck, seg=36, n_per=8); paint(nk, nf)
        coat(name + '_nc', [nk], s.neck, nf, lambda p: (-.35, 0, -1), L=.038, W=.0068, gap=.0056, lift=8, curl=.12, seed=9, tip=.12, mat=FU, keep=lambda p: p.z < .126); s.bell = collar(name + '_col', s.neck, (.044, 0, .070), (.047, .044), (0, R(33), 0))
        s.head = empty(name + '_head', (.082, 0, .150), s.neck); s.head.scale = (1.22,) * 3; s.hd = head(name, s.head); s.tail = empty(name + '_tail', (-.200, 0, .040), b); rng = random.Random(8)
        blades(name + '_tailm', s.tail, [((rng.uniform(-.006, .012), rng.uniform(-.014, .014), rng.uniform(-.006, .006)), (rng.uniform(-1.0, -.4), rng.uniform(-.35, .35), rng.uniform(.5, 1.2)), (1, 0, .3), rng.uniform(.045, .078), .013, lambda t: mix(CAR2, WHITE, ss(.3, .7, t))) for _ in range(40)], mat=FU, flat=.3)
        s.legs = {}
        for fr in (1, 0):
            for sd in (1, -1):
                x, z = (.118, -.022) if fr else (-.130, -.012); pv = empty(f'{name}_l{fr}{sd}', (x, .050 * sd, s.bz + z), s.root); ln = s.bz + z; k_ = ln * .52
                th = limb(pv.name + '_th', [(0, 0, .030), (.004 if fr else .012, 0, -.045), (0 if fr else -.010, 0, -k_ - .004)], [(.036, .034), (.030, .027), (.0175, .0170)] if fr else [(.050, .042), (.041, .034), (.0180, .0175)], SK, pv, seg=24); tc = lambda p: mix(CAR, CAR2, ss(-.04, -.12, p.z) * .7); paint(th, tc); coat(pv.name + '_tc', [th], pv, tc, (-.3, 0, -1), L=.034, W=.0068, gap=.0056, lift=8, curl=.12, seed=40 + sd + 5 * fr, tip=.12, mat=FU)
                kn = empty(pv.name + '_k', (0 if fr else -.010, 0, -k_), pv); q = ln - k_; sh = limb(pv.name + '_sh', [(0, 0, .012), (.001, 0, -.020), (.004, 0, -q * .62), (.007 if fr else .012, 0, -q + .016)], [.0175, .0165, .0125, .0148], SK, kn, seg=20); sc_ = lambda p: mix(CAR2, SOCK, ss(.0, -.03, p.z)); paint(sh, sc_)
                coat(pv.name + '_sc', [sh], kn, sc_, (-.1, 0, -1), L=.026, W=.0058, gap=.0050, lift=5, curl=.12, seed=70 + sd + 5 * fr, tip=.06, mat=FU); ft = empty(pv.name + '_ft', (.008 if fr else .013, 0, -q), kn); hoof(ft.name, ft, 1.28); s.legs[(fr, sd)] = (pv, kn, ft)


class Big:
    """The same guy as a Triceratops, about 2.5 units long. Same names as Goat."""
    big = True
    def __init__(s, name='tk', loc=(0, 0, 0), heading=0, scale=1.0, frill=True, horns=True):
        SK, FU = skinm(), furm(); s.name = name; s.bz = .78; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, s.bz), s.root)
        def field(p):
            c = mix(CAR, CAR2, ss(.12, .34, p.z) * .8); c = mix(c, CAR2, ss(.25, .7, math.sin(p.x * 15 + 1.6 * math.sin(p.z * 7)) * .5 + .5) * ss(-.05, .16, p.z) * .55); c = mix(c, WHITE, ss(-.10, -.24, p.z + .05 * noise.noise(p * 5))); k = noise.noise(Vector((p.x * 2.6 + 3, p.y * 2.6, p.z * 2.6))); return mix(c, WHITE, ss(.20, .30, k) * ss(-.1, -.3, p.x) * ss(-1.0, -.7, p.x) * .9)
        tor = limb(name + '_torso', [(-1.42, 0, -.34), (-1.10, 0, -.24), (-.78, 0, -.08), (-.42, 0, .035), (.0, 0, .04), (.38, 0, -.02), (.66, 0, -.06), (.82, 0, -.05)], [(.018, .020), (.075, .080), (.165, .180), (.315, .315), (.365, .350), (.315, .315), (.225, .235), (.165, .175)], SK, b, seg=52, n_per=8); paint(tor, field)
        coat(name + '_bc', [tor], b, field, lambda p: (-1, 0, -.6 if abs(p.y) > .12 else -.2), L=.110, W=.021, gap=.0165, lift=7, curl=.40, seed=2, tip=.12, mat=FU)
        s.neck = empty(name + '_neck', (.74, 0, -.03), b); nf = lambda p: mix(mix(CAR, CAR2, ss(.05, .14, p.z) * .6), WHITE, ss(-.06, -.12, p.z)); nk = limb(name + '_neckm', [(-.10, 0, .0), (.06, 0, .02), (.20, 0, .05), (.27, 0, .06)], [(.20, .21), (.165, .175), (.135, .145), (.115, .12)], SK, s.neck, seg=36, n_per=8); paint(nk, nf)
        coat(name + '_nc', [nk], s.neck, nf, (-1, 0, -.35), L=.105, W=.020, gap=.0160, lift=8, curl=.4, seed=9, tip=.12, mat=FU); s.bell = collar(name + '_col', s.neck, (.155, 0, .035), (.168, .155), (0, R(68), 0), bell=.045, th=.026)
        s.head = empty(name + '_head', (.27, 0, .085), s.neck); s.head.scale = (3.1,) * 3; s.hd = head(name, s.head, True); s.tail = empty(name + '_tail', (-1.40, 0, -.34), b); rng = random.Random(8)
        blades(name + '_tailm', s.tail, [((rng.uniform(-.0, .06), rng.uniform(-.015, .015), rng.uniform(-.015, .015)), (rng.uniform(-1.0, -.5), rng.uniform(-.35, .35), rng.uniform(-.1, .7)), (0, 0, 1), rng.uniform(.12, .22), .034, lambda t: mix(CAR2, WHITE, ss(.3, .7, t))) for _ in range(40)], mat=FU, flat=.3)
        if frill: s.hd['frill'].scale = (1,) * 3
        else: s.hd['frill'].scale = (.001,) * 3
        if horns:
            for o in s.hd['horns'] + [s.hd['nose']]: o.scale = (1,) * 3
            for o in s.hd['nubs']: o.scale = (.001,) * 3
        s.legs = {}
        for fr in (1, 0):
            for sd in (1, -1):
                x, z = (.40, -.14) if fr else (-.40, -.10); pv = empty(f'{name}_l{fr}{sd}', (x, (.205 if fr else .20) * sd, s.bz + z), s.root); ln = s.bz + z; k_ = ln * .50; A = .125 if fr else .165
                th = limb(pv.name + '_th', [(0, 0, .08), (.01, 0, -.12), (.0, 0, -k_ - .01)], [(A, A * .95), (A * .92, A * .82), (.092, .090)], SK, pv, seg=30); tc = lambda p: mix(CAR, CAR2, ss(-.05, -.3, p.z) * .8); paint(th, tc); coat(pv.name + '_tc', [th], pv, tc, (-.3, 0, -1), L=.095, W=.020, gap=.0165, lift=7, curl=.4, seed=40 + sd + 5 * fr, tip=.12, mat=FU)
                kn = empty(pv.name + '_k', (0, 0, -k_), pv); q = ln - k_; sh = limb(pv.name + '_sh', [(0, 0, .03), (.0, 0, -.08), (.004, 0, -q * .65), (.008, 0, -q + .035)], [.094, .090, .082, .098], SK, kn, seg=26); sc_ = lambda p: mix(CAR2, SOCK, ss(.02, -.08, p.z)); paint(sh, sc_)
                coat(pv.name + '_sc', [sh], kn, sc_, (-.1, 0, -1), L=.080, W=.018, gap=.0155, lift=6, curl=.4, seed=70 + sd + 5 * fr, tip=.05, mat=FU); ft = empty(pv.name + '_ft', (.010, 0, -q), kn); H = pbr('hoofb', '#d8c7a0', rough=.35, spec=.5)
                paint(sphere(ft.name + '_pad', (0, 0, .034), (.112, .108, .040), SK, ft, 26), lambda p: SOCK)
                for k in range(3): a = R(-38 + 38 * k); sphere(f'{ft.name}_n{k}', (math.cos(a) * .098, math.sin(a) * .092, .026), (.030, .034, .028), H, ft, 18, rot=(0, 0, a))
                s.legs[(fr, sd)] = (pv, kn, ft)


# ------------------------------------------------------------------ T. rex: blue-grey hide, dark stripes, rusty brows. About 1.25 high, 2.6 long
RX1, RX2, RX3, RXB, RXR = C3('#4b7d88'), C3('#27454f'), C3('#75a7a6'), C3('#e8dcb6'), C3('#c4562c')
def rexhide():
    m = bpy.data.materials.get('rexv')
    if m: return m
    m = vmat('rexv', rough=.56, spec=.36); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE')      # round pebble scales, darker in the gaps
    tc, vo, rp, mx, mr, bp = [N('ShaderNode' + k) for k in ('TexCoord', 'TexVoronoi', 'ValToRGB', 'Mix', 'MapRange', 'Bump')]; vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 52; L(tc.outputs['Object'], vo.inputs['Vector'])
    rp.color_ramp.elements[0].color = (.50, .50, .50, 1); rp.color_ramp.elements[1].position = .16; L(vo.outputs['Distance'], rp.inputs['Fac']); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(at.outputs['Color'], mx.inputs[6]); L(rp.outputs['Color'], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    mr.inputs['From Max'].default_value = .22; L(vo.outputs['Distance'], mr.inputs['Value']); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .012; L(mr.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m


class Rex:
    def __init__(s, name='rx', loc=(0, 0, 0), heading=0, scale=1.0):
        SM = rexhide(); s.name = name; s.bz = .62; s.root = empty(name, loc, rot=(0, 0, R(heading))); s.root.scale = (scale,) * 3; s.body = b = empty(name + '_body', (0, 0, s.bz), s.root)
        def stripes(x, y, z, up): w = math.sin(x * 26 + 1.8 * math.sin(z * 11 + abs(y) * 8) + 2 * noise.noise(Vector((x * 4, y * 4, z * 4)))) * .5 + .5; return ss(.62, .82, w) * up
        def bc(p, z0=0, bel=.0):
            zz = p.z - z0; c = mix(RX1, RX3, ss(.05, -.06, zz) * .7); c = mix(c, RX2, stripes(p.x, p.y, p.z, ss(-.03, .06, zz)) * .9); c = mix(c, RXB, ss(bel, bel - .07, zz)); return c * (1 + .20 * noise.noise(p * 18) + .16 * noise.noise(p * 55))
        axis = [(-.30, 0, .02), (-.12, 0, .0), (.08, 0, .035), (.25, 0, .12), (.34, 0, .21)]; ax = lambda x: float(np.interp(x, [q[0] for q in axis], [q[2] for q in axis]))
        tor = limb(name + '_torso', axis, [(.125, .150), (.165, .195), (.160, .185), (.120, .135), (.100, .110)], SM, b, seg=44, n_per=9); paint(tor, lambda p: bc(p, ax(p.x), -.03))
        s.tail = empty(name + '_tail', (-.28, 0, .03), b); tl = [(.04, 0, -.005), (-.18, 0, .010), (-.45, 0, .030), (-.75, 0, .055), (-1.05, 0, .11)]; paint(limb(name + '_tailm', tl, [(.128, .150), (.098, .112), (.062, .072), (.034, .040), (.007, .009)], SM, s.tail, seg=34, n_per=9), lambda p: bc(p, float(np.interp(-p.x, [-q[0] for q in tl], [q[2] for q in tl])), -.03))
        s.neck = empty(name + '_neck', (.32, 0, .19), b); paint(limb(name + '_neckm', [(-.05, 0, -.04), (.03, 0, .06), (.09, 0, .16), (.14, 0, .23)], [(.112, .122), (.100, .105), (.092, .098), (.090, .094)], SM, s.neck, seg=36, n_per=8), lambda p: mix(bc(p, 0, -9), RXB, ss(.02, .07, p.x - .55 * p.z)))
        h = s.head = empty(name + '_head', (.135, 0, .235), s.neck); up_ = [(-.075, 0, .018), (.03, 0, .022), (.13, 0, .010), (.24, 0, -.002), (.33, 0, -.012), (.375, 0, -.020)]; ur = [(.092, .088), (.108, .092), (.082, .068), (.066, .056), (.054, .046), (.030, .026)]; UX = [q[0] for q in up_]
        ub = lambda x: float(np.interp(x, UX, [q[2] - r[1] for q, r in zip(up_, ur)])); uw = lambda x: float(np.interp(x, UX, [r[0] for r in ur])); DM = C3('#6d1626')
        def uc(p):
            if p.z < ub(p.x) + .012 and abs(p.y) < uw(p.x) * .62 and p.x > .0: return DM
            c = mix(RX1, RX3, ss(.0, -.05, p.z) * .8); c = mix(c, RX2, max(stripes(p.x, p.y, p.z, ss(.0, .05, p.z)) * .9, .7 * ss(.05, .075, p.z + .16 * p.x))); return mix(c, C3('#5a2f38'), ss(.022, .010, p.z - ub(p.x)) * .8) * (1 + .20 * noise.noise(p * 22) + .18 * noise.noise(p * 65))
        paint(limb(name + '_skull', up_, ur, SM, h, seg=44, n_per=10), uc); NO = pbr('nostril', '#120a0a', rough=.45); BR = vmat('browv', rough=.5, spec=.35, fine=.8, fscale=70)
        s.gaze, s.lids, s.arms, s.legs = [], [], [], {}
        for sd in (1, -1):
            sphere(f'{name}_nos{sd}', (.352, .026 * sd, .008), (.012, .006, .008), NO, h, 16, rot=(0, R(20), R(-20 * sd)))
            for k in range(9): t = k / 8; q = sphere(f'{name}_rg{sd}{k}', (.095 + .215 * t, (.044 - .016 * t) * sd, .085 - .053 * t + .004 * math.sin(3 * t)), (.013 + .004 * (k % 2), .010 - .003 * t, .009 - .003 * t), BR, h, 18, rot=(0, R(12), 0)); paint(q, lambda p: mix(RXR, RX2, .55 + .3 * noise.noise(p * 80)))
            br = limb(f'{name}_brow{sd}', [(.004, .080 * sd, .084), (.040, .086 * sd, .090), (.082, .072 * sd, .080), (.108, .056 * sd, .068)], [(.012, .012), (.021, .017), (.018, .014), (.008, .008)], BR, h, seg=18); paint(br, lambda p: mix(RXR, RX2, .2 + .3 * noise.noise(p * 50)))
            e = empty(f'{name}_eye{sd}', (.054, .068 * sd, .054), h); r = .036; LD = scale_mat(name + '_lidm', '#2f525c', cells=80); g, lid = look2.eyeball(e.name, e, r, sd, '#f4c52a', LD, turn=48, up=0); s.gaze.append(g); s.lids.append(lid); pu = bpy.data.objects.get(e.name + '_p')
            if pu:                                                                                           # slit pupil, up and down
                d = Vector((math.cos(R(48)), math.sin(R(48)) * sd, 0)); hh = Vector((-d.y, d.x, 0))
                for v in pu.data.vertices: q = v.co.dot(hh); v.co = (v.co - hh * q * .55 + Vector((0, 0, v.co.z * .35)))
                for v in pu.data.vertices: v.co = v.co.normalized() * r * 1.024
        jw = s.jaw = empty(name + '_jaw', (.012, 0, -.055), h); jl = [(-.050, 0, -.004), (.05, 0, -.022), (.16, 0, -.026), (.27, 0, -.026), (.345, 0, -.022)]; jr = [(.082, .040), (.088, .036), (.070, .030), (.054, .026), (.026, .016)]; JX = [q[0] for q in jl]; jt = lambda x: float(np.interp(x, JX, [q[2] + r[1] for q, r in zip(jl, jr)])); jwid = lambda x: float(np.interp(x, JX, [r[0] for r in jr]))
        paint(limb(name + '_jawm', jl, jr, SM, jw, seg=38, n_per=9), lambda p: DM if p.z > jt(p.x) - .012 and abs(p.y) < jwid(p.x) * .66 and p.x > -.02 else mix(mix(RX3, RX1, .4), RXB, ss(-.03, -.052, p.z)) * (1 + .14 * noise.noise(p * 22)))
        sphere(name + '_throat', (.045, 0, -.050), (.060, .066, .050), pbr('rexthroat', '#4a0f1c', rough=.5), h, 26); TG = pbr('tonguep', '#ef8d99', rough=.35, spec=.5); s.tong = empty(name + '_tgp', (.03, 0, .0), jw); limb(name + '_tg', [(.0, 0, .012), (.09, 0, .010), (.18, 0, .004), (.245, 0, .003)], [(.044, .012), (.044, .012), (.034, .010), (.014, .006)], TG, s.tong, seg=26, n_per=8)
        IV, GM = pbr('rextooth', '#f3ead0', rough=.26, spec=.6), pbr('rexgum', '#a8404e', rough=.4, spec=.45); rng = random.Random(3); LU = (.030, .042, .050, .058, .046, .060, .044, .052, .040, .030)
        def tooth(nm, par, at, l, r, dn, lean, sd):
            sphere(nm + 'g', at, (r * 1.45, r * 1.25, r * 1.2), GM, par, 12); n = 9; tube(nm, [(at[0] - lean * l * (i / n) ** 2, at[1] + sd * .006 * math.sin(3.1 * i / n), at[2] + dn * l * i / n) for i in range(n + 1)], [(r * (1 - (i / n) ** 1.7) + .0005, r * .82 * (1 - (i / n) ** 1.7) + .0005) for i in range(n + 1)], IV, par, 14, side=(0, 1, 0))
        for sd in (1, -1):
            for k, l in enumerate(LU): x = .070 + .0300 * k; tooth(f'{name}_tu{sd}{k}', h, (x, uw(x) * .80 * sd if k < 9 else .020 * sd, ub(x) + .010), l * rng.uniform(.92, 1.08), .0118 * (l / .045) ** .4, -1, .22, sd)
            for k in range(9): x = .072 + .0295 * k; l = (.022, .028, .034, .030, .038, .032, .036, .030, .024)[k]; tooth(f'{name}_tl{sd}{k}', jw, (x, jwid(x) * .78 * sd, jt(x) - .008), l * rng.uniform(.92, 1.08), .0098, 1, .20, sd)
        for sd in (1, -1):                                                                                # silly little arms
            a = empty(f'{name}_arm{sd}', (.240, .098 * sd, .045), b); paint(limb(a.name + '_m', [(-.02, -.01 * sd, .01), (.020, .012 * sd, -.030), (.045, .014 * sd, -.072), (.085, .010 * sd, -.080)], [.030, .027, .019, .015], SM, a, seg=20), lambda p: mix(RX1, RX2, .3 + .4 * noise.noise(p * 30)))
            for k, dy in enumerate((-.009, .009)): tube(f'{a.name}_c{k}', [tuple(q) for q in curve_pts((.088, .010 * sd + dy, -.081), (.116, .010 * sd + dy * 1.4, -.106), bend=(.010, 0, .006), n=8)], [.0075 * (1 - i / 7.6) + .0006 for i in range(8)], pbr('rexclaw', '#1d1a1a', rough=.3, spec=.5), a, 12)
            s.arms.append(a)
            pv = empty(f'{name}_leg{sd}', (-.085, .125 * sd, s.bz - .05), s.root); lc = lambda p: mix(mix(RX1, RX2, stripes(p.x * .8 + p.z, p.y, p.z, 1) * .8), RX2, ss(-.25, -.42, p.z) * .6) * (1 + .14 * noise.noise(p * 18))
            paint(limb(pv.name + '_th', [(-.02, -.01 * sd, .08), (.02, .012 * sd, -.04), (.075, .016 * sd, -.17), (.060, .016 * sd, -.235)], [(.095, .125), (.098, .118), (.062, .070), (.046, .052)], SM, pv, seg=34, up=(1, 0, 0)), lc); paint(limb(pv.name + '_sh', [(.070, .016 * sd, -.205), (.0, .016 * sd, -.330), (-.050, .016 * sd, -.420), (-.012, .016 * sd, -.530)], [(.050, .054), (.040, .044), (.030, .032), (.032, .032)], SM, pv, seg=26, up=(1, 0, 0)), lc)
            ft = empty(pv.name + '_ft', (-.012, .016 * sd, -.535), pv)
            for k, a_ in enumerate((-32, 0, 32, 180)):
                L_ = (.150, .175, .150, .06)[k]; c_, s_ = math.cos(R(a_)), math.sin(R(a_)); paint(limb(f'{ft.name}_t{k}', [(0, 0, .006), (c_ * L_ * .5, s_ * L_ * .5, .010), (c_ * L_, s_ * L_, -.010)], [(.034, .030), (.030, .026), (.021, .018)], SM, ft, seg=18), lambda p: mix(RX2, RX1, .35)); tube(f'{ft.name}_c{k}', [tuple(q) for q in curve_pts((c_ * L_ * .97, s_ * L_ * .97, -.004), (c_ * (L_ + .062), s_ * (L_ + .062), -.030), bend=(0, 0, .016), n=9)], [.0165 * (1 - i / 8.7) + .0008 for i in range(9)], pbr('rexclaw', '#1d1a1a', rough=.3, spec=.5), ft, 14)
            s.legs[sd] = (pv, ft)
