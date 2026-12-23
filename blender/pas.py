"""Scene changes that happen inside the 3D world. No overlays: the camera itself hides the cut.
XF: clip -> (side, kind, options). 'out' covers the lens at the clip's last frame, 'in' uncovers it from the first frame.
Both halves share the same speed at the cut, so the eye reads one move."""
import bpy, math, random
from mathutils import Vector, noise
from rcore import *
import anim, duck
from anim import tk, ease, EXTRA
from look2 import C3, mix, ss, vmat, raw
from jungle2 import M
XF = dict(
 d1b=('out', 'leg', dict(z=.62, n=9)), d2a=('in', 'moss', dict(z=.42, n=10)),
 d2d=('out', 'water', dict(col='#17666b', n=9)), d3a=('in', 'water', dict(col='#17666b', n=9)),
 d3e=('out', 'palm', dict(z=.46, n=10)), d4a=('in', 'palm', dict(z=.46, n=10)),
 d4d=('out', 'fish', dict(z=.50, n=11)), d5a=('in', 'fish', dict(z=.50, n=11)),
 d5b=('out', 'bubbles', dict(col='#2b7fa3', n=10)), d5c=('in', 'water', dict(col='#2b7fa3', n=9)),
 d6c=('out', 'croc', dict(z=.62, n=12)), d7a=('in', 'croc', dict(z=.62, n=12)),
 d7f=('out', 'pine', dict(z=.95, n=10)), d8a=('in', 'pine', dict(z=.95, n=10)),
 d8c=('out', 'eye', dict(n=9)), d9a=('in', 'eye', dict(n=13)))
NIGHT = dict(d9b=(-1, 65), d9c=(1, 66))                                                                    # clip: (side, cut frame): night falls over the river, morning shows the bones


SHADE = dict(d8a=-2.2)                                                                                    # still behind the dark tree for a moment
def expo(cid, f):
    """extra exposure in stops for this frame"""
    if cid in SHADE: return SHADE[cid] * max(0.0, 1 - f / 5)
    if cid not in NIGHT: return 0.0
    sd, c = NIGHT[cid]; k = max(0.0, 1 - abs(f - c) / (6 if sd < 0 else 8)); return -6.5 * k ** 1.3


def bark(name, r, H, kind, seed=3):
    """One real trunk, dense enough to stand right in front of the lens."""
    A, B, G = dict(moss=('#6d5038', '#33241a', '#55752f'), pine=('#7a5540', '#3d2a22', '#58703c'), palm=('#b08a58', '#6f4d2e', '#8fae52'))[kind]; A, B, G = C3(A), C3(B), C3(G); ns, nz_ = 110, 200; V_, F_, C_ = [], [], []
    for k in range(nz_ + 1):
        z = (k / nz_ - .5) * H
        for j in range(ns):
            a = j / ns * math.tau; u = Vector((math.cos(a), math.sin(a), 0)); q = z / r
            if kind == 'palm':
                t = (q * 2.1 + .10 * math.sin(3 * a + seed)) % 1.0; h = .10 * (1 - t) ** 1.4 + .03 * noise.noise(Vector((a * 9, q * 1.2, seed))); c = mix(A, B, min(1, t * 1.15)); fib = noise.noise(Vector((a * 24, q * 1.4, seed))); c = c * (1 + .28 * fib)
            else:
                g_ = noise.noise(Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, q * .55 + seed))) + .45 * noise.noise(Vector((math.cos(a) * 8, math.sin(a) * 8, q * 1.5))); rid = abs(math.sin(a * 11 + 2.2 * g_)); h = .13 * rid + .08 * g_; c = mix(B, A, rid * .85 + .2 * g_)
                m = ss(.05, .42, noise.noise(Vector((math.cos(a) * 1.6 + 5, math.sin(a) * 1.6, q * .6))) + .10 * rid + (.12 if kind == 'moss' else -.12)); c = mix(c, G * (.75 + .5 * rid), m * .9); h += .05 * m; c = c * (.80 + .45 * (noise.noise(Vector((a * 30, q * 9, seed))) * .5 + .5))
            V_.append((u.x * r * (1 + h), u.y * r * (1 + h), z)); C_.append(c)
    F_ = [(k * ns + j, k * ns + (j + 1) % ns, (k + 1) * ns + (j + 1) % ns, (k + 1) * ns + j) for k in range(nz_) for j in range(ns)]
    o = raw('fx_' + name, V_, F_, C_, vmat('passbark', rough=.9, spec=.12, fine=.7, fscale=60), None); rng = random.Random(seed); m = M()
    for i in range(9 if kind != 'pine' else 5):                                                           # ferns and leaves growing on it: a living, uneven edge
        a = rng.uniform(0, math.tau); p = Vector((math.cos(a) * r, math.sin(a) * r, rng.uniform(-.42, .42) * min(H, 3.4 * r + 1))); m.frond(p, Vector((math.cos(a), math.sin(a), rng.uniform(.3, 1.0))), r * rng.uniform(1.0, 1.7), r * .42, rng, C3('#4a8f3e'), C3('#a3cf62'), pairs=18, arch=.6, lw=.26, droop=.2)
    l = m.obj('fx_' + name + '_leaf', vmat('leafv', rough=.55, spec=.25, trans=.12)); l.parent = o; return o


