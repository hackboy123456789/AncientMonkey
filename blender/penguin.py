"""The hero: a round penguin in a bow tie. One sculpted skin, thousands of short feathers. Faces +x, feet on z=0, about .60 high."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap
from sculpt import *
import sculpt
SS = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
PAL = dict(hero=dict(back='#141c33', back2='#2f4a86', white='#f6f3ea', cream='#ffd27a', cheek='#ff9d1e', beak='#ff8a1c', beak2='#26222c', foot='#f07a24', iris=('#d98a24', '#5a2608'), tie='#e0252e', lid='#38486e'))
for k, v in dict(q1=dict(tie='#2f7fe0', cheek='#ffb52e'), q2=dict(tie='#f2b51c', cheek='#ff7f2a'), q3=dict(tie='#2fa866', cheek='#ffc23a'), q4=dict(tie='#9a55d8', cheek='#ff9d1e')).items(): PAL[k] = dict(PAL['hero'], **v)
def fbm(P, s, o=2, sd=0): return np.array([noise.fractal(Vector(p) * s + Vector((sd, 0, 0)), 1.0, 2.0, o) for p in P])

def bodycol(C):
    B1, B2, WH, CR, CH = [C3(C[k]) for k in ('back', 'back2', 'white', 'cream', 'cheek')]
    def f(P):
        P = np.atleast_2d(P); x, y, z = P.T; r = np.hypot(x, y) + 1e-6; fr = x / r; n = np.sin(x * 90 + 3 * np.sin(z * 40)) * .03
        c = np.tile(B1, (len(P), 1)) * (1 + 0 * x[:, None]); hl = SS(.25, -.7, fr)[:, None]; c = c + (B2 - B1) * hl * .8                                   # blue shine on the back
        bib = SS(.18, .34, fr + n - .30 * SS(.10, .03, z)) * SS(.415, .395, z + .10 * np.abs(y) + n * .2); w = np.tile(WH, (len(P), 1)); w = w + (CR - WH) * (SS(.27, .40, z) * .95)[:, None]; c = c + (w - c) * bib[:, None]
        e = np.hypot((x + .012) / .040, (z - .452 + .35 * (x + .012)) / .050); ck = SS(1.10, .80, e + n * 2) * SS(.050, .066, np.abs(y)); c = c + (CH - c) * ck[:, None]                 # cheek patch
        nk = SS(.40, .43, z) * SS(.47, .44, z) * SS(.55, .30, np.abs(fr - .15)) * SS(.045, .06, np.abs(y)) * .75; c = c + (CR - c) * nk[:, None]; return c
    return f

def bowtie(name, par, at, s, col, rot=(0, 0, 0)):
    """Satin bow: two puffed loops with folds, knot, band."""
    e = empty(name, at, par, rot=rot); e.scale = (s,) * 3; M_ = vmat('satin', rough=.33, spec=.5, sheen=.35, fine=.12, fscale=300); c = C3(col); out = []
    for sd in (1, -1):
        p = empty(f'{name}_l{sd}', (0, 0, 0), e); V_, C_ = [], []; n, m = 22, 32
        for i in range(n + 1):
            t = i / n; h = .16 + .40 * ss(.0, .85, t) - .03 * ss(.9, 1, t); th = .10 + .13 * math.sin(math.pi * min(1, t * .85 + .1)) if i < n else .05
            for j in range(m): a = j / m * math.tau; fo = 1 + .10 * math.cos(a * 5 + .5) * (1 - t) ** .6; V_.append((math.cos(a) * th * fo + .03 * math.sin(t * 3), sd * t * .86, math.sin(a) * h * (1 - .10 * math.cos(a) ** 2))); C_.append(c * (1 - .45 * (1 - t) ** 3 * abs(math.cos(a * 2.5))) * (1 + .12 * math.sin(a * 3)))
        F_ = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)] + [tuple(n * m + j for j in range(m))]; raw(f'{name}_m{sd}', V_, F_, C_, M_, p); out.append(p)
    k = sphere(name + '_k', (.05, 0, 0), (.15, .15, .19), M_, e, 28); paint(k, lambda p: c * (.92 + .16 * math.cos(p.y * 40))); return e, out

def beak(name, h, C, at=(.092, 0, -.004), s=1.0):
    """Hooked upper bill and lower jaw, horn with a dark ridge, pink inside. Returns bill pivot, jaw pivot, tongue."""
    e = empty(name, at, h); e.scale = (s,) * 3; BK = vmat('beak4', rough=.26, spec=.55, fine=.14, fscale=90, trans=.05); O, D_ = C3(C['beak']), C3(C['beak2']); MO = pbr('mouth4', '#a02a3c', rough=.35, spec=.5)
    u = limb(name + '_u', [(-.030, 0, .004), (.010, 0, .006), (.048, 0, .000), (.080, 0, -.010), (.094, 0, -.024)], [(.031, .024), (.0245, .0195), (.0165, .0140), (.0088, .0088), (.0015, .003)], BK, e, seg=40, n_per=10)
    for v in u.data.vertices: v.co.z = max(v.co.z, -.0075 - .20 * max(0, v.co.x - .070) ** .75)
    paint(u, lambda p: mix(O * (1 + .10 * noise.noise(p * 90)), D_, max(ss(.012, .022, p.z - .20 * (.05 - p.x)) * .95, ss(.074, .086, p.x)) if p.x > -.02 else 0))
    for sd in (1, -1): sphere(f'{name}_n{sd}', (.020, .0180 * sd, .0115), (.0065, .0022, .0022), pbr('nostril', '#2a1512', rough=.45), e, 14, rot=(0, R(8), R(-12 * sd)))
    j = empty(name + '_jaw', (-.012, 0, -.006), e); lo = limb(name + '_lo', [(-.018, 0, -.004), (.020, 0, -.006), (.056, 0, -.0075), (.084, 0, -.0060)], [(.026, .012), (.0215, .0105), (.0135, .0078), (.0035, .0030)], BK, j, seg=36, n_per=10); MC = C3('#a83348')
    for v in lo.data.vertices: v.co.z = min(v.co.z, -.0005)
    paint(lo, lambda p: MC if p.z > -.0012 and abs(p.y) < .8 * np.interp(p.x, (-.018, .02, .056, .084), (.026, .0215, .0135, .0035)) else mix(O, D_, ss(.060, .078, p.x))); sphere(name + '_roof', (.010, 0, -.0045), (.034, .024, .004), MO, e, 24)
    t = empty(name + '_tg', (-.006, 0, .001), j); limb(name + '_tgm', [(0, 0, 0), (.026, 0, .002), (.050, 0, .0005), (.062, 0, -.001)], [(.014, .004), (.015, .0048), (.011, .004), (.004, .002)], pbr('tongue4', '#f28a98', rough=.3, spec=.55), t, seg=22); return e, j, t

def webfoot(name, par, C, s=1.0):
    """Fat orange foot: three toes, web between, dark claws, all one skin."""
    SK = scales('foot4', big=150, small=320, rough=.42, bump=.45, coat=.15, dark=.72); O = C3(C['foot']); D_ = O * .55; ps = [sphere('t', (0, 0, .020), (.030, .028, .022), None, None, 20)]; tips = []
    for a in (-24, 0, 24): d = Vector((math.cos(R(a)), math.sin(R(a)), 0)); ps.append(limb('t', [tuple(d * 0 + Vector((-.006, 0, .018))), tuple(d * .040 + Vector((0, 0, .017))), tuple(d * .072 + Vector((0, 0, .013))), tuple(d * .094 + Vector((0, 0, .009)))], [(.014, .012), (.0125, .0115), (.0118, .0105), (.0060, .0060)], None, None, seg=14)); tips.append((d * .092 + Vector((0, 0, .009)), d))
    for a in (-12, 12): d = Vector((math.cos(R(a)), math.sin(R(a)), 0)); ps.append(sphere('t', tuple(d * .040 + Vector((0, 0, .009))), (.038, .0125, .0062), None, None, 20, rot=(0, 0, R(a))))
    for p in ps: p.data.materials.clear()
    bpy.context.view_layer.update(); o = melt(name + '_m', ps, .0032, 5, SK, par); sink(o, lambda p: -.0010 * max(0, math.sin(p.x * 420)) * ss(.02, .035, p.x) * ss(.012, .017, p.z)); paint(o, lambda p: mix(O, D_, ss(.014, .004, p.z) * .7) * (1 + .12 * noise.noise(p * 70)))
    for i, (q, d) in enumerate(tips): limb(f'{name}_c{i}', [tuple(q - d * .008), tuple(q + d * .006 + Vector((0, 0, .002))), tuple(q + d * .019 - Vector((0, 0, .006)))], [(.0050, .0052), (.0042, .0044), (.0006, .0006)], pbr('claw4', '#2c2630', rough=.3, spec=.5), par, seg=14)
    par.scale = (s,) * 3; return o

FAST = False
class Penguin:
    """Pivots: root > body(hips) > chest > neck > head; flip[sd] = (shoulder, mid); legs[sd]; tail. hd = face parts."""
    bz = .145
    def __init__(s, name='pg', C='hero', tie=True, furn=1.0, flippers=True):
        C = s.C = PAL[C] if isinstance(C, str) else C; s.name = name; s.root = empty(name); s.body = empty(name + '_body', (0, 0, s.bz), s.root); s.chest = empty(name + '_chest', (-.004, 0, .135), s.body); s.neck = empty(name + '_neck', (.0, 0, .115), s.chest); s.head = empty(name + '_head', (.012, 0, .070), s.neck); H = Vector((.008, 0, .465)); SK = vmat('pskin', rough=.85, spec=.08)
        p = [sphere('q', (.004, 0, .185), (.132, .138, .150), None, None, 40), sphere('q', (.026, 0, .150), (.118, .120, .115), None, None, 40), sphere('q', (.006, 0, .290), (.108, .114, .120), None, None, 40), sphere('q', (.006, 0, .375), (.082, .086, .085), None, None, 32), sphere('q', tuple(H), (.094, .092, .086), None, None, 40), sphere('q', tuple(H + Vector((.040, 0, -.012))), (.066, .062, .054), None, None, 32), limb('q', [(-.09, 0, .12), (-.135, 0, .070), (-.178, 0, .035)], [(.055, .045), (.040, .022), (.012, .006)], None, None, seg=20)]
        for sd in (1, -1): p.append(sphere('q', tuple(H + Vector((.038, .054 * sd, .026))), (.034, .034, .034), None, None, 24)); p.append(sphere('q', tuple(H + Vector((.034, .056 * sd, -.030))), (.034, .026, .028), None, None, 24)); p.append(limb('q', [(.0, .060 * sd, .11), (.012, .064 * sd, .062), (.012, .064 * sd, .030)], [(.055, .055), (.036, .036), (.022, .022)], None, None, seg=18))
        for q in p: q.data.materials.clear()
        upd(); s.skin = melt(name + '_skin', p, .0065, 8, SK, s.root); s.flip = {}
        if flippers:
            for sd in (1, -1):
                sh = empty(f'{name}_sh{sd}', (.0, .098 * sd, .052), s.chest); el = empty(f'{name}_el{sd}', (.004, .040 * sd, -.075), sh); s.flip[sd] = (sh, el)
        s.legs = {}
        for sd in (1, -1): a = empty(f'{name}_leg{sd}', (.012, .064 * sd, -.085), s.body); f_ = empty(f'{name}_foot{sd}', (0, 0, -.052), a, rot=(0, 0, R(9 * sd))); webfoot(f'{name}_ft{sd}', f_, C, 1.12); s.legs[sd] = (a, f_)
        s.tail = empty(name + '_tail', (-.10, 0, -.035), s.body); upd()
        rg = s.rig = Rig(name, s.root); rg.add(s.body, (.0, 0, .10), (.0, 0, .20), .135).add(s.chest, (0, 0, .25), (0, 0, .33), .115).add(s.neck, (.004, 0, .385), (.006, 0, .405), .085).add(s.head, tuple(H + Vector((-.01, 0, -.005))), tuple(H + Vector((.04, 0, .01))), .115).add(s.tail, (-.13, 0, .075), (-.18, 0, .035), .05)
        for sd in (1, -1): rg.add(s.legs[sd][0], (.012, .064 * sd, .055), (.012, .064 * sd, .025), .030)
        if flippers:
            for sd in (1, -1): rg.add(s.flip[sd][0], (0, .102 * sd, .32), (.004, .130 * sd, .265), .034, None).add(s.flip[sd][1], (.004, .140 * sd, .245), (.008, .170 * sd, .13), .040, None)
        rg.build(); cf = s.cf = bodycol(C); P = co(s.skin); c = cf(P); at = s.skin.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(c * .8, 0, 1), np.ones((len(c), 1))], 1).astype('f').ravel()); s.nb = 7; bb = set(range(7)); rg.bind(s.skin, bones=bb)
        n = int((78000 if not FAST else 12000) * furn); wd = .0019 if not FAST else .0045; kp = lambda P: ~((P[:, 0] > .098) & (P[:, 2] > .440) & (P[:, 2] < .478) & (np.abs(P[:, 1]) < .021)) & (P[:, 2] > .040); ln = lambda P: .0165 - .007 * SS(.40, .46, P[:, 2]) + .012 * SS(.09, .05, P[:, 2]) + .006 * SS(.40, .30, P[:, 2]) * SS(.0, .08, P[:, 0])
        def fl(P): f = np.zeros_like(P); f[:, 2] = -1; hd = P[:, 2] > .42; f[hd] = np.stack([-1 * np.ones(hd.sum()), P[hd, 1] * 2, -.25 - (P[hd, 2] - .46) * -4], 1); return f
        f, rp = fur(name + '_fur', s.skin, cf, fl, n, ln, wd, .42, kp, clump=.012); rg.bind(f, P=rp, bones=bb); s.fur = f
        if flippers: s._flippers(C, n)
        t = random.Random(4); V = []
        for i in range(9): a = (t.random() - .5) * 60; q = limb(f'{name}_tuft{i}', [(-.01 + .003 * i, .002 * (i % 3 - 1), .080), (-.022 + .004 * i, .003 * (i % 3 - 1) + a * .0002, .104), (-.044 + .006 * i, a * .0006, .118 - .001 * i)], [(.0045, .0022), (.0036, .0018), (.0004, .0004)], furm(), s.head, seg=8); paint(q, lambda p: C3(C['back2']))
        s._face(C); s.tie = bowtie(name + '_tie', s.neck, (.092, 0, -.042), .082, C['tie'], (0, R(-14), 0)) if tie else None
    def _flippers(s, C, n):
        for sd in (1, -1):
            V_, F_ = [], []; m, k = 26, 20
            for i in range(m + 1):                                                                            # paddle: thick front edge, thin back edge
                t = i / m; ax = Vector((.0, .085, .335)).lerp(Vector((.0, .128, .27)), min(1, t * 3)) if t < .333 else Vector((.0, .128, .27)).lerp(Vector((.012, .190, .092)), (t - .333) / .667); w = (.030 + .014 * math.sin(math.pi * min(1, t * 1.35))) * (1 if t < .8 else math.sqrt(max(0, 1 - ((t - .8) / .2) ** 2)) + .02); th = .017 * (1 - .55 * t) * (1 if t < .9 else math.sqrt(max(.02, 1 - ((t - .9) / .1) ** 2))); nx = Vector((0, .93, .36))
                for j in range(k): a = j / k * math.tau; V_.append(tuple(Vector((ax.x + math.cos(a) * w - .006, 0, 0)) + Vector((0, ax.y, ax.z)) + nx * math.sin(a) * th * (1 + .5 * math.cos(a))))
            V_ = [(x, y * sd, z) for x, y, z in V_]; F_ = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)[::sd] for i in range(m) for j in range(k)] + [tuple(range(k))[::-sd], tuple(m * k + j for j in range(k))[::sd]]
            q = raw(f'{s.name}_fl{sd}', V_, F_, [(1, 1, 1)] * len(V_), vmat('pskin'), s.root); B1, B2, W_ = C3(C['back']), C3(C['back2']), C3(C['white'])
            def cf(P): o = P[:, 1] * sd * .93 + P[:, 2] * .36; ax = np.interp(P[:, 2], (.092, .27, .335), (.190 * .93 + .092 * .36, .128 * .93 + .27 * .36, .085 * .93 + .335 * .36)); c = np.tile(B1, (len(P), 1)); c = c + (B2 - B1) * SS(.0, .010, o - ax)[:, None] * .8; c = c + (W_ - c) * (SS(.001, -.003, o - ax))[:, None]; return c + (B2 * 1.5 - c) * (SS(.028, .034, P[:, 0]) * .5)[:, None]
            c = cf(co(q)); q.data.color_attributes['Col'].data.foreach_set('color', np.concatenate([c * .85, np.ones((len(c), 1))], 1).astype('f').ravel()); f, rp = fur(f'{s.name}_flf{sd}', q, cf, lambda P: np.tile(np.array([-.35, .15 * sd, -1.0]), (len(P), 1)), n // 8, .010, .0019 if not FAST else .004, .28, None, seed=5); bb = {1, 7 + 2 * (sd < 0), 8 + 2 * (sd < 0)}; s.rig.bind(q, bones=bb); s.rig.bind(f, P=rp, bones=bb)
    def _face(s, C):
        h = s.head; o = s.hd = {}; o['eyes'] = []
        for sd in (1, -1): e = eye(f'{s.name}_eye{sd}', h, .0335, sd, C['iris'], C['lid'], '#141a2c', turn=38); e['root'].location = (.058, .047 * sd, .032); o['eyes'].append(e)
        o['bill'], o['jaw'], o['tongue'] = beak(s.name + '_bk', h, C, (.090, 0, -.012), 1.08); o['brows'] = []
        for sd in (1, -1): w = empty(f'{s.name}_brow{sd}', (.066, .046 * sd, .068), h); b = limb(w.name + '_m', [(-.018, .016 * sd, -.004), (-.002, .006 * sd, .003), (.012, -.012 * sd, .001)], [(.002, .002), (.0052, .0044), (.0022, .002)], furm(), w, seg=14); paint(b, lambda p: C3(C['cream']) * .95); o['brows'].append(w)
