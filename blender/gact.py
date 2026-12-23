"""Acting for the four-legged hero and the T. rex: one call per frame sets a whole pose."""
import math
import numpy as np
from mathutils import Vector
from rcore import *
from anim import *
import anim
LX, LY = (-.6, 0, .5, 1), (-86, -56, -20, 80)
def face(q, f, jaw=3, lid=.3, gy=0, gp=0, cr=0, ew=1.0, brow=0, ba=0, ears=0, earf=0, chew=None, cheek=0, tongue=0, beard=0, seed=1):
    """brow -1..1 down / up, ba angry(+) / worried(-) tilt, ears lift in degrees, earf swing forward, cheek 0..1 (or pair), chew = phase in turns."""
    j = jaw; cy = 0
    if chew is not None: j += 5.5 * (1 - math.cos(chew * math.tau)) * .5 * 1.6; cy = 5 * math.sin(chew * math.tau)
    q['jaw'].rotation_euler = (0, R(j), R(cy)); l = lid if isinstance(lid, tuple) else (lid, lid); e_ = ears if isinstance(ears, tuple) else (ears, ears); c_ = cheek if isinstance(cheek, tuple) else (cheek, cheek)
    for o, k in zip(q['lids'], l): o.rotation_euler = (0, R(float(np.interp(k, LX, LY))), 0)
    for i, sd in enumerate((1, -1)):
        q['gaze'][i].rotation_euler = (0, R(gp), R(gy - cr * sd)); q['eyes'][i].scale = (ew,) * 3; w = q['brows'][i]; w.location.z = .058 + .010 * brow + .006 * (ew - 1) * 10 * .2; w.rotation_euler = (R(-ba * sd * -1), 0, 0)
        q['ears'][i].rotation_euler = (R((e_[i] + 2.5 * nz(f, .09, seed + i)) * sd), 0, R(-earf * sd)); q['cheeks'][i].scale = (max(Z, c_[i]),) * 3
    q['tongue'].scale = (1 + tongue, 1, 1); q['beard'].rotation_euler = (R(beard * .6 + 4 * nz(f, .11, seed + 4)), R(beard), 0)

def grow(q, horns=None, nose=None, frill=None, beak=None, stump=None, nubs=None):
    """horns: number or (left, right); frill: number or (y, z) for the fan opening."""
    k = lambda v: (max(Z, v),) * 3
    if horns is not None:
        for o, v in zip(q['horns'], horns if isinstance(horns, tuple) else (horns, horns)): o.scale = (max(Z, min(1.15, .35 + .65 * v)) if v > .01 else Z,) * 2 + (max(Z, v),)
    if stump is not None:
        for o, v in zip(q['stumps'], stump): o.scale = k(v)
    if nubs is not None: [setattr(o, 'scale', k(nubs)) for o in q['nubs']]
    if nose is not None: q['nose'].scale = k(nose)
    if frill is not None: q['frill'].scale = k(frill) if not isinstance(frill, tuple) else (max(Z, max(frill)), max(Z, frill[0]), max(Z, frill[1]))
    if beak is not None: q['beak'].scale = k(beak); q['beaklo'].scale = k(beak)

