"""Accessories and costumes for the realistic cast (rcast.TRex, tcast.Theri), plus optional cartoon eyes."""
import math
from mathutils import Vector
from rcore import empty, sphere, cone, box, tube, limb, curve_pts, pbr, emission, R


def _m(name, col, rough=0.5, spec=0.4, metal=0.0):
    return pbr(name, col, rough=rough, spec=spec, metal=metal)


# ---------------------------------------------------------------- faces
def cartoon_eyes_rex(r, size=0.2):
    """Big googly eyes on a TRex head (hides the realistic eyes)."""
    h = r.head
    for o in list(h.children):
        if '_eye' in o.name or '_pup' in o.name:
            o.hide_render = True
    W = _m('eye_white', '#f4f1ea', rough=0.15, spec=0.6)
    P = _m('eye_pupil', '#0a0806', rough=0.05, spec=0.9)
    out = []
    for sd in (1, -1):
        e = empty(f'{r.root.name}_ceye{sd}', (0.55, (0.42 + size * 0.35) * sd, 0.38), h)
        sphere(e.name + '_w', (0, 0, 0), (size * 0.9, size * 0.75, size), W, e, 20)
        sphere(e.name + '_p', (size * 0.35, size * 0.5 * sd, 0.02), (size * 0.45,) * 3, P, e, 16)
        sphere(e.name + '_h', (size * 0.55, size * 0.65 * sd, size * 0.22), (size * 0.12,) * 3, emission('eye_hl', '#ffffff', 6), e, 8)
        out.append(e)
    r.ceyes = out
    return out


def cartoon_eyes_theri(t, size=0.1):
    h = t.head
    for o in list(h.children):
        if '_eye' in o.name or '_hl' in o.name:
            o.hide_render = True
    W = _m('eye_white', '#f4f1ea', rough=0.15, spec=0.6)
    P = _m('eye_pupil', '#0a0806', rough=0.05, spec=0.9)
    out = []
    for sd in (1, -1):
        e = empty(f'{t.name}_ceye{sd}', (0.1, (0.15 + size * 0.4) * sd, 0.12), h)
        sphere(e.name + '_w', (0, 0, 0), (size * 0.9, size * 0.8, size), W, e, 18)
        sphere(e.name + '_p', (size * 0.4, size * 0.45 * sd, 0.0), (size * 0.45,) * 3, P, e, 14)
        sphere(e.name + '_h', (size * 0.6, size * 0.6 * sd, size * 0.25), (size * 0.12,) * 3, emission('eye_hl', '#ffffff', 6), e, 8)
        out.append(e)
    t.ceyes = out
    return out


# ---------------------------------------------------------------- Mom / Dad / Kid / Tarbo
def lipstick(r, col='#c4143a'):
    """Thin lipstick line along the front of the mouth only (subtle)."""
    L = _m('lipstick', col, rough=0.18, spec=0.8)
    h = r.head
    for sd in (1, -1):
        up = [(1.0 + 0.1 * k, (0.37 - 0.022 * k) * sd, -0.30 - 0.012 * k) for k in range(9)]
        tube(f'{r.root.name}_lipU{sd}', up, [0.03 - 0.0015 * k for k in range(9)], L, h, seg=8)
        lo = [(1.0 + 0.09 * k, (0.3 - 0.016 * k) * sd, 0.0 - 0.01 * k) for k in range(9)]
        tube(f'{r.root.name}_lipL{sd}', lo, [0.028 - 0.0015 * k for k in range(9)], L, r.jaw, seg=8)
    return r


def lashes(r):
    K = _m('lash', '#0b0b0b', rough=0.4)
    eyes = getattr(r, 'ceyes', None)
    for sd in (1, -1):
        base = Vector((0.55, 0.45 * sd, 0.42)) if not eyes else Vector(eyes[0 if sd == 1 else 1].location) + Vector((0, 0, 0.17))
        for k in range(4):
            cone(f'{r.root.name}_lash{sd}{k}', 0.02, 0.0, 0.18, tuple(base + Vector((-0.08 + k * 0.06, 0.02 * sd, 0))), K, r.head, 6,
                 rot=(R(-35 * sd), R(-30 + k * 15), 0))
    return r


def pearls(r, n=16):
    P = _m('pearl', '#f6f1e6', rough=0.08, spec=0.9)
    nk = r.neck
    for i in range(n):
        a = i / n * math.tau
        sphere(f'{r.root.name}_pearl{i}', (-0.25 + 0.15 * math.cos(a), 0.62 * math.sin(a), -0.15 + 0.5 * math.cos(a)), (0.075,) * 3, P, nk, 12)
    return r


