"""Version 2 of the hamster Short (simple production system): one valley, one hero, one hunter, one baby as ruler. Two takes, one hidden link (leaves).
Every picture hangs on the spoken words (F). The camera is a list of places; it travels from one to the next (trip)."""
import film
from film import *
from film2 import Back, K_, HAT, HT, baby_on_head
A0 = V(math.cos(R(HEAD0)), math.sin(R(HEAD0)), 0); N0 = V(A0.y, -A0.x, 0)          # his forward, his right side (towards the lens)
UP = V(0, 0, 1)
GS = 1.9                                                                             # size of the grown giant
P_ = lambda s, w, k=0, end=False: F(s, w, k, end)
def trip(f, *K):
    """K = (start, end, pos, look, lens): each place takes over smoothly between start and end."""
    free = lambda o: 0.0 if o in (26.5, 78) else 1.0                                 # the loop picture and the leaf link stay exact; every other camera floats
    p, l, n, w = Vector(K[0][2]), Vector(K[0][3]), K[0][4], free(K[0][4])
    for a, b, q, m, o in K[1:]:
        q = Vector(q).lerp(Vector(m), free(o) * min(.16, .0026 * max(0, f - a)))     # creeps closer
        u = tk(f, (a, 0), (b, 1)); p, l, n, w = p.lerp(Vector(q), u), l.lerp(Vector(m), u), n + (o - n) * u, w + (free(o) - w) * u
    h = f / 56 % 2; a = R(13.0 * w * math.asin(.985 * math.sin(math.pi * (h - .5))) / 1.4); d = p - l; p = l + V(d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z)      # slow walk around him, there and back
    p.z = max(min(p.z, .35), p.z + .060 * w * d.length * math.sin(math.pi * f / 56))                      # and up / down in between: an oval, so the camera never stands still at the turning point
    return p, l, n
EA = P_('h3_legs', 'high', 0, True) + 2
FC = NF - 1
Y0 = 13.0
STOP = P_('h1_drop', 'candy', 0, True) + 2
def swell(f, base, *P, ov=.28):
    """Growth in jumps (timing measured on the reference): 3 frames down, 4 frames up past the new size, back in about 8, then still. P = (frame, new value)."""
    v = last = base
    for a, b in P:
        u = f - a; d = b - last; last = b
        if -4 < u < 0: v -= d * .16 * math.sin(math.pi * (u + 4) / 4)
        elif 0 <= u < 4: v += d * (1 + ov) * math.sin(math.pi / 2 * u / 4)
        elif u >= 4: v += d * (1 + ov * math.exp(-(u - 4) / 3.2))
    return v
def leap(f, *T):
    """0 .. 1 .. 0 for the jump itself: he makes himself tall and thin and lifts off; a little below 0 = he ducks first and gives in when he lands."""
    o = 0.0
    for a in T:
        u = f - a
        if -5 < u < 0: o -= .38 * math.sin(math.pi * (u + 5) / 5)
        elif 0 <= u < 4: o += math.sin(math.pi / 2 * u / 4)
        elif 4 <= u < 24: o += math.exp(-(u - 4) / 3.0) * math.cos((u - 4) * .42)
    return o
def ballpath(f):
    """The ball rolls down the lane to the spot where he grows."""
    y = tk(f, (0, Y0), (STOP, G.y, 'l')); return V(w2.lane(y) if y > .4 else G.x, y, 0), Y0 - y
def opencam(c, f=0): return c + V(-.10, -1.42, .66), c + V(.02, .20, .585), 26.5

