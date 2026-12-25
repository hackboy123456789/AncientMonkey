"""Scene changes that happen inside the 3D world. No overlays: a real thing covers the lens at the cut.
XF: clip -> (side, kind, options). 'out' covers the lens at the clip's last frame, 'in' uncovers it from the first frame.
Both halves share the same speed at the cut, so the eye reads one move."""
import bpy, math, random
from mathutils import Vector, Matrix, noise
from rcore import *
import anim, goat, turtle
from anim import tk, ease, EXTRA
from look2 import C3, mix, ss, vmat, raw, paint
from jungle2 import M
XF = dict(
 t1d=('out', 'teeth', dict(z=.70, n=8)), t2a=('in', 'teeth', dict(z=.70, n=8)),
 t2f=('out', 'shell', dict(z=.70, n=9)), t3a=('in', 'shell', dict(z=.70, n=8)),
 t3d=('out', 'shutter', dict(z=.30, n=8)), t4a=('in', 'shutter', dict(z=.62, n=9)),
 t4d=('out', 'rexfall', dict(z=.85, n=8)), t5a=('in', 'rexfall', dict(z=.85, n=9)),
 t5e=('out', 'moss', dict(z=.62, n=10)), t6a=('in', 'moss', dict(z=.62, n=10)),
 t6d=('out', 'club', dict(z=.80, n=9)), t7a=('in', 'club', dict(z=.80, n=10)),
 t7e=('out', 'log', dict(z=.80, n=10)), t8a=('in', 'log', dict(z=.80, n=12)))
def expo(cid, f): return tk(f, (168, 0), (177, -6.0)) if cid == 't8e' else 0.0


def bark(name, r, H, kind, seed=3):
    """One real trunk, dense enough to stand right in front of the lens."""
    A, B, G = dict(moss=('#6d5038', '#33241a', '#55752f'), pine=('#7a5540', '#3d2a22', '#58703c'), palm=('#b08a58', '#6f4d2e', '#8fae52'))[kind]; A, B, G = C3(A), C3(B), C3(G); ns, nz_ = 110, 200; V_, F_, C_ = [], [], []
    for k in range(nz_ + 1):
        z = (k / nz_ - .5) * H
        for j in range(ns):
            a = j / ns * math.tau; u = Vector((math.cos(a), math.sin(a), 0)); q = z / r
            g_ = noise.noise(Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, q * .55 + seed))) + .45 * noise.noise(Vector((math.cos(a) * 8, math.sin(a) * 8, q * 1.5))); rid = abs(math.sin(a * 11 + 2.2 * g_)); h = .13 * rid + .08 * g_; c = mix(B, A, rid * .85 + .2 * g_)
            m = ss(.05, .42, noise.noise(Vector((math.cos(a) * 1.6 + 5, math.sin(a) * 1.6, q * .6))) + .10 * rid + (.12 if kind == 'moss' else -.12)); c = mix(c, G * (.75 + .5 * rid), m * .9); h += .05 * m; c = c * (.80 + .45 * (noise.noise(Vector((a * 30, q * 9, seed))) * .5 + .5))
            V_.append((u.x * r * (1 + h), u.y * r * (1 + h), z)); C_.append(c)
    F_ = [(k * ns + j, k * ns + (j + 1) % ns, (k + 1) * ns + (j + 1) % ns, (k + 1) * ns + j) for k in range(nz_) for j in range(ns)]
    o = raw('fx_' + name, V_, F_, C_, vmat('passbark', rough=.9, spec=.12, fine=.7, fscale=60), None); rng = random.Random(seed); m = M()
    for i in range(9 if kind != 'pine' else 5):                                                           # ferns and leaves growing on it: a living, uneven edge
        a = rng.uniform(0, math.tau); p = Vector((math.cos(a) * r, math.sin(a) * r, rng.uniform(-.42, .42) * min(H, 3.4 * r + 1))); m.frond(p, Vector((math.cos(a), math.sin(a), rng.uniform(.3, 1.0))), r * rng.uniform(1.0, 1.7), r * .42, rng, C3('#4a8f3e'), C3('#a3cf62'), pairs=18, arch=.6, lw=.26, droop=.2)
    l = m.obj('fx_' + name + '_leaf', vmat('leafv', rough=.55, spec=.25, trans=.12)); l.parent = o; return o