def curlers(r):
    cols = ['#ff8fc7', '#8fd3ff', '#ffe066']
    for i, (x, y) in enumerate([(-0.1, 0.2), (-0.1, -0.2), (0.25, 0.0), (-0.4, 0.0)]):
        cone(f'{r.root.name}_curl{i}', 0.11, 0.11, 0.36, (x, y + 0.18, 0.55), _m('curler' + str(i % 3), cols[i % 3], rough=0.35), r.head, 14,
             rot=(R(90), 0, 0))
    return r


def tie(r, col='#b3122b'):
    T = _m('tie', col, rough=0.45)
    b = r.body
    box(r.root.name + '_knot', (0.25, 0.28, 0.22), (2.55, 0, 4.0), T, b, rot=(0, R(-40), 0))
    cone(r.root.name + '_tie', 0.25, 0.06, 1.1, (2.35, 0, 2.95), T, b, 4, rot=(0, R(-25), R(45)))
    return r


def cap(r, col='#2b62d8', backwards=True):
    C = _m('cap', col, rough=0.7)
    sphere(r.root.name + '_capdome', (0.35, 0, 0.42), (0.55, 0.5, 0.28), C, r.head, 18)
    box(r.root.name + '_brim', (0.55, 0.48, 0.04), (-0.35 if backwards else 1.05, 0, 0.45), C, r.head)
    return r


def shades(r):
    S = _m('shades', '#0b0b0d', rough=0.05, spec=1.0, metal=0.3)
    eyes = getattr(r, 'ceyes', None)
    for sd in (1, -1):
        p = (0.6, 0.47 * sd, 0.36) if not eyes else tuple(Vector(eyes[0 if sd == 1 else 1].location) + Vector((0.12, 0.05 * sd, 0)))
        box(f'{r.root.name}_lens{sd}', (0.12, 0.34, 0.2), p, S, r.head)
    box(r.root.name + '_bridge', (0.06, 0.6, 0.05), (0.7, 0, 0.42), S, r.head)
    return r


# ---------------------------------------------------------------- Theri costumes
def turtle_shell(t):
    G = _m('shell', '#3f6b2e', rough=0.55)
    G2 = _m('shell2', '#2a4a1f', rough=0.6)
    sh = empty(t.name + '_shell', (0.3, 0, 3.4), t.body)
    sphere(sh.name + '_dome', (0, 0, 0), (1.55, 1.3, 1.1), G, sh, 30, rot=(0, R(-25), 0))
    for i, (x, y, z) in enumerate([(0.0, 0, 1.05), (-0.8, 0, 0.75), (0.75, 0, 0.8), (-0.2, 0.8, 0.7), (-0.2, -0.8, 0.7), (0.6, 0.7, 0.55), (0.6, -0.7, 0.55)]):
        n = Vector((x, y, z)).normalized()
        sphere(f'{sh.name}_sc{i}', tuple(Vector((x, y, z)) * 1.0), (0.38, 0.38, 0.06), G2, sh, 6,
               rot=(math.atan2(-n.y, n.z), math.atan2(n.x, n.z), 0))
    return sh


def chef_hat(t):
    Wm = _m('chef', '#f7f7f5', rough=0.8)
    hat = empty(t.name + '_chef', (0.0, 0, 0.17), t.head)
    cone(hat.name + '_band', 0.16, 0.16, 0.14, (0, 0, 0), Wm, hat, 18)
    for i, (x, y) in enumerate([(0, 0), (0.09, 0.09), (-0.09, 0.09), (0.09, -0.09), (-0.09, -0.09)]):
        sphere(f'{hat.name}_puff{i}', (x, y, 0.26), (0.14, 0.14, 0.13), Wm, hat, 14)
    return hat


def disguise(t):
    K = _m('rim', '#0b0b0b', rough=0.3)
    N = _m('fnose', '#d98a74', rough=0.5)
    g = empty(t.name + '_disg', (0, 0, 0), t.head)
    for sd in (1, -1):
        tube(f'{g.name}_rim{sd}', [(0.22, 0.12 * sd + 0.07 * math.cos(a), 0.1 + 0.07 * math.sin(a)) for a in [k / 16 * math.tau for k in range(17)]],
             [0.012] * 17, K, g, seg=6, cap=False)
    box(g.name + '_br', (0.02, 0.12, 0.015), (0.24, 0, 0.12), K, g)
    sphere(g.name + '_nose', (0.33, 0, 0.0), (0.08, 0.06, 0.06), N, g, 12)
    for sd in (1, -1):
        sphere(f'{g.name}_st{sd}', (0.33, 0.07 * sd, -0.07), (0.04, 0.09, 0.025), _m('stache', '#2e1d10', rough=0.9), g, 10)
    return g


def cape(t, col='#b3122b'):
    C = _m('cape', col, rough=0.6)
    c = empty(t.name + '_cape', (1.6, 0, 4.0), t.body)
    cone(c.name + '_cloth', 0.45, 1.3, 2.6, (-1.0, 0, -2.6), C, c, 16, rot=(0, R(-18), 0))
    return c