def tA():
    H, balls = w2.valley('noon'); d = hamster.Hamster(); bl = hamster.Ball(); al = allo.Allo(); v = View(30, 5.0); rock = stone('mv_rock', .17); [w2.grass(H, (w2.lane(y), y), 700, .9, 0, 40 + int(y)) for y in (3, 5, 7, 9, 11, 13)]
    S1, S2 = 'h1_drop', 'h2_grow'; back, hun, wan, eat = P_(S1, 'back'), P_(S1, 'hungry'), P_(S1, 'looks'), P_(S1, 'candy'); but, small, fig, whole, big = S0[S2], P_(S2, 'small'), P_(S2, 'fight'), P_(S2, 'whole'), P_(S2, 'big'); too, big2, pop = P_(S2, 'too', 1), P_(S2, 'big', 1), P_(S2, 'ball'); hu, mou, ful, pla, ple = P_(S2, 'hunter'), P_(S2, 'mouth'), P_(S2, 'full'), P_(S2, 'plastic'), P_(S2, 'plastic', 0, True)
    b3, needs, lun, good, lv, high = S0['h3_legs'], P_('h3_legs', 'needs'), P_('h3_legs', 'lunches'), P_('h3_legs', 'good'), P_('h3_legs', 'leaves'), P_('h3_legs', 'high'); fly = pop + 1; land = max(pop + 15, mou - 1); g2 = pop + 12
    pf = dust('bp', 14, (G.x + .1, G.y - .2, .05), STOP - 1, .10, .5); st_ = Stars('pops', 9, pop, .12, .9, 10); gp = [dust('g1', 14, (G.x, G.y, .1), pop, .18, 1.0, seed=3), dust('g2', 22, (G.x, G.y + .1, .05), g2, .15, 1.7, seed=4)]; rr = V(0, 0, BR); SA = lambda f: swell(f, 1.0, (whole, 1.22), (big - 2, 1.46), (big2, 1.62), (pop, 2.7), (g2, 4.4)); JA = lambda f: leap(f, pop) + .60 * leap(f, g2) + .30 * leap(f, whole, big - 2, big2)
    def st(f):
        c, dist = ballpath(f); c.z = H(c.x, c.y); vx = V(w2.lane(c.y - .3) - w2.lane(c.y + .3), -.6, 0).normalized() if c.y > .6 else V(.3, -1, 0).normalized(); hd = math.degrees(math.atan2(vx.y, vx.x)); run_ = f < STOP; u_ = tk(f, (STOP, 0), (STOP + 8, 1))
        in_ = max(0, min(1.1, (SA(f) - 1) / .62)) if f < pop else 1.0; r = BR * (1 + .34 * in_ + .012 * in_ * math.sin(f * 2.4)); hop = .10 * abs(math.sin(dist * 1.3)) * run_ * tk(f, (STOP - 12, 1), (STOP, 0)); bz = c + V(0, 0, hop)
        nib = tk(f, (small - 4, 0), (small + 4, 1), (whole - 3, 1), (whole, 0)); box_ = tk(f, (but + 2, 0), (but + 8, 1), (whole - 2, 1), (whole + 2, 0)); fear = tk(f, (0, .7), (hun, 1), (but, .8), (small, .3)); jo = tk(f, (pop, 0), (pop + 5, 1), (b3, .5), (b3 + 5, 0)); rum = tk(f, (b3 + 2, 0), (b3 + 7, 1), (lun + 6, 1), (lun + 11, 0)); up_ = tk(f, (good - 6, 0), (lv + 2, 1))
        # the ball
        if f < pop: bl(bz, r, dist / BR * 57.3 + 9 * hit(f, STOP, 1, 14, .9), hd, sq=.10 * hit(f, STOP, 1, 12) + .05 * nib * math.sin(f * .8) - .02 * in_)
        # the hamster
        s = SA(f); vel = (s - SA(f - 2)) / s; stag = tk(f, (g2 - 2, 0), (g2 + 3, 1), (g2 + 14, 1), (g2 + 30, 0)); lag = lambda n: max(.88, min(1.12, SA(f - n) / s)); ub = u_
        if run_: Hm(d, f, bz.x, bz.y, bz.z + .028, hd=hd + 0, p=32, cp=6, hp=-34 + 4 * math.sin(f * .5), hy=26 * tk(f, (hun - 6, 0), (hun, 1), (wan + 6, 1), (eat, 0)), run=dist * 2.35, jaw=tk(f, (0, 42), (hun, 30), (eat, 46)) + 5 * math.sin(f * .9), lid=-.5, ew=1.16, ba=-26, brow=1.3, cr=0, gy=30 * tk(f, (hun - 6, 0), (hun, 1), (wan + 6, 1), (eat, 0)), ck=1, hr=6 * math.sin(f * .35), s=1.0)
        else:
            q = f * .85; arms = ((62 + 46 * math.sin(q) * box_, 6), (62 - 46 * math.sin(q) * box_, 6)) if box_ > .05 else (tk(f, (whole, 40), (big, 80), (pop, 118), (g2 + 8, 40), (b3 + 4, 58), (good, 40), (high, 118)), tk(f, (whole, 25), (pop, 55), (g2 + 8, 14), (b3 + 4, 4), (high, 14)))
            Hm(d, f, c.x, c.y, c.z + (.028 if f < pop else 0) + .10 * s * abs(hit(f, high - 6, 1, 14, .5)) * (f > high - 6) + .13 * s * max(0, JA(f)) * (f >= pop), hd=tk(f, (STOP, hd), (STOP + 8, -84), (good, -84), (high, -52)), p=(1 - ub) * 32, s=s, puff=1 + .10 * in_ * (f < pop + 3) + .05 * rum * math.sin(f * 1.3), sq=-.36 * JA(f) + .12 * in_ * (f < pop) + .16 * hit(f, STOP, 1, 10) + .05 * rum * math.sin(f * 1.3 + 1), hp=-34 * (1 - ub) + tk(f, (STOP + 8, 0), (but, -14), (small, -16), (whole, 0)) + 28 * rum - 36 * up_ - 5 * jo, hy=tk(f, (STOP + 4, 0), (but, 26), (small, 18), (whole, 0)) + 30 * up_ + 26 * tk(f, (hu, 0), (mou, 1), (ple, 1), (ple + 6, 0)), hr=5 * box_ * math.sin(q * .5) + 5 * jo * math.sin(f * .3), arms=arms, ck=1 + .60 * in_ * (f < pop + 4) + .10 * jo, jaw=9 * stag + tk(f, (STOP, 26), (but, 8), (whole, 4), (pop, 18), (g2 + 8, 14), (ple, 8), (b3 + 6, 3), (high, 14)), lid=tk(f, (STOP, -.5), (but, .14), (whole, (.10)), (big, .30), (pop, .0), (b3, .06), (b3 + 6, .28), (good, .05)), ew=1 + .10 * fear * (f < whole) + .10 * jo + .10 * stag, ba=tk(f, (STOP, -15), (but + 6, 15), (whole, 6), (big, -10), (pop, 0), (b3, 0), (b3 + 8, -10)), brow=.3 + .6 * jo + .4 * up_ + .5 * fear * (f < but), smile=.55 * jo, gp=18 * rum - 16 * up_ - 10 * nib, gy=14 * nib, cr=0)
        k3 = 1.0 if run_ else lag(1); d.head.scale = (k3,) * 3; k5 = 1.0 if run_ else lag(2)                       # head and arms catch up a little later than the body
        for sd in (1, -1): d.arm[sd][0].scale = (k5,) * 3
        # the hunter: jaws right behind him from the first frame on
        lunge = tk(f, (hun - 9, 0), (hun - 1, 1), (hun + 4, .9), (hun + 14, 0)) + .8 * tk(f, (eat - 7, 0), (eat, 1), (eat + 4, .8), (STOP + 4, 0)); snap = max(max(0, 1 - abs(f - hun - 1) / 3.0), max(0, 1 - abs(f - eat - 2) / 3.0)); gone = tk(f, (ple + 6, 0), (lun + 6, 1, 'in')); stuck = f >= land; ar = tk(f, (STOP - 2, 0), (STOP + 12, 1)); look_ = tk(f, (STOP + 10, 0), (but + 6, 1), (big, 1), (pop, 0)); awe = tk(f, (whole + 2, 0), (big + 4, 1)); hop2 = .35 * math.sin(math.pi * tk(f, (g2, 0), (g2 + 9, 1, 'l'))); shake_ = tk(f, (land + 5, 0), (land + 9, 1), (ple + 4, 1), (ple + 10, 0)); go_ = V(-.70, 1.30, 0)
        if run_ or ar < 1: jm = c - vx * (.62 - .24 * lunge + .03 * math.sin(f * .7)); jm.z = 0
        gz = V(G.x - 1.95, G.y + 1.55, 0); hd2 = -36.0
        jawv = tk(f, (0, 40), (hun - 8, 34), (hun - 2, 46)) if f < hun - 2 else tk(f, (hun - 2, 46), (hun + 1, 5), (hun + 6, 8), (eat - 5, 44), (eat - 1, 44), (eat + 2, 4), (but, 6), (small, 10), (big + 4, 24), (pop, 34), (land - 4, 46), (land, 38))
        fcA = dict(tongue=.5 * tk(f, (but, 0), (but + 6, 1), (whole, 1), (whole + 4, 0)), lid=tk(f, (0, .12), (STOP, .15), (whole, .2), (big, 0)), ba=tk(f, (0, 12), (STOP, 6), (whole, 4), (big + 2, -14)), brow=.3 + .6 * awe, ew=1 + .14 * awe, cr=20 * tk(f, (land, 0), (land + 3, 1), (ple + 6, .8)), gp=8 * (1 - awe))
        ps1 = dict(crouch=.42, p=18, np_=26 + 10 * lunge, hp=-20 + 4 * lunge, hr=0, hy=0); ps2 = dict(crouch=.50 * (1 - awe), p=20 - 20 * awe, np_=30 - 34 * awe, hp=-14 + 24 * awe, hr=8 * look_ * math.sin(f * .22), hy=0); mixd = {k: ps1[k] * (1 - ar) + ps2[k] * ar for k in ps1}
        mixd['hr'] += 26 * shake_ * math.sin(f * 1.05); mixd['hy'] += 16 * shake_ * math.sin(f * .9 + 1); wk = dist / .95 if f < STOP + 8 else (12 * gone if 0 < gone < 1 else None)
        A(al, f, 0, 0, hop2, hd=(hd * (1 - ar) + hd2 * ar) + 190 * tk(f, (ple + 2, 0), (ple + 12, 1)), s=1.5, walk=wk, amp=30, jaw=jawv, wag=14 + 14 * look_, wsp=.95, arms=(16, 14 + 20 * hop2), **mixd, **fcA)
        q2 = gz + V(-4.6, 1.6, 0) * gone + go_ * .25 * tk(f, (g2, 0), (g2 + 9, 1)); al.root.location = q2; 
        if f < pop:
            tgt = V(G.x - .42, G.y + .34, 0) - V(.55, -.45, 0) * awe; tgt = Vector(jm).lerp(tgt, ar) if ar < 1 else tgt; bk = tk(f, (big, 0), (pop, 1)); moveto(al, al.head, (.62, 0, -.03), tgt, xy=True); al.root.location = al.root.location.lerp(q2, bk); al.root.location.z = hop2
        upd()
        # pop: the ball jumps off him and into the open mouth
        if f >= pop:
            m = al.head.matrix_world @ Vector((.47, 0, -.165)); w = tk(f, (pop, 0), (land, 1, 'l')); p = (c + V(0, 0, .45)).lerp(m, w) + UP * 1.35 * math.sin(math.pi * w); e_ = tk(f, (pop, r), (land, .33)); bl.root.location = p if not stuck else m; bl.root.scale = (e_,) * 3; bl.spin.rotation_euler = (f * .5 * (not stuck), f * .7 * (not stuck), 0)
            if stuck: bl.root.scale = (e_ * (1 + .10 * hit(f, land, 1, 10)),) * 3
        pf(f); st_(f, (G.x, G.y - .4, .75)); [g(f) for g in gp]; k_ = tk(f, (pop, 0), (pop + 16, 1, 'out')); rock.location = (G.x + .52 + 1.6 * k_, G.y - .12, .05); rock.rotation_euler = (0, 3 * k_, 0)
        # camera
        o = opencam(c); gq = V(G.x, G.y, 0); L1 = trip(f, (0, 0, *o), (STOP - 8, STOP + 14, gq + V(.22, -1.95, .70), gq + V(-.13, 0, .62), 31), (whole - 6, whole + 10, gq + V(.12, -2.85, .42), gq + V(-.24, 0, 1.13), 29), (pop - 5, pop + 5, gq + V(-.05, -4.6, 1.35), gq + V(-.42, 0, 1.36), 30), (land - 6, land + 8, gq + V(-.10, -4.5, 1.45), gq + V(-.46, 0, 1.40), 30), (b3 - 2, b3 + 12, gq + V(.10, -3.9, 1.30), gq + V(0, 0, 1.08), 31), (good + 6, EA - 3, *upcam(f, EA)))
        v(f, *L1, shake=.014 * run_ * (1 + math.sin(f * 1.1)) + .05 * hit(f, STOP, 1, 8) + .05 * hit(f, pop, 1, 7) + .05 * hit(f, g2, 1, 8), hand=.8)
    return st