def waterwall(col, w=1.0, h=1.1):
    """What the lens sees through the water once it goes under: a sheet with a real wavy edge that stays at the water line."""
    A, B = C3(col), C3(col) * .45; W_ = C3('#e9fffb'); nx, ny = 200, 150; V_, F_, C_ = [], [], []
    m = bpy.data.materials.new('wallwater_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; at, em, ou = N('ShaderNodeAttribute'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); at.attribute_name = 'Col'; em.inputs[1].default_value = 1.15; L(at.outputs['Color'], em.inputs[0]); L(em.outputs[0], ou.inputs[0])
    for j in range(ny + 1):
        v = (j / ny) ** 1.8
        for i in range(nx + 1):
            x = (i / nx - .5) * w; e = .014 * math.sin(x * 17) + .010 * math.sin(x * 37 + 1) + .008 * noise.noise(Vector((x * 9, 0, 2))); z = e * (1 - v) - v * h; y = .012 * math.sin(x * 23 + v * 9)
            dz = -z; ray = max(0, noise.noise(Vector((x * 7 + z * 2.2, 3, 1))) + .25 * noise.noise(Vector((x * 19 + z * 6, 7, 1)))) ** 1.3 * math.exp(-dz * 5); cau = max(0, 1 - abs(noise.noise(Vector((x * 11 + .4 * math.sin(z * 30), z * 26, 5)))) * 7) * math.exp(-dz * 16); c = mix(A * 1.5, B, ss(0, .40, dz)); c = c + (W_ - c) * min(1, .50 * ray + .16 * cau); c = mix(W_, c, ss(.004, .012, dz + e)); V_.append((x, y, z)); C_.append(c)
    F_ = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    o = raw('fx_wall', V_, F_, C_, m, None); o.visible_shadow = False; return o


class Pas:
    def __init__(s, cid, f0, f1):
        s.on = cid in XF; s.night = cid in NIGHT; s.f0, s.f1, s.base = f0, f1, None
        if not s.on: return
        s.side, s.kind, s.o = XF[cid]; s.n = s.o['n']; s.out = s.side == 'out'; s.fc = f1 - .5 if s.out else f0 - .5; s.obj = None; s.k = {}
        if s.kind in ('moss', 'pine', 'palm'): s.z = s.o['z']; s.obj = bark('trunk', s.z * .60, s.z * 7, s.kind)
        elif s.kind == 'leg': s.z = s.o['z']; s.obj = duck.bigleg('fx_passleg', (0, 0, -9)); s.obj.scale = (.92,) * 3; [setattr(o_, 'visible_shadow', False) for o_ in [s.obj, *s.obj.children_recursive]]     # its shadow would switch on in one frame
        elif s.kind == 'fish': s.z = s.o['z']; s.ani = duck.Fish('pf', scale=1.0, fine=3)
        elif s.kind == 'croc': s.z = s.o['z']; s.ani = duck.Croc('pc', scale=1.0, teeth=1.2)
        elif s.kind in ('water', 'bubbles'):
            s.obj = waterwall(s.o['col']); rr = random.Random(7); bm = pbr('lensbub', '#f2ffff', rough=.05, spec=.9, alpha=.55); drop = pbr('dropm', '#dff6ff', rough=.05, spec=.9)
            s.bub = [(sphere(f'fx_lb{i}', (0, 0, -9), (1, 1, 1), bm, None, 14), rr.uniform(-.2, .2), rr.uniform(.20, .44), rr.uniform(.0016, .0065) * (2.4 if i % 11 == 0 else 1), rr.uniform(-.35, .35), rr.uniform(.018, .040), rr.uniform(0, 6)) for i in range(70)]
            s.dr = [(sphere(f'fx_ld{i}', (0, 0, -9), (1, 1, 1), drop, None, 10), rr.uniform(-.22, .22), rr.uniform(.34, .6), rr.uniform(.002, .007), rr.uniform(.012, .036)) for i in range(44)]
            for q in s.bub + s.dr: q[0].visible_shadow = False
    def u(s, f):
        """-1 .. 0 before the cut (out), 0 .. 1 after it (in); 0 = lens fully covered"""
        return max(-1.0, (f - s.fc) / s.n) if s.out else min(1.0, (f - s.fc) / s.n)
    def slide(s, f):
        """signed distance of the camera or animal from the covering spot: fast at the cut, soft at the far end"""
        u = s.u(f); e = 1 - (1 - abs(u)) ** 1.9; return math.copysign(e, u) if u else 0.0
    def cam(s, f, pos, look, lens):
        """Camera part of the move. Returns new pos, look."""
        if not s.on: return pos, look
        pos, look = Vector(pos), Vector(look); q = s.slide(f); fw = (look - pos); L_ = fw.length; h = Vector((fw.x, fw.y, 0)).normalized(); rt = Vector((h.y, -h.x, 0))
        if s.kind in ('moss', 'pine', 'palm'): D_ = 1.55 * s.z; k = D_ * (1 + q) if s.out else -D_ * (1 - q); pos = pos + rt * k; look = look + rt * k * .72
        elif s.kind in ('leg', 'fish', 'croc'): k = .16 * s.z * ((1 + q) if s.out else -(1 - q)); pos = pos + rt * k; look = look + rt * k
        elif s.kind == 'water':                                                                          # straight down through the surface / up out of it
            w = (1 + q) if s.out else (1 - q); d = (pos.z + .25) * w; pos.z -= d; look.z -= d * .80; pos = pos + h * .10 * w
        elif s.kind == 'bubbles': w = 1 + q; pos.z += .34 * w; look.z += .50 * w
        elif s.kind == 'eye':
            w = (1 + q) if s.out else (1 - q)
            if w > 0:
                bpy.context.view_layer.update(); m = s.eye.matrix_world; e = m.translation; ax = (m.to_quaternion() @ s.ax).normalized(); r = s.r * m.to_scale().x; w2 = w ** 1.35
                d0 = (pos - e).length; d1 = r * 1.27; dd = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * w2); dr = ((pos - e) / d0).lerp(ax, min(1, w2 * 1.5)).normalized(); pos = e + dr * dd; look = look.lerp(e, min(1, w * 1.8))
        return pos, look
    def place(s, f, C):
        """C = camera (pos, look) of this frame; moving things keep to the camera of the cut frame."""
        if not s.on or s.kind == 'eye': return
        P, L_ = C; h = (L_ - P); h = Vector((h.x, h.y, 0)).normalized(); rt = Vector((h.y, -h.x, 0)); q = s.slide(f)
        if s.base is None: s.base = (P.copy(), h.copy(), rt.copy())
        P0, h0, r0 = s.base
        if s.kind in ('moss', 'pine', 'palm'): far = .11 * max(0, abs(f - s.fc) - .75 * s.n) * s.z / .6; s.obj.location = P0 + h0 * s.z + r0 * (far if s.out else -far); s.obj.rotation_euler = (0, .05, .6)          # passed trees keep leaving, so they never drift back over the hero
        elif s.kind == 'leg': k = -q * 1.75 * s.z; s.obj.location = (*(P0 + h0 * s.z + r0 * k)[:2], .05 + .55 * abs(q) ** 2 - .55); s.obj.rotation_euler = (0, 0, math.atan2(h0.y, h0.x)); s.obj.scale = (1.04,) * 3 if abs(q) < .999 else (1e-4,) * 3
        elif s.kind == 'fish':
            k = -q * 4.4 * s.z; p = P0 + h0 * s.z + r0 * (k + .02); hd = math.degrees(math.atan2(-r0.y, -r0.x)); on = abs(q) < .999; anim.fish(s.ani, f, p.x, p.y, P0.z - .02 + (L_ - P).normalized().z * s.z, hd, sw=.6, s=(1.55 if on else 1e-4))
        elif s.kind == 'croc':
            k = -q * 5.4 * s.z; hd = math.degrees(math.atan2(-r0.y, -r0.x)); p = P0 + h0 * s.z + r0 * (k - (.70 if s.out else .42)); on = abs(q) < .999; anim.croc(s.ani, f, p.x, p.y, P0.z + (L_ - P).normalized().z * s.z - .12 + .25 * max(0, 1 - 2 * abs(q)) - 1.9 * max(0, q) ** 1.8, hd, 4, 2, s=((1.75, .72) if on else 1e-4))
        elif s.kind in ('water', 'bubbles'):
            z = .25; o = s.obj; o.rotation_euler = (0, 0, math.atan2(h.y, h.x) - math.pi / 2); wl = 0.0; w = (1 + q) if s.out else (1 - q)
            if s.kind == 'bubbles': a = tk(f, (s.f1 - 7, 0), (s.f1 - 1, 1, 's')); wl = P.z + .32 - .64 * a if a > 0 else -9; o.scale = (1.6, 1, -1); o.location = (*(P + h * .40)[:2], wl)                       # he reaches the surface: its bright underside comes down over the lens
            else: o.location = (*(P + h * z)[:2], wl); wl = 0.0
            if abs(q) >= .999 or (s.kind == 'water' and P.z > .055): o.location.z = -9                      # lens is out of the water: the sheet is gone
            under = 1.0 if s.kind == 'bubbles' else ss(.10, -.10, P.z)
            for b, x, d, r, z0, v, ph in s.bub:
                k = (z0 + v * (f - s.fc) + .35) % .70 - .35; zz = P.z + k * (1.3 if s.kind == 'water' else 1.5); on = abs(q) < .999 and ((s.kind == 'water' and zz < -.012) or (s.kind == 'bubbles' and (abs(x) * 3 + abs(z0) < 1.9 * (1 + q) + .02))); p = P + h * (d if s.kind == 'bubbles' else z - .02 - .05 * (d - .2)) + rt * (x * (1.4 if s.kind == 'bubbles' else 1) + .006 * math.sin(f * .7 + ph)); b.location = (p.x, p.y, zz); b.scale = (r * (1.9 if s.kind == 'bubbles' else 1) if on else 1e-5,) * 3
            cross = next((g for g in range(int(s.f0), int(s.f1)) if False), None)
            t0 = s.f1 - 6 if s.out else s.f0 + 4                                                          # spray where the lens breaks the surface
            for b, x, d, r, v in s.dr:
                t = f - t0; zz = v * t - .0022 * t * t; p = P + h * d + rt * x * (1 + .03 * t); b.location = (p.x, p.y, zz + .01); b.scale = (r if s.kind == 'water' and 0 < t < 16 and zz > -.01 else 1e-5,) * 3
