"""Acting for the hamster (both forms) and the Allosaurus."""
import math
import numpy as np
from mathutils import Vector
from rcore import *
from anim import *
from sculpt import setlid
def hface(q, f, jaw=2, lid=.10, low=None, gy=0, gp=0, cr=0, ew=1.0, brow=0, ba=0, tongue=0, smile=0, ear=0, seed=1):
    q['jaw'].rotation_euler = (0, R(max(0, jaw)), 0); l = lid if isinstance(lid, tuple) else (lid, lid); b_ = brow if isinstance(brow, tuple) else (brow, brow); er = ear if isinstance(ear, tuple) else (ear, ear)
    for i, sd in enumerate((1, -1)):
        e = q['eyes'][i]; setlid(e, l[i], max(low if low is not None else .06, smile * .75), ba * .8); e['gaze'].rotation_euler = (0, R(gp), R(gy - cr * sd)); e['root'].scale = (ew,) * 3; w = q['brows'][i]; w.location.z = .071 + .0085 * b_[i] + .035 * (ew - 1); w.rotation_euler = (R(-ba * sd), 0, 0)
        q['ears'][i].rotation_euler = (R((-24 - er[i]) * sd), R(-6 - er[i] * .3 + 3 * nz(f, .16, seed + i)), R(24 * sd))
    q['tongue'].scale = (1 + tongue, 1, 1)
two = lambda v: v if isinstance(v, tuple) else (v, v)
def Hm(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, bob=0, sq=0, cp=0, cy=0, hy=0, hp=0, hr=0, run=None, arms=(20, 0), legs=None, ck=1.0, s=1.0, puff=1.0, idle=1.0, seed=1, roll3=None, **fc):
    """run = step count of a gallop on four paws. arms = (forward swing, outward) in degrees or two of them. ck cheek size. puff = round body."""
    i = idle; bob += i * .0022 * math.sin(f * .19); hy += i * 2.4 * nz(f, .05, seed); hp += i * 2 * nz(f, .055, seed + 3); hr += i * 2.4 * nz(f, .045, seed + 5); fc['gy'] = fc.get('gy', 0) + i * 3 * nz(f, .07, seed + 8); A = arms if isinstance(arms[0], tuple) else (arms, arms); lg = two(legs if legs is not None else 0)
    if run is not None: a = run * math.pi; bob += .012 * abs(math.sin(a)); p += 3 * math.sin(a * 2); A = ((55 * math.sin(a) - 30, 4), (55 * math.sin(a + math.pi) - 30, 4)); lg = (38 * math.sin(a + math.pi), 38 * math.sin(a)); hp -= 2 * math.sin(a * 2)
    d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)) if roll3 is None else tuple(R(v) for v in roll3); d.root.scale = (s,) * 3; d.body.location = (0, 0, d.bz * (1 - .5 * sq) + bob); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = ((1 + sq * .5) * puff, (1 + sq * .5) * puff, (1 - sq) * puff)
    d.chest.rotation_euler = (0, R(cp + i * 1.2 * math.sin(f * .19)), R(cy)); d.head.rotation_euler = (R(hr), R(hp), R(hy)); c = two(ck)
    for k, sd in enumerate((1, -1)):
        a, h = d.arm[sd]; a.rotation_euler = (R(A[k][1] * sd), R(-A[k][0]), 0); a, ft = d.legs[sd]; a.rotation_euler = (0, R(lg[k] - p), 0); a.location.z = -.080 - bob * .6; ft.rotation_euler = (0, R(-lg[k] * .6), R(12 * sd)); d.cheek[sd].scale = (c[k],) * 3
    d.tail.rotation_euler = (0, 0, R(18 * math.sin(f * .7) * i)); hface(d.hd, f, seed=seed, **fc)