def jawrow(name, up, w=1.0):
    """A row of big T. rex teeth in red gum, seen from inside. Local x right, y up, z towards the lens; closed edge at y=0."""
    s = 1 if up else -1; e = empty(name); IV = vmat('ptooth', rough=.28, spec=.55, fine=.25, fscale=40); GM = vmat('pgum', rough=.38, spec=.5, fine=.5, fscale=14); n, m = 80, 26; V_, C_ = [], []
    for i in range(n + 1):
        x = (i / n * 2 - 1) * w
        for j in range(m + 1): v = j / m; y = -.01 + v * 1.7 + .045 * math.cos(x * math.pi * 7 + (0 if up else math.pi)) * (1 - v); V_.append((x, y * s, .06 * math.sin(math.pi * min(1, v * 2.2)) + .02 * noise.noise(Vector((x * 5, y * 6, 1))) - .05)); C_.append(mix(C3('#c4495a'), C3('#6d1626'), ss(0, .5, v)) * (1 + .25 * noise.noise(Vector((x * 7, y * 7, 3)))))
    raw(name + '_g', V_, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], C_, GM, e)
    for k in range(-4, 5):
        x = (k + (.0 if up else .5)) * w * .285; L_ = .46 + .05 * math.sin(k * 2.3); q = limb(f'{name}_t{k}', [(x, .30 * s, 0), (x, .12 * s, .02), (x + .01, (-.05) * s, .02), (x + .015, (.26 - L_) * s, .0)], [(.150 * w, .11), (.140 * w, .10), (.085 * w, .07), (.004, .004)], IV, e, seg=30, n_per=9, up=(0, 0, 1)); paint(q, lambda p: mix(C3('#fff6de'), C3('#cfa868'), ss(.05, .28, p.y * s)) * (1 + .05 * noise.noise(p * 30)))
    return e


def slats(name, C):
    """Roller door of bone: x right, y up, z towards the lens. Lower edge at y=-.62."""
    e = empty(name); bo, bd = C3(C['bone']), C3(C['plate2']); V_, F_, C_ = [], [], []; nx, ny = 60, 150
    for j in range(ny + 1):
        y = -.62 + 1.9 * j / ny; s = ((y + .62) / .155) % 1; b = .045 * math.sin(math.pi * s) ** .5 + (.03 if y < -.57 else 0)
        for i in range(nx + 1): x = (i / nx * 2 - 1) * .8; V_.append((x, y, b - .10 * x * x + .006 * noise.noise(Vector((x * 9, y * 5, 1))))); C_.append(mix(bd, bo, ss(.0, .20, min(s, 1 - s))) * (.90 + .25 * noise.noise(Vector((x * 5, y * 26, 2)))))
    F_ = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; raw(name + '_m', V_, F_, C_, vmat('pslat', rough=.5, spec=.4, fine=.5, fscale=30), e); tube(name + '_h', [(-.13, -.50, .04), (-.12, -.50, .11), (.12, -.50, .11), (.13, -.50, .04)], [.018] * 4, pbr('shandle', '#4a3a30', rough=.35, metal=.6), e, 12); return e


