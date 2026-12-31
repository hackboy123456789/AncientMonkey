"""Frame-by-frame acting: a clip gives step(f); everything that moves is recorded and written as linear keys."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import *
from look2 import lid_ang

def ease(e, t):
    if e == 'l': return t
    if e == 'h': return 0.0 if t < 1 else 1.0
    if e == 'in': return t * t * t
    if e == 'out': return 1 - (1 - t) ** 3
    if e == 'b': c = 2.2; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2                          # overshoot
    if e == 'e': return 1 - math.exp(-5.2 * t) * math.cos(t * 15) * (1 - t) if t < 1 else 1.0            # springy
    return t * t * (3 - 2 * t)

def tk(f, *K):
    """Track: (frame, value[, ease into this key]) ... -> value at f."""
    if f <= K[0][0]: return K[0][1]
    for a, b in zip(K, K[1:]):
        if f < b[0]: u = ease(b[2] if len(b) > 2 else 's', (f - a[0]) / (b[0] - a[0])); return tuple(x + (y - x) * u for x, y in zip(a[1], b[1])) if isinstance(b[1], tuple) else a[1] + (b[1] - a[1]) * u
    return K[-1][1]

def nz(f, sp=.05, s=0.0): return noise.noise(Vector((f * sp, s * 7.3, 1.7)))
def hit(f, f0, amp=1.0, n=10, w=1.5): return 0.0 if f < f0 or f > f0 + n else amp * math.exp(-(f - f0) / (n / 3.2)) * math.cos((f - f0) * w)
def blink(f, *at): return max([0.0] + [max(0, 1 - abs(f - a - 1.5) / 2.2) for a in at])
def pumps(f, base, *P):
    """Growth in jerks: (frame, new value). Each jump squeezes back first, then overshoots."""
    v = base
    for a, b in P:
        if f < a - 3: return v
        if f < a: return v - (b - v) * .10 * ((f - a + 3) / 3)
        if f < a + 9: return v + (b - v) * ease('e', (f - a) / 9)
        v = b
    return v

EXTRA = []                                                                                              # (datablock, path)
def bake(N, step, handles=True):
    objs = [o for o in bpy.data.objects if not (o.type == 'MESH' and o.name.startswith(('pal', 'con', 'tf', 'fr', 'src_', 'ground', 'terrain')) and not o.get('mv'))]; A = {o: np.zeros((N, 9)) for o in objs}; X = [np.zeros(N) for _ in EXTRA]; LAST = {}
    for f in range(N):
        step(f)
        for o in objs:
            e = o.rotation_euler.copy()
            if f: e.make_compatible(LAST[o])
            LAST[o] = e; A[o][f, :3], A[o][f, 3:6], A[o][f, 6:] = o.location, e, o.scale
        for i, (d, p) in enumerate(EXTRA): X[i][f] = getattr(d, p) if isinstance(p, str) else d.default_value
    def curve(idb, path, idx, v):
        if not idb.animation_data: idb.animation_data_create()
        if not idb.animation_data.action: idb.animation_data.action = bpy.data.actions.new(idb.name)
        fc = idb.animation_data.action.fcurves.new(path, index=idx) if idx >= 0 else idb.animation_data.action.fcurves.new(path); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([np.arange(N), v], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * N); fc.update()
    late = [o.name for o, a in A.items() if o.type == 'MESH' and not o.name.startswith(('fx_', 'mv_')) and (np.ptp(a, 0) > 1e-6).any()]; print('MOVING MESHES', len(late), late[:12])
    for o, a in A.items():
        for c in range(9):
            if np.ptp(a[:, c]) > 1e-6: curve(o, ('location', 'rotation_euler', 'scale')[c // 3], c % 3, a[:, c])
    for (d, p), v in zip(EXTRA, X):
        if np.ptp(v) > 1e-6:
            if isinstance(d, bpy.types.ShapeKey): curve(d.id_data, d.path_from_id('value'), -1, v)
            elif isinstance(p, str) and not isinstance(d, bpy.types.ID): curve(d.id_data, d.path_from_id(p), -1, v)
            elif isinstance(p, str): curve(d, p, -1, v)
            else: nt = d.id_data; curve(nt, d.path_from_id('default_value'), -1, v)

Z = .001
def show(o, on): o.scale = (1, 1, 1) if on else (Z,) * 3

def pose(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, bob=0, sq=0, ny=0, np_=0, hy=0, hp=0, hr=0, jaw=4, lid=.3, gy=0, gp=0, cr=0, wl=0, wr=0, walk=None, amp=26, legs=None, bill=None, snout=None, cones=None, tail=None, wag=None, sail=None, s=1.0, ew=1.0, idle=1.0, seed=1):
    """One pose for the duck or the giant. hd heading; p,r body pitch and roll; n* neck, h* head; lid 0 wide .5 rest 1 shut; walk = step count."""
    i = idle; big = d.bz > .3; bob += i * .0022 * math.sin(f * .16) * (3 if big else 1); hy += i * 2.2 * nz(f, .045, seed); hp += i * 1.6 * nz(f, .05, seed + 3); hr += i * 1.6 * nz(f, .04, seed + 5); gy += i * 3 * nz(f, .07, seed + 8)
    if walk is not None: r += amp * .16 * math.sin(walk * math.pi); bob += (.007 if not big else .02) * abs(math.sin(walk * math.pi)); hp += 2 * math.sin(walk * 2 * math.pi)
    d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)); d.root.scale = (s,) * 3; d.body.location = (0, 0, d.bz + bob); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = (1 + sq * .5, 1 + sq * .5, 1 - sq)
    d.neck.rotation_euler = (0, R(np_), R(ny)); d.head.rotation_euler = (R(hr), R(hp), R(hy)); q = d.hd
    if 'jaw' in q: q['jaw'].rotation_euler = (0, R(jaw), 0)
    if 'billjaw' in q: q['billjaw'].rotation_euler = (0, R(jaw), 0)
    if hasattr(d, 'bjaw'): d.bjaw.rotation_euler = (0, R(jaw), 0)
    l = lid if isinstance(lid, tuple) else (lid, lid)
    for o, k in zip(q['lids'], l): o.rotation_euler = (0, R(float(np.interp(k, (-.6, 0, .5, 1), (-88, -58, -20, 80)))), 0)
    for g, sd in zip(q['gaze'], (1, -1)): g.rotation_euler = (0, R(gp), R(gy - cr * sd))
    for e in q['eyes']: e.scale = (1.28 * ew,) * 3
    for sd, (pv, ft) in d.legs.items():
        a = 0.0; up = 0.0
        if walk is not None: ph = walk * math.pi + (0 if sd > 0 else math.pi); a = -amp * math.sin(ph); up = (.016 if not big else .05) * max(0, math.cos(ph))
        if legs is not None: a = legs[0 if sd > 0 else 1]
        pv.rotation_euler = (0, R(a), 0); ft.rotation_euler = (0, R(-a * .8), 0); pv.location.z = (.098 if not big else .47) + up + bob * .4
    if hasattr(d, 'wings'):
        for w, a, sd in zip(d.wings, (wl, wr), (1, -1)): w.rotation_euler = (R(a * sd), 0, R(-a * .25 * sd))
    if hasattr(d, 'arms'):
        for w, a, sd in zip(d.arms, (wl, wr), (1, -1)): w.rotation_euler = (R(a * .3 * sd), R(-a), 0)
    if bill is not None: q['bill'].scale = (max(Z, bill), max(Z, min(1, bill * 3)), max(Z, min(1, bill * 3))) if not isinstance(bill, tuple) else bill
    if snout is not None: k = max(Z, snout); q['snout'].scale = (k, max(Z, min(1, .55 + .45 * k)) if k > .02 else Z, max(Z, min(1, .55 + .45 * k)) if k > .02 else Z)
    if cones is not None:
        for j, e in enumerate(q['cones']): e.scale = (max(Z, cones if not callable(cones) else cones(j % 6)),) * 3
    if tail is not None: k = max(Z, tail); d.tail.scale = (k, max(Z, min(1, k * 1.4)), max(Z, min(1, k * 1.2)))
    if wag is not None and hasattr(d, 'tail') and d.tail: d.tail.rotation_euler = (0, R(wag[1]), R(wag[0]))
    if sail is not None: d.sail.scale = (1, 1, max(Z, sail))

def croc(c, f, x=0, y=0, z=0, hd=0, gape=5, low=2, roll=0, gy=0, scared=0, s=None):
    c.root.location = (x, y, z + .012 * math.sin(f * .11)); c.root.rotation_euler = (R(roll), 0, R(hd)); c.upper.rotation_euler = (0, R(-gape), 0); c.lower.rotation_euler = (0, R(low), 0)
    if s is not None: c.root.scale = (s[0], s[1], s[0]) if isinstance(s, tuple) else (s,) * 3
    for e, l in zip(c.eyes, c.brow): e.scale = (1 + .30 * scared,) * 3; e.rotation_euler = (0, 0, R(gy)); l.scale = (max(Z, 1 - scared * 1.2),) * 3

def fish(k, f, x=0, y=0, z=0, hd=0, p=0, sw=1.0, s=None, wave=0):
    k.root.location = (x, y, z); k.root.rotation_euler = (0, R(p), R(hd + 5 * sw * math.sin(f * .42)))
    if s: k.root.scale = (s,) * 3
    for i, q in enumerate(k.fins): sd = 1 if i % 2 == 0 else -1; b = -118 if i < 2 else -140; q.rotation_euler = (R(b * sd + sd * (16 * math.sin(f * .33 + i) + wave * 55 * (1 + math.sin(f * .9)) * (i == 1 or i == 0))), R(-30), 0)

PASS = [None]; CAMNOW = []
ARC = [0.0, 0.0]                                                                                          # degrees per frame, middle frame: steady swing around the subject, so the picture never stands still
ZOOM = [1.0, 1.0, 0.0, 0.0, 0, 1]                                                                       # closer: at start, at end, aim right, aim up, first and last frame
SWAY = []                                                                                    # (frame, degrees): a short swing around the hero, fastest on that frame, nothing 40 frames away
PUNCH = []                                                                                   # (frame, size): quick push-in on a word, 5 pictures in, 26 out
punch = lambda f: 1 + sum(A * (1 - (1 - min(1, (f - c) / 5)) ** 2 if f - c < 5 else .5 + .5 * math.cos(math.pi * (f - c - 5) / 26)) for c, A in PUNCH if 0 < f - c < 31)
class View:
    """Camera with a little hand shake, pushes and hits."""
    def __init__(s, lens=30, fstop=4.5, focus=None): s.c = Cam(lens, fstop, focus); EXTRA.append((s.c.cam.data, 'lens'))
    def __call__(s, f, pos, look, lens=30, roll=0, shake=0, hand=1.0):
        j = Vector((nz(f, .06, 21), nz(f, .07, 22), nz(f, .06, 23))) * .010 * hand * (Vector(pos) - Vector(look)).length; k = Vector((math.sin(f * 2.9), 0, math.cos(f * 3.7))) * shake
        if ZOOM[:4] != [1.0, 1.0, 0.0, 0.0]: u = (f - ZOOM[4]) / max(1, ZOOM[5] - ZOOM[4]); a = Vector((ZOOM[2], 0, ZOOM[3])); d = Vector(pos) - Vector(look); look = Vector(look) + a; pos = look + d / (ZOOM[0] + (ZOOM[1] - ZOOM[0]) * u)
        lens = lens * punch(f)
        if SWAY: an = sum(A * math.sin((f - c) * math.tau / 60) * math.exp(-((f - c) / 17) ** 2 / 1.4) for c, A in SWAY); d = Vector(pos) - Vector(look); d.rotate(__import__('mathutils').Euler((0, 0, R(an)))); pos = Vector(look) + d
        if ARC[0]: d = Vector(pos) - Vector(look); d.rotate(__import__('mathutils').Euler((0, 0, R(ARC[0] * (f - ARC[1]))))); pos = Vector(look) + d
        if PASS[0]: pos, look = PASS[0].cam(f, pos, look, lens)
        CAMNOW[:] = [Vector(pos), Vector(look)]
        s.c.rig.location, s.c.tgt.location = Vector(pos) + j + k, Vector(look) + j * .4 + k * .7; s.c.cam.data.lens = lens; s.c.cam.rotation_euler = (0, 0, R(roll + shake * 60 * math.sin(f * 2.3)))

class Splash:
    """Drops thrown from a point; gravity in units per frame^2."""
    def __init__(s, name, n, mat, at, f0, up=.05, out=.03, r=.008, g=.0042, floor=-.02, seed=1, life=30):
        rr = random.Random(seed); s.f0, s.at, s.g, s.fl, s.life = f0, Vector(at), g, floor, life; s.o = []; s.v = []; s.r = []
        for i in range(n):
            a = rr.uniform(0, math.tau); q = rr.uniform(.35, 1.2); o = sphere(f'fx_{name}{i}', (0, 0, -9), (1, 1, 1), mat, None, 10); o.visible_shadow = False; s.o.append(o); s.v.append(Vector((math.cos(a) * out * q, math.sin(a) * out * q, up * rr.uniform(.45, 1.15)))); s.r.append(r * rr.uniform(.4, 1.5))
    def __call__(s, f, at=None):
        t = f - s.f0; a = Vector(at) if at is not None else s.at
        for o, v, r in zip(s.o, s.v, s.r):
            if t < 0 or t > s.life: o.scale = (Z * .01,) * 3; continue
            p = a + v * t; p.z = a.z + v.z * t - .5 * s.g * t * t; on = p.z > s.fl; o.location = p; o.scale = (r if on else 1e-5,) * 3