def tB():
    H, balls = w2.valley('noon'); d = hamster.Brachio(); back = Back(d); al = allo.Allo(); bl = hamster.Ball(); v = View(30, 5.0); b1 = w2.Baby('ba', '#46b6e6'); trunk = bpy.data.objects['con_eat']; htr = hid(trunk); hal = hid(al.root); hb1 = hid(b1.root); hbl = hid(bl.root); th = w2.tooth('mv_tooth', .26); hth = hid(th); hbal = [hid(e) for e, c, r in balls]
    q = lambda s, *w: [P_(s, x) if isinstance(x, str) else P_(s, *x) for x in w]
    so, legs, grw, lon, bk, sl = q('h3_legs', 'so', 'legs', 'grow', 'longer', ('back', 0), 'slide'); b4, still, away, nk, l1, l2, l3, eats, tre, tal, hou = [S0['h4_neck']] + q('h4_neck', 'still', 'away', 'neck', ('longer', 0), ('longer', 1), ('longer', 2), 'eats', 'trees', 'tall', 'houses'); houe = P_('h4_neck', 'houses', 0, True)
    b5, lng, hold, big, chu, hea, so5, sma, sto, che, swa, lea, who = [S0['h5_head']] + q('h5_head', 'long', 'hold', 'big', 'chubby', ('head', 0), 'so', 'small', 'stops', 'chewing', 'swallows', 'leaves', 'whole'); whoe = P_('h5_head', 'whole', 0, True); t5 = P_('h5_head', 'tummy') + 4; boom = P_('h6_belly', 'boom'); step6 = P_('h6_belly', 'step') + 2; lit6 = P_('h6_belly', 'little')
    b6, lv6, hug, be0, so6, be1, gr0, rst, him, gr1, wei, five, ele = [S0['h6_belly']] + q('h6_belly', 'big', 'little', ('tummy', 0), 'so', ('tummy', 1), ('grows', 0), 'rest', 'him', ('grows', 1), 'weighs', 'five', 'elephants'); elee = P_('h6_belly', 'elephants', 0, True)
    b7, com, bck, mor, bit, all_, get, brk, too = [S0['h7_back']] + q('h7_back', 'comes', 'back', 'more', 'bite', 'all', 'gets', 'broken', 'tooth'); bite = P_('h7_back', 'bite', 0, True) + 1; tooe = P_('h7_back', 'tooth', 0, True)
    b8, ham, now8, bra = [S0['h8_name']] + q('h8_name', 'hamster', 'now', 'brachiosaurus'); brae = P_('h8_name', 'brachiosaurus', 0, True); b9, tra, all9, lit, bal = [S0['h9_ball']] + q('h9_ball', 'trade', 'all', 'little', 'ball'); bale = P_('h9_ball', 'ball', 0, True)
    ft = [dust(f'fd{i}', 10, tuple(G + A0 * .72 + N0 * .55 * sd + V(0, 0, .1)), t, .17, .6, seed=9 + i) for i, (t, sd) in enumerate(((legs + 8, 1), (legs + 19, -1), (legs + 30, 1), (legs + 30, -1)))]; s0_, s1_ = sl - 2, sl + 16; land_ = s1_ + 20; bites = [eats, eats + 8, tre + 1, tal + 1]; crumbs = [Splash(f'cr{i}', 8, pbr('leafbit', '#7cc04a', rough=.6), (0, 0, 0), t, .07, .06, .032, .006, 0, 20 + i, 26) for i, t in enumerate(bites)]
    n4 = len(balls) // 2; gd = [dust(f'gd{i}', 12, tuple(G + (A0 * .72 + N0 * .55 * sd) * k + V(0, 0, .1)), t, .16 * k, 1.1 * k, seed=31 + i) for i, (t, sd, k) in enumerate(((rst + 8, 1, 1.4), (rst + 20, -1, 1.75), (rst + 32, 1, GS)))]; stomp = boom; LEG = G + (A0 * .72 + N0 * .55) * GS; LEG2 = G + (A0 * .72 - N0 * .55) * GS; sd_ = dust('sd', 18, tuple(G + (A0 * .9 + N0 * .55) * GS + V(0, 0, .1)), stomp, .4, 2.8, seed=41)
    ahd = -8.0; ad = V(math.cos(R(ahd)), math.sin(R(ahd)), 0); JT = LEG + V(-.62, -.06, .95); st_ = Stars('hit', 9, bite, .13, .9, 11); st2 = Stars('t', 5, too, .06, .35, 8); TP = JT + V(-.75, -1.15, 0); TP.z = H(TP.x, TP.y) + .12
    BP = G + A0 * 10.2 + N0 * .10; BP.z = H(BP.x, BP.y); ED = A0; push = bale + 3
    T3 = (legs, legs + 11, legs + 22); TB = (be1, be1 + 13); TG = (rst, rst + 12, rst + 24); SG = lambda f: swell(f, 1.0, (TG[0], 1.26), (TG[1], 1.56), (TG[2], GS))      # like the reference: several jumps in a row, feet stay on their place, a small one stands beside him as ruler
    def st(f):
        fl = swell(f, 0.0, (T3[0], .34), (T3[1], .66), (T3[2], 1.0)); NL = lambda f: swell(f, .10, (l1, .38), (l2, .68), (l3, 1.0), ov=.20); nl = NL(f); JB = .55 * leap(f, *T3) + .14 * leap(f, l1, l2, l3) + .45 * leap(f, *TB) + leap(f, *TG[:2]) + .68 * leap(f, TG[2]) + .42 * leap(f, bra); nv = NL(f) - NL(f - 2); gw = tk(f, (rst - 6, 0), (rst, 1), (gr1 + 10, 1), (gr1 + 26, 0)); lw = tk(f, (legs - 3, 0), (legs + 1, 1), (lon + 8, 1), (lon + 18, 0)); br = sum(max(0, 1 - abs(f - t - 4) / 4.5) for t in bites); cy = max(0, math.sin(f * .75)) * tk(f, (eats + 8, 0), (eats + 14, 1), (houe, 1), (lng, 0))
        fat = sum(.14 * tk(f, (t + 5, 0), (t + 10, 1, 'b')) for t in bites); shr = tk(f, (sma, 0), (sma + 7, 1, 'b')); ck = (1 + fat) * (1 - shr) + .96 * shr; hs = pumps(1 + 0 * f, 1, ) if False else (1.0 + .34 * fat / .56 + .04 * hit(f, hea, 1, 10)) * (1 - shr) + .66 * shr
        s = tk(f, (0, .92), (legs, .92), (lon + 9, 1.0)); s = s * SG(f); belly = swell(f, 1.0, (TB[0], 1.50), (TB[1], 2.05), ov=.45); belly += (1.28 - belly) * tk(f, (TG[0], 0), (TG[2] + 6, 1)); gro = tk(f, (t5 + 4, 0), (t5 + 8, 1), (be1 - 4, 1), (be1, 0)); belly += gro * (.10 + .30 * abs(math.sin(f * .33)))
        strain = tk(f, (still - 6, 0), (still, 1), (l1 - 3, 1), (l1 + 2, 0)); ld = tk(f, (lng, 0), (hold, .25), (chu, .72, 'in'), (hea + 4, 1, 'e'), (sma + 12, 1), (sma + 30, 0, 'b')); eat = tk(f, (eats - 8, 0), (eats, 1), (houe, 1), (lng, .2), (lng + 6, 0)); gul = tk(f, (swa - 5, 0), (swa + 2, 1), (whoe, 1), (whoe + 6, 0)); suck = tk(f, (swa, 0), (lea, .55), (who, 1)); smug = tk(f, (sma + 8, 0), (sto, 1), (swa - 4, 1), (swa, 0)); awe = tk(f, (b6, 0), (hug, 1), (so6, 1), (be1, 0)); joy = tk(f, (gr1, 0), (gr1 + 8, 1), (b7, 1), (b7 + 8, .3), (bite, .3), (bite + 6, 0), (b8 - 2, 0), (now8, 1), (brae + 4, 1), (b9 + 4, 0)); no = tk(f, (sto - 2, 0), (sto + 2, 1), (che + 8, 1), (che + 12, 0)); ldn = tk(f, (bite + 8, 0), (too, 1), (b8, 1), (now8, 0)); sad = tk(f, (b9 - 2, 0), (all9, 1)); low = tk(f, (b9 - 6, 0), (lit + 2, 1)); boop = tk(f, (bal, 0), (push, 1, 'b'), (push + 10, .5))
        lum = tk(f, (who + 2, 1.05), (t5 + 4, -.15, 'l')); lump = (lum, .85 * tk(f, (who, 0), (who + 3, 1), (t5, 1), (t5 + 5, 0))) if who <= f < t5 + 6 else next(((-.1 + 1.25 * (f - a + 2) / 15, .30 * math.sin(math.pi * (f - a + 2) / 15)) for a in (l3, l2, l1) if a - 2 <= f < a + 12), None); step_ = tk(f, (ele - 4, 0), (ele + 6, 1), (step6 - 3, 1), (step6, 0, 'in')); stp2 = tk(f, (step6 + 2, 0), (step6 + 8, 1), (stomp - 3, 1), (stomp, 0, 'in')); jolt = hit(f, stomp, 1, 12) + .6 * hit(f, step6, 1, 9)
        np_ = tk(f, (0, 0), (still - 6, 0), (still, 20), (l1, 4), (l3 + 8, -12), (eats - 8, -8), (eats, 32), (houe, 36), (lng + 4, 0), (who + 6, -4), (t5 + 4, 58), (so6, 64), (be1 + 4, 56), (rst, 0), (gr1, -14), (b8, -10)) + 7 * br * eat + 104 * ld + 38 * gul + 30 * ldn + (140 + 4 * boop) * low; nc = 42 * ld + 20 * low + 14 * ldn + 34 * tk(f, (t5 - 4, 0), (t5 + 6, 1), (be1 + 4, 1), (rst, 0)); hy = tk(f, (so, 0), (lon, -24), (still, -30), (l1, -46), (eats - 8, -46), (eats, 0), (houe, 0), (lng, -40), (chu, -24), (hea + 4, 46), (sma + 13, 46), (sma + 28, -56), (swa - 4, -40), (swa, 0), (whoe, 0), (t5 + 6, -34), (be1, -40), (rst, -40), (gr1 + 8, -50), (bite, -50), (too, -20), (b8, -20), (now8, -50), (b9, -46), (lit, 0)); hp = tk(f, (so, -18), (lon, 0), (still, -10), (l1, 0), (l3 + 4, 14), (eats - 8, 4), (eats, 12), (houe, 8), (lng, 0), (b9, 4)) + 30 * tk(f, (t5 - 4, 0), (t5 + 6, 1), (be1 + 4, 1), (rst, 0)) + 16 * ldn + 8 * low - 6 * boop + 4 * joy
        hop3 = tk(f, (b4 + 2, 0), (b4 + 8, 1), (l1 - 8, 1), (l1 - 2, 0)) * abs(math.sin(f * .23)); B(d, f, G.x, G.y, .55 * hop3 + .30 * s * max(0, JB), hd=HEAD0, fl=fl, nl=nl, s=s, np_=np_, nc=nc, ny=6 * eat * (1 - low) + 19 * ld * math.sin(f * .21) + 9 * joy * math.sin(f * .17), sq=-.34 * JB - .10 * hop3 + .05 * hit(f, lon, 1, 12) - .04 * strain + .06 * hit(f, be1, 1, 10) + .05 * jolt, belly=belly, lump=lump, hs=hs * max(.90, min(1.1, SG(f - 1) / SG(f))), ck=ck + .10 * cy * eat, hp=hp + 45 * nv + 14 * JB, hy=hy + 15 * no * math.sin(f * .75), hr=10 * ld * math.sin(f * .3) + 5 * smug + 6 * sad + 4 * joy * math.sin(f * .2), tail=6 * math.sin(f * .1) * (f > s1_), tz=-24 * tk(f, (s1_ - 6, 0), (s1_, 1), (s1_ + 10, 0)), lift=(.75 * step_ + .22 * gro * max(0, math.sin(f * .33)), .22 * gro * max(0, -math.sin(f * .33)) + .85 * stp2, 0, 0), jaw=tk(f, (so, 4), (lon, 16), (bk, 6), (still - 2, 4), (still, 22), (l1, 12), (l3, 26), (eats - 8, 8), (eats, 2), (houe, 4), (chu, 14), (hea + 4, 20), (sma, 18), (sma + 9, 5), (swa - 4, 3), (swa + 2, 32), (who, 34), (whoe, 2), (b6 + 6, 4), (hug, 13), (be1, 15), (rst, 6), (gr1, 20), (b7, 8), (bite, 6), (now8, 16), (brae + 3, 9), (b9 + 2, 3)) + 22 * br * eat + 13 * cy, tongue=.35 * strain + .3 * ld, lid=np.clip(.12 + .18 * smug + .30 * sad + .14 * ld - .10 * awe, 0, .6), ew=1 + .10 * awe + .14 * gw + .08 * lw + .10 * hit(f, l3, 1, 20) + .07 * joy, cr=8 * awe, gp=14 * strain * -1 + 20 * awe + 16 * ldn + 6 * low, gy=tk(f, (bk, 0), (sl, 26), (s1_, 30), (still, 0)), ba=-14 * awe - 12 * gw - 10 * strain - 20 * sad - 12 * ld, brow=.3 + .5 * awe + .5 * sad + .3 * joy, smile=.55 * smug + .65 * joy, ear=8 * joy)
        [g(f) for g in ft + gd]; sd_(f); upd(); mo = d.hc.matrix_world @ (Vector((.135, 0, -.045)) * K_)
        for i, (e, c, r) in enumerate(balls):                                                              # first half: four bites; second half: one long slurp
            t = bites[min(3, i * 4 // max(1, n4))] + (i % 2) * 2 if i < n4 else swa + 2 + int((who - swa - 4) * (i - n4) / max(1, len(balls) - n4 - 1)); u = tk(f, (t, 0), (t + 6, 1, 'in')); e.location = c.lerp(mo, u); e.scale = (max(1e-4, 1 - u) * (1 + .10 * hit(f, t - 6, 1, 6)),) * 3
        tu = tk(f, (lea, 0), (who + 3, 1, 'in')); htr(tu < .999); trunk.location = T0.lerp(V(mo.x, mo.y, mo.z - 4.6 * (1 - tu)), min(1, tu * 1.6)); trunk.scale = (1 - .5 * tu, 1 - .5 * tu, max(.01, 1 - tu))
        for g, t in zip(crumbs, bites): g(f, mo if f >= t else None)
        # the baby: slide, then ruler on his head
        u = tk(f, (s0_, 0), (s1_, 1, 'l')) ** 1.6; p, a = back(u); h = d.hc.matrix_world @ HT; bs = 1.25
        if f < s1_: b1(f, p + UP * .07 * abs(math.sin(f * .45)) * (f < s0_), (0, 0 if f < s0_ else a, HEAD0 + 180), bs, jaw=8 + 26 * (f >= s0_), hp=(-20 - a * .5) * (f >= s0_))
        elif f < s1_ + 26: g = f - s1_; p = back(1)[0] + (-A0 * .16) * min(g, 12) + UP * (.10 * g - .010 * g * g); p.z = max(p.z, 0); b1(f, p, (0, -360 * min(1, g / 12), HEAD0 + 180), bs, jaw=34, lid=0)
        if be0 - 6 <= f < b7 + 10:                                                                        # the small one beside him: does not grow, only stares and jumps
            run = max(0, f - stomp - 4); q = G + A0 * (3.7 + .16 * run) + N0 * (3.4 if f < five else .5); q.z = H(q.x, q.y); hb_ = sum(max(0, math.sin(math.pi * (f - a - 3) / 8)) * (a + 3 <= f <= a + 11) for a in (*TB, *TG, step6, stomp)); big_ = tk(f, (rst, 0), (TG[2] + 6, 1))
            b1(f, q + UP * (.16 * hb_ + .10 * abs(math.sin(f * .7)) * (run > 0)), (0, 0, HEAD0 + (180 if not run else 180 - 180 * min(1, run / 5))), 1.7, jaw=6 + 24 * big_, hp=-14 - 34 * big_, sq=-.15 * hb_)
        hb1(lon - 2 <= f < s1_ + 40 and f < still + 6 or be0 - 6 <= f < b7 + 10)
        # the hunter comes back
        hv = f > b7 - 30; hal(hv); hop = tk(f, (b7 - 6, 0), (bite - 2, 1)); sit = tk(f, (tooe - 2, 0), (b8 + 2, 1)); flee = tk(f, (now8, 0), (brae + 14, 1, 'in')); ow = tk(f, (bite + 5, 0), (bite + 10, 1)); shk = tk(f, (bite, 0), (bite + 2, 1), (bite + 6, 0)); oh = tk(f, (brk, 0), (too, 1), (tooe, .4)); pull = tk(f, (bite + 5, 0), (bite + 10, 1, 'out'))
        if hv:
            A(al, f, 0, 0, .10 * ow * abs(math.sin(f * .6)) * (1 - sit), hd=ahd + 176 * tk(f, (now8, 0), (now8 + 9, 1)), s=1.5, walk=(hop * 7 if 0 < hop < 1 else 9 * flee if 0 < flee < 1 else None), amp=28, crouch=.30 * hop * (1 - pull) + .1, p=14 - 12 * pull, np_=24 - 24 * pull - 24 * sit, hp=tk(f, (b7, -6), (bite, -14), (bite + 8, 6), (too, 26), (tooe, 20), (b8 + 2, -30)), hy=tk(f, (bite + 6, 0), (too, -26), (tooe, -22), (b8 + 2, 6)), hr=7 * shk * math.sin(f * 1.6), jaw=tk(f, (b7, 12), (mor, 20), (bit, 42), (bite - 1, 42), (bite + 1, 14), (bite + 5, 14), (bite + 9, 36), (too, 20), (tooe, 6), (b8 + 3, 26)), cr=tk(f, (bite, 0), (bite + 2, 22), (bite + 12, 12), (too, 20), (tooe, 0)), lid=tk(f, (b7, .22), (bite, .1), (bite + 2, 0)), ew=1 + .16 * tk(f, (bite, 0), (bite + 2, 1), (too, .5), (b8, 1)), ba=tk(f, (b7, 12), (bite, 14), (bite + 3, -16)), brow=.4 + .5 * ow, gp=tk(f, (tooe, 0), (b8 + 2, -20)), wag=tk(f, (b7, 24), (bite, 24), (bite + 2, 0)), arms=(20 * oh, 14))
            t_ = JT - ad * (6.6 * (1 - hop) + 1.15 * pull + 6.0 * flee) + V(0, -.5, 0) * pull; q_ = tk(f, (bite + 6, 1), (bite + 12, 0))
            moveto(al, al.head if f < bite + 6 else al.head, (.42, 0, -.06), t_, xy=True) if f <= bite + 12 else None
            if f <= bite + 12: PL[0] = al.root.location.copy()
            elif PL[0] is None: moveto(al, al.head, (.42, 0, -.06), t_, xy=True)
            else: al.root.location = PL[0] - ad * 6.0 * flee
            al.root.location.z = .10 * ow * abs(math.sin(f * .6)) * (1 - sit)
        upd(); st_(f, tuple(JT + V(-.1, -.55, .1))); t0 = bite + 6; hth(t0 <= f < b9 + 10)
        if f >= t0:
            m0 = TS[0] = TS[0] or (al.head.matrix_world @ Vector((.60, .05, -.06))).copy(); w = tk(f, (t0, 0), (too + 2, 1, 'l')); b_ = abs(hit(f, too + 2, 1, 14, 1.0)); th.location = m0.lerp(TP, w) + UP * (1.0 * math.sin(math.pi * w) + .16 * b_); th.rotation_euler = (R(75 + 25 * b_), R(720 * (1 - w) + 30), R(35 + 200 * (1 - w)))
        st2(f, tuple(TP + V(0, -.05, .1)))
        # his little ball
        rl = tk(f, (push, 0), (FC + 1, 1, 'l')); L_ = 2.6 * rl; bp = BP + ED * L_; bp.z = H(bp.x, bp.y); hbl(f > b8 - 10); bl(bp, BR, 0, -35, sq=.05 * hit(f, push, 1, 8)); bl.spin.rotation_euler = (Matrix.Rotation(R(-35), 3, 'Z') @ Matrix.Rotation(R(L_ / BR * 57.3 * 1.0 + 8 * math.sin(f * .2) * (f < push)), 3, 'Y')).to_euler()
        # camera
        fr_ = G + A0 * .72; hh_ = Vector(d.hc.matrix_world.translation); CH.append((f, tuple(hh_))) if not CH or CH[-1][0] != f else None; hs_ = [c for c in CH if f - 5 <= c[0] <= f]; hh = sum((Vector(c[1]) for c in hs_), V(0, 0, 0)) / len(hs_); hh = hh.lerp(hh_, tk(f, (sma, 0), (sma + 10, 1), (sma + 32, 1), (sma + 46, 0))); bp1 = Vector(b1.root.location) if f < s1_ else back(1)[0]
        r_ = tk(f, (legs, 0), (lon + 6, 1)); neck = d.nk[0].matrix_world.translation; mid = G + A0 * 1.9 + UP * 2.6; lp = neck.lerp(hh, max(0, min(1, lum))) if lum > 0 else (G + A0 * .3 + UP * 1.7); sg = s
        w1, l1_, n1 = trip(f, (0, 0, *upcam(f, EA)), (EA, EA + 14, fr_ + V(1.55, -5.3, .60 + 1.9 * r_), fr_ + V(.95, -.2, .80 + 1.60 * r_), 27), (lon, lon + 14, G + N0 * 6.6 + A0 * 2.6 + UP * 2.6, G + A0 * 1.15 + UP * 2.0, 28), (lon + 18, sl - 3, bp1 + N0 * 3.2 - A0 * .7 + UP * .55, bp1 + UP * .20 - A0 * .1, 30), (s1_ - 5, s1_ + 9, hh + V(.30, -3.3, .05), hh + V(.12, 0, .05), 30), (l1 - 2, l3 + 6, hh + V(-1.7, -4.1, .30), hh + V(.10, 0, -.45), 30), (eats - 8, eats + 4, hh + V(.25, -3.9, .50), hh + V(.40, 0, -.08), 31),
            (lng - 2, hold + 4, hh.lerp(mid, .5) + V(1.6, -9.0, .5), hh.lerp(mid, .5) + V(.1, 0, 0), 30), (so5 - 6, sma + 13, hh + V(.62, -4.1, .10), hh + V(.52, 0, .0), 30), (sma + 3, sma + 30, hh + V(.15, -2.9, .12), hh + V(.05, 0, -.08), 31), (swa - 8, swa, hh + V(.35, -4.0, .55), hh + V(.30, 0, -.25), 30), (who - 1, who + 8, lp + V(.8, -4.2, .3), lp, 31), (t5 - 6, t5 + 5, hh.lerp(mid, .62) + V(1.4, -8.4, .4), hh.lerp(mid, .62) + V(0, 0, .1), 28), (t5 + 4, b6 - 6, hh.lerp(mid, .58) + V(4.4, -6.6, .9), hh.lerp(mid, .58) + V(0, 0, .1), 28), (b6 + 8, lit6 + 4, hh + V(-.35, -3.5, -.25), hh + V(-.12, 0, -.12), 30), (so6, be1 - 1, hh.lerp(mid, .70) + V(.6, -8.2, .2), hh.lerp(mid, .70) + V(0, 0, .1), 28), (gr0 + 9, rst + 3, G + V(6.5, -17.8, 1.5), G + V(2.3, -.8, 6.3), 28), (wei - 4, five + 6, hh + V(-1.1, -6.0, -1.0), hh + V(-.15, 0, -.30), 29), (ele - 2, step6 - 2, G + V(6.0, -9.2, .7), G + V(2.4, -.8, 2.4), 27),
            (b7 - 8, mor, JT + V(-.55, -5.0, .55), JT + V(-.75, 0, .35), 30), (bit - 4, bite + 1, JT + V(-.35, -3.7, .25), JT + V(-.45, 0, .30), 30), (bite + 1, bite + 10, TP + V(.15, -3.9, .75), TP + V(.0, .6, 1.25), 26), (tooe - 1, now8 - 2, G + V(3.4, -13.6, .8), G + V(1.5, -.4, 6.5), 24), (now8 - 4, bra - 2, G + V(10.0, -17.0, 1.4), G + V(2.5, -.8, 7.4), 28), (bra - 4, b9, G + V(-2.0, -20.0, 5.5), G + V(2.1, -.8, 7.3), 28), (b9 - 3, lit + 2, BP + A0 * 3.6 + N0 * 1.6 + UP * .8, BP - A0 * .8 + UP * 1.05, 27), (push - 2, FC - 4, *endcam(bp)))
        dd = (w1 - l1_).length
        v(f, w1, l1_, n1, shake=.03 * hit(f, lon, 1, 8) + .02 * hit(f, l3, 1, 8) + sum(.012 * hit(f, t + 5, 1, 5) for t in bites) + .03 * hit(f, hea + 2, 1, 8) + sum(.0035 * dd * hit(f, t, 1, 8) for t in (rst + 8, rst + 20, rst + 32)) + .010 * dd * hit(f, stomp, 1, 12) + .006 * dd * hit(f, step6, 1, 9) + .06 * hit(f, bite, 1, 9), hand=.6)
    CH.clear(); PL[0] = TS[0] = None; return st
def endcam(c):
    """Same view of the ball as in frame 1, turned to where the ball rolls."""
    a = R(HEAD0 + 90); q = lambda w: V(w.x * math.cos(a) - w.y * math.sin(a), w.x * math.sin(a) + w.y * math.cos(a), w.z); p, l, n = opencam(V(0, 0, 0)); return c + q(p), c + q(l), n
CH, PL, TS = [], [None], [None]
