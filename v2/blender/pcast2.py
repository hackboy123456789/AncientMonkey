"""Plush cartoon co-stars in the same look as the pigeon: fuzzy feather/plush coat (_feather shader), chunky round
shapes, big glossy eyes with lids, tufts. Both face +X, feet on z=0 at root."""
import math, random
from mathutils import Vector
from rcore import empty, sphere, cone, limb, tube, curve_pts, pbr, emission, key, R
from pcast import _feather


def _eye(name, par, loc, sd, r, iris, lidmat, look_side=1.0):
    W = pbr('eye_white', '#fbfaf6', rough=0.12, spec=0.7)
    IR = pbr(name + '_iris', iris, rough=0.1, spec=0.8)
    PU = pbr('eye_pupil', '#090807', rough=0.05, spec=0.9)
    e = empty(name, loc, par)
    sphere(name + '_w', (0, 0, 0), (r, r * 0.85, r * 1.05), W, e, 18)
    sphere(name + '_i', (r * 0.35, r * 0.45 * sd * look_side, 0), (r * 0.66, r * 0.5, r * 0.7), IR, e, 14)
    sphere(name + '_p', (r * 0.55, r * 0.62 * sd * look_side, 0), (r * 0.4, r * 0.32, r * 0.45), PU, e, 12)
    sphere(name + '_h', (r * 0.75, r * 0.75 * sd * look_side, r * 0.33), (r * 0.16,) * 3, emission('eye_hl', '#ffffff', 6), e, 8)
    sphere(name + '_lid', (0, 0, r * 0.5), (r * 1.09, r * 0.93, r * 0.66), lidmat, e, 18)
    return e


def _tufts(par, spots, mat, rng):
    for k, (loc, r, rx, ry) in enumerate(spots):
        for j in range(3):
            o = cone(f'{par.name}_tf{k}_{j}', r * 0.45, 0.0, r * rng.uniform(1.4, 2.0),
                     tuple(Vector(loc) + Vector((rng.uniform(-0.01, 0.01), rng.uniform(-0.01, 0.01), 0))),
                     mat, par, 6, rot=(rx + rng.uniform(-0.3, 0.3), ry + rng.uniform(-0.3, 0.3), rng.uniform(0, 6.28)))
            o.scale = (1, 0.45, 1)


