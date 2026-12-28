"""The fox Short as one long flowing take (tA). Every moment hangs on a spoken word (F). There are two identical big trees on one lane: when the bark fills the picture (EB)
the story moves from tree A to tree C, so that the last run arrives exactly where the first one begins."""
import bpy, math, json, os
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
import anim, beast, forest
from anim import *
from beast import *
from forest import trunk, Branch as BR, TA, TC, LANE
from clips_head import Puff, Stars, hid, upd, W
from look2 import vmat, paint, C3
TL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../timeline.json'))); NF = round(TL['duration'] * 24)
def F(shot, word, k=0, end=False):
    ws = [w for l in TL['lines'] if l['shot'] == shot for w in l['words'] if w[0].lower().strip(".,!?'") == word.lower()]; return round(ws[k][2 if end else 1] * 24)
S0 = {l['shot']: round(l['start'] * 24) for l in TL['lines']}
V = lambda *a: Vector(a); UP = V(0, 0, 1); q_ = lambda s, *w: [F(s, x) if isinstance(x, str) else F(s, *x) for x in w]
def dust(name, n, at, f0, r=.12, sp=.5, col='#dccfae', up=.25, life=18, seed=1): return Puff(name, n, at, f0, r, sp, col, up, life, seed)
def swell(f, base, *P, ov=.28):
    """Body change in jumps: 3 frames squeeze, 4 frames past the new size, settles in about 8, then still."""
    v = last = base
    for a, b in P:
        u = f - a; d = b - last; last = b
        if -4 < u < 0: v -= d * .16 * math.sin(math.pi * (u + 4) / 4)
        elif 0 <= u < 4: v += d * (1 + ov) * math.sin(math.pi / 2 * u / 4)
        elif u >= 4: v += d * (1 + ov * math.exp(-(u - 4) / 3.2) * math.cos((u - 4) * .5))
    return v
def blend(A_, B_, u, hop=0, d=(0, 0, 1)):
    """From place A to place B; hop = height of the arc, d its direction."""
    if u <= 0: return A_
    if u >= 1: return B_
    q = A_.to_quaternion().slerp(B_.to_quaternion(), u); p = A_.translation.lerp(B_.translation, u) + Vector(d) * hop * math.sin(math.pi * u); return Matrix.Translation(p) @ q.to_matrix().to_4x4()
def trip(f, *K):
    """Camera places (start, end, pos, look, lens, float): each takes over smoothly. float 0..1 = how much the camera wanders around the subject while it stays."""
    K = [(*q[:5], min(1.7, .35 + 1.6 * q[5]) if q[5] else 0) for q in K]; p, l, n, w = Vector(K[0][2]), Vector(K[0][3]), K[0][4], K[0][5]
    for a, b, q, m, o, fl in K[1:]:
        if f <= a: break
        q = Vector(q).lerp(Vector(m), fl * min(.14, .0024 * max(0, f - a))); u = tk(f, (a, 0), (b, 1)); p, l, n, w = p.lerp(q, u), l.lerp(Vector(m), u), n + (o - n) * u, w + (fl - w) * u
    h = f / 58 % 2; a = R(11.0 * w * math.asin(.985 * math.sin(math.pi * (h - .5))) / 1.4); d = p - l; p = l + V(d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z); p.z = max(min(p.z, .30), p.z + .05 * w * d.length * math.sin(math.pi * f / 58)); return p, l, n
class Path:
    """Smooth way through points, asked by length walked."""
    def __init__(s, *P):
        L = catmull([Vector(p) for p in P], 24); s.p = [Vector(q) for q in L]; s.d = [0]
        for a, b in zip(s.p, s.p[1:]): s.d.append(s.d[-1] + (b - a).length)
        s.L = s.d[-1]
    def __call__(s, d):
        i = min(max(0, int(np.searchsorted(s.d, d)) - 1), len(s.p) - 2); u = (d - s.d[i]) / max(1e-9, s.d[i + 1] - s.d[i]); a, b = s.p[i], s.p[i + 1]; j = min(i + 1, len(s.p) - 2); t = (b - a).normalized().lerp((s.p[j + 1] - s.p[j]).normalized(), max(0, min(1, u))); return a + (b - a) * u, t.normalized()