def slope(L):
    """Body pitch that puts the shoulder on front legs of length factor L."""
    dx, dz, h = 1.65, .40, 1.62; t = 2.02 * L - h
    lo, hi = -50.0, 40.0
    for _ in range(30): m = (lo + hi) / 2; v = dx * math.sin(R(m)) + dz * math.cos(R(m)); lo, hi = (m, hi) if v < t else (lo, m)
    return -(lo + hi) / 2                                                                                  # as rotation about +y (nose down = plus)
def B(d, f, x=0, y=0, z=0, hd=0, fl=1.0, nl=1.0, np_=0, ny=0, nc=0, hp=0, hy=0, hr=0, r=0, p=0, sq=0, walk=None, amp=13, legs=None, lift=None, tail=0, tz=0, ck=1.0, s=1.0, hs=1.0, bs=1.0, belly=1.0, lump=None, idle=1.0, seed=1, roll3=None, **fc):
    """fl 0..1 front leg length (0 = as short as a hamster's), nl 0..1 neck length; np_ neck pitch (+ forward/down), nc curl, ny neck yaw; legs = (fL, fR, hL, hR) swing; lift the same, raised in units."""
    i = idle; L = .62 + .38 * fl; sl = slope(L); d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)) if roll3 is None else tuple(R(v) for v in roll3); d.root.scale = (s,) * 3; br = i * .008 * math.sin(f * .13); lg = legs or (0, 0, 0, 0); lf = lift or (0, 0, 0, 0); bob = br
    if walk is not None: a = walk * math.pi; ph = (0, math.pi, math.pi * 1.5, math.pi * .5); lg = tuple(-amp * math.cos(a + q) for q in ph); lf = tuple(.16 * max(0, math.sin(a + q)) for q in ph); r += 1.6 * math.sin(a); bob += .02 * abs(math.sin(a)); np_ += 2.5 * math.sin(a * 2)
    d.body.location = (0, 0, d.HIP.z + bob - .5 * sq); d.body.rotation_euler = (R(r), R(sl + p), 0); d.body.scale = (bs * (1 + .3 * sq), bs * (1 + .3 * sq), bs * (1 - .5 * sq)); m = max(.02, nl); n = d.NS; un = sl + p
    for k, e in enumerate(d.nk):
        if k: e.location = d.ND * d.L * m
        e.rotation_euler = (0, R(((np_ - un) if k == 0 else 0) * .55 + ((np_ - un) * .45 / (n - 1) if k else 0) + nc * (k - (n - 1) / 2) / n + i * .5 * nz(f, .05, seed + k)), R(ny / n + i * .5 * nz(f, .045, seed + 9 + k))); g_ = 1 + (lump[1] * math.exp(-(((k + .5) / n - lump[0]) / .13) ** 2) if lump else 0); d.nb[k].scale = (g_, g_, m)
    d.belly.scale = (1 + .55 * (belly - 1), belly, belly); d.head.location = d.ND * d.L * m; d.head.scale = (hs,) * 3; d.head.rotation_euler = (R(hr + i * 1.2 * nz(f, .04, seed + 7)), R(hp - np_ + i * 1.5 * nz(f, .05, seed + 8)), R(hy + i * 2 * nz(f, .045, seed + 9))); c = two(ck)
    for k, (q, sd) in enumerate((('f', 1), ('f', -1), ('h', 1), ('h', -1))):
        a, mid, ft = d.leg[q, sd]; ln, sc = (2.02, L) if q == 'f' else (1.32, 1.0); sc = sc - lf[k] / ln - bob / ln * .6; a.rotation_euler = (R(-r), R(lg[k] - un), 0); mid.scale = (1, 1, sc); ft.location = (.02 if q == 'f' else -.02, .03 * sd, -ln * sc); ft.rotation_euler = (0, R(-lg[k]), 0)
    for sd, v in zip((1, -1), c): d.cheek[sd].scale = (v,) * 3
    for k, e in enumerate(d.tail): e.rotation_euler = (0, R(tz * .3 - (un * .25 if k < 3 else 0)), R(tail * (.25 + .15 * k) + i * 3 * nz(f, .06, seed + 20 + k)))
    hface(d.hd, f, seed=seed, **fc)
