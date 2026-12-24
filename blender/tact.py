"""Acting for the turtle, in both sizes: one call per frame sets a whole pose. The T. rex gets crossed eyes and popping eyes."""
import math
import numpy as np
from mathutils import Vector, Euler
from rcore import *
from anim import *
import gact
LX, LY = (-.6, 0, .5, 1), (-86, -56, -20, 80)
def face(q, f, jaw=2, lid=.4, gy=0, gp=0, cr=0, ew=1.0, brow=0, ba=0, tongue=0, shut=None, seed=1):
    """lid 0 wide .5 sleepy 1 shut (number or pair); brow -1..1; ba angry(+) / worried(-); shut 0..1 bone shutters present."""
    q['jaw'].rotation_euler = (0, R(jaw), 0); l = lid if isinstance(lid, tuple) else (lid, lid); b_ = brow if isinstance(brow, tuple) else (brow, brow)
    for o, k in zip(q['lids'], l): o.rotation_euler = (0, R(float(np.interp(k, LX, LY))), 0)
    for i, sd in enumerate((1, -1)): q['gaze'][i].rotation_euler = (0, R(gp), R(gy - cr * sd)); q['eyes'][i].scale = (ew,) * 3; w = q['brows'][i]; w.location.z = .056 + .011 * b_[i] + .06 * (ew - 1); w.rotation_euler = (R(-ba * sd), 0, 0)
    q['tongue'].scale = (1 + tongue, 1, 1)
    if shut is not None:
        for o, v in zip(q['shut'], shut if isinstance(shut, tuple) else (shut, shut)): o.scale = (max(Z, v),) * 3

def T(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, bob=0, sq=0, ny=0, np_=0, hy=0, hp=0, hr=0, walk=None, amp=22, legs=None, knees=None, lift=None, tail=0, tz=0, whip=None, s=1.0, bs=(1, 1, 1), tuck=0, stretch=0, idle=1.0, seed=1, drop=0, cap_=0, capr=0, roll3=None, **fc):
    """walk = step count (diagonal pairs); drop lowers the body on bent legs; tuck 0..1 pulls the head in; tail bend in degrees over the whole tail, whip = one number per tail part; bs body scale; lift = extra leg angles sideways (4)."""
    i = idle; u = d.bz; bob += i * .010 * u * math.sin(f * .17); hy += i * 2.4 * nz(f, .045, seed); hp += i * 1.8 * nz(f, .05, seed + 3); hr += i * 2.0 * nz(f, .04, seed + 5); fc['gy'] = fc.get('gy', 0) + i * 3 * nz(f, .07, seed + 8); sl = 0
    if walk is not None: bob += .05 * u * abs(math.sin(walk * math.pi)); sl = amp * .22 * math.sin(walk * math.pi); r += sl; hp += 2.5 * math.sin(walk * 2 * math.pi)
    d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)) if roll3 is None else tuple(R(v) for v in roll3); d.root.scale = (s,) * 3; b = bs; zb = u * (.35 * b[2] + .65) + bob - drop * u
    d.body.location = (0, 0, zb); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = (b[0] * (1 + sq * .5), b[1] * (1 + sq * .5), b[2] * (1 - sq))
    kx, ky, kz = d.body.scale; m = 1 / max(.05, 1); inv = (1 / kx, 1 / ky, 1 / kz); d.neck.scale = inv; d.neck.location.x = d.nx - tuck * (.135 if not d.big else .28) + stretch; d.neck.rotation_euler = (0, R(np_ - 28 * tuck), R(ny)); d.head.rotation_euler = (R(hr), R(hp + 26 * tuck), R(hy))
    if d.big:
        n = len(d.tl); w = whip or [tail / n] * n; tw = 3 * i * nz(f, .06, seed + 9); d.tl[0].scale = inv
        for e, a in zip(d.tl, w): e.rotation_euler = (0, R(-tz / n), R(a + tw))
        for (o, L, W, H, g), k in zip(d.P.o, range(99)):
            if g < 8: o.scale = (o.scale.x / 1, o.scale.y, o.scale.z)
    else: d.tail.rotation_euler = (0, 0, R(tail + 16 * i * nz(f, .14, seed + 9)))
    for n, ((fr, sd), (pv, kn, ft)) in enumerate(d.legs.items()):
        a = kb = up = 0.0
        if walk is not None: ph = walk * math.pi + (0 if (fr == 1) == (sd > 0) else math.pi); a = -amp * math.sin(ph); k = max(0, math.cos(ph)); kb = 34 * k * amp / 24; up = .05 * u * k
        if legs is not None: a = legs[n]
        if knees is not None: kb = knees[n]
        if drop: q = math.degrees(math.acos(max(.15, 1 - drop * 1.15))); a -= q; kb += 2 * q
        hx, hy_, hz = d.hip[(fr, sd)]; v = Vector((hx * kx, hy_ * ky, hz * kz)); v.rotate(Euler((R(r), R(p), 0)))
        pv.location = (v.x, v.y, zb + v.z + up); pv.rotation_euler = (R((lift[n] if lift else 0) * sd), R(a), 0); kn.rotation_euler = (0, R(kb), 0); ft.rotation_euler = (0, R(-(a + kb) * .75), 0)
    if d.cap: a, t = d.cap; a.rotation_euler = (R(capr), R(-20 + cap_ * .4), 0); t.rotation_euler = (R(8 * nz(f, .12, seed + 20) * i - hy * .5 - sl), R(cap_ + 7 * nz(f, .15, seed + 22) * i), 0)
    face(d.hd, f, seed=seed, **fc)

def X(d, f, *a, cr=0, ew=1.0, **k):
    """T. rex; cr crosses the eyes, ew makes them pop."""
    gact.rex(d, f, *a, **k)
    for g, sd in zip(d.gaze, (1, -1)): g.rotation_euler.z += R(-cr * sd); g.parent.scale = (ew,) * 3