# ------------------------------------------------------------------ the clock
crun1, fif, mil, this1, fox1, just1, fnd, out1 = q_('f1_drop', 'run', 'fifty', 'million', 'this', 'fox', 'just', 'found', 'out'); SNAP = 10; SNAP2 = this1 - 19; SNM = (SNAP + SNAP2) // 2; b2 = S0['f2_claws']; ever, clw, badw, climb, so2, get2, sharp, need, now2, up2, tree2, croc2, only, look2_ = q_('f2_claws', 'forever', 'claws', 'bad', 'climbing', 'so', 'get', 'sharp', 'needles', 'now', 'up', 'tree', 'crocodile', 'only', 'look')
b3 = S0['f3_small']; heavy, bran, bends, those, teeth, so3, body, small, now3, tiny, bran2, jumps, back3 = q_('f3_small', 'heavy', 'branch', 'bends', 'those', 'teeth', 'so', 'body', 'small', 'now', 'tiny', ('branch', 1), 'jumps', 'back')
b4 = S0['f4_legs']; long4, shake, thin, so4, legs4, short, now4, tum, hug = q_('f4_legs', 'long', 'shake', 'thin', 'so', ('legs', 1), 'short', 'now', 'tummy', 'hug')
b5 = S0['f5_tail']; runs5, tips, so5, extra5, long5, now5, runs6, road = q_('f5_tail', 'runs', 'tips', 'so', 'extra', 'long', 'now', ('runs', 1), 'road'); over5 = F('f5_tail', 'over', 0, True)
b6 = S0['f6_feet']; lunch, ground, only6, way6, so6, back6, feet6, extra6, bendy, now6, run6, down6, head6, squir = q_('f6_feet', 'lunch', 'ground', 'only', 'way', 'so', 'back', 'feet', 'extra', 'bendy', 'now', 'run', 'down', 'head', 'squirrel')
b7 = S0['f7_back']; croc7, comes, mouth, open7, little, runs7, around, tree7, and7, big7, bite7, wood = q_('f7_back', 'crocodile', 'comes', 'mouth', 'open', 'little', 'runs', 'around', 'tree', 'and', 'big', 'bite', 'wood'); woode = F('f7_back', 'wood', 0, True)
b8 = S0['f8_name']; mia, so8, g1, g2, g3, gpa = q_('f8_name', 'miacis', 'so', 'great', ('great', 1), ('great', 2), 'grandpa'); gpae = F('f8_name', 'grandpa', 0, True)
b9 = S0['f9_end']; much, later, anim9, him9, dogs, bears, foxes = q_('f9_end', 'much', 'later', 'animals', 'him', 'dogs', 'bears', 'foxes')
EB = b7 - 5; SP = .125                                                                # the tree change hides behind the bark; running speed
HIT1 = clw - 2                                                                        # first slap on the trunk
Y0 = round(4.6 + SP * (HIT1 - 8) - 5.15 - .35, 2); P0 = V(LANE(Y0), Y0, 0)
ROUTE = Path(*[(LANE(y), y, 0) for y in (Y0 + 6, Y0 + 3, Y0, 18, 15, 12, 9, 6.5, 4.6)], (2.05, 3.0, 0), (2.15, 1.5, 0), (2.0, .35, 0), (1.45, -.05, 0)); D0 = 6.0 + (ROUTE.L - ROUTE.L)
D0 = min((ROUTE(d)[0] - P0).length + d * 0 or 1e-6 for d in [0]) and next(d for d in np.arange(0, 12, .01) if ROUTE(d)[0].y <= Y0)
LEAP9 = anim9 - 6; LAND9 = LEAP9 + 11; RUN9 = (NF - LAND9) * SP
TC.y = Y0 + RUN9 + 2.0; Q0 = V(LANE(Y0 + RUN9), Y0 + RUN9, 0)                          # he lands here and runs to P0
OUT = Path(*[(LANE(y), y, 0) for y in np.linspace(Y0 + RUN9, Y0 - 3, 9)])
GAP = lambda u: tk(u, (-40, 3.2), (-6, 2.62), (0, 2.56), (SNAP, 2.42), (SNAP + 12, 2.85), (SNM - 8, 2.85), (SNM - 1, 2.02), (SNM + 3, 2.04), (SNM + 11, 2.75), (SNAP2 - 8, 2.75), (SNAP2 - 1, 2.02), (SNAP2 + 3, 2.05), (SNAP2 + 14, 3.05), (HIT1, 3.1))      # how far the hunter is behind him
JAW = lambda u: tk(u, (-30, 30), (-4, 44), (SNAP - 5, 47), (SNAP - 1, 3, 'in'), (SNAP + 5, 6), (SNAP + 14, 30), (SNM - 5, 46), (SNM - 1, 10, 'in'), (SNM + 2, 9), (SNM + 4, 2), (SNM + 7, 5), (SNM + 13, 32), (SNAP2 - 5, 44), (SNAP2 - 1, 10, 'in'), (SNAP2 + 2, 9), (SNAP2 + 4, 2), (SNAP2 + 7, 7), (SNAP2 + 18, 34), (HIT1, 34))
HP1 = lambda u: tk(u, (-20, -4), (0, -1), (SNAP - 4, -5), (SNAP, 5), (SNAP + 12, -2), (SNM - 5, -4), (SNM - 1, 31), (SNM + 4, 29), (SNM + 12, 0), (SNAP2 - 5, -4), (SNAP2 - 1, 41), (SNAP2 + 4, 38), (SNAP2 + 12, -3), (HIT1, 0))
def loop(f): return f if f < NF / 2 else f - NF                                       # clock that has no jump at the loop point