def goat(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, bob=0, sq=0, ny=0, np_=0, hy=0, hp=0, hr=0, walk=None, amp=24, legs=None, knees=None, tw=0, tp=0, s=1.0, bs=None, idle=1.0, seed=1, drop=0, **fc):
    """legs: {(front, side): degrees} or 4 numbers FL FR HL HR; walk = step count (diagonal pairs); bs body scale (x, y, z); drop lowers the body with bent knees."""
    i = idle; B = d.big; u = d.bz; bob += i * .006 * u * math.sin(f * .17) * 2; hy += i * 2.4 * nz(f, .045, seed); hp += i * 1.8 * nz(f, .05, seed + 3); hr += i * 1.8 * nz(f, .04, seed + 5); fc['gy'] = fc.get('gy', 0) + i * 3 * nz(f, .07, seed + 8); tw += 14 * i * nz(f, .12, seed + 9)
    if walk is not None: bob += .035 * u * abs(math.sin(walk * math.pi)); r += amp * .10 * math.sin(walk * math.pi); hp += 2.5 * math.sin(walk * 2 * math.pi)
    d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)); d.root.scale = (s,) * 3; b = bs or (1, 1, 1); d.body.location = (0, 0, u * (b[2] * .5 + .5) + bob - drop * u); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = (b[0] * (1 + sq * .5), b[1] * (1 + sq * .5), b[2] * (1 - sq))
    d.neck.rotation_euler = (0, R(np_), R(ny)); d.head.rotation_euler = (R(hr), R(hp), R(hy)); d.tail.rotation_euler = (0, R(tp), R(tw)); d.bell.rotation_euler.x = R(10 * math.sin(f * .5) * min(1, abs(amp) / 24 if walk is not None else .25))
    for n, ((fr, sd), (pv, kn, ft)) in enumerate(d.legs.items()):
        a = kb = up = 0.0
        if walk is not None: ph = walk * math.pi + (0 if (fr == 1) == (sd > 0) else math.pi); a = -amp * math.sin(ph); k = max(0, math.cos(ph)); kb = (52 if fr else -38) * k * amp / 26; kb = abs(kb) if fr else abs(kb); up = .035 * u * k
        if legs is not None: a = legs[n]
        if knees is not None: kb = knees[n]
        if drop: q = math.degrees(math.acos(max(.2, 1 - drop * 1.05))); a -= q; kb += 2 * q
        x0, z0 = ((.118, -.022) if fr else (-.130, -.012)) if not B else ((.40, -.14) if fr else (-.40, -.10)); v = Vector((x0 * b[0], 0, z0 * b[2])); v.rotate(__import__('mathutils').Euler((0, R(p), 0)))
        pv.location.x = v.x; pv.location.z = d.body.location.z + v.z + up - (sq * .4 * u); pv.rotation_euler = (0, R(a), 0); kn.rotation_euler = (0, R(kb), 0); ft.rotation_euler = (0, R(-(a + kb) * .7), 0)
    face(d.hd, f, seed=seed, **fc)

def rex(d, f, x=0, y=0, z=0, hd=0, s=1.0, p=0, r=0, bob=0, sq=0, ny=0, np_=0, hy=0, hp=0, hr=0, jaw=4, lid=0, walk=None, amp=24, legs=None, al=0, ar=0, twag=0, look=0, lp=0, seed=3, idle=1.0):
    """T. rex. al / ar arm lift; lid 0 open .. 1 shut; look turns the pupils."""
    i = idle; hy += i * 2 * nz(f, .04, seed); hp += i * 1.5 * nz(f, .05, seed + 2); bob += i * .006 * math.sin(f * .13)
    if walk is not None: bob += .030 * abs(math.sin(walk * math.pi)); r += amp * .16 * math.sin(walk * math.pi); hp += 3 * math.sin(walk * 2 * math.pi)
    d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)); d.root.scale = (s,) * 3; d.body.location = (0, 0, d.bz + bob); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = (1 + sq * .5, 1 + sq * .5, 1 - sq); d.neck.rotation_euler = (0, R(np_), R(ny)); d.head.rotation_euler = (R(hr), R(hp), R(hy)); d.jaw.rotation_euler = (0, R(jaw), 0)
    for n, (sd, (pv, ft)) in enumerate(d.legs.items()):
        a = up = 0.0
        if walk is not None: ph = walk * math.pi + (0 if sd > 0 else math.pi); a = -amp * math.sin(ph); up = .05 * max(0, math.cos(ph))
        if legs is not None: a = legs[n]
        pv.rotation_euler = (0, R(a - p), 0); ft.rotation_euler = (0, R(-a * .8), 0); pv.location.z = d.bz - .05 + up + bob * .5
    for a, v, sd in zip(d.arms, (al, ar), (1, -1)): a.rotation_euler = (R(v * .25 * sd), R(-v), 0)
    for i_, sd in enumerate((1, -1)): d.lids[i_].rotation_euler = (0, R(float(np.interp(lid, LX, LY))), 0); d.gaze[i_].rotation_euler = (0, R(lp), R(look))
    d.tail.rotation_euler = (0, R(3 * math.sin(f * .1)), R(twag + 7 * math.sin(f * .12)))
