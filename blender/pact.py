"""Acting for the penguin (every form shares the face)."""
import math
import numpy as np
from mathutils import Vector
from rcore import *
from anim import *
from sculpt import setlid
def pface(q, f, jaw=2, lid=.18, low=None, gy=0, gp=0, cr=0, ew=1.0, brow=0, ba=0, tongue=0, smile=0, seed=1, bz=(.066, .061)):
    """lid 0 wide .5 sleepy 1 shut; low lower lid 0..1; gy,gp look; cr cross eyes; ew eye pop; brow up/down; ba angry(+) worried(-); smile lifts lower lids."""
    q['jaw'].rotation_euler = (0, R(max(0, jaw)), 0); l = lid if isinstance(lid, tuple) else (lid, lid); b_ = brow if isinstance(brow, tuple) else (brow, brow)
    for i, sd in enumerate((1, -1)):
        e = q['eyes'][i]; setlid(e, l[i], max(low if low is not None else .10, smile * .75), ba * .8); e['gaze'].rotation_euler = (0, R(gp), R(gy - cr * sd)); e['root'].scale = (ew,) * 3
        if q.get('brows'): w = q['brows'][i]; w.location.z = bz[1] + (.0065 if bz[1] < .065 else .010) * b_[i] + .035 * (ew - 1); w.rotation_euler = (R(-ba * sd), 0, 0)
    if q.get('tongue'): q['tongue'].scale = (1 + tongue, 1, 1)
def P(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, bob=0, sq=0, cp=0, cy=0, ny=0, np_=0, hy=0, hp=0, hr=0, walk=None, amp=16, legs=None, fl=8, fr=None, fs=0, fb=0, tail=0, s=1.0, puff=1.0, idle=1.0, seed=1, tie=0, nl=0, roll3=None, **fc):
    """hd heading; p,r whole body pitch/roll; cp,cy chest; n* neck; h* head; fl,fr flippers out to the side in degrees (0 at the body, 90 level), fs forward swing, fb tip bend; walk step count (waddle); puff balloon body."""
    i = idle; bob += i * .0022 * math.sin(f * .19); hy += i * 2.6 * nz(f, .045, seed); hp += i * 2 * nz(f, .05, seed + 3); hr += i * 2.6 * nz(f, .04, seed + 5); fc['gy'] = fc.get('gy', 0) + i * 3 * nz(f, .07, seed + 8); fr = fl if fr is None else fr
    if walk is not None: r += 9 * amp / 16 * math.sin(walk * math.pi); bob += .010 * abs(math.sin(walk * math.pi)); hr -= 6 * math.sin(walk * math.pi); cy += 5 * math.cos(walk * math.pi)
    d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)) if roll3 is None else tuple(R(v) for v in roll3); d.root.scale = (s,) * 3; d.body.location = (0, 0, d.bz * (1 - .5 * sq) + bob); d.body.rotation_euler = (R(r), R(p), 0); k = puff
    d.body.scale = ((1 + sq * .5) * k, (1 + sq * .5) * k, (1 - sq) * (1 + (k - 1) * .8)); ch = 1 + (k - 1) * .25; d.chest.scale = (ch / max(1, k ** .6), ch / max(1, k ** .6), ch / max(1, k ** .6)); d.chest.rotation_euler = (0, R(cp + 1.2 * i * math.sin(f * .19)), R(cy)); d.neck.rotation_euler = (0, R(np_), R(ny)); d.neck.location.z = .115 + nl; d.head.rotation_euler = (R(hr), R(hp), R(hy))
    for sd, a in ((1, fl), (-1, fr)):
        if sd in d.flip: sh, el = d.flip[sd]; b = fb[0 if sd > 0 else 1] if isinstance(fb, tuple) else fb; g = fs[0 if sd > 0 else 1] if isinstance(fs, tuple) else fs; sh.rotation_euler = (R(a * sd), R(-g), 0); el.rotation_euler = (R(b * sd), R(-g * .2), 0)
    for sd, (a, ft) in d.legs.items():
        an = up = 0.0
        if walk is not None: ph = walk * math.pi + (0 if sd > 0 else math.pi); an = -amp * math.cos(ph); up = .018 * max(0, math.sin(ph))
        if legs is not None: an = legs[0 if sd > 0 else 1]
        a.rotation_euler = (R(-r * .8), R(an - p), 0); a.location.z = -.085 + up - bob * .8; ft.rotation_euler = (0, R(-an * .7), R(9 * sd))
    d.tail.rotation_euler = (0, 0, R(tail + 10 * i * nz(f, .13, seed + 9)))
    if d.tie: d.tie[0].rotation_euler = (R(tie + 4 * i * nz(f, .1, seed + 11)), R(-14), 0)
    pface(d.hd, f, seed=seed, **fc)