def tA():
    H, (br, sk), _ = forest.build(); d = Fox('fx'); k = Croc('cr'); v = View(30, 5.6); bug = forest.beetle(); hk = hid(k.root); hb = hid(bug.root)
    G_ = lambda x, y: V(x, y, H(x, y)); CS = 1.2; TS = lambda a, z, off=.0: trunk(a, z, off)
    BUG = V(1.35, -1.5, 0); BITE = bite7 + 3; running7 = comes + 10; ZB = 1.18; hit_ = Stars('hit', 9, BITE, .13, .9, 10); chin = Stars('chin', 7, jumps + 2, .10, .6, 9, seed=5); wood_ = Splash('wd', 16, pbr('chip', '#c98a52', rough=.8), (0, 0, 0), BITE, .075, .055, .030, .006, 0, 3, 30); bark_ = Splash('bk', 12, pbr('chip', '#c98a52'), (0, 0, 0), HIT1 + 3, .04, .03, .018, .005, 0, 6, 24)
    dd = [dust(f'd{i}', 10, (0, 0, 0), t, r, s, seed=3 + i) for i, (t, r, s) in enumerate(((HIT1 - 8, .10, .4), (climb + 4, .16, .7), (jumps + 12, .20, 1.0), (LAND9, .10, .45), (BITE, .16, .8)))]; lv = Splash('lf', 16, pbr('leafbit', '#7cc04a', rough=.6), (0, 0, 0), jumps + 3, .05, .06, .034, .003, 0, 8, 44); hair = Splash('hr', 14, pbr('hairbit', '#e9e9ee', rough=.8), (0, 0, 0), gpae + 6, .035, .03, .022, .002, 0, 9, 26)
    tuft = [Splash(f'tf{i}', 12 if t == SNAP else 20, pbr('tailhair', '#fff4e2', rough=.8), (0, 0, 0), t if t == SNAP else t + 3, *((.045, .035, .022) if t == SNAP else (.085, .06, .042)), .0022, 0, 30 + i, 24) for i, t in enumerate((SNAP, SNAP2, SNM))]; dizzy = Stars('dz', 5, over5 - 6, .06, .35, 9, seed=8); pops = [Stars(f'pp{i}', 7, t, r, s, 8, seed=20 + i) for i, (t, r, s) in enumerate(((small, .10, .75), (short, .06, .42), (long5, .06, .45), (foxes, .10, .75)))]
    # ---- the body: one clock for each part that changes
    SZ = lambda f: swell(f, 1.0, (small, .50), (foxes, 1.0)); LG = lambda f: swell(f, 1.0, (short, .50), (foxes, 1.0)); TLN = lambda f: swell(f, 1.0, (extra5, 1.45), (long5, 2.05), (foxes, 1.0)); TTH = lambda f: swell(f, 1.0, (extra5, .84), (long5, .66), (foxes, 1.0)); CL = lambda f: tk(f, (0, .12), (1, .12)) if f < so2 else swell(f, .12, (get2, .5), (sharp, .85), (need, 1.25)) * tk(f, (up2 + 20, 1), (b4, .62), (foxes - 1, .62), (foxes + 4, .10)); TU = lambda f: swell(f, 0.0, (feet6, 60), (bendy, 172), ov=.12) * tk(f, (LEAP9 - 4, 1), (LEAP9 + 6, 0))
    EARS = lambda f: tk(f, (small, 1), (small + 5, .80)) if f < dogs - 2 else tk(f, (dogs - 2, .8), (dogs + 2, 1.05), (bears - 2, 1.05), (bears + 2, .52), (foxes, .52), (foxes + 4, 1.0, 'b'))
    BEND = lambda f: tk(f, (now2 + 12, 0), (croc2, .12), (b3, .15), (heavy, .30), (bends, .52), (teeth + 4, 1.05), (small - 2, 1.08), (small + 6, .78), (small + 12, .90), (small + 18, .86), (jumps - 5, .92)) if f < jumps else .92 * math.exp(-(f - jumps) / 9.0) * math.cos((f - jumps) * .42) + .03
    XB = lambda f: tk(f, (up2 + 12, 1.15), (tree2 + 8, 1.75), (b3 + 2, 1.75), (bends, 2.75), (teeth, 2.95), (b5, 2.95), (runs5 + 2, 2.9, 'l'), (tips, 2.42, 'l'), (so5 + 2, 2.42), (now5 + 3, 2.42), (road + 8, 1.02, 'l'), (road + 14, .98))
    sink = lambda f: tk(f, (now4 - 2, 0), (tum + 3, 1), (b5 - 2, 1), (b5 + 5, 0))
    def onb(f, x, th=0, sg=1, off=0.0): p, t, u = BR.at(x, BEND(f), th, sg, off); return place(p, t, u)
    def ont(a, z, sp=0.0, off=0.0):
        """On the trunk; sp = heading in degrees, 0 = head up, 180 = head down, 90 = to the left."""
        p, n = TS(a, z, off); w = UP.cross(n); return place(p, UP * math.cos(R(sp)) + w * math.sin(R(sp)), n)
    CP = {}
    def st(f):
        O = TA if f < EB else TC; i_ = max(0, min(1, f / 20, (NF - f) / 20)); lf = loop(f); s, L, bd = SZ(f), LG(f), BEND(f); T_ = Matrix.Translation(O); kw = dict(s=s, L=L, tl=TLN(f), tt=TTH(f), claw=CL(f), turn=TU(f), ears=EARS(f), idle=i_, hs=1.32 + .10 * tk(f, (small, 0), (small + 5, 1), (foxes, 1), (foxes + 4, 0)))
        sk.value = bd; feet = None; M = None; chase = .05 * math.sin(lf * .3)
        # ============================== the fox
        z1 = tk(f, (HIT1, .92), (HIT1 + 3, 1.02, 'out'), (badw - 2, .98), (climb + 4, .42, 'in'), (so2, .40))
        if f < HIT1 - 8:                                                                     # 1 he runs at us
            dist = D0 + tk(f, (0, 0), (HIT1 - 8, ROUTE.L - D0, 'l')); p, t = ROUTE(dist); M = place(G_(p.x, p.y), t); tir = tk(f, (b2, 0), (ever, 1)); glance = tk(f, (SNM + 9, 0), (SNM + 12, .55), (SNM + 16, .55), (SNM + 20, 0), (this1 - 1, 0), (this1 + 4, 1), (just1 + 1, 1), (fnd, 0)); shock = .75 * tk(f, (SNAP2 + 1, 0), (SNAP2 + 5, 1, 'b'), (this1 - 1, 1), (this1 + 3, 0)) + tk(f, (fnd - 1, 0), (fnd + 4, 1, 'b'), (b2 + 2, 1), (b2 + 12, 0)); yel = max(0, 1 - abs(f - SNAP - 3) / 6) + 1.0 * max(0, 1 - abs(f - SNAP2 - 6) / 6) + 1.5 * max(0, 1 - abs(f - SNM - 7) / 6)
            bait = max(tk(f, (t_ - 9, 0), (t_ - 3, 1), (t_ + 3, 1), (t_ + 7, 0)) for t_ in (SNM, SNAP2))
            M = Matrix.Translation(UP * .16 * max(0, yel)) @ M; kw.update(run=.12 * f, jaw=30 + 8 * math.sin(f * .5) + 14 * shock + 10 * yel, tongue=(.45 + .1 * math.sin(f * .75)) * (1 - shock), ear=34 - 44 * shock, ew=1.14 + .22 * shock + .10 * yel, ba=-15 - 6 * shock, brow=1.1 + .7 * shock, lid=0, hy=70 * glance + 5 * chase, hr=8 * glance, np_=8, tz=8 - 16 * yel + 34 * bait, wag=5, gy=20 * glance, hp=-4 + 8 * tir - 6 * shock)
        elif f < now2 + 2:                                                                   # 2 bad claws: slap, slide; then the claws come out
            A_ = place(G_(1.45, -.05), (-1, 0, 0)); B_ = ont(-14, z1); u = tk(f, (HIT1 - 8, 0), (HIT1, 1, 'l')); M = blend(A_, B_, u, .25); sl = tk(f, (badw - 3, 0), (badw + 4, 1), (climb + 2, 1), (climb + 7, 0)); scr = f * .55; X = {('f', 1): .20, ('f', -1): .20, ('h', 1): -.235, ('h', -1): -.235}
            feet = {q: (X[q] + (.10 if q[0] == 'f' else .05) * math.sin(scr * 2 + i * 1.7) * sl + (.06 if q[0] == 'f' else 0), .036 + .05 * max(0, math.cos(scr * 2 + i * 1.7)) * sl, 0, 0) for i, q in enumerate(KEYS)} if u >= 1 else {('f', 1): (.36, .20, 0, -40), ('f', -1): (.36, .16, 0, -40), ('h', 1): (-.40, .05, 0, 30), ('h', -1): (-.36, .08, 0, 30)}
            see = tk(f, (so2 - 4, 0), (so2 + 4, 1), (now2 - 3, 1), (now2, 0)); jo = tk(f, (sharp - 2, 0), (need + 2, 1), (now2, .6)); kw.update(jaw=tk(f, (HIT1 - 8, 26), (HIT1, 34), (climb, 24), (so2, 8), (sharp, 8), (need, 26), (now2, 20)), ew=1.12 + .08 * see, ba=-15 + 20 * jo, brow=1 + .4 * see, lid=0, ear=tk(f, (HIT1 - 8, 34), (HIT1, 26), (so2, 0)), hp=tk(f, (HIT1 - 6, 0), (HIT1, -12), (climb, 12), (so2, 4), (need, 0)), hy=(30 + 14 * jo) * see - 26 * sl * math.sin(f * .5) * .4, sq=.20 * hit(f, HIT1, 1, 10), up=-.03, gy=12 * see, tz=tk(f, (HIT1, 0), (climb + 4, -34), (now2, -20)), wag=10 * jo, smile=.5 * jo)
        elif f < b4 - 3000 or f < so4 * 0 + b4:                                               # 3 up in one go, out on the branch
            cl = tk(f, (now2 + 2, .40), (up2 + 14, 3.02, 'l')); A_ = ont(-14 - 30 * math.sin(math.pi * min(1, (cl - .4) / 2.6)), cl); xb = XB(f); fly = tk(f, (jumps, 0), (jumps + 16, 1, 'l')) if f >= jumps else 0; B_ = onb(f, xb); u = tk(f, (up2 + 13, 0), (up2 + 23, 1)); M = blend(A_, B_, u, .30, (.4, -.3, .9))
            if 0 < fly < 1: M = Matrix.Translation(UP * .62 * math.sin(math.pi * fly)) @ M
            wk = xb / (1.05 if True else 1) * 2.0; walking = up2 + 20 < f < teeth; fear = tk(f, (b3 + 4, 0), (bends, .5), (teeth, 1), (small, 1), (small + 6, .2)); jo = tk(f, (tree2, 0), (tree2 + 8, 1), (b3, 1), (b3 + 6, 0)); lookd = tk(f, (croc2 - 4, 0), (croc2 + 4, 1), (bends, .8), (teeth, 1), (jumps - 4, 1), (jumps, .2)); boing = hit(f, jumps + 16, 1, 14, .8)
            trem = fear * .012 * math.sin(f * 2.3); own = tk(f, (small + 4, 0), (small + 12, 1), (jumps - 4, 1), (jumps, 0))
            kw.update(run=(.21 * (f - now2) if f < up2 + 14 else wk if walking else None), kind='bound' if f < up2 + 14 else 'walk', A=.24 if f < up2 + 14 else .13, lift=.10 if f < up2 + 14 else .06, up=trem - .05 * fear, jaw=tk(f, (now2, 22), (tree2, 10), (only, 16), (b3, 6), (teeth - 4, 14), (teeth + 4, 30), (small, 34), (small + 7, 8), (jumps - 2, 8), (jumps + 3, 34), (b4, 12)), ew=1 + .20 * fear + .16 * (0 < fly < 1), ba=-14 * fear + 8 * jo, brow=.3 + .9 * fear + .3 * jo, lid=.10 * (1 - fear), hp=26 * lookd - 8 * own, hy=-34 * lookd * jo + 46 * own - 46 * tk(f, (heavy - 6, 0), (heavy, 1), (bends - 2, 1), (bends + 8, 0)), gp=14 * lookd * (1 - own), ear=38 * fear + 20 * (0 < fly < 1), tz=-16 - 14 * jo + 14 * fear, wag=16 * jo, wsp=.5, smile=.7 * jo + .4 * own, tongue=.35 * jo, sq=.22 * boing - .20 * (fly > 0) * math.sin(math.pi * fly), p=-6 * fear + 10 * math.sin(math.pi * 2 * fly))
            if 0 < fly < 1: feet = {q: (d.LEG[q[0]][2][0] + (.12 if q[0] == 'f' else -.12), .10, 0, 30) for q in KEYS}
        elif f < b6 + 4:                                                                     # 4 long legs shake -> short -> hug; 5 tips over -> long tail -> runs
            xb = XB(f); turnp = tk(f, (b5 - 6, 0), (b5 + 5, 1)); sg = 1 if turnp < .5 else -1; sh = tk(f, (b4 + 2, .4), (shake, 1), (thin + 8, 1), (short - 2, .9), (short + 5, 0)); hugk = sink(f); a1 = -1 * tk(f, (tips - 3, 0), (tips + 2, 14), (tips + 9, 180, 'in'), (over5 + 3, 180)) if f < over5 + 3 else -180 - 180 * tk(f, (over5 + 3, 0), (so5 + 4, 1)) + 0
            wob = 22 * math.sin(f * .55) * tk(f, (so5 + 4, 0), (so5 + 8, 1), (long5, 1), (long5 + 8, 0)) + 9 * math.sin(f * 1.1) * tk(f, (runs5, 0), (runs5 + 3, 1), (tips - 2, 1), (tips, 0)); hang = max(0, min(1, (1 - math.cos(R(a1))) / 2)); sway = 16 * math.sin(f * .33) * hang
            M = onb(f, xb, a1 + wob * .6 + sway + 10 * sh * math.sin(f * .5), sg, .0); 
            if 0 < turnp < 1: M = Matrix.Translation(UP * .16 * math.sin(math.pi * turnp)) @ blend(onb(f, xb, 0, 1), onb(f, xb, 0, -1) , turnp, 0) if False else Matrix.Translation(UP * .16 * math.sin(math.pi * turnp) + BR.at(xb, bd)[0]) @ Matrix.Rotation(-math.pi * turnp, 4, 'Z') @ onb(f, xb, 0, 1).to_quaternion().to_matrix().to_4x4()
            going = runs5 <= f < tips or now5 + 3 <= f < road + 9; n4 = lambda i: math.sin(f * (1.9 + .23 * i) + i * 2)
            if sh > .02 or hugk > .02: feet = {q: (d.LEG[q[0]][2][0] * (1 - .10 * (1 - L)) + (.11 * n4(i) * sh) + (.05 if q[0] == 'f' else -.05) * hugk, .036 + .05 * max(0, n4(i + 2)) * sh - .10 * hugk, 0, (-30 if q[0] == 'f' else 30) * hugk) for i, q in enumerate(KEYS)}
            glad = tk(f, (now5, 0), (now5 + 6, 1), (road + 12, 1), (b6 + 2, .3)); hap = hugk; sc_ = tk(f, (tips - 3, 0), (tips + 4, 1), (so5 + 4, 1), (so5 + 12, .3), (long5, 0))
            kw.update(run=((xb - 3) * -2.9 if f < tips + 2 else (xb - 3) * -2.5) if going else None, kind='bound' if f > now5 else 'gallop', A=.20, lift=.12, up=-.115 * hugk * 1.0 + .012 * sh * n4(5) - .02 * hang, r=5 * sh * n4(1) * .8 + (-wob * .25), p=3 * sh * n4(3), jaw=tk(f, (b4, 14), (shake, 28), (short, 30), (short + 8, 6), (hug, 9), (b5, 6), (tips, 30), (over5, 14), (so5 + 8, 12), (long5, 22), (now5 + 4, 16)), ew=1 + .20 * sh + .16 * sc_, lid=tk(f, (hug - 6, 0), (hug + 2, .82), (b5 - 5, .82), (b5, .08)), ba=-15 * sh - 14 * sc_ + 4 * glad, brow=.3 + .8 * sh + .8 * sc_, smile=.9 * hap + .7 * glad, ear=30 * sh + 26 * sc_ * (1 - hang), hy=-34 * sh - 12 * sh * math.sin(f * .16) - 38 * hugk + 30 * tk(f, (extra5 - 4, 0), (extra5 + 4, 1), (now5, 1), (now5 + 5, 0)) + 40 * tk(f, (road - 22, 0), (road - 13, 1), (b6 - 2, 1), (b6 + 4, 0)), hp=10 * hugk + 30 * tk(f, (b6 - 6, 0), (b6 + 3, 1)) + 34 * hang * 0 - 20 * hang, hr=-14 * hugk + 6 * sh * math.sin(f * 1.3), tz=tk(f, (b5, -10), (extra5, 4), (long5 + 6, 14)) + 30 * hang, curl=-30 + 52 * tk(f, (extra5, 0), (long5 + 8, 1)), ty=-18 * math.sin(f * .17) * tk(f, (long5, 0), (long5 + 8, 1)), wag=22 * tk(f, (long5, 0), (long5 + 6, 1), (now5, .5)) + 8 * hap, wsp=.35, tongue=.35 * glad, gy=0, cr=24 * hang * tk(f, (tips + 8, 0), (tips + 12, 1)))
        elif f < EB:                                                                         # 6 he only knows the way up -> bendy feet -> head first down
            ang = tk(f, (b6 + 4, -32), (ground, -38), (way6 + 6, -46), (now6, -46), (down6 + 10, -30), (EB, -24)); z6 = tk(f, (b6 + 4, 3.0), (ground, 2.86), (only6, 2.84), (way6, 2.70), (way6 + 4, 2.52, 'in'), (way6 + 9, 2.50), (now6 + 3, 2.50), (squir - 3, .82, 'l'), (squir + 5, .74), (EB, .70)); spn = 180 * tk(f, (now6 - 3, 0), (now6 + 8, 1)); A_ = onb(f, .98, 0, -1); u = tk(f, (b6 + 2, 0), (b6 + 13, 1)); M = blend(A_, ont(ang, z6, -spn), u, .22, (.3, -.9, .3)); slip = tk(f, (way6 - 2, 0), (way6 + 2, 1), (way6 + 9, 1), (way6 + 14, 0)); lookd = tk(f, (b6 + 8, 0), (lunch, 1), (ground + 6, 1), (way6, .5), (so6, 0)); seeb = tk(f, (so6 - 2, 0), (back6 + 2, 1), (now6 - 5, 1), (now6, 0)); dn = tk(f, (now6 + 6, 0), (now6 + 12, 1), (squir - 2, 1), (squir + 2, 0)); sniff = tk(f, (squir, 0), (squir + 6, 1)); wow = tk(f, (bendy, 0), (bendy + 4, 1), (now6 + 20, .7))
            kw.update(run=.17 * (f - now6) if dn > .1 else None, kind='bound', A=.17, lift=.09, jaw=tk(f, (b6, 12), (lunch, 20), (way6, 10), (way6 + 3, 32), (so6, 8), (feet6, 12), (bendy, 26), (now6, 12), (down6, 30), (squir, 12)), tongue=.55 * lookd * (f < only6) + .3 * dn, ew=1 + .16 * slip + .14 * wow, ba=-14 * slip - 6 * wow, brow=.3 + .8 * slip + .8 * wow, lid=.04, hy=-52 * lookd * (1 - seeb) - 98 * seeb + 6 * math.sin(f * .2), ny=-48 * seeb - 16 * lookd, hp=tk(f, (b6 + 6, 0), (lunch, 10), (so6, -6), (now6 + 4, -30), (squir, -44)), gy=-22 * seeb - 10 * lookd, ear=26 * slip, tz=-16 + 6 * math.sin(f * .2), curl=-50, ty=-46 * seeb, hf=1 + .55 * tk(f, (so6, 0), (feet6, 1), (now6 + 6, 1), (now6 + 20, 0)) + .14 * math.sin(f * .9) * wow * (f < now6), wag=12, smile=.6 * dn + .3 * sniff, up=-.03); widef = tk(f, (so6 - 4, 0), (back6, 1), (now6 - 2, 1), (now6 + 4, 0))
            if widef > .02 and dn < .1 and slip < .02: feet = {('h', sd): (d.LEG['h'][2][0] * .95 - .10 * widef, .036, 0, 0) for sd in (1, -1)}
            if slip > .02 and dn < .1: feet = {q: (d.LEG[q[0]][2][0] * (1 - .10 * (1 - L)) + .10 * math.sin(f * 1.5 + i * 2) * slip * (q[0] == 'h'), .036 + .06 * slip * (q[0] == 'h') * abs(math.sin(f * 1.5 + i)), 0, 0) for i, q in enumerate(KEYS)}
        elif f < b8 - 2 or f < LEAP9:                                                         # 7 round the tree; 8 on the stuck nose
            ang = tk(f, (EB, -24), (runs7 - 2, -24), (runs7 + 4, -40), (BITE + 4, -732, 'l'), (woode + 4, -738)); z7 = tk(f, (EB, .74), (runs7 - 2, .78), (runs7 + 4, .85), (BITE + 4, 2.05, 'l')); sp7 = tk(f, (EB, -180), (runs7 - 3, -180), (runs7 + 4, -66), (BITE, -66), (BITE + 8, -180)); M = ont(ang, z7, sp7); see = tk(f, (croc7 - 2, 0), (croc7 + 5, 1), (runs7, 1), (runs7 + 6, 0)); rn = runs7 + 1 < f < BITE + 4; J8 = b8 - 9; sit = tk(f, (J8, 0), (J8 + 10, 1)); smg = tk(f, (BITE + 6, 0), (BITE + 12, 1)); 
            kw.update(run=.24 * (f - runs7) if rn else None, kind='bound', A=.17, lift=.10, jaw=tk(f, (EB, 10), (croc7 + 3, 8), (mouth, 30), (runs7, 26), (BITE + 4, 12), (b8, 14)), ew=1 + .24 * see, ba=-16 * see + 6 * smg, brow=.3 + 1.0 * see, lid=0, ear=34 * see * (f > mouth), hp=tk(f, (EB, -44), (runs7, -30), (runs7 + 6, -6), (BITE + 6, -34), (J8, -30)), hy=30 * see - 20 * rn, tz=-14, curl=-50, wag=10, smile=.8 * smg, tongue=.3 * rn, up=-.03)
            if f >= J8 and 'nose' in CP:
                bd_ = tk(f, (g1 - 1, 0), (g1 + 4, .42, 'b'), (g2 - 1, .42), (g2 + 4, .82, 'b'), (g3 - 1, .82), (g3 + 4, 1.45, 'b'), (gpae + 5, 1.45), (gpae + 7, 0)); strk = tk(f, (gpa - 5, 0), (gpa + 1, 1), (gpae + 4, 1), (gpae + 9, 0)); old = min(1, bd_ / 1.4); N_ = CP['nose']; N2 = place(N_ - O, (-.10, -1, .0)); M = blend(M, N2, sit, .55); proud = tk(f, (b8 + 2, 0), (mia, 1), (so8, 1), (so8 + 6, .2)); st_ = math.sin((f - gpa) * .55); lkus = tk(f, (gpae + 8, 0), (b9 + 4, 1)); cr_ = tk(f, (LEAP9 - 6, 0), (LEAP9, 1))
                X = d.LEG; ff = {('h', 1): (-.06, .036, 0, 0), ('h', -1): (-.06, .036, 0, 0), ('f', 1): (.215 + .10 * strk, .036 + (.40 + .07 * st_) * strk, 0, -60 * strk), ('f', -1): (.215, .036, 0, 0)}; feet = {q: tuple(a + (b - a) * sit for a, b in zip((X[q[0]][2][0], .036, 0, 0), w)) for q, w in ff.items()}
                kw.update(run=None, p=-34 * sit + 34 * cr_ * 0, up=tk(f, (J8, -.03), (J8 + 10, -.015)) - .05 * cr_, bx=.02, jaw=tk(f, (J8, 12), (b8 + 3, 8), (mia, 22), (mia + 12, 12), (g1, 8), (g3, 12), (gpae + 6, 10), (gpae + 10, 24), (b9 + 6, 8), (much, 14)), hp=34 * sit - 10 * proud + 6 * old + 8 * math.sin(f * .45) * proud, hy=8 * math.sin(f * .12), hr=10 * math.sin(f * .11) * sit + 7 * old * math.sin(f * .2), ew=1 + .16 * (gpae + 6 < f < b9 + 6), ba=-8 * old * 0 + 0, brow=.4 + .5 * proud - .3 * old, lid=.05 + .42 * old, smile=.8 * proud + .5 * old, beard=bd_, wag=16, wsp=.3, tz=18 * sit, curl=-70 * sit, claw=.4, tongue=0, ear=16 * old, sq=.16 * hit(f, J8 + 10, 1, 10) + .10 * sum(hit(f, g, 1, 8) for g in (g1, g2, g3)))
        else:                                                                                # 9 off the nose and straight at us: picture 1 again
            u = tk(f, (LEAP9, 0), (LAND9, 1, 'l')); p, t = OUT(max(0, (f - LAND9) * SP)); B_ = place(G_(p.x, p.y), t); w9 = tk(f, (LAND9 - 4, 0), (LAND9 + 8, 1)); A_ = place(CP.get('nose9', V(1.6, 0, 1.3) + O) , (-.10, -1, 0)); M = blend(A_, B_, u, .55); T_ = Matrix(); m9 = tk(f, (foxes - 2, 0), (foxes + 5, 1)); jy = tk(f, (dogs - 4, 1), (foxes - 2, 1), (foxes + 4, 0)); flop = tk(f, (dogs - 2, 0), (dogs + 2, 1), (bears - 2, 1), (bears + 1, 0))
            lk9 = f * 0 + tk(f, (LAND9, .5), (LAND9 + 10, 1)); kw.update(run=.12 * (f - NF) if f >= LAND9 else None, up=0, jaw=18 + 12 * lk9 + 8 * math.sin(lf * .5), tongue=.45 * lk9 + .1 * math.sin(lf * .75), ear=34 * (1 - flop) * lk9 + 105 * flop, ew=1.14, ba=-15 * lk9, brow=1.1, lid=0, hy=5 * chase, np_=8 * lk9, tz=8 * m9 - 14 * (1 - m9), curl=-30 - 30 * (1 - m9), wag=5, hp=-4, hs=1.32 + .10 * (1 - m9))
            if u < 1: feet = {('f', 1): (.34, .10, 0, -30), ('f', -1): (.32, .13, 0, -30), ('h', 1): (-.34, .10, 0, 40), ('h', -1): (-.32, .13, 0, 40)}
        Fx(d, f, T_ @ M, feet=feet, **kw); upd(); hw = d.head.matrix_world @ V(.08, 0, 0); fp = (T_ @ M).translation; CP['h'] = hw
        # ============================== the crocodile
        ck = dict(jaw=30, ba=12, lid=.12, idle=i_); hk(not (road - 20 < f < EB)); KM = None; kfeet = None
        ARR = climb - 6                                                                       # he brakes at the tree
        stand = tk(f, (up2 + 4, 0), (croc2, 1), (b3 + 4, 1), (heavy + 4, 0)); 
        if f < so2 + 0:
            gap = GAP(lf); dist = D0 + tk(f, (0, 0), (HIT1 - 8, ROUTE.L - D0, 'l')) - gap; far = tk(f, (0, 0), (HIT1 - 8, 0), (ARR + 4, 1)); p, t = ROUTE(min(dist, ROUTE.L - gap)); E_ = place(G_(3.72, -.05), (-1, .02, 0)); KM = blend(place(G_(p.x + .30, p.y), t), E_, far); sn = max(max(0, 1 - abs(f - t) / 3.0) for t in (SNAP, SNM, SNAP2))
            ck.update(run=.0475 * f if f < ARR + 2 else None, jaw=JAW(lf) if f < HIT1 else tk(f, (HIT1, 34), (ARR, 40), (climb + 6, 40), (climb + 8, 4), (so2, 14)), tongue=.25 * math.sin(lf * .5) + .2, p=-6 * tk(f, (ARR - 8, 0), (ARR, 1), (climb + 6, 0)), hp=HP1(lf) if f < HIT1 else -4, hr=6 * math.sin(lf * .15), wag=8, sq=.10 * hit(f, ARR + 4, 1, 12))
        elif f < jumps + 3 + 40 or f < b4 + 60:
            # snaps at the tail as he goes up; stands up on the tree; then waits below the branch end
            sx = 3.72 - .35 * tk(f, (now2 - 3, 0), (now2 + 2, 1), (now2 + 6, .3)); snp = max(0, 1 - abs(f - now2 - 3) / 2.5); go = tk(f, (b3 + 4, 0), (teeth - 6, 1)); fall = tk(f, (jumps + 1, 0), (jumps + 12, 1)); rear = tk(f, (bends - 6, 0), (teeth, 1)) * (1 - fall); 
            K1 = place(G_(sx - 1.12 * stand, -.05), (-1, .02, 0)); K2 = place(G_(5.62 + .55 * fall, -.10), (-1, 0, 0)); KM = blend(K1, K2, go); lick = tk(f, (only, 0), (only + 6, 1), (b3, 1), (b3 + 5, 0)); hun = tk(f, (those - 6, 0), (teeth + 3, 1), (jumps - 1, 1), (jumps + 2, 0)); dz = tk(f, (jumps + 6, 0), (jumps + 12, 1))
            if stand > .02: kfeet = {('f', 1): (.52 + .74 * stand, .085 + 1.72 * stand, 0, -70 * stand), ('f', -1): (.52 + .80 * stand, .085 + 1.58 * stand, 0, -70 * stand)}
            if rear > .02 or 0 < fall < 1: pw = max(rear, .6 * (1 - fall)); kfeet = {('f', 1): (.52 + .36 * pw, .085 + 1.25 * pw + .06 * math.sin(f * .6) * pw, 0, 40 * pw), ('f', -1): (.52 + .42 * pw, .085 + 1.10 * pw - .06 * math.sin(f * .6) * pw, 0, 40 * pw)}
            ck.update(run=2.4 * go if 0 < go < 1 else None, kind='trot', A=.25, lift=.12, p=-47 * stand - 40 * rear + 6 * fall, up=.18 * stand + .30 * rear - .10 * dz, hp=tk(f, (so2, -4), (now2, -8)) - 6 * stand + 12 * rear * 0 + 8 * dz, np_=-6 * stand + 8 * rear, jaw=tk(f, (so2, 14), (now2 - 2, 38), (now2 + 2, 40), (now2 + 4, 2), (croc2, 6), (only, 16), (b3, 10), (bends, 22), (teeth, 40), (jumps, 42), (jumps + 2, 1), (b4, 3)) + 3 * hun * math.sin(f * .5), tongue=.55 * lick + .3 * hun, hr=8 * lick * math.sin(f * .3) + 12 * dz * math.sin(f * .4), hy=0, lid=tk(f, (croc2, .10), (only, .30), (b3, .12), (jumps, .1), (jumps + 3, .7), (b4, .4)), ba=12 - 26 * stand - 20 * fall, cr=24 * fall, gp=-10 * stand - 6 * rear, wag=12, tz=-8 * stand - 6 * rear, sq=.12 * hit(f, jumps + 13, 1, 12))
        elif f < EB: ck.update(jaw=4); KM = place(G_(9, 5), (-1, 0, 0))
        else:
            wayin = tk(f, (EB, 0), (BITE - 1, 1, 'l')); RT = CP.setdefault('rt', Path((1.7, 13.5, 0), (1.5, 10.5, 0), (1.45, 7.8, 0), (1.55, 5.4, 0), (1.72, 3.4, 0), (2.10, 1.8, 0), (2.95, .45, 0), (3.05, .0, 0))); p, t = RT(RT.L * tk(f, (croc7 - 16, .20), (mouth, .62, 'l'), (open7 + 8, .81), (little + 8, .84), (BITE - 16, .88), (BITE - 1, .965, 'in'), (BITE + 1, 1.0))); KM = place(G_(p.x, p.y + O.y) - O, t.lerp((V(1.1, -2.2, 0) - p).normalized(), tk(f, (croc7, 0), (running7, 1))).lerp(V(-1, 0, 0), tk(f, (BITE - 15, 0), (BITE - 2, 1)))); stuck = tk(f, (BITE, 0), (BITE + 2, 1)); tug = tk(f, (woode, 0), (woode + 8, 1), (b8, .5), (much, .4), (LEAP9, 1)); free = tk(f, (LEAP9 + 8, 0), (LEAP9 + 12, 1))
            ck.update(run=.0475 * (f - NF) if f < BITE else None, jaw=tk(f, (EB, 34), (BITE - 5, 44), (BITE, 25), (LEAP9 + 10, 25), (LEAP9 + 14, 36)), tongue=.3 * (1 - stuck), ba=12 - 26 * stuck, brow=.3 + .7 * stuck, ew=1 + .14 * stuck, lid=.12 - .10 * stuck, gy=26 * math.sin((f - BITE) * .16) * stuck, idle=(1 - stuck) * i_, p=-4 * stuck + 1.5 * tug * math.sin(f * 1.1), wag=14 * stuck, hp=1.0 * tug * math.sin(f * 1.2), cr=10 * hit(f, BITE, 1, 20, .4))
            if f >= LEAP9 + 10:                                                               # loose again, after him
                j9 = LEAP9 + 10; u9 = tk(f, (j9, 0), (NF - 14, 1)); ps, ts = OUT((f - LAND9) * SP - GAP(lf)); lead = V(LANE(ps.y) + .16, ps.y, 0); w0 = max(0, (f - LAND9) * SP - 2.95); 
                back_ = (f - LAND9) * SP - GAP(lf); lead = V(LANE(OUT.p[0].y - back_) + .30, OUT.p[0].y - back_, 0); K9 = place(G_(lead.x, lead.y), (LANE(lead.y - .5) - LANE(lead.y + .5), -1, 0)); K8 = Matrix.Translation(O) @ KM; turn9 = tk(f, (j9, 0), (j9 + 16, 1)); KM = Matrix.Translation(-O) @ blend(K8, K9, turn9, .12)
                ck.update(run=.0475 * (f - NF), jaw=JAW(lf), tongue=.25 * math.sin(lf * .5) + .2, ba=12, brow=0, ew=1, lid=.12, gy=0, p=0, hp=HP1(lf) * tk(f, (j9, 0), (NF - 8, 1)), hr=6 * math.sin(lf * .15) * tk(f, (j9, 0), (NF - 12, 1)), wag=8, idle=i_, cr=0)
        if f >= EB and f < LEAP9 + 10 and f >= BITE: ck['np_'] = 0
        Cr(k, f, Matrix.Translation(O) @ KM, s=CS, feet=kfeet, **ck); upd()
        if BITE <= f < LEAP9 + 10:                                                             # teeth stay in the same spot of the bark
            m = k.head.matrix_world @ V(.80, 0, -.02); g_ = O + TS(-6, ZB)[0] * 1.0 + V(-.05, 0, 0); k.root.location = k.root.location + V(g_.x - m.x, g_.y - m.y, 0); upd()
        CP['nose'] = k.head.matrix_world @ V(.50, 0, .085)
        if f <= LEAP9: CP['nose9'] = CP['nose'].copy()
        if f == max(LEAP9, 0) or 'nose9' not in CP: pass
        kh = k.head.matrix_world @ V(.35, 0, 0)
        # ============================== small things
        bz = tk(f, (b6 - 20, 0), (EB, 1.0, 'l')); bp = BUG + V(.9 * bz - .5, .25 * math.sin(bz * 5), 0); hb(b6 - 30 < f < EB); bug(f, G_(bp.x, bp.y), 10 + 30 * math.cos(bz * 5), 1.7, .06 * abs(math.sin(f * .5)))
        dd[0](f, tuple(G_(1.5, 0))); dd[1](f, tuple(G_(3.0, -.3))); dd[2](f, tuple(G_(5.2, -.2))); dd[3](f, tuple(G_(Q0.x, Q0.y))); dd[4](f, tuple(O + V(1.0, -.4, ZB))); hit_(f, tuple(O + V(1.05, -.75, ZB + .1))); chin(f, tuple(kh + V(-.2, -.4, .2))); wood_(f, tuple(O + V(.75, -.45, ZB))); bark_(f, tuple(O + V(.72, -.2, 1.1))); lv(f, tuple(O + BR.c(4.4, 0) + V(0, -.2, .1))); hair(f, tuple(hw + V(0, -.12, -.10))); dizzy(f, tuple(hw + V(0, -.2, .1)))
        bark = .95 + .075 * max(-7, min(16, EB - f))
        tp = d.tail[-1][0].matrix_world.translation; [q(f, tuple(tp + V(0, 0, .1))) for q in tuft]
        for q in pops: q(f, tuple(fp + V(0, -.35, .16 * s)))
        # ============================== the camera
        X = lambda x, y, z: O + V(x, y, z); run_p, run_t = ROUTE(D0 + tk(f, (0, 0), (HIT1 - 8, ROUTE.L - D0, 'l'))) if f < NF / 2 else OUT((f - LAND9) * SP); gz_ = V(run_p.x, run_p.y, 0); front = (gz_ + V(.30, -1.90, .62), gz_ + V(.14, .3, .93)); bz_ = O + BR.c(XB(f), bd); hh = hw; bzs = O + BR.c(XB(small), BEND(small - 2)); wh = lambda q, l: ((T_ @ M).translation + V(*q), (T_ @ M).translation + V(*l))
        if f < EB:
            pawp = O + TS(-14, z1 + .20)[0]; climbz = max(.4, min(3.3, fp.z))
            c = trip(f, (0, 0, *front, 27, 0), (SNAP + 1, SNAP + 13, gz_ + V(.72, -1.64, .36), gz_ + V(.06, .10, .80), 24.5, .04), (SNAP2 - 1, SNAP2 + 8, gz_ + V(.36, -1.62, .78), gz_ + V(-.02, .1, .88), 29, .2), (b2 + 2, HIT1 - 2, X(1.75, -4.5, 1.05), X(1.45, 0, 1.0), 30, .5), (climb + 2, so2 + 5, pawp + V(.70, -1.72, .18), pawp + V(.42, 0, .14), 31, .35), (now2 - 1, now2 + 9, V(O.x + 1.35, -4.1, climbz + .35), V(O.x + 1.05, 0, climbz + .15), 30, .4), (tree2 + 2, croc2 + 4, X(1.80, -4.7, 2.25), X(1.70, 0, 2.42), 30, .8),
                     (only - 2, look2_ + 4, *wh((.62, -1.62, .42), (.40, 0, .30)), 30, .4), (heavy - 8, heavy + 1, *wh((.60, -1.18, .56), (.42, 0, .50)), 31, .3), (bends - 6, teeth - 2, bz_ + V(.72, -3.1, .05), bz_ + V(.72, 0, -.03), 30, .7), (small - 16, small - 7, bzs + V(.52, -2.35, .16), bzs + V(.52, 0, .16), 30, 0), (now3 - 2, tiny + 2, bz_ + V(.52, -2.35, .14), bz_ + V(.50, 0, .06), 31, .6), (jumps, jumps + 7, bz_ + V(.65, -3.9, .05), bz_ + V(.62, 0, .05), 31, .3), (jumps + 17, jumps + 27, bz_ + V(.20, -2.2, .25), bz_ + V(.10, 0, .20), 31, .5), (b4 - 4, shake + 2, bz_ + V(.42, -1.55, .30), bz_ + V(.04, 0, .20), 31, 1.4), (now4 + 2, hug + 4, bz_ + V(.62, -1.22, .22), bz_ + V(.06, 0, .10), 32, 1.2),
                     (b5 - 4, runs5 + 4, bz_ + V(-.20, -2.05, .18), bz_ + V(-.05, 0, .02), 31, .6), (over5 - 1, over5 + 6, bz_ + V(-.55, -1.12, -.44), bz_ + V(-.40, 0, -.34), 31, .3), (so5 + 2, so5 + 11, bz_ + V(-.20, -1.95, .20), bz_ + V(-.05, 0, .10), 31, .4), (extra5 - 6, extra5 + 5, bz_ + V(.30, -2.15, .30), bz_ + V(.17, 0, .22), 30, .8), (now5, now5 + 12, bz_ + V(-.34, -1.95, .22), bz_ + V(.14, 0, .18), 31, .4),
                     (road - 24, road - 10, bz_ + V(-.10, -1.25, .34), bz_ + V(-.22, 0, .27), 31, .2), (lunch + 1, ground + 1, X(1.62, -2.35, .22), X(1.05, -.55, 1.18), 22, .3), (only6 - 6, way6, fp + V(.52, -1.38, .42), fp + V(.07, 0, .05), 31, .7), (so6 - 2, back6 + 5, fp + V(.50, -1.16, -.10), fp + V(.08, 0, .06), 32, .9), (now6 - 3, now6 + 8, fp + V(.72, -1.95, .10), fp + V(.12, 0, -.12), 31, .4), (squir + 3, EB + 1, O + V(math.cos(R(-78)), math.sin(R(-78)), 0) * 1.02 + V(0, 0, bark), O + V(0, 0, bark), 30, 0))
        else:
            sit = b8 - 9; fr2 = front; 
            c = trip(f, (0, 0, O + V(math.cos(R(-78)), math.sin(R(-78)), 0) * 1.02 + V(0, 0, bark), O + V(0, 0, bark), 30, 0), (EB - 2, croc7 + 1, X(1.12, -2.35, .48), X(1.14, 0, .98), 30, .25), (mouth, open7 + 6, X(1.12, -2.45, .46), X(1.34, 0, 1.0), 27, .2), (little - 3, BITE - 6, X(1.25, -2.6, .50), X(1.52, .3, 1.12), 26, .25), (BITE - 6, BITE + 5, X(1.45, -3.2, 1.30), X(1.38, 0, 1.42), 30, .6), (b8 - 7, b8 + 5, fp + V(.16, -1.32, .30), fp + V(.08, 0, .22), 31, .6), (so8 - 2, g1 + 2, fp + V(.06, -1.08, .28), fp + V(.03, 0, .24), 31, .6), (gpae + 4, b9 + 6, fp + V(.10, -2.2, .34), fp + V(.06, 0, .18), 30, .4), (LEAP9 - 2, LAND9 + 6, gz_ + V(.30, -1.50, .46), gz_ + V(.14, .3, .42), 26, 0), (foxes - 7, foxes + 5, *fr2, 27, 0))
        v(f, *c, shake=.012 * (f < HIT1) * (1 + math.sin(lf * 1.1)) * i_ + .04 * hit(f, HIT1, 1, 8) + .05 * hit(f, jumps + 2, 1, 9) + .07 * hit(f, BITE, 1, 10) + .045 * hit(f, SNAP, 1, 7) + .085 * hit(f, SNAP2, 1, 8) + .07 * hit(f, SNM, 1, 8) + .02 * hit(f, now2 + 3, 1, 6) + .03 * sum(hit(f, t, 1, 6) for t in (small, short, long5, bendy, foxes)), hand=.8 * i_)
    return st