class Pas:
    def __init__(s, cid, f0, f1):
        s.on = cid in XF; s.f0, s.f1, s.base = f0, f1, None
        if not s.on: return
        s.side, s.kind, s.o = XF[cid]; s.n = s.o['n']; s.out = s.side == 'out'; s.fc = f1 - .5 if s.out else f0 - .5; s.z = s.o['z']; k = s.z / .70; s.two = None
        if s.kind == 'moss': s.obj = bark('trunk', s.z * .60, s.z * 7, 'moss')
        elif s.kind == 'teeth': s.obj, s.two = jawrow('fx_jup', True), jawrow('fx_jlo', False); s.sc = .60 * k
        elif s.kind == 'shell': s.obj = empty('fx_psh'); t = turtle.shellmesh('fx_pshm', s.obj, turtle.PAL['hero']); s.sc = 3.5 * k
        elif s.kind == 'shutter': s.obj = slats('fx_slat', turtle.PAL['hero']); s.sc = 1.08 * k
        elif s.kind == 'rexfall':
            s.obj = empty('fx_rexf'); f = lambda p: mix(mix(mix(goat.RX1, goat.RX2, ss(.55, .8, math.sin(p.x * 11 + 2 * noise.noise(p * 3)) * .5 + .5) * .9), goat.RX3, .25 * (noise.noise(p * 7) + .5)), goat.RXB, ss(-.12, -.30, p.y)); hd = goat.rexhide().copy(); hd.name = 'rexvbig'; next(n for n in hd.node_tree.nodes if n.type == 'TEX_VORONOI').inputs['Scale'].default_value = 15
            paint(limb('fx_rexfm', [(-1.7, .30, 0), (-.8, .05, 0), (0, 0, 0), (.8, .05, 0), (1.7, .30, 0)], [(.25, .25), (.60, .60), (.74, .74), (.62, .62), (.36, .36)], hd, s.obj, seg=70, n_per=14, up=(0, 1, 0)), f); s.sc = 1.0 * k
        elif s.kind == 'club':
            s.obj = empty('fx_clb'); a = turtle.Anky('fx_ck'); a.root.location.z = -40; [setattr(o, 'parent', s.obj) for o in []]; s.ani = a; a.club.parent = s.obj; a.club.matrix_parent_inverse.identity(); a.club.location = (.18, 0, 0); a.club.rotation_euler = (0, 0, 0); s.sc = 3.3 * k
        elif s.kind == 'log': s.obj = empty('fx_lg'); b = bark('flog', .66, 5.0, 'pine', 5); b.parent = s.obj; b.rotation_euler = (0, R(90), 0); s.sc = 1.0 * k
        for o in [s.obj, *s.obj.children_recursive] + ([*s.two.children_recursive] if s.two else []): o.visible_shadow = False
    def u(s, f): return max(-1.0, (f - s.fc) / s.n) if s.out else min(1.0, (f - s.fc) / s.n)               # -1..0 before the cut, 0..1 after it; 0 = lens fully covered
    def slide(s, f): u = s.u(f); e = 1 - (1 - abs(u)) ** 1.9; return math.copysign(e, u) if u else 0.0
    def cam(s, f, pos, look, lens):
        """Camera part of the move. Returns new pos, look."""
        if not s.on: return pos, look
        pos, look = Vector(pos), Vector(look); q = s.slide(f); fw = (look - pos); h = Vector((fw.x, fw.y, 0)).normalized(); rt = Vector((h.y, -h.x, 0)); w = (1 + q) if s.out else (1 - q)
        if s.kind == 'moss': D_ = 1.55 * s.z; k = D_ * (1 + q) if s.out else -D_ * (1 - q); pos = pos + rt * k; look = look + rt * k * .72
        elif s.kind in ('shell', 'club'): k = .14 * s.z * ((1 + q) if s.out else -(1 - q)); pos = pos + rt * k; look = look + rt * k
        elif s.kind in ('rexfall', 'log'): look = look - Vector((0, 0, .10 * w * s.z * (1 if s.out else -1)))
        return pos, look
    def place(s, f, C):
        """C = camera (pos, look) of this frame; moving things keep to the camera of the cut frame."""
        if not s.on: return
        P, L_ = C; fw = (L_ - P).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw); q = s.slide(f); on = abs(q) < .999
        if s.base is None: s.base = (P.copy(), fw.copy(), rt.copy(), up.copy())
        P0, f0, r0, u0 = s.base; z = s.z; face = lambda: Matrix((r0, u0, -f0)).transposed(); sc = s.sc if s.kind != 'moss' else 1
        def put(o, p, m, k=1.0): o.location = p; o.rotation_euler = m.to_euler(); o.scale = (sc * k if on else 1e-4,) * 3
        if s.kind == 'moss': h0 = Vector((f0.x, f0.y, 0)).normalized(); far = .11 * max(0, abs(f - s.fc) - .75 * s.n) * z / .6; s.obj.location = P0 + h0 * z + r0 * (far if s.out else -far); s.obj.rotation_euler = (0, .05, .6)
        elif s.kind == 'teeth':                                                                          # the T. rex bites the lens: both rows close, then open again. They stay with the camera
            for o, sg in ((s.obj, 1), (s.two, -1)): o.location = P + fw * z + up * sg * (max(0, abs(q) - .16) / .84 * .95 - .035) * z; o.rotation_euler = Matrix((rt, up, -fw)).transposed().to_euler(); o.scale = (sc if on else 1e-4,) * 3
        elif s.kind == 'shutter': o = s.obj; o.location = P + fw * z + up * abs(q) * 1.75 * z; o.rotation_euler = Matrix((rt, up, -fw)).transposed().to_euler(); o.scale = (sc if on else 1e-4,) * 3
        elif s.kind == 'shell': m = face() @ Matrix.Rotation(f * .55, 3, 'Z') @ Matrix.Rotation(.18 * math.sin(f), 3, 'X'); put(s.obj, P0 + f0 * z + r0 * -q * 1.75 * z + u0 * .5 * abs(q) ** 2 * z, m)
        elif s.kind == 'rexfall': m = face() @ Matrix.Rotation(.45 - .5 * q, 3, 'Z'); put(s.obj, P0 + f0 * (z + .35) + u0 * -q * 2.5 * z + r0 * q * .5 * z, m)
        elif s.kind == 'club': m = face() @ Matrix.Rotation(-.55 * q, 3, 'Z'); put(s.obj, P0 + f0 * (z + .25) + r0 * -q * 3.0 * z + u0 * .35 * q * q * z, m)
        elif s.kind == 'log': m = face() @ Matrix.Rotation(-.16 - .30 * q, 3, 'Z'); put(s.obj, P0 + f0 * (z + .25) + u0 * -q * 2.3 * z, m)
