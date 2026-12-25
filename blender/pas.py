"""Scene changes that happen inside the 3D world. No overlays: a real thing covers the lens at the cut.
XF: clip -> (side, kind, options). 'out' covers the lens at the clip's last frame, 'in' uncovers it from the first frame.
Both halves share the same speed at the cut, so the eye reads one move."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
import anim, sculpt, quetz, penguin, mosa, ice, river
from anim import tk, ease, EXTRA
from look2 import C3, mix, ss, vmat, raw, paint
XF = dict(
 p1c=('out', 'sheet', dict(z=.40, n=9)), p2a=('in', 'sheet', dict(z=.40, n=10)),
 p2c=('out', 'flank', dict(z=.80, n=9)), p3a=('in', 'flank', dict(z=.80, n=9)),
 p3d=('out', 'self', dict(z=.40, n=9)), p4a=('in', 'self', dict(z=.40, n=9)),
 p4d=('out', 'skin', dict(z=.40, n=9)), p5a=('in', 'skin', dict(z=.40, n=9)),
 p5e=('out', 'neck', dict(z=.70, n=9)), p6a=('in', 'neck', dict(z=.70, n=9)),
 p6d=('out', 'spray', dict(z=.62, n=9)), p7a=('in', 'spray', dict(z=.62, n=9)),
 p7d=('out', 'wing', dict(z=.80, n=9)), p8a=('in', 'wing', dict(z=.80, n=9)))
TV = dict(sheet=(0, 1.95), flank=(-1.75, .0), skin=(-1.85, .10), neck=(1.55, .25), spray=(0, 2.05), wing=(-1.45, -1.0))
def expo(cid, f): return tk(f, (190, 0), (196, -1.2)) if cid == 'p5e' else tk(f, (0, -1.2), (7, 0)) if cid == 'p6a' else 0.0
def patch(nx, ny, fn, col, mat, name, par, w, h):
    """Curved sheet: fn(u,v) -> depth and edge shift; u,v in -1..1."""
    V, C_ = [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx * 2 - 1, j / ny * 2 - 1; x, y, z = fn(u, v); V.append((x * w, y * h, z)); C_.append(col(u, v))
    return raw('fx_' + name, V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], C_, mat, par)
def build(kind):
    e = empty('fx_pas'); n3 = lambda *p: noise.noise(Vector(p)); rng = random.Random(4)
    if kind == 'sheet':
        A, B, W_ = C3('#1a86a8'), C3('#7fdcea'), C3('#f4ffff'); wv = lambda u, s: .035 * math.sin(u * 5 + s) + .025 * math.sin(u * 11 + 2 * s) + .03 * n3(u * 4, s, 1)
        patch(90, 110, lambda u, v: (u, v + wv(u, 1 if v > 0 else 4) * abs(v) ** 3, .03 * math.sin(v * 9 + 3 * n3(u * 2, v * 2, 5)) + .02 * n3(u * 7, v * 7, 2)), lambda u, v: mix(mix(A, B, ss(-.3, .6, n3(u * 3, v * 5, 3))), W_, max(ss(.90, .985, abs(v)), ss(.35, .6, n3(u * 6, v * 9, 8)))), vmat('psheet', rough=.08, spec=.8, trans=.25), 'sheet', e, .80, .86); bm = pbr('bubble', '#dffbff', rough=.02, spec=1, alpha=.45)
        for i in range(60): sphere(f'fx_pb{i}', (rng.uniform(-.6, .6), rng.choice((-1, 1)) * .86 + rng.gauss(0, .10), rng.uniform(0, .06)), (rng.uniform(.008, .035),) * 3, bm, e, 12)
    elif kind == 'flank':
        SK = mosa.vmat('x') if False else sculpt.scales('pflank', big=26, small=70, rough=.42, spec=.45, bump=.4, coat=.16, trans=.04, dark=.80); M = mosa.MC; K = [C3(M[k]) for k in M if isinstance(M[k], str)][:4]
        o = limb('fx_flk', [(-1.35, -.10, -.25), (-.7, 0, 0), (0, .02, .04), (.7, 0, 0), (1.35, .1, -.25)], [(.25, .25), (.66, .5), (.80, .55), (.66, .5), (.25, .25)], SK, e, seg=90, n_per=22, up=(0, 1, 0)); bk, lt, be = C3('#1f8fa6'), C3('#5fd0d0'), C3('#e4f4ee'); paint(o, lambda p: mix(mix(bk, bk * .45, ss(.05, .3, n3(p.x * 2.4, p.y * 2, 1))), be, ss(-.12, -.42, p.y + .06 * n3(p.x * 6, 0, 3))) * (1 + .2 * n3(p.x * 9, p.y * 9, 2)))
    elif kind == 'skin':                                                                                     # his arm sweeps past the lens: feathered arm bone in front, wing skin behind it
        A, B = C3(quetz.C['mem']), C3(quetz.C['mem2']); patch(130, 140, lambda u, v: (u + (.09 * abs(math.sin(v * 5.2 + .6)) - .05) * ss(.6, 1, u), v, .030 * math.sin(v * 15 + 2 * u) - .16 * ss(.2, 1, u) ** 2), lambda u, v: mix(A, B, ss(-.7, .7, u + .4 * n3(v * 4, u * 1.5, 1))) * (.82 + .15 * math.sin(v * 80 + 7 * u)) * (1 - .15 * math.exp(-((n3(v * 5, u * 2, 7) - .1) / .05) ** 2)) * (1 - .5 * ss(.94, 1, u)), quetz.memmat(), 'skin', e, .74, 1.12)
        o = limb('fx_arm', [(-.70, -1.35, .0), (-.76, -.5, .04), (-.74, .35, .05), (-.66, 1.35, .0)], [(.12, .11), (.13, .12), (.15, .13), (.17, .15)], vmat('pskin'), e, seg=40, n_per=16, up=(1, 0, 0)); K1, K2 = np.array(C3(quetz.C['back'])), np.array(C3(quetz.C['back2'])); cf = lambda P: (K1 + (K2 - K1) * (np.sin(P[:, 1] * 11 + 3 * P[:, 0])[:, None] * .5 + .5) * .8) * np.array([.22, .30, .42]); paint(o, lambda p: C3(quetz.C['back']) * .3); f, _ = sculpt.fur('fx_armf', o, cf, lambda P: np.tile(np.array([0, -1., .1]), (len(P), 1)), 26000, .075, .0050, .42, clump=.05, tip=.03); f.parent = e
    elif kind in ('neck', 'wing'):
        if kind == 'neck':
            o = limb('fx_nek', [(-.25, -1.5, -.1), (-.06, -.7, 0), (.04, 0, .03), (.02, .7, 0), (-.15, 1.5, -.1)], [(.62, .5), (.60, .5), (.58, .5), (.60, .5), (.66, .5)], vmat('pskin'), e, seg=60, n_per=14, up=(1, 0, 0)); A, B, C_ = C3('#1b2a57'), C3('#2f4fa8'), C3('#f0dfb4')
            def cf(P): t = np.clip((P[:, 0] - .10) / .25, 0, 1)[:, None]; return (A + (B - A) * (np.sin(P[:, 1] * 9)[:, None] * .5 + .5) * .6) * (1 - t) + np.array(C_) * t
            paint(o, lambda p: A); c = cf(sculpt.co(o)); o.data.color_attributes['Col'].data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype('f').ravel()); f, _ = sculpt.fur('fx_nekf', o, cf, lambda P: np.tile(np.array([0, -1., .1]), (len(P), 1)), 95000, .055, .0042, .40, lambda P: P[:, 2] > -.15, clump=.05, tip=.05); f.parent = e
        else:
            A, B = C3(quetz.C['mem']), C3(quetz.C['mem2']); patch(120, 120, lambda u, v: (u, v + .03 * math.sin(u * 8), .06 * math.sin(v * 3) + .02 * math.sin(u * 30)), lambda u, v: mix(A * .7, B, ss(.7, -.9, v + .4 * n3(u * 2, v * 3, 1))) * (.75 + .28 * math.sin(v * 80 + 6 * u)), quetz.memmat(), 'wng', e, 1.0, .86); q = tube('fx_wbone', [(-1.02, .90, .03), (0, .86, .06), (1.02, .90, .03)], [.075, .06, .05], vmat('armskin', rough=.7, spec=.2, fine=.3, fscale=60), e, 20); paint(q, lambda p: C3('#26386f'))
    elif kind == 'spray':
        W_, B = C3('#fbffff'), C3('#9fe0ee'); h = lambda u, v: .10 * abs(n3(u * 3, v * 3, 2)) + .05 * abs(n3(u * 8, v * 8, 4)) + .02 * n3(u * 20, v * 20, 1); patch(150, 200, lambda u, v: (u, v + (.16 * abs(n3(u * 4, 1 if v > 0 else 7, 3)) + .10 * abs(n3(u * 11, 2, v > 0))) * (1 if v > 0 else -1) * abs(v) ** 4, h(u, v)), lambda u, v: mix(B, W_, ss(.02, .10, h(u, v))), vmat('foamv', rough=.35, spec=.5, trans=.3), 'spr', e, .72, .84); m = pbr('drop', '#e8fbff', rough=.05, spec=1)
        for i in range(150): sphere(f'fx_sp{i}', (rng.uniform(-.6, .6), rng.choice((-1, 1)) * (.90 + abs(rng.gauss(0, .16))), rng.uniform(-.05, .15)), (rng.uniform(.006, .030),) * 3, m, e, 10)
    for o in e.children_recursive: o.visible_shadow = False
    return e
class Pas:
    def __init__(s, cid, f0, f1):
        s.on = cid in XF; s.f0, s.f1, s.base = f0, f1, None
        if not s.on: return
        s.side, s.kind, s.o = XF[cid]; s.n = s.o['n']; s.out = s.side == 'out'; s.fc = f1 - .5 if s.out else f0 - .5; s.z = s.o['z']; s.obj = build(s.kind) if s.kind != 'self' else None
    def u(s, f): return max(-1.0, (f - s.fc) / s.n) if s.out else min(1.0, (f - s.fc) / s.n)               # -1..0 before the cut, 0..1 after it; 0 = lens fully covered
    def slide(s, f): u = s.u(f); e = 1 - (1 - abs(u)) ** 1.9; return math.copysign(e, u) if u else 0.0
    def cam(s, f, pos, look, lens): return pos, look
    def place(s, f, C):
        """C = camera (pos, look) of this frame; the thing keeps to the camera of each frame, plus its own move."""
        if not s.on or s.obj is None: return
        P, L_ = C; fw = (L_ - P).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw); q = s.slide(f); on = abs(q) < .999; tx, ty = TV[s.kind]; s.obj.location = P + fw * s.z + (rt * tx + up * ty) * q * s.z; s.obj.scale = (s.z * 1.06 if on else 1e-4,) * 3; s.obj.rotation_euler = (Matrix((rt, up, -fw)).transposed() @ Matrix.Rotation({'wing': -.6, 'skin': .16, 'neck': -.18, 'flank': .10}.get(s.kind, 0) + .12 * q, 3, 'Z')).to_euler()