class PlushRex:
    """Chunky plush T-Rex, ~0.85 m tall: huge head, tiny arms, fuzzy coat with darker back stripes, big hungry eyes."""
    def __init__(self, name='lurker', loc=(0, 0, 0), heading=0, s=1.0):
        rng = random.Random(7)
        self.name = name
        C1 = _feather(name + '_coat', '#6f8a4e')
        C2 = _feather(name + '_coat2', '#4d6436')
        BEL = _feather(name + '_belly', '#d8c79a')
        TOOTH = pbr(name + '_tooth', '#f6f2e6', rough=0.25, spec=0.7)
        GUM = pbr(name + '_mouth', '#9a3440', rough=0.4)
        CLAW = pbr(name + '_claw', '#2a2420', rough=0.3, spec=0.6)
        self.root = empty(name, loc, rot=(0, 0, R(heading)))
        self.root.scale = (s, s, s)
        self.body = empty(name + '_body', (0, 0, 0.42), self.root)
        b = self.body
        limb(name + '_torso', [(-0.3, 0, 0.0), (-0.1, 0, 0.02), (0.1, 0, 0.08), (0.2, 0, 0.18)],
             [(0.17, 0.16), (0.23, 0.22), (0.21, 0.2), (0.13, 0.13)], C1, b, seg=24)
        sphere(name + '_bel', (0.08, 0, -0.02), (0.17, 0.16, 0.16), BEL, b, 20)
        # tail
        limb(name + '_tail', [(-0.28, 0, 0.0), (-0.5, 0, -0.04), (-0.72, 0, -0.1), (-0.9, 0, -0.14)],
             [(0.14, 0.13), (0.09, 0.085), (0.05, 0.05), (0.015, 0.015)], C1, b, seg=18)
        for k in range(5):
            sphere(f'{name}_stripe{k}', (-0.25 + 0.1 * k, 0, 0.19 - 0.01 * k), (0.035, 0.12, 0.03), C2, b, 10)
        # head on a short thick neck
        self.neck = empty(name + '_neck', (0.2, 0, 0.18), b)
        limb(name + '_neckm', [(0, 0, 0), (0.05, 0, 0.1)], [(0.12, 0.115), (0.1, 0.1)], C1, self.neck, seg=18)
        self.head = empty(name + '_head', (0.1, 0, 0.16), self.neck)
        h = self.head
        sphere(name + '_skull', (0, 0, 0), (0.16, 0.13, 0.12), C1, h, 22)
        limb(name + '_muzzle', [(0.05, 0, -0.01), (0.2, 0, -0.03), (0.27, 0, -0.04)], [(0.1, 0.09), (0.075, 0.07), (0.05, 0.05)], C1, h, seg=18)
        sphere(name + '_brow', (0.05, 0, 0.07), (0.1, 0.1, 0.04), C2, h, 14)
        for sd in (1, -1):
            for k in range(7):
                cone(f'{name}_tu{sd}{k}', 0.011, 0.0, 0.03, (0.08 + 0.028 * k, (0.075 - 0.004 * k) * sd, -0.065), TOOTH, h, 6, rot=(R(180), 0, 0))
        self.jaw = empty(name + '_jaw', (0.02, 0, -0.07), h)
        limb(name + '_jawm', [(0, 0, 0), (0.15, 0, -0.01), (0.23, 0, -0.01)], [(0.08, 0.05), (0.06, 0.04), (0.04, 0.03)], BEL, self.jaw, seg=16)
        sphere(name + '_tongue', (0.1, 0, 0.012), (0.1, 0.045, 0.012), GUM, self.jaw, 12)
        for sd in (1, -1):
            for k in range(6):
                cone(f'{name}_tl{sd}{k}', 0.009, 0.0, 0.024, (0.07 + 0.028 * k, (0.05 - 0.003 * k) * sd, 0.01), TOOTH, self.jaw, 6)
        self.eyes = [_eye(f'{name}_eye{sd}', h, (0.06, 0.1 * sd, 0.045), sd, 0.045, '#f2c230', C2) for sd in (1, -1)]
        _tufts(h, [((-0.08, 0, 0.1), 0.05, 0, R(-60)), ((-0.12, 0, 0.06), 0.045, 0, R(-80))], C1, rng)
        _tufts(b, [((-0.2 + 0.08 * k, 0, 0.22 - 0.005 * k), 0.06, 0, R(-70 + 10 * k)) for k in range(5)], C2, rng)
        # tiny arms
        for sd in (1, -1):
            a = empty(f'{name}_arm{sd}', (0.16, 0.14 * sd, 0.02), b)
            limb(a.name + '_m', [(0, 0, 0), (0.05, 0.01 * sd, -0.04), (0.08, 0.01 * sd, -0.05)], [0.03, 0.022, 0.018], C1, a)
            for k, dy in enumerate((-0.008, 0.008)):
                path = curve_pts((0.08, 0.01 * sd + dy, -0.05), (0.1, 0.01 * sd + dy, -0.07), bend=(0.01, 0, 0.005), n=5)
                tube(f'{a.name}_c{k}', [tuple(p) for p in path], [0.006 * (1 - i / 5) + 0.001 for i in range(5)], CLAW, a, seg=6)
        # big drumstick legs
        self.legs = {}
        for sd in (1, -1):
            piv = empty(f'{name}_leg{sd}', (-0.05, 0.13 * sd, -0.05), b)
            limb(piv.name + '_th', [(0, 0, 0.04), (0.02, 0, -0.14)], [0.12, 0.08], C1, piv)
            limb(piv.name + '_sh', [(0.02, 0, -0.14), (-0.02, 0, -0.3), (0.0, 0, -0.36)], [0.055, 0.045, 0.04], C1, piv)
            ft = empty(piv.name + '_ft', (0.0, 0, -0.36), piv)
            for k, a_ in enumerate((-0.35, 0.0, 0.35)):
                limb(f'{ft.name}_toe{k}', [(0, 0, 0), (0.09 * math.cos(a_), 0.09 * math.sin(a_), -0.01)], [0.03, 0.022], C1, ft)
                cone(f'{ft.name}_cl{k}', 0.012, 0.0, 0.03, (0.1 * math.cos(a_), 0.1 * math.sin(a_), -0.01), CLAW, ft, 6, rot=(0, R(90), a_))
            self.legs[sd] = (piv, ft)

    def stand(self, f):
        key(self.body, 'location', f)

    def jawk(self, f, ang=20):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0))

    def place(self, f, loc=None, heading=None):
        if loc is not None:
            key(self.root, 'location', f, loc)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)))


