"""Four-legged cast of the fox Short. Quad = shared legs that find the ground (two bones each, length can change), long tail, face.
Fox: one model that turns into the Miacis by its own numbers (size, legs, tail, back feet, claws, ears). Croc: the running hunter. Both face +x, feet on z=0."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap
from sculpt import *
from anim import nz
from hamster import SS, setcol
FAST = [False]
KEYS = [('f', 1), ('f', -1), ('h', 1), ('h', -1)]

class Quad:
    TH = 1.0                                                                                    # thickness of the legs
    """LEG[q] = (hip, knee, foot) in root space for the left side (+y)."""
    def pivots(s):
        s.leg = {}; s.half = dict(f=empty(s.name + '_fore', (0, 0, 0), s.body), h=empty(s.name + '_rear', (0, 0, 0), s.body)); s.arch = dict(f=0.0, h=0.0)
        for q, sd in KEYS:
            hp, kn, ft = [Vector((v[0], v[1] * sd, v[2])) for v in s.LEG[q]]; n = f'{s.name}_{q}{sd}'
            a = empty(n + 'a', tuple(hp - s.HP), s.half[q]); a1 = empty(n + 'a1', (0, 0, 0), a); k = empty(n + 'k', tuple(kn - hp), a); k1 = empty(n + 'k1', (0, 0, 0), k); t = empty(n + 't', tuple(ft - kn), k); s.leg[q, sd] = (a, a1, k, k1, t)
        s.tail = []; par, pr = s.half['h'], s.HP
        for i, q in enumerate(s.TP[:-1]): e = empty(f'{s.name}_t{i}', tuple(Vector(q) - pr), par); l = empty(f'{s.name}_tl{i}', (0, 0, 0), e); s.tail.append((e, l, Vector(s.TP[i + 1]) - Vector(q))); par, pr = e, Vector(q)
    def bones(s, rg, rh, rk, rt):
        for q, sd in KEYS:
            hp, kn, ft = [Vector((v[0], v[1] * sd, v[2])) for v in s.LEG[q]]; a, a1, k, k1, t = s.leg[q, sd]; o = lambda p, sd=sd: 1.0 * (p[1] * sd > .0) * (p[2] < s.HP.z + .06 * s.U)
            rg.add(a1, tuple(hp), tuple(kn + (hp - kn) * .12), rh[q], o).add(k1, tuple(kn + (ft - kn) * .08), tuple(ft), rk[q], o)
        for i, (e, l, d) in enumerate(s.tail): p = Vector(s.TP[i]); rg.add(l, tuple(p), tuple(p + d * .96), rt[i])
    def spine(s, a, y=0):
        """a + = back arched up like an angry cat (feet gather), - = hollow (long leap). y = bends sideways."""
        s.arch = dict(f=a, h=-a); s.half['f'].rotation_euler = (0, R(a), R(y)); s.half['h'].rotation_euler = (0, R(-a), R(-y))
    def legs(s, tgt, p, L=1.0, fp=None, ft_yaw=0, bend=None):
        """tgt[key] = (x, z, yaw of the foot, pitch of the foot) in root space, side by side with the hip. L leg length."""
        for q, sd in KEYS:
            hp, kn, ft = [Vector((v[0], v[2])) for v in s.LEG[q]]; a, a1, k, k1, t = s.leg[q, sd]; b = s.body.location; o = hp - Vector((s.HP.x, s.HP.z)); ar = s.arch[q]; c_, s_ = math.cos(R(ar)), math.sin(R(ar)); o = Vector((o.x * c_ + o.y * s_, -o.x * s_ + o.y * c_)); c_, s_ = math.cos(R(p)), math.sin(R(p)); sx, sz = s.body.scale[0], s.body.scale[2]; o = Vector((o.x * sx, o.y * sz)); h = Vector((b.x + o.x * c_ + o.y * s_, b.z - o.x * s_ + o.y * c_))
            v1, v2 = kn - hp, ft - kn; L1, L2 = v1.length * L, v2.length * L; g = Vector(tgt[q, sd][:2]) - h; yo = (s.LEG[q][2][1] - s.LEG[q][0][1]) * sd; rl = 0.0
            if len(tgt[q, sd]) > 4: dy, dz = tgt[q, sd][4] - s.LEG[q][0][1] * sd, min(-.02, g.y); dp = math.sqrt(max(1e-4, dy * dy + dz * dz - yo * yo)); rl = (math.atan2(dz, dy) - math.atan2(-dp, yo) + math.pi) % math.tau - math.pi; g.y = -dp      # the leg swings out to the side from the hip
            D_ = max(abs(L1 - L2) + .02 * s.U, min((L1 + L2) * .998, g.length)); c1 = math.acos(max(-1, min(1, (L1 * L1 + D_ * D_ - L2 * L2) / (2 * L1 * D_)))); sg = 1 if (q == 'h') else -1
            th = math.atan2(g.y, g.x) + c1 * sg; kx, kz = L1 * math.cos(th), L1 * math.sin(th); e = g.normalized() * D_; s2 = math.atan2(e.y - kz, e.x - kx); w = lambda z: (z + math.pi) % math.tau - math.pi; P_ = R(p + ar); ra = w(-(th - math.atan2(v1.y, v1.x))) - P_; rk = w(-(s2 - math.atan2(v2.y, v2.x)) - ra - P_)
            a.rotation_mode = 'ZYX'; a.rotation_euler = (rl, ra, 0); k.rotation_euler = (0, rk, 0); a1.scale = k1.scale = (1, 1, 1)
            for leaf, v in ((a1, v1), (k1, v2)): leaf.scale = ((1 + (1 - L) * .10) * s.TH, (1 + (1 - L) * .10) * s.TH, L)
            k.location = Vector((v1.x, s.LEG[q][1][1] * sd - s.LEG[q][0][1] * sd, v1.y)) * L; k.location.y = (s.LEG[q][1][1] - s.LEG[q][0][1]) * sd; t.location = Vector((v2.x * L, (s.LEG[q][2][1] - s.LEG[q][1][1]) * sd, v2.y * L))
            t.rotation_euler = (Matrix.Rotation(-(ra + rk) - P_ + R(tgt[q, sd][3]), 3, 'Y') @ Matrix.Rotation(R(tgt[q, sd][2]) * sd, 3, 'Z')).to_euler()
    def tailpose(s, f, ln=1.0, th=1.0, tz=0, ty=0, curl=0, wag=0, wsp=.3, stiff=0, seed=3):
        n = len(s.tail)
        for i, (e, l, d) in enumerate(s.tail):
            if i: pd = s.tail[i - 1][2]; e.location = pd * ln
            l.scale = (ln, th, th); e.rotation_euler = (0, R((tz if i == 0 else 0) + curl / n * (i > 0) + 1.5 * nz(f, .05, seed + i)), R((ty * .5 if i == 0 else ty * .5 / (n - 1)) + wag * (.3 + .2 * i) * math.sin(f * wsp - i * .7)))
RUNK = dict(f=((0, -1.0, 0, 25), (.16, -1.12, .45, 80), (.42, -.30, 1.0, 105), (.66, .70, 1.0, 45), (.86, 1.28, .55, -18), (1, 1.0, 0, -6)),      # paw folds under the chest, then reaches far out and slaps down
            h=((0, -1.0, 0, 35), (.14, -1.38, .42, 85), (.34, -1.05, .90, 95), (.60, .15, .85, 50), (.84, 1.18, .35, 0), (1, 1.0, 0, 0)))          # kicks out behind, then swings right under the belly
def runstep(ph, A, lift, x0, z0=0.0, st=.34, P=(.44, .60, .0, .13)):
    """One leg after the other: back, back, long leap, front, front, gather. While a paw is down it stays on its spot of ground (A must fit the speed)."""
    o = {}
    for (q, sd), a in zip(KEYS, P):
        u = (ph - a) % 1.0; c = x0[q] + (.05 if q == 'f' else .16) * A
        if u < st: k = u / st; o[q, sd] = (c + A * (1 - 2 * k), z0, 0, 26 * ss(.72, 1, k)); continue
        v = (u - st) / (1 - st); K = RUNK[q]; i = max(j for j in range(len(K) - 1) if K[j][0] <= v); g = lambda j: K[max(0, min(len(K) - 1, j))]; t = (v - K[i][0]) / (K[i + 1][0] - K[i][0]); r = []
        for m in (1, 2, 3): a_, b_, c_, d_ = (g(i + j)[m] for j in (-1, 0, 1, 2)); r.append(b_ + .5 * t * (c_ - a_ + t * (2 * a_ - 5 * b_ + 4 * c_ - d_ + t * (3 * (b_ - c_) + d_ - a_))))
        o[q, sd] = (c + A * r[0], z0 + lift * max(0, r[1]), 0, r[2])
    return o
def runbody(ph):
    """(up -1..1, nose down -1..1, arch -1..1) of the body that belongs to runstep."""
    t = math.tau; return .7 * math.cos(t * (ph - .33)) + .3 * math.cos(2 * t * (ph - .33)), -math.cos(t * (ph - .22)), math.cos(t * (ph - .92)) + .15
def gait(kind, ph, A, lift, x0, z0=0.0):
    """Foot places for a running or walking cycle ph (1 = one full cycle). x0[q] = middle place under the hip."""
    P = {'gallop': (0.0, .13, .50, .60), 'bound': (0.0, .05, .48, .53), 'walk': (.0, .5, .75, .25), 'trot': (0, .5, .5, 0)}[kind]; st = {'gallop': .38, 'bound': .36, 'walk': .62, 'trot': .5}[kind]; o = {}
    for (q, sd), a in zip(KEYS, P):
        u = (ph + a) % 1.0
        if u < st: x, z, fp = A * (1 - 2 * u / st), 0, 0
        else: v = (u - st) / (1 - st); w = v * v * (3 - 2 * v); x, z, fp = A * (-1 + 2 * w), lift * math.sin(math.pi * v), 55 * math.sin(math.pi * min(1, v * 1.3)) * (v < .77)
        o[q, sd] = (x0[q] + x, z0 + z, 0, fp)
    return o

# ================================================================= the fox
FC = dict(or_='#f98d34', back='#c4571c', white='#fff4e2', sock='#2b1916', earin='#f3b9a0', iris=('#f0a01c', '#7a3a08'), lid='#d4691f', rim='#24110c')
class Fox(Quad):
    U = 1.0; HP = Vector((0, 0, .42)); H = Vector((.385, 0, .680)); NK = Vector((.235, 0, .480))
    LEG = {'f': ((.190, .078, .400), (.165, .084, .225), (.200, .084, .036)), 'h': ((-.215, .080, .400), (-.150, .098, .245), (-.235, .096, .036))}
    TP = [(-.290, 0, .455), (-.400, 0, .440), (-.515, 0, .425), (-.630, 0, .415), (-.745, 0, .415), (-.850, 0, .425), (-.955, 0, .440)]
    def __init__(s, name='fx', furn=1.0):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', tuple(s.HP), s.root); H = s.H; SK = vmat('pskin', rough=.85, spec=.08); v = lambda *a: tuple(H + Vector(a))
        p = [limb('q', [(.285, 0, .485), (.190, 0, .435), (.02, 0, .415), (-.16, 0, .425), (-.265, 0, .445), (-.315, 0, .455)], [(.075, .080), (.118, .132), (.103, .112), (.110, .118), (.070, .076), (.03, .03)], None, None, seg=34, n_per=7), limb('q', [(.170, 0, .440), (.265, 0, .530), v(-.05, 0, -.03)], [(.112, .110), (.094, .096), (.088, .086)], None, None, seg=28, up=(1, 0, 0))]
        p += [sphere('q', v(0, 0, .004), (.112, .124, .102), None, None, 40), limb('q', [v(.03, 0, -.020), v(.115, 0, -.030), v(.180, 0, -.040), v(.212, 0, -.044)], [(.074, .068), (.048, .043), (.032, .029), (.018, .016)], None, None, seg=26, n_per=6)]
        for sd in (1, -1):
            p += [sphere('q', v(.012, .082 * sd, -.040), (.062, .050, .054), None, None, 26), sphere('q', v(.050, .052 * sd, .030), (.040, .040, .042), None, None, 22)]
            p.append(limb('q', [(.185, .060 * sd, .430), (.172, .084 * sd, .330), (.165, .084 * sd, .225), (.190, .084 * sd, .110), (.200, .084 * sd, .030)], [(.084, .064), (.070, .056), (.052, .046), (.043, .040), (.044, .042)], None, None, seg=20, n_per=6, up=(1, 0, 0)))
            p.append(limb('q', [(-.215, .058 * sd, .430), (-.200, .092 * sd, .330), (-.150, .098 * sd, .245), (-.215, .097 * sd, .150), (-.235, .096 * sd, .030)], [(.112, .076), (.096, .066), (.062, .052), (.043, .040), (.045, .042)], None, None, seg=20, n_per=6, up=(1, 0, 0)))
        p.append(limb('q', [(-.255, 0, .455), *s.TP[1:]], [(.036, .036), (.046, .046), (.066, .066), (.078, .078), (.074, .074), (.050, .050), (.010, .010)], None, None, seg=26, n_per=6))
        KD = FC.get('kind')
        if KD == 'bear':                                                                                    # short broad snout, heavy body, hump, thick legs
            p += [sphere('q', v(.085, 0, -.030), (.095, .066, .056), None, None, 30), sphere('q', (.05, 0, .415), (.25, .150, .150), None, None, 34), sphere('q', (.17, 0, .50), (.13, .105, .095), None, None, 28)]
            for sd in (1, -1): p += [limb('q', [(.178, .082 * sd, .36), (.168, .088 * sd, .20), (.198, .088 * sd, .035)], [(.080, .070), (.068, .062), (.058, .056)], None, None, seg=20, n_per=6, up=(1, 0, 0)), limb('q', [(-.205, .090 * sd, .36), (-.175, .100 * sd, .22), (-.235, .098 * sd, .035)], [(.098, .078), (.078, .068), (.060, .058)], None, None, seg=20, n_per=6, up=(1, 0, 0))]
        for q in p: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_skin', p, .0072, 6, SK, s.root); s.pivots()
        s.neck = empty(name + '_neck', tuple(s.NK - s.HP), s.half['f']); s.head = empty(name + '_head', tuple(H + Vector((-.05, 0, -.03)) - s.NK), s.neck); s.hc = empty(name + '_h', (.05, 0, .03), s.head)
        s.claws = []; s.cdir = []
        for q, sd in KEYS: s._paw(f'{name}_p{q}{sd}', s.leg[q, sd][4], q == 'h')
        upd(); rg = s.rig = Rig(name, s.root); rg.add(s.half['f'], (.16, 0, .435), (.045, 0, .435), .125).add(s.half['h'], (-.075, 0, .432), (-.22, 0, .430), .125, lambda q: 1.0 if q[0] > -.34 else .02); s.bones(rg, dict(f=.052, h=.066), dict(f=.040, h=.040), (.05, .055, .07, .08, .075, .055))
        rg.add(s.neck, (.255, 0, .515), (.310, 0, .610), .085).add(s.head, tuple(H + Vector((-.03, 0, 0))), tuple(H + Vector((.16, 0, -.03))), .120, lambda q: 1.0 * (q[2] > .54), 1.3); rg.build()
        O_, B_, W_, S_ = [np.array(C3(FC[k])) for k in ('or_', 'back', 'white', 'sock')]; Hn = np.array(H); kind = FC.get('kind')
        def cf(P):
            P = np.atleast_2d(P); x, y, z = P.T; ay = np.abs(y); n = np.sin(x * 60 + 3 * np.sin(z * 45)) * .010; c = np.tile(O_, (len(P), 1)); tl = x < -.33; hd = (z > .575) & (x > .24); h = P - Hn
            c = c + (B_ - c) * (SS(.07, .0, ay) * SS(.47, .54, z + n) * ~hd * ~tl * .7)[:, None]
            c = c + (W_ - c) * (SS(.350, .315, z + n) * SS(.085, .05, ay) * (x > -.25) * (x < .22) * ~hd * (z > .285))[:, None]                               # belly
            fr = SS(.20, .27, x + n + (.50 - z) * .25) * SS(.095, .060, ay) * ~hd * (z > .30); c = c + (W_ - c) * fr[:, None]                                  # bib
            leg = (z < .30) & ~tl & (ay > .012); c = c + (S_ - c) * (SS(.215, .150, z + n) * leg)[:, None]
            t_ = np.clip((-x - .33) / .60, 0, 1); c = c + (W_ - c) * (SS(.74, .82, t_ + n * 2) * tl)[:, None]; c = c + (B_ - c) * (SS(.42, .50, z) * tl * .45 * SS(.74, .6, t_))[:, None]
            m = np.maximum(SS(-.012, -.040, h[:, 2] + n * .6 - .10 * np.maximum(0, .05 - h[:, 0]) + .22 * np.maximum(0, h[:, 0] - .11) * .0), 0) * SS(-.075, -.03, h[:, 0]); c = np.where(hd[:, None], np.tile(O_, (len(P), 1)) * 1.0 + (W_ - O_) * m[:, None], c)
            tp = SS(.030, .012, ay) * SS(.05, .09, h[:, 2]) * hd * (.45 if kind != 'spots' else .15); c = c + (B_ - c) * tp[:, None]
            if kind == 'spots':                                                                                # rows of dark spots, a dark line on the back, rings on the tail, a dark mask
                body = ~tl & ~hd & (z > .27) & ~((x > .20) & (ay < .07)); rw = np.floor((z - .30) / .052); u = (x + .3) / .078 + .5 * (rw % 2) + .15 * np.sin(rw * 7); du = (u - np.floor(u) - .5) * .078; dz_ = (z - .30) - (rw + .5) * .052; sp = SS(1.25, .85, np.sqrt((du / .021) ** 2 + (dz_ / .0155) ** 2) + n * 8)
                c = c + (B_ - c) * (sp * body * SS(.27, .31, z) * .95)[:, None]; c = c + (B_ - c) * (SS(.030, .014, ay) * SS(.50, .54, z) * SS(.24, .18, x) * ~hd * ~tl)[:, None]
                ring = SS(-.15, .25, np.sin((-x - .33) / .62 * math.tau * 5.5)); c = np.where(tl[:, None], O_ * 1.15 + (B_ - O_ * 1.15) * np.maximum(ring, SS(.90, .95, t_))[:, None], c)
                ey = SS(.040, .024, np.sqrt((h[:, 0] - .085) ** 2 * .55 + (ay - .055) ** 2 * .5 + (h[:, 2] - .028) ** 2)) * hd; ck = SS(.016, .007, np.abs(h[:, 2] + .012 + .35 * (h[:, 0] - .02))) * hd * SS(.03, .05, ay) * SS(.10, .06, h[:, 0]); c = c + (B_ - c) * np.maximum(ey, ck * .8)[:, None]
            if kind == 'dog':                                                                                  # brown head, dark saddle, white legs and tail tip, white line down the face
                c = c + (B_ - c) * (SS(.395, .440, z + n * 1.6) * SS(.215, .165, x + n) * ~hd * ~tl)[:, None]; c = c + (B_ - c) * (tl * SS(.74, .66, t_) * SS(.395, .43, z) * .9)[:, None]
                c = c + (W_ - c) * (SS(.022, .010, ay) * hd * SS(.0, .03, h[:, 0]))[:, None]
            if kind == 'bear':                                                                                 # all brown, only the snout is light
                mz = SS(.085, .115, h[:, 0]) * hd; c = np.tile(O_, (len(P), 1)) * (1 + 6 * n)[:, None]; c = c + (B_ - c) * (SS(.33, .20, z) * ~hd)[:, None]; c = c + (W_ - c) * mz[:, None]
            return c
        s.cf = cf; P0 = co(o); C0_ = cf(P0) * .60
        if kind is None: hl = SS(.075, .040, P0[:, 2]) * (P0[:, 0] > -.33); C0_ = C0_ + (np.array((.060, .055, .052))[None] * (.82 + .36 * np.random.RandomState(3).rand(len(P0)))[:, None] - C0_) * hl[:, None]      # the bare end of the leg is grey like the fur: from behind it must look like a heel, not like a hole
        setcol(o, C0_); rg.bind(o, 4.5)
        def fl(P):
            x, y, z = P.T; f = np.stack([-np.ones(len(P)), y * 1.5, -.45 * np.ones(len(P))], 1); hd = (z > .575) & (x > .24); hx = P - Hn; f[hd] = np.stack([-1 * np.ones(hd.sum()), y[hd] * 7, -.25 + 0 * y[hd]], 1); lg = (z < .33) & (x > -.33); f[lg] = (-.15, 0, -1); return f
        def ln(P): x, y, z = P.T; h = P - Hn; hd = (z > .575) & (x > .24); L_ = np.where(hd, .026 - .017 * SS(.03, .10, h[:, 0]) + .026 * SS(.07, .10, np.abs(y)) * SS(.02, -.02, h[:, 2]), .034); L_ = np.where((z < .30) & (x > -.33), .016, L_); return np.where(x < -.36, .062, L_) + .020 * SS(.20, .27, x) * (~hd) * SS(.10, .05, np.abs(y))
        kp = lambda P: ~((np.abs(P[:, 1]) < .030) & (P[:, 0] > H.x + .185)) & (P[:, 2] > .030)
        n = int((120000 if not FAST[0] else 22000) * furn); f_, rp = fur(name + '_fur', o, cf, fl, n, ln, .0019 if not FAST[0] else .0042, .56, kp, clump=.016); rg.bind(f_, 4.5, P=rp); s.fur = f_
        # thick tufts that break the outline: cheeks, chest, back of the neck, hips, tail
        def l2(P): x, y, z = P.T; h = P - Hn; hd = (z > .575) & (x > .24); ay = np.abs(y); a = np.where(x < -.36, .105, .046); a = np.where(hd, .012 + .075 * SS(.075, .115, ay) * SS(.03, -.03, h[:, 2]) * SS(.07, .02, h[:, 0]) + .035 * SS(-.03, -.09, h[:, 0]), a); return np.where((x > .20) & ~hd & (ay < .09), .085, a)
        def k2(P): x, y, z = P.T; h = P - Hn; hd = (z > .575) & (x > .24); return np.where(hd, (h[:, 0] < .06) & ((np.abs(y) > .075) & (h[:, 2] < .03) | (h[:, 0] < -.04)), (z > .33) | (x < -.36))
        n2 = int((15000 if not FAST[0] else 5000) * furn); f2, r2 = fur(name + '_tuft', o, lambda P: cf(P) * (.86 + .22 * np.random.RandomState(4).rand(len(P), 1)), fl, n2, l2, .0046 if not FAST[0] else .008, .80, k2, seed=7, clump=.030, curl=.35, tip=.5); rg.bind(f2, 4.5, P=r2); s._face(); s._beard()
    def _paw(s, nm, par, back):
        """Dark soft paw with long claws that can come out (s.claws: empties, scale 0..1)."""
        L = .062 if back else .054; ps = [sphere('t', (.010, 0, -.010), (.036, .031, .024), None, None, 22)]; tp = []
        for i in range(4): a = R((i - 1.5) * 21); d = Vector((math.cos(a), math.sin(a), 0)); ps.append(limb('t', [(.006, 0, -.012), tuple(d * L * .7 + Vector((0, 0, -.014))), tuple(d * L + Vector((0, 0, -.021)))], [(.017, .016), (.0145, .0135), (.010, .009)], None, None, seg=12)); tp.append((d * L + Vector((0, 0, -.017)), d))
        for p in ps: p.data.materials.clear()
        upd(); o = melt(nm + '_m', ps, .0040, 4, vmat('pskin', rough=.85, spec=.08), par); S_ = C3(FC['sock']); paint(o, lambda p: S_ * (1.05 + .4 * noise.noise(p * 70)))
        pm = pbr('pad8', FC.get('pad', '#e59a92'), rough=.6, spec=.3, emit='#e59a92', emit_s=.10)                                          # soft pads: seen from below a paw must not look like a black hole
        sphere(f'{nm}_pd', (.0125, 0, -.0335), (.0180, .0230, .0145), pm, par, 20)
        for i, (q, d) in enumerate(tp): sphere(f'{nm}_pt{i}', tuple(d * L * .86 + Vector((0, 0, -.0262))), (.0102, .0082, .0080), pm, par, 14)
        for i, (q, d) in enumerate(tp):
            e = empty(f'{nm}_ce{i}', tuple(q - d * .004), par); limb(f'{nm}_c{i}', [(0, 0, 0), tuple(d * .020 + Vector((0, 0, .006))), tuple(d * .040 + Vector((0, 0, .001))), tuple(d * .052 - Vector((0, 0, .012)))], [(.0072, .0072), (.0062, .0062), (.0038, .0038), (.0004, .0004)], pbr('claw7', '#fff0cf', rough=.2, spec=.7), e, seg=10); s.claws.append(e); s.cdir.append(d.copy())
    def _face(s):
        e_ = s.hc; nm = s.name; o = s.hd = dict(eyes=[], brows=[], ears=[])
        for sd in (1, -1):
            e = eye(f'{nm}_eye{sd}', e_, .0365, sd, FC['iris'], FC['lid'], FC['rim'], turn=42, pup=23, slit=.18, iang=46); e['root'].location = (.074, .056 * sd, .030); o['eyes'].append(e)
            w = empty(f'{nm}_brow{sd}', (.084, .052 * sd, .070), e_); b = limb(w.name + '_m', [(-.020, .018 * sd, -.005), (-.002, .005 * sd, .003), (.014, -.014 * sd, .000)], [(.0026, .0024), (.0066, .0054), (.0026, .0024)], furm(), w, seg=14); paint(b, lambda p: C3(FC['sock'])); o['brows'].append(w)
            ea = empty(f'{nm}_ear{sd}', (-.020, .070 * sd, .070), e_); V_, C_ = [], []; n, m = 40, 14
            for i in range(m + 1):                                                                          # tall pointed ear, a deep cup, dark at the tip and the back
                t = i / m
                for j in range(n):
                    a = j / n * math.tau; c, z_ = math.cos(a), math.sin(a); wd = .050 * (1 - (.80 * max(0, z_) ** 1.4 if FC.get('kind') not in ('spots', 'bear') else 0)); x = .004 - .034 * (1 - t * t) + .010 * t ** 3; V_.append((x, c * wd * t, .052 + (z_ * (.098 if FC.get('kind') not in ('spots', 'bear') else .050) if z_ > 0 else z_ * .058) * t)); up = ss(.085, .115, V_[-1][2]) * (FC.get('kind') != 'dog'); C_.append(mix(mix(C3(FC['earin']), C3(FC['white']), ss(.45, .7, t) * .7), mix(C3(FC['or_']), C3(FC['sock']), up), ss(.78, .90, t)))
            if FC.get('kind') == 'dog':                                                                         # soft ears that fold over and hang
                r_ = .020; z0 = .050
                def fo(q):
                    x, y, z = q; u = z - z0; r2 = r_ - x
                    if u <= 0: return (x, y * 1.10, z)
                    w_ = y * 1.25; a_ = min(u / r_, math.pi); rest = max(0, u - math.pi * r_) * 1.5; return (r_ - r2 * math.cos(a_) + rest * .10, w_ + sd * (.012 * a_ + rest * .25), z0 + r2 * math.sin(a_) - rest)
                VR, V_ = V_, [fo(q) for q in V_]
            F_ = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]; ob = raw(ea.name + '_m', V_, F_, C_, vmat('ear4', rough=.6, spec=.2, trans=.25, sheen=.2), ea); sm = ob.modifiers.new('t', 'SOLIDIFY'); sm.thickness = .008; sm.offset = -1; o['ears'].append(ea)
            V2 = [Vector(q) + Vector((-.010, 0, 0)) for q in V_] if FC.get('kind') != 'dog' else [Vector(fo((q[0] - .010, q[1] * 1.06, q[2]))) for q in VR]; k_ = raw(ea.name + '_b', V2, [q[::-1] for q in F_], [mix(C3(FC['or_']), C3(FC['sock']), ss(.055, .105, q.z)) if FC.get('kind') != 'dog' else C3(FC['back']) * 1.25 for q in V2], furm(), ea)
        BE = FC.get('kind') == 'bear'; sphere(nm + '_nose', (.216, 0, -.030) if not BE else (.222, 0, -.022), (.017, .020, .015) if not BE else (.021, .030, .019), pbr('nose5', '#1c1214', rough=.22, spec=.7), e_, 26); MO = pbr('mouth4', '#8a2236', rough=.35, spec=.5); sphere(nm + '_mth', (.120, 0, -.066), (.070, .030, .012), MO, e_, 28)
        j = o['jaw'] = empty(nm + '_jaw', (.030, 0, -.062), e_); q = limb(nm + '_chin', [(-.02, 0, -.010), (.05, 0, -.014), (.115, 0, -.012), (.152, 0, -.006)], [(.052, .014), (.040, .014), (.026, .012), (.010, .006)], vmat('pskin', rough=.85, spec=.08), j, seg=26); paint(q, lambda p: C3(FC['white']) * .97 if p.z < -.004 else C3('#8a2236'))
        t = o['tongue'] = empty(nm + '_tg', (.045, 0, -.001), j); limb(nm + '_tgm', [(0, 0, 0), (.045, 0, .004), (.085, 0, .002), (.100, 0, -.002)], [(.022, .005), (.021, .006), (.016, .005), (.004, .003)], pbr('tongue4', '#f28a98', rough=.3, spec=.55), t, seg=18); TM = vmat('tooth4', rough=.22, spec=.55, trans=.10)
        for sd in (1, -1):
            for x, l in ((.165, .022), (.125, .010), (.100, .010)): z = limb(f'{nm}_to{sd}{x}', [(x, (.052 - .20 * (x - .06)) * sd * .72, -.058), (x - .001, (.052 - .20 * (x - .06)) * sd * .72, -.060 - l * .6), (x - .004, (.052 - .20 * (x - .06)) * sd * .70, -.060 - l)], [(.0048, .0045), (.0036, .0034), (.0004, .0004)], TM, e_, seg=10); paint(z, lambda p: C3('#fff6df'))
    def _beard(s):
        """Old man's beard and brows for the grandpa line: thousands of thin soft hairs that end in points."""
        b = s.beard = empty('mv_' + s.name + '_beard', (.095, 0, -.075), s.hc); m = vmat('beardm', rough=.85, spec=.06, sheen=.4); k_ = .35 if FAST[0] else 1
        def hairs(name, roots, dirs, ln, par, w, bend, tint, seed):
            """Each hair = 4 rows of 2 points and a tip; it starts along dirs and hangs down by bend."""
            rs = np.random.RandomState(seed); n = len(roots); out = roots * np.array([1.0, 2.2, 0]) + np.array([.02, 0, .01]) + rs.normal(0, .012, (n, 3)); side = np.cross(dirs, out); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9; V_ = []; C_ = []; c0 = np.array([.80, .80, .84]) * rs.uniform(.80, 1.12, (n, 1)) * tint
            for t, wd in ((0, .8), (.3, 1.0), (.6, .8), (.85, .45), (1, .05)):
                q = roots + dirs * ln[:, None] * t + bend(t, ln, roots); V_ += [q - side * w * wd, q + side * w * wd]; C_ += [c0 * (.62 + .38 * min(1, t * 2.2))] * 2
            V_ = np.stack(V_, 1).reshape(-1, 3); C_ = np.stack(C_, 1).reshape(-1, 3); F_ = [(h * 10 + 2 * r, h * 10 + 2 * r + 1, h * 10 + 2 * r + 3, h * 10 + 2 * r + 2) for h in range(n) for r in range(4)]
            return raw(name, V_.tolist(), F_, C_, m, par)
        rs = np.random.RandomState(3); n = int(3400 * k_); a = rs.uniform(-1, 1, n) * rs.uniform(.3, 1, n) ** .5; x = rs.uniform(-.060, .052, n); y = a * .040 * (1 - .35 * (x > .02)); lk = np.floor((a + 1) * 4.5) + 9 * np.floor((x + .06) / .038); wv = np.sin(lk * 12.9) * 1.7                          # hairs gather in locks
        ro = np.stack([x, y, .006 - .10 * np.abs(a) * .12 + rs.uniform(-.004, .004, n)], 1); d = np.stack([.10 + rs.normal(0, .07, n), a * .28 + rs.normal(0, .06, n), -np.ones(n)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); ln = .165 * (1 - .55 * np.abs(a) ** 1.4) * rs.uniform(.70, 1.08, n)
        hairs('mv_' + s.name + '_bd0', ro, d, ln, b, .0016 if not FAST[0] else .0030, lambda t, l, r: np.stack([.020 * t * t + .006 * np.sin(t * 5 + wv), -r[:, 1] * 1.05 * t ** 1.6 + .006 * np.sin(t * 4.2 + wv * 2), 0 * l], 1), 1.0, 4)
        c = limb('mv_' + s.name + '_bdc', [(-.004, 0, -.022), (.004, 0, -.055), (.014, 0, -.092), (.022, 0, -.125)], [(.012, .010), (.030, .022), (.017, .013), (.001, .001)], m, b, seg=16, n_per=5); paint(c, lambda p: C3('#b9bac4'))
        s.obrow = []
        for sd in (1, -1):
            e = empty(f'mv_{s.name}_ob{sd}', (.106, .054 * sd, .076), s.hc); s.obrow.append(e); n = int(620 * k_); r2 = np.random.RandomState(8 + sd); u = r2.uniform(-.5, .5, n); th = 1 - (2 * u) ** 4 * .6
            ro = np.stack([r2.uniform(-.004, .006, n), u * .060, .004 * r2.normal(0, 1, n) * th + .010 * (.25 - u * u) * 2], 1); d = np.stack([.75 + r2.normal(0, .12, n), u * 1.1 + .55 * sd + r2.normal(0, .15, n), .55 + r2.normal(0, .18, n)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); ln = .040 * th * r2.uniform(.6, 1.15, n) * (1 + .45 * (u * sd > .2))
            hairs(f'mv_{s.name}_obm{sd}', ro, d, ln, e, .0011 if not FAST[0] else .0022, lambda t, l, r: np.stack([0 * l, 0 * l, -l * .95 * t * t], 1), 1.0, 5)

def fface(q, f, jaw=2, lid=.10, low=None, gy=0, gp=0, cr=0, ew=1.0, brow=0, ba=0, tongue=0, smile=0, ear=0, ears=1.0, seed=1):
    """ear: + laid back / down (scared), - pricked up. ears: size."""
    q['jaw'].rotation_euler = (0, R(max(0, jaw)), 0); l = lid if isinstance(lid, tuple) else (lid, lid); b_ = brow if isinstance(brow, tuple) else (brow, brow); er = ear if isinstance(ear, tuple) else (ear, ear)
    for i, sd in enumerate((1, -1)):
        e = q['eyes'][i]; setlid(e, l[i], max(low if low is not None else .06, smile * .75), ba * .8); e['gaze'].rotation_euler = (0, R(gp), R(gy - cr * sd)); e['root'].scale = (ew,) * 3; w = q['brows'][i]; w.location.z = .070 + .0095 * b_[i] + .037 * (ew - 1); w.rotation_euler = (R(-ba * sd), 0, 0)
        q['ears'][i].rotation_euler = (R((-20 - er[i] * .55) * sd), R(-8 - er[i] + 3 * nz(f, .16, seed + i)), R((22 + er[i] * .5) * sd)); q['ears'][i].scale = (ears,) * 3
    q['tongue'].scale = (1 + tongue, 1 + tongue * .15, 1)

def Fx(d, f, M=None, s=1.0, L=1.0, tl=1.0, tt=1.0, claw=.15, turn=0, feet=None, run=None, kind='gallop', A=.20, lift=.13, up=0.0, bx=0, p=0, r=0, yaw=0, sq=0, np_=0, ny=0, hp=0, hy=0, hr=0, tz=0, ty=0, curl=-30, wag=0, wsp=.3, hs=1.32, beard=0, hf=1.0, idle=1.0, seed=1, st=0.0, gal=1.0, arch=0.0, paw=1.30, tree=0.0, dig=52, spr=(.085, .060), twig=None, **fc):
    """tree 0..1 = he holds on to the big trunk: every paw reaches out and lies flat on the round bark (spr = how far to the side, front and back). dig = claws of a paw that touches bend down into the wood.
    twig = (weight, bend of the branch, hang 0..1, swing in degrees): the paws follow the round branch; when he hangs they go round its sides and hook on.
    st = body longer (+) or shorter (-). gal = how wild the gallop is. M = 4x4 place (x forward, z away from the ground). L leg length, tl/tt tail length and thickness, claw 0..1, turn 0..180 back feet. up = body higher (+) or lower (-).
    run = cycles of the gait, else feet = {key: (x, z, yaw, pitch)} or None = standing."""
    i = idle; d.root.matrix_world = (M or Matrix()) @ Matrix.Scale(s, 4); x0 = {q: d.LEG[q][2][0] * (1 - .10 * (1 - L)) for q in 'fh'}; dz = -.364 * (1 - L); bob = i * .0028 * math.sin(f * .19); A = A * (.45 + .55 * L); zf = .036
    ar = arch
    if run is not None and kind == 'run':
        T = runstep(run, A, lift * (.5 + .5 * L), x0, zf); u_, n_, a_ = runbody(run); bob += .040 * gal * u_; p += 8 * gal * n_; ar += 17 * gal * a_; np_ -= (8 * n_ + 13 * a_) * gal; hp -= 3 * gal * n_; tz += 9 * gal * a_ - 6 * n_; st += -.05 * gal * a_
    elif run is not None:
        T = gait(kind, run, A, lift * (.5 + .5 * L), x0, zf); g = run * math.tau
        if kind in ('gallop', 'bound'): bob += .034 * gal * math.sin(g + 1.0) * (.4 + .6 * L); p += 9 * gal * math.sin(g - .5); np_ -= 6 * gal * math.sin(g - .5); hp -= 3 * gal * math.sin(g - .5); tz -= 7 * gal * math.sin(g - 1.2); st += .11 * (gal - 1) * math.sin(g + 2.2)
        else: bob += .006 * math.sin(2 * g); r += 2.5 * math.sin(g)
    else: T = {k: (x0[k[0]], zf, 0, 0) for k in KEYS}
    if feet:
        for k, v in feet.items(): T[k] = v
    if turn: T = {k: (v[0] + (-.02 * turn / 180 if k[0] == 'h' else 0), v[1], v[2] + (turn if k[0] == 'h' else 0), v[3]) for k, v in T.items()}
    d.body.location = (bx, 0, d.HP.z + dz + up + bob - .10 * sq); d.body.rotation_euler = (R(r), R(p), R(yaw)); d.body.scale = ((1 + .35 * sq) * (1 + st), (1 + .35 * sq) * (1 - .4 * st), (1 - .7 * sq) * (1 - .4 * st)); d.spine(ar); nl = {}; tch = {k: 1 - ss(.05, .11, v[1]) for k, v in T.items()}
    if tree > .01:
        import forest; W_ = d.root.matrix_world.copy(); Wi = W_.inverted(); W3 = Wi.to_3x3()
        for (q, sd), v in T.items():
            x_, z_, yw_, pt_ = v[:4]; y_ = d.LEG[q][2][1] * sd; P = W_ @ Vector((x_, y_ + sd * spr[q == 'h'], 0)); a_ = math.degrees(math.atan2(P.y, P.x)); k_ = ss(.36, .27, abs(P.z - 3.30)) * (abs(a_) < 30); a_ += (-30 - a_) * k_; pt, n_ = forest.trunk(a_, P.z); l_ = Wi @ (pt + n_ * z_ * s); w_ = tree; T[q, sd] = (x_ + (l_.x - x_) * w_, z_ + (l_.z - z_) * w_, yw_, pt_, y_ + (l_.y - y_) * w_); nl[q, sd] = (W3 @ n_).normalized()
    tw = twig[0] if twig else 0
    if tw > .01:
        import forest; BR = forest.Branch; W_ = d.root.matrix_world.copy(); Wi = W_.inverted(); W3 = Wi.to_3x3(); hg = twig[2]; T = dict(T); u0 = (W_.to_3x3() @ Vector((0, 0, 1))).normalized()
        for (q, sd), v in T.items():
            x_, z_, yw_, pt_ = v[:4]; y_ = d.LEG[q][2][1] * sd; P = W_ @ Vector((x_, 0, 0)); bx_ = max(.5, min(forest.XL - .1, P.x)); ct = BR.c(bx_, twig[1]); rb_ = BR.rb(bx_); tg = (BR.c(bx_ + .05, twig[1]) - BR.c(bx_ - .05, twig[1])).normalized(); u1 = Matrix.Rotation(R(twig[3] * hg * (1 if tg.dot(W_.to_3x3() @ Vector((1, 0, 0))) > 0 else -1)), 3, tg) @ u0; u1 = (u1 - tg * u1.dot(tg)).normalized(); sdw = (W_.to_3x3() @ Vector((0, 1, 0))); sdw = (sdw - tg * sdw.dot(tg) - u1 * sdw.dot(u1)).normalized()
            th = math.asin(min(.62, abs(y_) * s * .8 / rb_)); th = (th + (R(40 + 34 * ss(.5, 1.0, L)) - th) * hg) * sd; n_ = u1 * math.cos(th) + sdw * math.sin(th); t_ = tch[q, sd]; z_ = max(z_, .040); pt_ = min(pt_, math.degrees(math.asin(max(.02, min(1, (z_ - .034) / .078))))); lo = min(z_, .040); l_ = Wi @ (ct + n_ * (rb_ + lo * s) + u1 * (z_ - lo) * s); w_ = tw; yy = l_.y + (y_ - l_.y) * (1 - t_); T[q, sd] = (x_ + (l_.x - x_) * w_, z_ + (l_.z - z_) * w_, yw_ + 62 * hg * t_ * w_, pt_, y_ + (yy - y_) * w_); nl[q, sd] = Vector((0, 0, 1)).lerp((W3 @ n_).normalized(), t_ * tw).normalized()
    if nl:                                                                                      # every paw that holds must reach: if not, the body comes closer
        ex = 0.0
        for (q, sd), v in T.items():
            if tch[q, sd] < .5: continue
            hp_, kn_, ft_ = [Vector((c[0], c[2])) for c in d.LEG[q]]; o_ = hp_ - Vector((d.HP.x, d.HP.z)); aa = R(d.arch[q]); o_ = Vector((o_.x * math.cos(aa) + o_.y * math.sin(aa), -o_.x * math.sin(aa) + o_.y * math.cos(aa))); o_ = Vector((o_.x * d.body.scale[0], o_.y * d.body.scale[2])); h_ = Vector((d.body.location.x + o_.x * math.cos(R(p)) + o_.y * math.sin(R(p)), d.body.location.z - o_.x * math.sin(R(p)) + o_.y * math.cos(R(p)))); mx_ = ((kn_ - hp_).length + (ft_ - kn_).length) * L * .97; dy_ = abs(v[4] - d.LEG[q][0][1] * sd) if len(v) > 4 else 0; rz = math.sqrt(max(1e-4, mx_ * mx_ - min(mx_ * .9, abs(v[0] - h_.x)) ** 2 - min(mx_ * .4, dy_) ** 2)); ex = max(ex, (h_.y - v[1] - rz) * ss(.5, .9, tch[q, sd]))
        d.body.location.z -= min(ex, max(0, d.body.location.z - .215)) * max(tree, tw)
    if nl and (abs(r) > .1 or abs(yaw) > .1):                                                   # a body that rolls must not drag the holding paws along
        B_ = d.body.location.copy(); ry, rx, rz = Matrix.Rotation(R(p), 3, 'Y'), Matrix.Rotation(R(r), 3, 'X'), Matrix.Rotation(R(yaw), 3, 'Z'); K_ = ry @ rx.inverted() @ ry.inverted() @ rz.inverted()
        for (q, sd), v in T.items(): w = B_ + K_ @ (Vector((v[0], v[4] if len(v) > 4 else d.LEG[q][2][1] * sd, v[1])) - B_); T[q, sd] = (w.x, w.z, v[2], v[3], w.y)
    d.legs(T, p, L)
    for (q, sd), n_ in nl.items():                                                              # the sole lies flat on the bark, wherever the leg comes from
        a_, _, k_, _, t_ = d.leg[q, sd]; ro = lambda e: e.rotation_euler.to_matrix(); up_ = Vector((0, 0, 1)).lerp(n_, tree if tw <= .01 else 1).normalized(); t_.rotation_euler = ((ro(d.body) @ ro(d.half[q]) @ ro(a_) @ ro(k_)).inverted() @ Vector((0, 0, 1)).rotation_difference(up_).to_matrix() @ Matrix.Rotation(R(T[q, sd][3]), 3, 'Y') @ Matrix.Rotation(R(T[q, sd][2]) * sd, 3, 'Z')).to_euler()
    for q, sd in KEYS: d.leg[q, sd][4].scale = (paw * (hf if q == 'h' else 1),) * 3
    d.neck.rotation_euler = (0, R(np_ + i * 1.2 * nz(f, .05, seed)), R(ny + i * 1.6 * nz(f, .045, seed + 1))); d.head.scale = (hs,) * 3; d.head.rotation_euler = (R(hr + i * 2.2 * nz(f, .045, seed + 5)), R(hp + i * 1.8 * nz(f, .055, seed + 3)), R(hy + i * 2.4 * nz(f, .05, seed))); fc['gy'] = fc.get('gy', 0) + i * 3 * nz(f, .07, seed + 8)
    d.tailpose(f, tl, tt, tz, ty, curl, wag, wsp)
    for j, e in enumerate(d.claws): c_ = d.cdir[j]; e.scale = (max(.02, claw),) * 3; e.rotation_euler = Matrix.Rotation(R(dig * tch[KEYS[j // 4]]), 3, Vector((0, 0, 1)).cross(c_)).to_euler()
    b = max(1e-4, beard); w_ = min(1.55, b * 2.2) if b > .01 else 1e-4; d.beard.scale = (w_, w_, b)
    for e in d.obrow: e.scale = (b,) * 3
    fface(d.hd, f, seed=seed, **fc)

# ================================================================= the crocodile
CC = dict(back='#2f7d5a', back2='#174a3c', side='#5fae6a', belly='#f6e6ae', horn='#d8b04a', mouth='#d8405a', hoof='#33241f', iris=('#ffe03a', '#e07a10'))
class Croc(Quad):
    TH = 1.22; U = 1.9; HP = Vector((0, 0, .80)); NK = Vector((.72, 0, .88)); H = Vector((.98, 0, .98))
    LEG = {'f': ((.53, .20, .74), (.35, .29, .45), (.55, .285, .085)), 'h': ((-.55, .21, .76), (-.33, .31, .49), (-.62, .295, .085))}
    TP = [(-.80, 0, .80), (-1.18, 0, .78), (-1.56, 0, .76), (-1.94, 0, .76), (-2.32, 0, .80), (-2.66, 0, .88)]
    def __init__(s, name='cr'):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', tuple(s.HP), s.root); H = s.H; SK = scales('crocskin', big=26, small=70, rough=.42, spec=.40, bump=.45, coat=.12, trans=.03, dark=.78); v = lambda *a: tuple(H + Vector(a))
        P = [limb('q', [(.80, 0, .90), (.52, 0, .84), (.05, 0, .80), (-.48, 0, .81), (-.80, 0, .80), *s.TP[1:]], [(.19, .19), (.265, .255), (.285, .265), (.255, .245), (.185, .195), (.130, .155), (.092, .120), (.060, .090), (.034, .055), (.008, .010)], None, None, seg=40, n_per=7), limb('q', [(.60, 0, .85), (.80, 0, .92), v(-.02, 0, .0)], [(.22, .22), (.185, .180), (.175, .150)], None, None, seg=30, up=(1, 0, 0))]
        P.append(limb('q', [v(-.16, 0, .0), v(.02, 0, .035), v(.24, 0, .025), v(.50, 0, .005), v(.74, 0, .000), v(.90, 0, .005), v(.965, 0, .0)], [(.13, .10), (.205, .125), (.170, .100), (.125, .075), (.115, .068), (.105, .064), (.03, .02)], None, None, seg=40, n_per=7)); P.append(sphere('q', v(.86, 0, .050), (.085, .085, .040), None, None, 24))
        for sd in (1, -1):
            P += [sphere('q', v(.08, .115 * sd, .105), (.105, .080, .085), None, None, 26), sphere('q', v(-.03, .165 * sd, -.045), (.12, .075, .085), None, None, 24)]
            # front leg: round shoulder, elbow that points back, thick forearm, thin wrist
            P.append(limb('q', [(.56, .13 * sd, .82), (.50, .225 * sd, .66), (.385, .280 * sd, .50), (.375, .290 * sd, .42), (.455, .288 * sd, .29), (.535, .285 * sd, .16), (.550, .285 * sd, .07)], [(.185, .135), (.160, .118), (.104, .092), (.098, .088), (.090, .080), (.056, .055), (.066, .066)], None, None, seg=26, n_per=6, up=(1, 0, 0)))
            P.append(sphere('q', (.325, .292 * sd, .465), (.050, .046, .052), None, None, 18))
            # back leg: big thigh, knee in front, calf, thin ankle
            P.append(limb('q', [(-.55, .12 * sd, .80), (-.50, .230 * sd, .68), (-.375, .298 * sd, .54), (-.355, .310 * sd, .46), (-.46, .305 * sd, .33), (-.59, .297 * sd, .17), (-.62, .295 * sd, .07)], [(.205, .140), (.215, .140), (.142, .110), (.112, .100), (.100, .086), (.056, .056), (.068, .068)], None, None, seg=26, n_per=6, up=(1, 0, 0)))
            P.append(sphere('q', (-.300, .312 * sd, .500), (.056, .056, .060), None, None, 18))
        for q in P: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_skin', P, .0165, 6, SK, s.root); lip = lambda x: H.z - .050 + .016 * math.sin((x - H.x) * 13 + .6) * ss(.12, .3, x - H.x)
        for w in o.data.vertices:
            if w.co.x > H.x + .10 and w.co.z < lip(w.co.x): w.co.z = lip(w.co.x)
        sink(o, lambda p: (0 if p.x > H.x + .08 and p.z < lip(p.x) + .015 else .010 * noise.noise(p * 4)))
        def col(p):
            n = noise.fractal(p * 2.6, 1, 2, 3); h = p - H
            if h.x > .09 and p.z < lip(p.x) + .010 and abs(p.y) < .19 and p.z > .85: return C3(CC['mouth']) * (1.0 + .10 * math.sin(p.x * 30))
            hd = p.x > H.x - .12 and p.z > .80; cz = float(np.interp(p.x, (-2.6, -1.5, -.8, 0, .6, .9), (.87, .76, .80, .80, .85, .92))); rr = float(np.interp(p.x, (-2.6, -1.5, -.8, 0, .6, .9), (.03, .12, .19, .26, .25, .19))); u = (p.z - cz) / rr if not hd else (h.z - .005) / .09
            lx = float(np.interp(p.z, (.07, .16, .29, .45, .66), (.550, .535, .455, .35, .50))) if p.x > 0 else float(np.interp(p.z, (.07, .17, .33, .48, .69), (-.62, -.59, -.46, -.33, -.50)))
            lg = max(ss(.55, .48, p.z), ss(.185, .235, abs(p.y)) * ss(.30, .20, abs(p.x - lx)) * ss(.74, .66, p.z)) if not hd else 0; u = u * (1 - lg) + lg * (.30 + .55 * ss(.50, .15, p.z) - .95 * ss(.262, .215, abs(p.y)) * ss(.60, .45, p.z))   # legs: green outside, light inside
            st = ss(.35, .75, math.sin(p.x * 9.5 + 2.0 * n)) * ss(-.1, .4, u); c = mix(C3(CC['side']), C3(CC['back']), ss(.0, .6, u + .3 * n)); c = mix(c, C3(CC['back2']), st * .75); return mix(c, C3(CC['belly']), ss(-.18, -.48, u + .15 * n)) * (1 + .10 * noise.noise(p * 9))
        paint(o, col); s.pivots(); s.neck = empty(name + '_neck', tuple(s.NK - s.HP), s.half['f']); s.head = empty(name + '_head', tuple(H - s.NK), s.neck); s.hc = s.head
        for q, sd in KEYS: s._foot(f'{name}_p{q}{sd}', s.leg[q, sd][4])
        upd(); rg = s.rig = Rig(name, s.root); rg.add(s.half['f'], (.48, 0, .84), (.10, 0, .82), .29).add(s.half['h'], (-.20, 0, .81), (-.62, 0, .80), .29); s.bones(rg, dict(f=.140, h=.180), dict(f=.088, h=.095), (.19, .14, .10, .075, .05)); rg.add(s.neck, (.76, 0, .90), (.90, 0, .95), .19).add(s.head, tuple(H + Vector((.02, 0, .02))), tuple(H + Vector((.9, 0, 0))), .22, lambda q: 1.0 * (q[2] > .78), 1.3); rg.build(); rg.bind(o, 5); s._scutes(rg); s._face(SK)
    def _foot(s, nm, par):
        """Wide foot: round heel, four toes with knuckles, each ends in a small dark hoof nail."""
        h = '_ph' in nm; A = (-46, -16, 14, 44) if not h else (-36, -8, 20, 46); D_ = [Vector((math.cos(R(a)), math.sin(R(a)), 0)) for a in A]; LN = (.86, 1.0, .98, .82)
        ps = [sphere('t', (-.012, 0, -.022), (.078, .078, .060), None, None, 24)]
        for d, l in zip(D_, LN): ps += [limb('t', [(0, 0, -.018), tuple(d * .070 * l + Vector((0, 0, -.026))), tuple(d * .125 * l + Vector((0, 0, -.034))), tuple(d * .165 * l + Vector((0, 0, -.054)))], [(.042, .040), (.032, .032), (.034, .032), (.024, .024)], None, None, seg=16, n_per=5)]
        for q in ps: q.data.materials.clear()
        upd(); o = melt(nm + '_m', ps, .0085, 3, scales('crocskin'), par); paint(o, lambda p: mix(C3(CC['back']), C3(CC['back2']), ss(-.02, -.07, p.z) * .8) * (.92 + .22 * noise.noise(p * 16)))
        for a, d, l in zip(A, D_, LN):
            q = limb(f'{nm}_h{a}', [tuple(d * .148 * l + Vector((0, 0, -.036))), tuple(d * .178 * l + Vector((0, 0, -.050))), tuple(d * .212 * l + Vector((0, 0, -.080)))], [(.019, .021), (.022, .022), (.006, .006)], pbr('hoof', CC['hoof'], rough=.38, spec=.45), par, seg=16, n_per=5)
    def _scutes(s, rg):
        """Two rows of bony bumps along the back, one row on the tail."""
        V_, F_, C_ = [], [], []; top = lambda x: float(np.interp(x, (-2.6, -2.3, -1.9, -1.5, -1.18, -.8, -.48, .05, .52, .80, .95), (.89, .845, .845, .875, .930, .985, 1.045, 1.055, 1.085, 1.085, 1.10))); A, B = C3(CC['horn']), C3(CC['back2'])
        for i in range(27):
            x = .84 - i * .125; k = 1 if x < -1.2 else 2; h = (.075 if x > -.9 else .085) * (1 - .55 * ss(-1.6, -2.5, x)); w = .058 * (1 - .4 * ss(-1.4, -2.4, x))
            for y in ((-.085, .085) if k == 2 else (0,)):
                b = len(V_); n = 14
                for m, (r, z) in enumerate(((1.15, -.03), (.92, .25), (.50, .72), (.0, 1.0))):
                    for j in range(n): a = j / n * math.tau; V_.append((x + math.cos(a) * w * 1.25 * r - .35 * h * max(0, z), y + math.sin(a) * w * .72 * r, top(x) - abs(y) * .16 + h * z)); C_.append(mix(B, A, ss(.1, .8, z)))
                F_ += [(b + m * n + j, b + m * n + (j + 1) % n, b + (m + 1) * n + (j + 1) % n, b + (m + 1) * n + j) for m in range(3) for j in range(n)]
        from mathutils.bvhtree import BVHTree; tree = BVHTree.FromPolygons([v.co.copy() for v in s.skin.data.vertices], [tuple(q.vertices) for q in s.skin.data.polygons])
        for sd in (1, -1):                                                                                  # keeled scales down the back edge and the outside of each leg
            for pts, bx in ((((.355, .285, .60), (.285, .292, .50), (.300, .292, .40), (.375, .290, .29), (.470, .288, .19)), -1), (((-.680, .260, .62), (-.600, .300, .48), (-.560, .303, .38), (-.590, .300, .29), (-.650, .297, .20)), -1), (((.470, .345, .62), (.400, .380, .50), (.410, .378, .40), (.480, .368, .29)), 0), (((-.480, .375, .66), (-.380, .410, .54), (-.400, .405, .43), (-.500, .392, .31)), 0)):
                for m_, (px, py, pz) in enumerate(pts):
                    b = len(V_); n = 10; hh = (.046, .050, .044, .036, .028)[m_]; N_ = Vector((-1, 0, .25)).normalized() if bx else Vector((0, sd, .15)).normalized(); q0 = Vector((px, py * sd, pz)); hit_ = tree.ray_cast(q0 + N_ * .35, -N_, .9); c, N_ = (hit_[0], (hit_[1] * .7 + N_ * .3).normalized()) if hit_[0] else (q0, N_); U_ = Vector((0, 0, 1)); W_ = N_.cross(U_).normalized(); U_ = W_.cross(N_); c = c - N_ * .010
                    for (r, z) in ((1.1, -.2), (.8, .35), (.4, .75), (0, 1)):
                        for q_ in range(n): t = q_ / n * math.tau; w_ = c + (U_ * math.cos(t) * .042 + W_ * math.sin(t) * .024) * r * hh / .046 + N_ * hh * z * (1 if bx else .62) - U_ * .018 * max(0, z); V_.append(tuple(w_)); C_.append(mix(B, mix(C3(CC['back']), A, .45), ss(.2, .9, z)))
                    F_ += [(b + m * n + q_, b + m * n + (q_ + 1) % n, b + (m + 1) * n + (q_ + 1) % n, b + (m + 1) * n + q_) for m in range(3) for q_ in range(n)]
        o = raw(s.name + '_sc', V_, F_, C_, vmat('hornv', rough=.4, spec=.45, fine=.5, fscale=60), None); rg.bind(o, 5)
    def _face(s, SK):
        h = s.head; nm = s.name; s.hd = hd = dict(eyes=[], brows=[]); TM = vmat('tooth4', rough=.22, spec=.55, trans=.10); T_ = C3('#fff6dc'); HM = vmat('hornv')
        for sd in (1, -1):
            e = eye(f'{nm}_eye{sd}', h, .078, sd, CC['iris'], '#2f7a52', '#10261c', turn=40, pup=19, slit=.45, iang=46); e['root'].location = (.120, .112 * sd, .150); hd['eyes'].append(e)
            SO = scales('croclid', big=62, small=150, rough=.5, spec=.35, bump=.5, coat=.06, trans=.02, dark=.72); so_ = cap(f'{nm}_eye{sd}_sock', .078 * 1.045, (-math.cos(R(40)), -math.sin(R(40)) * sd, .10), 82, SO, e['root'], 40, 14); paint(so_, lambda p: mix(C3(CC['side']), C3(CC['back']), .75))
            for u_ in ('up', 'lo'):                                                                          # scaly lids with skin folds
                l_ = bpy.data.objects[f'{nm}_eye{sd}_{u_}m']; l_.data.materials.clear(); l_.data.materials.append(scales('croclid', big=62, small=150, rough=.5, spec=.35, bump=.5, coat=.06, trans=.02, dark=.72))
                for k_, w in enumerate(l_.data.vertices): t_ = (k_ // 44) / 16; w.co *= 1 + (.030 * math.sin(t_ * 30) ** 3 + .012 * noise.noise(w.co * 45)) * ss(.05, .3, t_) * ss(.86, .74, t_)
                paint(l_, lambda p: mix(mix(C3(CC['side']), C3(CC['back']), .55 + .5 * noise.noise(p * 22)), C3('#10261c'), ss(.030, .012, abs(p.z))) * (1 - .30 * max(0, -math.sin(math.degrees(math.acos(max(-1, min(1, abs(p.z) / max(1e-4, p.length))))) / 86 * 30))))
            b = empty(f'{nm}_brow{sd}', (.135, .108 * sd, .235), h); q = limb(b.name + '_m', [(-.105, .020 * sd, -.052), (-.055, .020 * sd, -.004), (.020, .010 * sd, .004), (.092, -.014 * sd, -.040)], [(.012, .014), (.024, .034), (.024, .036), (.010, .012)], SK, b, seg=22, n_per=8); paint(q, lambda p: mix(C3(CC['back']), C3(CC['back2']), ss(-.03, .015, p.z)) * (1 + .12 * noise.noise(p * 40))); hd['brows'].append(b); sphere(f'{nm}_nos{sd}', (.905, .040 * sd, .086), (.020, .013, .012), pbr('nostril', '#140a18', rough=.45), h, 16)
        j = s.jaw = hd['jaw'] = empty(nm + '_jaw', (.00, 0, -.055), h); P = [limb('q', [(-.10, 0, -.01), (.10, 0, -.040), (.36, 0, -.042), (.62, 0, -.040), (.82, 0, -.036), (.93, 0, -.020)], [(.135, .055), (.172, .058), (.132, .048), (.108, .044), (.098, .042), (.03, .02)], None, None, seg=34, n_per=8)]
        for q in P: q.data.materials.clear()
        upd(); o = melt(nm + '_jawm', P, .0125, 5, SK, j)
        for w in o.data.vertices: w.co.z = min(w.co.z, -.006) if w.co.x > -.02 else w.co.z
        jw = lambda x: float(np.interp(x, (.0, .10, .36, .62, .82, .93), (.15, .165, .126, .102, .092, .03))); paint(o, lambda p: C3(CC['mouth']) if p.z > -.012 and abs(p.y) < jw(p.x) * .86 and p.x > -.05 else mix(C3(CC['side']), C3(CC['belly']), ss(-.02, -.055, p.z + .012 * noise.noise(p * 12))))
        s.tongue = hd['tongue'] = empty(nm + '_tgp', (.08, 0, -.004), j); limb(nm + '_tg', [(0, 0, 0), (.22, 0, .014), (.46, 0, .012), (.60, 0, .002)], [(.095, .020), (.085, .022), (.064, .018), (.012, .008)], pbr('tongue4b', '#f28a98', rough=.28, spec=.6), s.tongue, seg=24); sphere(nm + '_thr', (.02, 0, -.045), (.13, .14, .060), pbr('throat', '#2c0610', rough=.6), h, 24)
        up = lambda x: float(np.interp(x, (.1, .24, .5, .74, .9), (.175, .158, .115, .106, .092)))
        for par, sg, zz, xx in ((h, -1, -.040, .945), (j, 1, -.012, .905)):                               # front teeth: seen when he comes at us
            for i in range(6): u = (i - 2.5) / 2.5; l = (.075 if abs(u) > .5 else .055) * (1 if sg < 0 else .85); y = u * .078; x = xx - .045 * u * u; q = limb(f'{nm}_ft{sg}{i}', [(x, y, zz - .012 * sg), (x + .004, y, zz + l * .45 * sg), (x - l * .08, y, zz + l * sg)], [(l * .27, l * .27), (l * .17, l * .17), (.0014, .0014)], TM, par, seg=10, n_per=5); paint(q, lambda p: T_)
        for par, sg, n, x0, x1, w, zz, Z_ in ((h, -1, 13, .16, .90, up, lambda x: -.046 + .016 * math.sin(x * 13 + .6), .075), (j, 1, 12, .15, .86, jw, lambda x: -.010, .062)):
            for sd in (1, -1):
                for i in range(n):
                    x = x0 + (x1 - x0) * i / (n - 1) + .006 * math.sin(i * 5.1 + sg); l = Z_ * (.42 + .62 * abs(math.sin(i * 2.3 + (sg > 0) * 1.1)) ** 1.5); y = w(x) * sd * (.90 if sg < 0 else .84); z = zz(x); r = l * .20 + .0045; q = limb(f'{nm}_t{sg}{sd}{i}', [(x, y, z - .020 * sg), (x + .002, y + .005 * sd, z + l * .40 * sg), (x - l * .16, y + .002 * sd, z + l * sg)], [(r * 1.15, r * 1.05), (r * .72, r * .68), (.0012, .0012)], TM, par, seg=12, n_per=6); paint(q, lambda p, z=z, l=l: mix(C3('#d9b27a'), T_, ss(.0, .38, abs(p.z - z) / l)))
from pact import pface
def Cr(d, f, M=None, s=1.2, L=1.22, run=None, kind='gallop', A=.42, lift=.26, feet=None, up=0, p=0, r=0, yaw=0, sq=0, np_=0, ny=0, hp=0, hy=0, hr=0, tz=0, ty=0, curl=0, wag=0, wsp=.25, hs=1.0, idle=1.0, seed=5, arch=0.0, paw=1.15, **fc):
    i = idle; d.root.matrix_world = (M or Matrix()) @ Matrix.Scale(s, 4); x0 = {q: d.LEG[q][2][0] for q in 'fh'}; bob = i * .008 * math.sin(f * .16)
    ar = arch
    if run is not None and kind == 'run':
        T = runstep(run, A, lift, x0, .085, .38); u_, n_, a_ = runbody(run); bob += .070 * u_; p += 7 * n_; ar += 10 * a_; np_ -= 7 * n_ + 8 * a_; tz += 7 * a_ - 5 * n_; r += 3 * math.sin(run * math.tau)
    elif run is not None:
        T = gait(kind, run, A, lift, x0, .085); g = run * math.tau
        if kind in ('gallop', 'bound'): bob += .06 * math.sin(g + 1); p += 8 * math.sin(g - .5); np_ -= 7 * math.sin(g - .5); tz -= 5 * math.sin(g - 1.3)
        else: bob += .012 * math.sin(2 * g); r += 2.5 * math.sin(g); yaw += 3 * math.sin(g); ty += 14 * math.sin(g)
    else: T = {k: (x0[k[0]], .085, 0, 0) for k in KEYS}
    if feet:
        for k, v in feet.items(): T[k] = v
    d.body.location = (0, 0, d.HP.z + .715 * (L - 1) + up + bob - .2 * sq); d.body.rotation_euler = (R(r), R(p), R(yaw)); d.body.scale = (1 + .3 * sq, 1 + .3 * sq, 1 - .5 * sq); d.spine(ar); d.legs(T, p, L)
    for k in KEYS: d.leg[k][4].scale = (paw,) * 3
    d.neck.rotation_euler = (0, R(np_ + i * 1.2 * nz(f, .05, seed)), R(ny + i * 1.5 * nz(f, .045, seed + 1))); d.head.scale = (hs,) * 3; d.head.rotation_euler = (R(hr + i * 1.5 * nz(f, .04, seed + 2)), R(hp + i * 1.5 * nz(f, .05, seed + 3)), R(hy + i * 2 * nz(f, .045, seed + 4))); d.tailpose(f, 1, 1, tz, ty, curl, wag, wsp); pface(d.hd, f, seed=seed, bz=(.135, .235), **{**dict(jaw=3), **fc})

def place(at, fwd=(1, 0, 0), up=(0, 0, 1)):
    """Matrix with x = fwd, z = up."""
    z = Vector(up).normalized(); x = Vector(fwd); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); return Matrix(((x.x, y.x, z.x, at[0]), (x.y, y.y, z.y, at[1]), (x.z, y.z, z.z, at[2]), (0, 0, 0, 1)))
KIN = dict(dog=dict(or_='#c98344', back='#33231b', white='#fff4e2', sock='#fff0dc', earin='#e9b49c', iris=('#8a5a2a', '#3a1f0c'), lid='#a8642e', rim='#1c100a'), bear=dict(or_='#70452a', back='#452717', white='#dcb49a', sock='#3a2014', earin='#a87a58', iris=('#7a4a22', '#2e180a'), lid='#5d3721', rim='#1c100a'))
def kin(kind, name):
    """A relative of the fox: the same bones, another coat and shape."""
    keep = dict(FC); FC.update(kind=kind, **KIN[kind]); q = Fox(name); FC.clear(); FC.update(keep); return q
