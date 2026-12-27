"""The hero in both forms, one face. Hamster: round, on two or four paws, cheeks can puff. Brachio: the same guy as a Brachiosaurus whose
front legs and neck really get longer while the camera runs (no swap, no cut). Both face +x, feet on z=0. Plus the plastic ball."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap
from sculpt import *
import sculpt
SS = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
C = dict(gold='#e58a2a', dark='#8a4517', white='#fff3df', cream='#ffdca0', pink='#f0a49a', iris=('#7a431c', '#1d0d06'), lid='#c87a30', rim='#2a150c')
FAST = False

def headparts(H, k):
    """Closed lumps of the head around point H, size k (k=1: hamster)."""
    v = lambda *a: tuple(H + Vector(a) * k); r = lambda *a: tuple(x * k for x in a)
    p = [sphere('q', v(0, 0, 0), r(.108, .120, .098), None, None, 40), sphere('q', v(.070, 0, -.030), r(.062, .062, .048), None, None, 32)]
    for sd in (1, -1): p += [sphere('q', v(.045, .074 * sd, -.042), r(.056, .056, .054), None, None, 28), sphere('q', v(.056, .050 * sd, .034), r(.040, .040, .040), None, None, 24)]
    return p

def face(s, h, k):
    """Everything on the head: eyes, lids, brows, nose, teeth, jaw, tongue, ears, whiskers. Positions relative to the head pivot."""
    nm = s.name; e_ = empty(nm + '_fc', (0, 0, 0), h); e_.scale = (k,) * 3; o = s.hd = dict(eyes=[], brows=[], ears=[])
    for sd in (1, -1):
        e = eye(f'{nm}_eye{sd}', e_, .0335, sd, C['iris'], C['lid'], C['rim'], turn=44, pup=25, iang=46); e['root'].location = (.070, .053 * sd, .036); o['eyes'].append(e)
        w = empty(f'{nm}_brow{sd}', (.080, .048 * sd, .071), e_); b = limb(w.name + '_m', [(-.018, .016 * sd, -.004), (-.002, .005 * sd, .003), (.012, -.012 * sd, .001)], [(.0022, .002), (.0056, .0046), (.0024, .002)], furm(), w, seg=14); paint(b, lambda p: C3(C['dark']) * .8); o['brows'].append(w)
        ea = empty(f'{nm}_ear{sd}', (-.022, .078 * sd, .078), e_, rot=(R(-24 * sd), R(-6), R(24 * sd))); V_, F_, C_ = [], [], []; n, m = 30, 12
        for i in range(m + 1):                                                                              # round ear: a soft cup
            t = i / m
            for j in range(n): a = j / n * math.tau; x = -.012 * (1 - t * t) + .010 * t ** 3; V_.append((x, math.cos(a) * .040 * t, .030 + math.sin(a) * .043 * t)); C_.append(mix(C3(C['pink']), C3(C['dark']) * 1.3, ss(.70, .86, t)))
        F_ = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]; ob = raw(ea.name + '_m', V_, F_, C_, vmat('ear4', rough=.6, spec=.2, trans=.25, sheen=.2), ea); sm = ob.modifiers.new('t', 'SOLIDIFY'); sm.thickness = .007; sm.offset = -1; o['ears'].append(ea)
    sphere(nm + '_nose', (.133, 0, -.012), (.011, .015, .010), pbr('nose4', '#e8707a', rough=.25, spec=.6), e_, 24)
    MO = pbr('mouth4', '#8a2236', rough=.35, spec=.5); sphere(nm + '_mth', (.074, 0, -.062), (.042, .034, .017), MO, e_, 28)
    j = o['jaw'] = empty(nm + '_jaw', (.020, 0, -.058), e_); q = sphere(nm + '_chin', (.052, 0, -.014), (.044, .038, .016), vmat('pskin', rough=.85, spec=.08), j, 32); paint(q, lambda p: C3(C['white']) * .95 if p.z < .004 else C3('#8a2236'))
    for v in q.data.vertices: v.co.z = min(v.co.z, .25)
    t = o['tongue'] = empty(nm + '_tg', (.030, 0, -.001), j); sphere(nm + '_tgm', (.022, 0, 0), (.028, .021, .006), pbr('tongue4', '#f28a98', rough=.3, spec=.55), t, 24)
    TM = vmat('tooth4', rough=.22, spec=.55, trans=.10)
    for sd in (1, -1): q = box(f'{nm}_tooth{sd}', (.009, .0125, .026), (.119, .0066 * sd, -.056), TM, e_, (0, R(6), 0)); bv = q.modifiers.new('b', 'BEVEL'); bv.width = .0035; bv.segments = 3; paint(q, lambda p: C3('#fff6df'))
    WM = pbr('whisk', '#fff8ec', rough=.4, spec=.4)
    for sd in (1, -1):
        for i in range(4): a = R(-22 + 14 * i); L = .105; p0 = Vector((.112, .030 * sd, -.020 - .004 * i)); d = Vector((.10, .95 * sd, math.sin(a) * .8)).normalized(); tube(f'{nm}_wh{sd}{i}', [tuple(p0 + d * L * t - Vector((.05 * t * t, 0, .03 * t * t))) for t in (0, .33, .66, 1)], [.0011, .0009, .0007, .0002], WM, e_, 6)

def headcol(h, y):
    """Colour on the head, h = points relative to the head centre in hamster size."""
    G, D_, W, CR = [np.array(C3(C[k])) for k in ('gold', 'dark', 'white', 'cream')]; x, z = h[:, 0], h[:, 2]; n = np.sin(x * 90 + 3 * np.sin(z * 40)) * .004; ay = np.abs(y)
    c = np.tile(G, (len(h), 1)); c = c + (D_ - c) * (SS(.030, .012, ay) * SS(.05, .085, z) * SS(.075, .02, x) * .65)[:, None]                                    # dark stripe over the head
    mz = np.maximum(SS(.064, .050, np.hypot(ay * .92, z + .046 + n)) * SS(.02, .05, x), SS(.011, .006, ay + n) * SS(.0, .06, x) * SS(.10, .06, z)); c = c + (W - c) * mz[:, None]              # white muzzle and blaze
    ck = SS(1.1, .8, np.hypot((x - .012) / .052, (z + .046 + n) / .052)) * SS(.060, .082, ay); c = c + (CR - c) * ck[:, None]; return c + (W - c) * (SS(-.066, -.084, z + n))[:, None]

def setcol(o, c): at = o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1))], 1).astype('f').ravel())

def paw(nm, par, k=1.0, toes=4, back=False):
    SK = scales('pawskin', big=120, small=300, rough=.45, bump=.2, coat=.12, dark=.9); O = C3(C['pink']); L = .062 if back else .036; ps = [sphere('t', (.012 if back else .004, 0, .013), (.034 if back else .020, .021, .014), None, None, 20)]
    for i in range(toes): a = R((i - (toes - 1) / 2) * (17 if back else 24)); d = Vector((math.cos(a), math.sin(a), 0)); ps.append(limb('t', [(.004, 0, .012), tuple(d * L * .7 + Vector((0, 0, .012))), tuple(d * L + Vector((0, 0, .007)))], [(.009, .009), (.0076, .0074), (.0050, .0050)], None, None, seg=12))
    for p in ps: p.data.materials.clear()
    upd(); o = melt(nm + '_m', ps, .0026, 5, SK, par); paint(o, lambda p: O * (1 + .10 * noise.noise(p * 60)))
    for i in range(toes): a = R((i - (toes - 1) / 2) * (17 if back else 24)); d = Vector((math.cos(a), math.sin(a), 0)); q = d * L + Vector((0, 0, .008)); limb(f'{nm}_c{i}', [tuple(q), tuple(q + d * .009 + Vector((0, 0, .001))), tuple(q + d * .017 - Vector((0, 0, .005)))], [(.0030, .0030), (.0024, .0024), (.0004, .0004)], pbr('claw5', '#f3e2c4', rough=.3, spec=.5), par, seg=10)
    par.scale = (k,) * 3; return o

class Hamster:
    """Pivots: root > body > chest > head; arm[sd]=(shoulder, hand); legs[sd]=(hip, foot); cheek[sd] scale puffs a cheek."""
    bz = .150; H = Vector((.052, 0, .400))
    def __init__(s, name='hm', furn=1.0):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', (0, 0, s.bz), s.root); s.chest = empty(name + '_chest', (.004, 0, .095), s.body); s.head = empty(name + '_head', (.022, 0, .085), s.chest); H = s.H; hp = Vector((.026, 0, .330)); SK = vmat('pskin', rough=.85, spec=.08)
        p = [sphere('q', (-.012, 0, .160), (.148, .152, .150), None, None, 40), sphere('q', (.010, 0, .245), (.122, .130, .120), None, None, 40), sphere('q', (.030, 0, .325), (.100, .112, .085), None, None, 32)] + headparts(H, 1)
        for sd in (1, -1): p += [sphere('q', (.030, .092 * sd, .075), (.070, .050, .064), None, None, 24), limb('q', [(.055, .088 * sd, .265), (.100, .098 * sd, .235), (.135, .080 * sd, .225)], [(.036, .036), (.027, .027), (.017, .017)], None, None, seg=18)]
        for q in p: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_skin', p, .0062, 7, SK, s.root); s.arm, s.legs, s.cheek = {}, {}, {}
        for sd in (1, -1):
            a = empty(f'{name}_sh{sd}', (.055, .088 * sd, .020), s.chest); f = empty(f'{name}_hd{sd}', (.085, -.008 * sd, -.040), a); paw(f'{name}_pw{sd}', f, 1.05); s.arm[sd] = (a, f)
            a = empty(f'{name}_hip{sd}', (.030, .094 * sd, -.080), s.body); f = empty(f'{name}_ft{sd}', (.030, .004 * sd, -.068), a, rot=(0, 0, R(12 * sd))); paw(f'{name}_fm{sd}', f, 1.15, 5, True); s.legs[sd] = (a, f)
            s.cheek[sd] = empty(f'{name}_ck{sd}', tuple(H + Vector((.030, .070 * sd, -.044)) - Vector((.026, 0, .330))), s.head)
        s.tail = empty(name + '_tail', (-.150, 0, -.045), s.body); q = limb(name + '_tm', [(.02, 0, 0), (-.018, 0, .006), (-.034, 0, .012)], [(.016, .016), (.013, .013), (.004, .004)], vmat('pskin'), s.tail, seg=16); paint(q, lambda p: C3(C['pink'])); upd()
        rg = s.rig = Rig(name, s.root); rg.add(s.body, (-.01, 0, .12), (0, 0, .20), .155).add(s.chest, (.010, 0, .245), (.022, 0, .300), .115).add(s.head, tuple(H + Vector((-.02, 0, 0))), tuple(H + Vector((.05, 0, -.01))), .118)
        for sd in (1, -1): rg.add(s.arm[sd][0], (.075, .096 * sd, .250), (.135, .080 * sd, .225), .034, None, 1.3).add(s.legs[sd][0], (.030, .094 * sd, .075), (.040, .096 * sd, .045), .050).add(s.cheek[sd], tuple(H + Vector((.030, .070 * sd, -.044))), tuple(H + Vector((.040, .082 * sd, -.046))), .050, lambda p, sd=sd: 1.0 * (p[1] * sd > .035), 1.1)
        rg.build(); G, D_, W, CR = [np.array(C3(C[k])) for k in ('gold', 'dark', 'white', 'cream')]; Hn = np.array(H)
        def cf(P):
            P = np.atleast_2d(P); x, y, z = P.T; n = np.sin(x * 70 + 3 * np.sin(z * 40)) * .012; c = np.tile(G, (len(P), 1)); c = c + (D_ - c) * (SS(.034, .012, np.abs(y)) * SS(-.02, -.08, x) * .6)[:, None]
            r = x / (np.hypot(x + .02, y) + 1e-6); be = np.maximum(SS(.20, .42, r + n * 3), SS(.075, .045, z)); c = c + (W - c) * be[:, None]; bnd = SS(.018, .010, np.abs(z - .255 - .10 * x + n * .5)) * SS(.3, .0, r); c = c + (CR - c) * bnd[:, None] * .85; hd = SS(.300, .335, z); return c * (1 - hd)[:, None] + headcol(P - Hn, y) * hd[:, None]
        s.cf = cf; P = co(o); setcol(o, cf(P) * .85); rg.bind(o); kp = lambda P: ~((np.abs(P[:, 1]) < .034) & (P[:, 0] > H.x + .062) & (P[:, 2] < H.z - .052) & (P[:, 2] > H.z - .080)) & (P[:, 2] > .018)
        def fl(P): x, y, z = P.T; f = np.stack([-.5 * np.ones(len(P)), y * 1.5, -1 * np.ones(len(P))], 1); hd = z > .33; f[hd] = np.stack([-1 * np.ones(hd.sum()), y[hd] * 4, .35 * np.sign(z[hd] - H.z + .01)], 1); return f
        ln = lambda P: .021 - .011 * SS(.33, .37, P[:, 2]) * SS(.05, .10, P[:, 0]) + .006 * SS(.30, .20, P[:, 2]); n = int((76000 if not FAST else 12000) * furn); f, rp = fur(name + '_fur', o, cf, fl, n, ln, .0017 if not FAST else .0042, .46, kp, clump=.014); rg.bind(f, P=rp); s.fur = f
        h = empty(name + '_h', tuple(H - Vector((.026, 0, .330))), s.head); s.hc = h; face(s, h, 1.0)

class Brachio:
    """Grown-up form. B(...) in hact.py sets fl (front legs 0..1) and nl (neck 0..1). Shoulder about 2.6 high, head up to 6 at full length."""
    HIP = Vector((-.95, 0, 1.62)); NS = 6; NL = 3.7; K = 4.5; LF = 2.02; ND = Vector((math.cos(R(62)), 0, math.sin(R(62))))
    def __init__(s, name='br', furn=1.0):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', tuple(s.HIP), s.root); hip = s.HIP; D = s.ND; N0 = Vector((1.02, 0, 2.72)); L = s.NL / s.NS; H = s.H = N0 + D * s.NL + Vector((.14, 0, .20)); SK = vmat('pskin', rough=.85, spec=.08); s.L = L
        p = [limb('q', [(1.12, 0, 2.70), (.72, 0, 2.42), (.10, 0, 2.02), (-.60, 0, 1.72), (-1.20, 0, 1.55), (-1.75, 0, 1.38), (-2.40, 0, 1.14), (-3.05, 0, .92), (-3.60, 0, .80), (-3.95, 0, .78)], [(.38, .44), (.70, .74), (.90, .86), (.88, .82), (.68, .64), (.36, .38), (.22, .23), (.13, .13), (.07, .07), (.015, .015)], None, None, seg=40, n_per=6)]
        p.append(limb('q', [tuple(N0 - D * .55), tuple(N0 + D * .1), tuple(N0 + D * 1.0), tuple(N0 + D * 2.2), tuple(N0 + D * 3.3), tuple(H + Vector((-.06, 0, -.02)))], [(.50, .56), (.40, .46), (.295, .32), (.240, .250), (.225, .230), (.20, .22)], None, None, seg=34, n_per=8, up=(1, 0, 0))); p += headparts(H, s.K)
        for sd in (1, -1):
            p.append(limb('q', [(.66, .40 * sd, 2.50), (.70, .52 * sd, 1.95), (.72, .55 * sd, 1.20), (.70, .55 * sd, .55), (.72, .55 * sd, .14), (.72, .55 * sd, .015)], [(.32, .26), (.315, .27), (.215, .205), (.190, .190), (.225, .225), (.225, .225)], None, None, seg=26, up=(1, 0, 0)))
            p.append(limb('q', [(-.95, .30 * sd, 1.70), (-.92, .48 * sd, 1.25), (-.88, .50 * sd, .72), (-.95, .50 * sd, .14), (-.95, .50 * sd, .015)], [(.46, .32), (.40, .30), (.23, .21), (.225, .220), (.225, .220)], None, None, seg=26, up=(1, 0, 0)))
        for q in p: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_skin', p, .040, 9, SK, s.root); s.nk = []; s.nb = []; par = s.body; at = N0 - hip; nd_ = Vector((0, 0, 1)).rotation_difference(D).to_euler()
        for i in range(s.NS): e = empty(f'{name}_n{i}', tuple(at), par); b = empty(f'{name}_nb{i}', (0, 0, 0), e, rot=tuple(nd_)); s.nk.append(e); s.nb.append(b); par, at = e, D * L
        s.head = empty(name + '_head', tuple(D * L), s.nk[-1]); s.hc = empty(name + '_h', tuple(H - N0 - D * s.NL), s.head); s.leg = {}; s.cheek = {}
        for sd in (1, -1):
            a = empty(f'{name}_fs{sd}', tuple(Vector((.70, .52 * sd, 2.02)) - hip), s.body); m = empty(f'{name}_fm{sd}', (0, 0, 0), a); f = empty(f'{name}_ff{sd}', (.02, .03 * sd, -2.02), a); s.leg['f', sd] = (a, m, f)
            a = empty(f'{name}_hs{sd}', tuple(Vector((-.93, .46 * sd, 1.32)) - hip), s.body); m = empty(f'{name}_hm{sd}', (0, 0, 0), a); f = empty(f'{name}_hf{sd}', (-.02, .04 * sd, -1.32), a); s.leg['h', sd] = (a, m, f)
            for q in 'fh':
                for i in range(4 if q == 'h' else 3): t = R((i - (1.5 if q == 'h' else 1)) * 30); d = Vector((math.cos(t), math.sin(t), 0)); n_ = sphere(f'{name}_nl{q}{sd}{i}', tuple(d * .205 + Vector((0, 0, .062))), (.060, .058, .062), pbr('claw5b', '#f4dcc0', rough=.35, spec=.45), s.leg[q, sd][2], 20, rot=(0, 0, t))
            s.cheek[sd] = empty(f'{name}_ck{sd}', tuple(Vector((.030, .070 * sd, -.044)) * s.K), s.hc)
        s.tail = []; par = s.body; pt = [Vector((-1.75, 0, 1.38)), Vector((-2.40, 0, 1.14)), Vector((-3.05, 0, .92)), Vector((-3.60, 0, .80))]; pr = hip
        for i, q in enumerate(pt): e = empty(f'{name}_t{i}', tuple(q - pr), par); s.tail.append(e); par, pr = e, q
        s.belly = empty(name + '_belly', tuple(Vector((-.10, 0, 1.85)) - hip), s.body); upd(); rg = s.rig = Rig(name, s.root); rg.add(s.body, (.80, 0, 2.30), (-1.35, 0, 1.52), .74).add(s.belly, (.42, 0, 1.62), (-.62, 0, 1.28), .62, lambda p: float(np.clip((2.05 - p[2]) / .5, 0, 1)) * (p[2] > .85), 1.15)
        for i in range(s.NS): a = N0 + D * L * i; rg.add(s.nb[i], tuple(a + D * .04), tuple(a + D * (L - .04)), (.42, .32, .28, .25, .23, .23)[i], None, 1.1)
        rg.add(s.head, tuple(H + Vector((-.08, 0, 0))), tuple(H + Vector((.2, 0, -.04))), .55)
        for sd in (1, -1):
            sg = lambda p, sd=sd: 1.0 * (p[1] * sd > .10); rg.add(s.leg['f', sd][1], (.70, .53 * sd, 1.72), (.71, .55 * sd, .36), .25, sg).add(s.leg['f', sd][2], (.72, .55 * sd, .20), (.72, .55 * sd, .02), .22, sg)
            rg.add(s.leg['h', sd][1], (-.92, .49 * sd, 1.08), (-.92, .50 * sd, .36), .26, sg).add(s.leg['h', sd][2], (-.95, .50 * sd, .20), (-.95, .50 * sd, .02), .22, sg); rg.add(s.cheek[sd], tuple(H + Vector((.030, .070 * sd, -.044)) * s.K), tuple(H + Vector((.040, .082 * sd, -.046)) * s.K), .225, lambda p, sd=sd: 1.0 * (p[1] * sd > .12) * (p[2] > H.z - .65), 1.1)
        for i, q in enumerate(pt): nx = pt[i + 1] if i < 3 else Vector((-3.95, 0, .78)); rg.add(s.tail[i], tuple(q), tuple(nx), (.36, .24, .15, .08)[i])
        rg.build(); G, D_, W, CR = [np.array(C3(C[k])) for k in ('gold', 'dark', 'white', 'cream')]; Hn, Nn, Dn = np.array(H), np.array(N0), np.array(D); Pp = np.array(Vector((D.z, 0, -D.x)))
        def cf(P):
            P = np.atleast_2d(P); x, y, z = P.T; t = (P - Nn) @ Dn; isn = (t > .0) & (x > .9); hd = SS(s.NL - .22, s.NL - .02, t) * (x > 1.5); n = np.sin(x * 9 + 3 * np.sin(z * 6)) * .05 + np.array([noise.noise(Vector(p) * 2.2) for p in P]) * .10
            zc = np.interp(x, (-3.9, -2.4, -1.2, -.6, .1, .7, 1.1), (.78, 1.12, 1.50, 1.66, 1.92, 2.28, 2.5)); rr = np.interp(x, (-3.9, -2.4, -1.2, -.6, .1, .7, 1.1), (.05, .20, .52, .68, .74, .66, .45)); u = np.where(isn, -((P - Nn) @ Pp) / .26, (z - zc) / rr)
            c = np.tile(G, (len(P), 1)); c = c + (D_ - c) * (SS(.55, .95, u + n) * SS(.50, .15, np.abs(y)) * .75)[:, None]; sp = np.array([noise.noise(Vector(p) * 2.7 + Vector((7, 0, 0))) for p in P]); c = c + (D_ - c) * (SS(.22, .38, sp) * SS(-.2, .2, u) * .5)[:, None]
            leg = (z < zc - rr * .75) & (np.abs(y) > .22) & ~isn; c = c + (W - c) * (SS(-.12, -.42, u + n) * ~leg)[:, None]; c = c + (W - c) * (SS(.52, .40, z + n) * leg)[:, None]; c = c + (CR - c) * (SS(-.02, -.18, u + n) * SS(-.42, -.22, u + n) * ~leg)[:, None] * .8
            return c * (1 - hd)[:, None] + headcol((P - Hn) / s.K, y / s.K) * hd[:, None]
        s.cf = cf; P = co(o); sk_ = cf(P) * .85; tn_ = (P - Nn) @ Dn; og = SS(.10, .30, sk_[:, 0] - sk_[:, 2]) * SS(s.NL - .9, s.NL - .6, tn_) * SS(H.x + .05, H.x - .15, P[:, 0]); sk_ = sk_ + (np.array(C3('#8d6030')) - sk_) * og[:, None]; setcol(o, sk_); rg.bind(o, 5); kp = lambda P: ~((np.abs(P[:, 1]) < .034 * s.K) & (P[:, 0] > H.x + .062 * s.K) & (P[:, 2] < H.z - .052 * s.K) & (P[:, 2] > H.z - .080 * s.K)) & (P[:, 2] > .10)
        def fl(P):
            t = (P - Nn) @ Dn; f = np.tile(np.array([-1, 0, -.45]), (len(P), 1)); f = np.where(((t > .05) & (P[:, 0] > .9))[:, None], -Dn, f); f = np.where(((P[:, 2] < 1.5) & (P[:, 0] > -1.4))[:, None], np.array([0, 0, -1.]), f); hd = t > s.NL - .1; h = (P - Hn) / s.K; return np.where(hd[:, None], np.stack([-np.ones(len(P)), h[:, 1] * 4, .35 * np.sign(h[:, 2] + .01)], 1), f)
        ln = lambda P: np.where((P - Nn) @ Dn > s.NL - .1, .062 - .030 * SS(.05, .10, (P[:, 0] - H.x) / s.K), .105 - .03 * (P[:, 2] < .9)); n = int((150000 if not FAST else 20000) * furn); f, rp = fur(name + '_fur', o, cf, fl, n, ln, .0062 if not FAST else .016, .44, kp, clump=.055); rg.bind(f, 5, P=rp); s.fur = f; face(s, s.hc, s.K)

# ------------------------------------------------------------------ the ball
def plastic(name='ballp', tint='#bfe9ff', rim=.62, base=.05):
    """Clear plastic: nearly nothing in the middle, bright and glossy at the edge."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, pw, mr, pb, tr, mx, ou = [N('ShaderNode' + k) for k in ('LayerWeight', 'Math', 'MapRange', 'BsdfPrincipled', 'BsdfTransparent', 'MixShader', 'OutputMaterial')]
    lw.inputs[0].default_value = .35; pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; mr.inputs['To Min'].default_value = base; mr.inputs['To Max'].default_value = rim; pb.inputs['Base Color'].default_value = lin(tint); pb.inputs['Roughness'].default_value = .06; pb.inputs['Specular IOR Level'].default_value = .9; tr.inputs[0].default_value = (.95, .985, 1, 1)
    L(lw.outputs['Facing'], pw.inputs[0]); L(pw.outputs[0], mr.inputs['Value']); L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(pb.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; m.use_transparent_shadow = True; return m
class Ball:
    """Hamster ball of radius 1 (scale root). spin = everything that rolls (seam, side caps, slots), glint stays with the light."""
    def __init__(s, name='bl', col='#ff3f6c', col2='#ffd23a'):
        s.root = empty('mv_' + name); s.spin = empty('mv_' + name + '_sp', (0, 0, 0), s.root); g = sphere(f'fx_{name}_g', (0, 0, 0), (1, 1, 1), plastic(), s.spin, 72); g.visible_shadow = False; A = vmat('ballrim', rough=.18, spec=.6, trans=.15); c1, c2 = C3(col), C3(col2); n = 72
        for k, y in enumerate((.62, -.62)): q = tube(f'mv_{name}_sm{k}', [(math.cos(i / n * math.tau) * .788, y, math.sin(i / n * math.tau) * .788) for i in range(n + 1)], [.017] * (n + 1), A, s.spin, 10); paint(q, lambda p: c1)
        for sd in (1, -1):                                                                                 # round caps left and right with a star of slots
            V_, F_, C_ = [], [], []; m = 48
            for i in range(m + 1):
                a = R(23) * i / m
                for j in range(n): t = j / n * math.tau; V_.append((math.sin(a) * math.cos(t) * 1.012, sd * (math.cos(a) * 1.012 + .02 * (i < m - 1)), math.sin(a) * math.sin(t) * 1.012)); C_.append(mix(c1, c2, 1.0 * (i / m < .45)))
            q = raw(f'mv_{name}_cap{sd}', V_, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-sd] for i in range(m) for j in range(n)], C_, A, s.spin)
            for i in range(8): t = i / 8 * math.tau; pts = [(math.sin(a) * math.cos(t), sd * math.cos(a), math.sin(a) * math.sin(t)) for a in [R(29 + 2.2 * u) for u in range(6)]]; q = tube(f'mv_{name}_sl{sd}{i}', [tuple(Vector(p) * 1.003) for p in pts], [.012, .017, .018, .018, .017, .012], A, s.spin, 8); paint(q, lambda p: c2 if i % 2 else c1)
        for i, (az, el, r) in enumerate(((-122, 50, 6), (-104, 41, 2.4))): q = cap(f'fx_{name}_gl{i}', 1.022, (math.cos(R(az)) * math.cos(R(el)), math.sin(R(az)) * math.cos(R(el)), math.sin(R(el))), r, emission('ball_hl_nofog', '#ffffff', 1.7), s.root, 26, 4); q.visible_shadow = False
    def __call__(s, at, r, roll=0, hd=0, sq=0):
        """at = contact point on the ground, r radius, roll angle in degrees, hd rolling direction."""
        s.root.location = (at[0], at[1], at[2] + r * (1 - sq)); s.root.scale = (r * (1 + sq * .5), r * (1 + sq * .5), r * (1 - sq)); s.spin.rotation_euler = (Matrix.Rotation(R(hd), 3, 'Z') @ Matrix.Rotation(R(roll), 3, 'Y')).to_euler()