class PlushProto:
    """Plush Protoceratops, ~0.45 m tall: stocky quadruped, parrot beak, big rounded frill, no horns, sleepy-grumpy eyes."""
    def __init__(self, name='proto', loc=(0, 0, 0), heading=0, s=1.0):
        rng = random.Random(11)
        self.name = name
        C1 = _feather(name + '_coat', '#c9925a')
        C2 = _feather(name + '_coat2', '#9a6538')
        FR = _feather(name + '_frill', '#d9734e', sheen=0.6)
        BEAK = pbr(name + '_beak', '#3a3230', rough=0.35, spec=0.5)
        self.root = empty(name, loc, rot=(0, 0, R(heading)))
        self.root.scale = (s, s, s)
        self.body = empty(name + '_body', (0, 0, 0.26), self.root)
        b = self.body
        limb(name + '_torso', [(-0.25, 0, 0.0), (-0.08, 0, 0.04), (0.1, 0, 0.03), (0.2, 0, 0.0)],
             [(0.13, 0.12), (0.18, 0.17), (0.17, 0.16), (0.11, 0.11)], C1, b, seg=24)
        limb(name + '_tail', [(-0.24, 0, 0.0), (-0.42, 0, -0.04), (-0.58, 0, -0.1)], [(0.1, 0.09), (0.06, 0.06), (0.015, 0.015)], C1, b, seg=16)
        for k in range(4):
            sphere(f'{name}_sp{k}', (-0.2 + 0.11 * k, 0, 0.18), (0.04, 0.1, 0.025), C2, b, 10)
        self.head = empty(name + '_head', (0.24, 0, 0.04), b)
        h = self.head
        sphere(name + '_skull', (0.05, 0, 0), (0.12, 0.1, 0.1), C1, h, 22)
        limb(name + '_muzzle', [(0.1, 0, -0.02), (0.2, 0, -0.04)], [(0.07, 0.065), (0.045, 0.04)], C1, h, seg=14)
        cone(name + '_beak', 0.035, 0.0, 0.07, (0.22, 0, -0.045), BEAK, h, 10, rot=(0, R(115), 0))
        sphere(name + '_frill', (-0.06, 0, 0.09), (0.05, 0.2, 0.17), FR, h, 22, rot=(0, R(-25), 0))
        sphere(name + '_frillrim', (-0.075, 0, 0.095), (0.035, 0.215, 0.185), C2, h, 22, rot=(0, R(-25), 0))
        self.eyes = [_eye(f'{name}_eye{sd}', h, (0.09, 0.075 * sd, 0.035), sd, 0.035, '#8fcf4a', C2) for sd in (1, -1)]
        _tufts(h, [((0.02, 0, 0.09), 0.03, 0, R(-40))], C1, rng)
        self.legs = {}
        for sd in (1, -1):
            for fx in (0.12, -0.15):
                piv = empty(f'{name}_leg{sd}{fx}', (fx, 0.11 * sd, -0.04), b)
                limb(piv.name + '_m', [(0, 0, 0.02), (0.01, 0, -0.12), (0.02, 0, -0.22)], [0.065, 0.05, 0.045], C1, piv)
                sphere(piv.name + '_ft', (0.035, 0, -0.215), (0.06, 0.05, 0.025), C2, piv, 12)
                self.legs[(sd, fx)] = piv

    def stand(self, f):
        key(self.body, 'location', f)

    def place(self, f, loc=None, heading=None):
        if loc is not None:
            key(self.root, 'location', f, loc)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)))

    def walk(self, f0, f1, period=16, amp=20):
        q = max(2, period // 4)
        for (sd, fx), piv in self.legs.items():
            ph = (0.0 if sd == 1 else 0.5) + (0.25 if fx < 0 else 0)
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                key(piv, 'rotation_euler', f, (0, R(-amp * math.sin(t * math.tau)), 0))
