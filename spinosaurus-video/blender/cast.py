"""Characters + props + environments."""
import math, random
from mathutils import Vector, Euler
from core import *
from core import _mesh_obj
import bmesh

R = math.radians


# ================================================================ eyes
class Eye:
    def __init__(self, name, parent, loc, direction, r=0.26, skin_mat=None, ink=0.025):
        d = Vector(direction).normalized()
        self.piv = empty(name, loc, parent)
        self.piv.rotation_mode = 'QUATERNION'
        self.piv.rotation_quaternion = d.to_track_quat('X', 'Z')
        self.white = sphere(name + '_w', (0, 0, 0), (r, r, r), toon('eyewhite', '#f6f3ea', thresh=0.05), self.piv, ink)
        self.gaze = empty(name + '_gaze', (0, 0, 0), self.piv)
        self.pupil = sphere(name + '_p', (r * 0.82, 0, 0), (r * 0.25, r * 0.5, r * 0.5), flat('pupil', '#0d0b10'), self.gaze, 0)
        self.lid = dome(name + '_lid', r * 1.08, skin_mat, self.piv, ink=ink)
        self.lid.rotation_euler = (0, R(-100), 0)
        self.r = r

    def lidk(self, f, ang, ip='BEZIER'):
        key(self.lid, 'rotation_euler', f, (0, R(ang), 0), ip)

    def look(self, f, yaw=0, pitch=0, ip='BEZIER'):
        key(self.gaze, 'rotation_euler', f, (0, R(-pitch), R(yaw)), ip)

    def blink(self, f, base=-100):
        self.lidk(f - 1, base)
        self.lidk(f + 1, 92, 'LINEAR')
        self.lidk(f + 3, 92)
        self.lidk(f + 5, base)

    def pupil_size(self, f, s):
        r = self.r
        key(self.pupil, 'scale', f, (s, s, s))


class Eyes:
    def __init__(self, eyes):
        self.e = eyes

    def __getattr__(self, n):
        def fn(*a, **k):
            for e in self.e:
                getattr(e, n)(*a, **k)
        return fn


def blinks(eyes, f0, f1, seed=1, every=(30, 70), base=-100):
    rnd = random.Random(seed)
    f = f0 + rnd.randint(8, 30)
    while f < f1 - 6:
        eyes.blink(f, base)
        f += rnd.randint(*every)


# ================================================================ dinosaurs
class Dino:
    """Cartoon theropod facing +X. kind: 'spino', 'carch', 'prey', 'skeleton'."""

    def __init__(self, name, kind='spino', color='#6f9a4a', sail='#e0703a', loc=(0, 0, 0), heading=0, scale=1.0,
                 leg=1.0, quad=False, fin=False, teeth=True):
        self.name = name
        self.kind = kind
        S = scale
        bone = kind == 'skeleton'
        self.mat = mat = toon(name + '_skin', color)
        dark = toon(name + '_dark', color if bone else _shade(color, 0.72))
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body_piv = empty(name + '_bodypiv', (0, 0, 0), self.root)
        b = self.body_piv
        ink = 0.045
        lh = leg  # leg length factor (1 = tiny spino legs)
        hip_z = 1.25 * lh + 0.9 if kind != 'prey' else 1.4
        if kind == 'carch':
            hip_z = 3.2
        self.hip_z = hip_z
        z = hip_z
        if kind in ('spino', 'skeleton'):
            pts = [(-3.0, 0, z + .1), (-1.2, 0, z + .3), (0.6, 0, z + .45), (1.8, 0, z + 1.1), (2.6, 0, z + 1.9)]
            rad = [0.95, 1.15, 1.0, 0.62, 0.48]
            self.neck_end = Vector((2.6, 0, z + 1.9))
        elif kind == 'carch':
            pts = [(-2.6, 0, z), (-1.0, 0, z + .15), (0.6, 0, z + .3), (1.5, 0, z + 1.0), (2.1, 0, z + 1.7)]
            rad = [1.0, 1.2, 1.05, 0.75, 0.7]
            self.neck_end = Vector((2.1, 0, z + 1.7))
        else:  # prey: small biped
            pts = [(-0.8, 0, z), (0.2, 0, z + .1), (0.8, 0, z + .6), (1.1, 0, z + 1.2)]
            rad = [0.42, 0.5, 0.3, 0.26]
            self.neck_end = Vector((1.1, 0, z + 1.2))
        self.body = skin(name + '_body', pts, rad, mat, b, ink=ink)
        hip = Vector(pts[0])
        # ---- tail (two segments)
        tl = 1.0 if kind != 'prey' else 0.45
        self.tail1 = empty(name + '_t1', hip, b)
        t1 = skin(name + '_tail1', [(0, 0, 0), (-2.6 * tl, 0, -0.25 * tl)], [rad[0] * .98, rad[0] * .55], mat, self.tail1, ink=ink)
        self.tail2 = empty(name + '_t2', (-2.6 * tl, 0, -0.25 * tl), self.tail1)
        t2 = skin(name + '_tail2', [(0, 0, 0), (-2.2 * tl, 0, -0.25 * tl), (-4.0 * tl, 0, -0.35 * tl)],
                  [rad[0] * .55, rad[0] * .28, 0.06], mat, self.tail2, ink=ink)
        self.fin = None
        if fin or kind == 'spino':
            self.fin = sphere(name + '_fin', (-2.0 * tl, 0, 0.0), (2.0, 0.07, 0.75), toon(name + '_sailm', sail), self.tail2, ink * .8)
            if not fin:
                self.fin.scale = (1, 1, 0.0001)
        # ---- head
        ne = self.neck_end
        self.head = empty(name + '_head', ne, b)
        if kind in ('spino', 'skeleton'):
            hp = [(0, 0, 0), (0.9, 0, 0.15), (2.0, 0, -0.1), (3.1, 0, -0.35), (3.5, 0, -0.3)]
            hr = [0.5, 0.48, 0.28, 0.2, 0.26]
            jp = [(0, 0, 0), (1.5, 0, -0.32), (2.9, 0, -0.5)]
            jr = [0.32, 0.18, 0.14]
            jaw_at = (0.5, 0, -0.32)
            eye_at, eye_r = (0.75, 0.32, 0.42), 0.27
        elif kind == 'carch':
            hp = [(0, 0, 0), (0.8, 0, 0.3), (1.9, 0, 0.1), (2.6, 0, -0.15)]
            hr = [0.7, 0.75, 0.55, 0.4]
            jp = [(0, 0, 0), (1.2, 0, -0.35), (2.2, 0, -0.45)]
            jr = [0.5, 0.36, 0.26]
            jaw_at = (0.4, 0, -0.45)
            eye_at, eye_r = (0.8, 0.45, 0.75), 0.3
        else:
            hp = [(0, 0, 0), (0.45, 0, 0.1), (0.95, 0, 0.0)]
            hr = [0.28, 0.3, 0.16]
            jp = [(0, 0, 0), (0.7, 0, -0.08)]
            jr = [0.16, 0.1]
            jaw_at = (0.15, 0, -0.14)
            eye_at, eye_r = (0.4, 0.2, 0.22), 0.14
        self.skull = skin(name + '_skull', hp, hr, mat, self.head, ink=ink)
        self.jaw = empty(name + '_jawp', jaw_at, self.head)
        self.jawm = skin(name + '_jaw', jp, jr, dark if not bone else mat, self.jaw, ink=ink * .8)
        self.teeth = []
        if teeth and kind != 'prey':
            tm = toon('tooth', '#fbf6e8', thresh=0.08)
            n = 7
            for i in range(n):
                u = (i + 0.5) / n
                if kind == 'carch':
                    x, zt, sz = 0.5 + u * 1.7, -0.36 - u * 0.05, 0.16
                    zj = -0.2 - u * 0.1
                else:
                    x, zt, sz = 0.9 + u * 2.3, -0.28 - u * 0.2, 0.12
                    zj = -0.18 - u * 0.15
                for side in (-1, 1):
                    w = 0.17 if kind != 'carch' else 0.3
                    self.teeth.append(cyl(f'{name}_tu{i}{side}', sz * .45, 0.0, sz, (x, side * w, zt + 0.12), tm, self.head, 0, 6, rot=(math.pi, 0, 0)))
                    self.teeth.append(cyl(f'{name}_tl{i}{side}', sz * .4, 0.0, sz * .9, (x - .2, side * w * .9, zj + .1), tm, self.jaw, 0, 6))
        # nostril
        if kind in ('spino',):
            sphere(name + '_nos', (1.9, 0.17, 0.12), (0.12, 0.05, 0.06), flat('pupil', '#0d0b10'), self.head, 0)
            sphere(name + '_nos2', (1.9, -0.17, 0.12), (0.12, 0.05, 0.06), flat('pupil', '#0d0b10'), self.head, 0)
        # eyes
        self.eyes = None
        if not bone:
            ex, ey, ez = eye_at
            eL = Eye(name + '_eL', self.head, (ex, ey, ez), (0.35, 0.9, 0.25), eye_r, mat)
            eR = Eye(name + '_eR', self.head, (ex, -ey, ez), (0.35, -0.9, 0.25), eye_r, mat)
            self.eyes = Eyes([eL, eR])
            self.eL, self.eR = eL, eR
        else:
            for s in (1, -1):
                sphere(name + f'_sock{s}', (eye_at[0], s * eye_at[1] * .9, eye_at[2]), (.2, .12, .17), flat('socket', '#3b3226'), self.head, 0)
        # ---- sail
        self.sail = None
        if kind in ('spino', 'skeleton'):
            self.sail = self._sail(name, b, z, sail if not bone else color, bone)
        # ---- legs
        self.legs = []
        lx = hip.x + 0.3 if kind != 'prey' else -0.4
        for side in (1, -1):
            sy = side * (0.75 if kind != 'prey' else 0.32)
            piv = empty(f'{name}_leg{side}', (lx, sy, z - 0.2), b)
            if kind == 'prey':
                L = 1.2
                lp = [(0, 0, 0), (0.25, 0, -L * .5), (-0.05, 0, -L)]
                lr = [0.28, 0.16, 0.1]
                foot = (0.15, 0, -L - 0.07)
                fs = (0.28, 0.14, 0.08)
            else:
                L = (z - 0.2) - 0.12
                lp = [(0, 0, 0), (0.45 * lh, 0, -L * .5), (0.0, 0, -L)]
                lr = [0.6 if kind == 'spino' else .7, 0.38, 0.24] if not bone else [0.3, 0.18, 0.14]
                foot = (0.35, 0, -L - 0.02)
                fs = (0.62, 0.38, 0.15)
            skin(f'{name}_legm{side}', lp, lr, dark if not bone else mat, piv, ink=ink)
            sphere(f'{name}_foot{side}', foot, fs, dark if not bone else mat, piv, ink * .8)
            self.legs.append(piv)
        # ---- arms
        self.arms = []
        ax = pts[2][0] + 0.2
        az = pts[2][2] - 0.2
        for side in (1, -1):
            sy = side * (rad[2] * 0.75)
            piv = empty(f'{name}_arm{side}', (ax, sy, az), b)
            if quad:
                la = az - 0.1
                ap = [(0, 0, 0), (0.25, 0, -la * .5), (0.1, 0, -la)]
                ar = [0.38, 0.26, 0.18]
                sphere(f'{name}_hand{side}', (0.3, 0, -la), (0.4, 0.28, 0.12), dark, piv, ink * .8)
            else:
                k = 1.0 if kind != 'prey' else 0.4
                ap = [(0, 0, 0), (0.5 * k, 0, -0.75 * k), (1.1 * k, 0, -0.6 * k)]
                ar = [0.28 * k, 0.18 * k, 0.12 * k] if not bone else [.14, .1, .08]
            skin(f'{name}_armm{side}', ap, ar, dark if not bone else mat, piv, ink=ink * .8)
            self.arms.append(piv)
        if quad:
            self.body_piv.rotation_euler = (0, R(8), 0)
        # extras
        self.props = {}

    def _sail(self, name, parent, z, color, bone):
        """Fan-shaped sail along the back."""
        x0, x1, H = -2.8, 1.0, 3.0
        cols = 14
        bm = bmesh.new()
        rows = 4
        grid = []
        for i in range(cols + 1):
            u = i / cols
            x = x0 + (x1 - x0) * u
            h = H * (math.sin(math.pi * min(max(u * 1.05, 0), 1)) ** 0.75) + 0.15
            hb = z + 0.6 + 0.35 * math.sin(math.pi * u)
            col = []
            for j in range(rows + 1):
                v = j / rows
                col.append(bm.verts.new((x - 0.25 * v * (u - 0.5), 0, hb + h * v)))
            grid.append(col)
        for i in range(cols):
            for j in range(rows):
                bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        if bone:
            mat = toon(name + '_sailbone', color)
        else:
            mat = toon(name + '_sailm', (color, _shade(color, 0.78)), tex=('stripesX', 3.2))
        o = _mesh_obj(name + '_sail', bm, mat, parent)
        so = o.modifiers.new('thick', 'SOLIDIFY')
        so.thickness = 0.12
        so.offset = 0
        outline(o, 0.04)
        if bone:
            o.modifiers.new('wire', 'WIREFRAME').thickness = 0.12
        return o

    # ------------------------------------------------ animation helpers
    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def head_rot(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.head, 'rotation_euler', f, (R(roll), R(-pitch), R(yaw)), ip)

    def jawk(self, f, ang, ip='BEZIER'):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0), ip)

    def chomp(self, f, n=3, period=6, ang=25):
        for i in range(n):
            self.jawk(f + i * period, 0)
            self.jawk(f + i * period + period // 2, ang)
        self.jawk(f + n * period, 0)

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body_piv, 'rotation_euler', f, (R(roll), R(-pitch), R(yaw)), ip)

    def tail_wag(self, f0, f1, period=24, amp=12, phase=0):
        f = f0
        i = 0
        while f <= f1:
            s = math.sin(phase + i * math.pi)
            key(self.tail1, 'rotation_euler', f, (0, 0, R(amp * 0.5 * s)))
            key(self.tail2, 'rotation_euler', f + period // 6, (0, 0, R(amp * s)))
            f += period // 2
            i += 1

    def walk(self, f0, f1, period=16, amp=28, bob=0.08, arm=10):
        f = f0
        i = 0
        bz = self.body_piv.location.z
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            key(self.legs[0], 'rotation_euler', f, (0, R(amp * s), 0))
            key(self.legs[1], 'rotation_euler', f, (0, R(-amp * s), 0))
            key(self.arms[0], 'rotation_euler', f, (0, R(arm * s), 0))
            key(self.arms[1], 'rotation_euler', f, (0, R(-arm * s), 0))
            key(self.body_piv, 'location', f, (0, 0, bz))
            key(self.body_piv, 'location', f + period // 4, (0, 0, bz + bob))
            f += period // 2
            i += 1
        for l in self.legs + self.arms:
            key(l, 'rotation_euler', f, (0, 0, 0))
        key(self.body_piv, 'location', f, (0, 0, bz))

    def stand(self, f):
        for l in self.legs + self.arms:
            key(l, 'rotation_euler', f, (0, 0, 0))

    def breathe(self, f0, f1, period=48, amt=0.02):
        f = f0
        i = 0
        while f <= f1:
            s = 1 + (amt if i % 2 else 0)
            key(self.body, 'scale', f, (1, s, s))
            f += period // 2
            i += 1

    def fin_on(self, f, dur=8):
        if self.fin:
            key(self.fin, 'scale', f, (1, 1, 0.0001))
            key(self.fin, 'scale', f + dur * 0.6, (1, 1, 1.25))
            key(self.fin, 'scale', f + dur, (1, 1, 1))

    def fin_show(self):
        if self.fin:
            self.fin.scale = (1, 1, 1)


def _shade(h, k):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return '#' + ''.join(f'{int(x * k):02x}' for x in c)


# ================================================================ people
class Person:
    def __init__(self, name, loc=(0, 0, 0), heading=0, coat='#f2efe6', pants='#3d4a63', skin_c='#f0c49a', hair='#4a2f1f',
                 moustache=False, glasses=False, hat=None, height=1.0, belly=1.0):
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (height, height, height)
        sm = toon(name + '_skin', skin_c)
        cm = toon(name + '_coat', coat)
        pm = toon(name + '_pants', pants)
        self.body_piv = empty(name + '_bp', (0, 0, 0), self.root)
        b = self.body_piv
        self.legs = []
        for s in (1, -1):
            lp = empty(f'{name}_leg{s}', (0, s * 0.13, 0.85), b)
            cyl(f'{name}_legm{s}', 0.08, 0.07, 0.8, (0, 0, -0.82), pm, lp, 0.025)
            sphere(f'{name}_shoe{s}', (0.07, 0, -0.84), (0.15, 0.09, 0.07), toon('shoe', '#2b2220'), lp, 0.02)
            self.legs.append(lp)
        self.torso = skin(name + '_torso', [(0, 0, 0.8), (0, 0, 1.15), (0, 0, 1.45)], [0.24 * belly, 0.26 * belly, 0.2], cm, b, ink=0.025)
        self.head = empty(name + '_head', (0, 0, 1.55), b)
        sphere(name + '_skull', (0, 0, 0.25), (0.26, 0.24, 0.3), sm, self.head, 0.022)
        sphere(name + '_nose', (0.25, 0, 0.2), (0.07, 0.07, 0.07), toon(name + '_nosem', _shade(skin_c, 0.9)), self.head, 0.015)
        self.eyes = []
        for s in (1, -1):
            e = sphere(f'{name}_eye{s}', (0.22, s * 0.09, 0.3), (0.03, 0.035, 0.05), flat('pupil', '#0d0b10'), self.head, 0)
            self.eyes.append(e)
        if hair:
            sphere(name + '_hair', (-0.03, 0, 0.36), (0.25, 0.25, 0.2), toon(name + '_hairm', hair), self.head, 0.02)
        if moustache:
            for s in (1, -1):
                sphere(f'{name}_mou{s}', (0.25, s * 0.07, 0.13), (0.04, 0.09, 0.035), toon('moustache', '#2a1a12'), self.head, 0.012,
                       rot=(R(-20 * s), 0, 0))
        if glasses:
            gm = toon('glasses', '#222222')
            for s in (1, -1):
                o = cyl(f'{name}_gl{s}', 0.065, 0.065, 0.01, (0.255, s * 0.095, 0.3), flat('lens', '#cfe3ee'), self.head, 0.012, 12,
                        rot=(0, R(90), 0), base=False)
        if hat == 'helmet':
            hm = toon('pith', '#d9c79a')
            sphere(name + '_hat', (0, 0, 0.45), (0.3, 0.3, 0.2), hm, self.head, 0.02)
            cyl(name + '_brim', 0.45, 0.45, 0.03, (0, 0, 0.42), hm, self.head, 0.02, 20)
        elif hat == 'top':
            hm = toon('tophat', '#26232a')
            cyl(name + '_hat', 0.18, 0.18, 0.35, (0, 0, 0.5), hm, self.head, 0.02, 16)
            cyl(name + '_brim', 0.3, 0.3, 0.025, (0, 0, 0.5), hm, self.head, 0.02, 16)
        self.arms = []
        for s in (1, -1):
            ap = empty(f'{name}_arm{s}', (0, s * 0.27, 1.38), b)
            cyl(f'{name}_armm{s}', 0.06, 0.05, 0.62, (0, 0, 0), cm, ap, 0.022, rot=(math.pi, 0, 0))
            sphere(f'{name}_hand{s}', (0, 0, -0.64), (0.07, 0.07, 0.07), sm, ap, 0.015)
            ap.rotation_euler = (R(-8 * s), 0, 0)
            self.arms.append(ap)

    def arm(self, f, side, raise_side=0, forward=0, ip='BEZIER'):
        """side 0=left(+y) 1=right(-y). raise_side: degrees outward, forward: degrees forward."""
        s = 1 if side == 0 else -1
        key(self.arms[side], 'rotation_euler', f, (R(-raise_side * s), R(-forward), 0), ip)

    def head_rot(self, f, yaw=0, pitch=0, roll=0, ip='BEZIER'):
        key(self.head, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def walk(self, f0, f1, period=14, amp=25):
        f = f0
        i = 0
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            key(self.legs[0], 'rotation_euler', f, (0, R(amp * s), 0))
            key(self.legs[1], 'rotation_euler', f, (0, R(-amp * s), 0))
            key(self.body_piv, 'location', f, (0, 0, 0))
            key(self.body_piv, 'location', f + period // 4, (0, 0, 0.04))
            f += period // 2
            i += 1
        for l in self.legs:
            key(l, 'rotation_euler', f, (0, 0, 0))

    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def blinks(self, f0, f1, seed=3):
        rnd = random.Random(seed)
        f = f0 + rnd.randint(5, 30)
        while f < f1 - 5:
            for e in self.eyes:
                s = e.scale.copy()
                key(e, 'scale', f - 1, tuple(s))
                key(e, 'scale', f + 1, (s.x, s.y, 0.1), 'LINEAR')
                key(e, 'scale', f + 3, tuple(s))
            f += rnd.randint(36, 80)


# ================================================================ fish / animals / props
def fish(name, loc=(0, 0, 0), length=1.0, color='#e8a33c', parent=None, saw=False):
    root = empty(name, loc, parent)
    m = toon(name + '_m', color)
    L = length
    sphere(name + '_body', (0, 0, 0), (0.5 * L, 0.16 * L, 0.24 * L), m, root, 0.02 * L + 0.01)
    tail = empty(name + '_tailp', (-0.45 * L, 0, 0), root)
    sphere(name + '_tail', (-0.15 * L, 0, 0), (0.18 * L, 0.03 * L, 0.2 * L), toon(name + '_m2', _shade(color, 0.8)), tail, 0.015 * L + .01)
    for s in (1, -1):
        sphere(f'{name}_eye{s}', (0.3 * L, s * 0.12 * L, 0.06 * L), (0.06 * L,) * 3, toon('eyewhite', '#f6f3ea', thresh=0.05), root, 0.008 * L)
        sphere(f'{name}_pup{s}', (0.33 * L, s * 0.16 * L, 0.06 * L), (0.03 * L,) * 3, flat('pupil', '#0d0b10'), root, 0)
    if saw:
        sm = toon(name + '_saw', '#b9a98a')
        box(name + '_sawb', (0.9 * L, 0.12 * L, 0.04 * L), (0.9 * L, 0, 0), sm, root, 0.01 * L)
        for i in range(8):
            for s in (1, -1):
                cyl(f'{name}_st{i}{s}', 0.025 * L, 0, 0.08 * L, (0.55 * L + i * 0.1 * L, s * 0.06 * L, 0), toon('tooth', '#fbf6e8'), root, 0, 5,
                    rot=(R(-90 * s), 0, 0), base=True)
    return root, tail


def fish_swim(tail, f0, f1, period=8, amp=25):
    f, i = f0, 0
    while f <= f1:
        key(tail, 'rotation_euler', f, (0, 0, R(amp * (1 if i % 2 else -1))))
        f += period // 2
        i += 1


def palm(name, loc, h=7.0, lean=8, rot=0, seed=0):
    rnd = random.Random(seed)
    root = empty(name, loc)
    root.rotation_euler = (0, R(lean), R(rot))
    trunk = toon('trunk', ('#9b7650', '#7d5c3c'), tex=('ringsZ', 6.0))
    pts = [(0, 0, 0), (0.15, 0, h * .35), (0.45, 0, h * .7), (0.9, 0, h)]
    skin(name + '_trunk', pts, [0.3, 0.24, 0.2, 0.17], trunk, root, ink=0.05, sub=1)
    leaf = toon('leaf', '#4f9a3c')
    top = Vector(pts[-1])
    for i in range(7):
        a = i / 7 * math.tau + rnd.random() * 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        p = [top, top + d * 1.6 + Vector((0, 0, 0.6)), top + d * 3.0 + Vector((0, 0, -0.2)), top + d * 3.8 + Vector((0, 0, -1.2))]
        skin(f'{name}_leaf{i}', [tuple(x - top) for x in p], [(0.15, 0.5), (0.18, 0.55), (0.1, 0.4), 0.04], leaf, root, loc=top, ink=0.04, sub=1)
    for i in range(3):
        sphere(f'{name}_nut{i}', top + Vector((0.25 * math.cos(i * 2.1), 0.25 * math.sin(i * 2.1), -0.3)), (.2, .2, .22), toon('nut', '#6b4a2a'), root, 0.02, 10)
    return root


def bush(name, loc, s=1.0, color='#5aa042', seed=0):
    rnd = random.Random(seed)
    root = empty(name, loc)
    m = toon('bush' + color, color)
    for i in range(4):
        sphere(f'{name}_{i}', (rnd.uniform(-.6, .6) * s, rnd.uniform(-.6, .6) * s, (0.5 + rnd.uniform(0, .4)) * s),
               (s * rnd.uniform(.6, .9),) * 3, m, root, 0.04, 12)
    return root


def rock(name, loc, s=1.0, color='#a89a84'):
    return sphere(name, loc, (s * 1.2, s, s * 0.7), toon('rock', color), None, 0.04, 8)


def cloud(name, loc, s=1.0):
    root = empty(name, loc)
    m = toon('cloud', '#ffffff', thresh=0.02, shadow_tint=(0.88, 0.9, 0.98, 1))
    for i, (x, z, r) in enumerate([(-1.6, 0, 1.0), (0, 0.4, 1.5), (1.5, 0.1, 1.1), (0.6, -0.3, 1.0), (-0.7, -0.3, 0.9)]):
        sphere(f'{name}_{i}', (x * s, 0, z * s), (r * s, r * s * .8, r * s * .75), m, root, 0.08 * s, 14)
    return root


def puff(name, loc, s=1.0, color='#e6dcc8', parent=None):
    return sphere(name, loc, (s, s, s * 0.8), toon('puff' + color, color, thresh=0.05), parent, 0.03 * s + 0.01, 10)


def dust_burst(name, loc, f, n=6, s=0.6, spread=1.5, color='#e6dcc8', seed=0, life=18):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = rnd.uniform(0, math.tau)
        p = puff(f'{name}{i}', loc, s * rnd.uniform(.6, 1.1), color)
        tgt = Vector(loc) + Vector((math.cos(a) * spread, math.sin(a) * spread, rnd.uniform(0.2, 1.0) * spread * .5))
        key(p, 'scale', f - 1, (0.001,) * 3)
        key(p, 'location', f, loc)
        key(p, 'scale', f + 4, (s,) * 3)
        key(p, 'location', f + life, tuple(tgt))
        key(p, 'scale', f + life, (0.001,) * 3)
        out.append(p)
    return out


def bubbles(name, start, f0, f1, n=10, rise=4.0, seed=0, s=0.12, spread=0.4):
    rnd = random.Random(seed)
    m = toon('bubble', '#d6f1ff', thresh=0.02)
    for i in range(n):
        b = sphere(f'{name}{i}', start, (s,) * 3, m, None, 0.012, 10)
        fa = f0 + int((f1 - f0) * i / n)
        life = rnd.randint(20, 40)
        p0 = Vector(start) + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), 0))
        key(b, 'scale', 0, (0.001,) * 3, 'CONSTANT')
        key(b, 'scale', fa, (0.001,) * 3)
        key(b, 'location', fa, tuple(p0))
        key(b, 'scale', fa + 3, (s * rnd.uniform(.6, 1.4) / s,) * 3)
        key(b, 'location', fa + life, tuple(p0 + Vector((rnd.uniform(-.3, .3), 0, rise))))
        key(b, 'scale', fa + life, (0.001,) * 3)


def sunglasses(name, parent, loc, s=1.0):
    root = empty(name, loc, parent)
    m = flat('shades', '#111114')
    for sd in (1, -1):
        sphere(f'{name}_l{sd}', (0, sd * 0.38 * s, 0), (0.08 * s, 0.3 * s, 0.22 * s), m, root, 0)
    box(name + '_br', (0.05 * s, 0.5 * s, 0.05 * s), (0, 0, 0.08 * s), m, root, 0)
    return root


def tophat(name, parent, loc, s=1.0):
    root = empty(name, loc, parent)
    m = toon('tophat', '#26232a')
    cyl(name + '_c', 0.3 * s, 0.3 * s, 0.55 * s, (0, 0, 0), m, root, 0.03)
    cyl(name + '_b', 0.5 * s, 0.5 * s, 0.05 * s, (0, 0, 0), m, root, 0.03)
    cyl(name + '_band', 0.31 * s, 0.31 * s, 0.1 * s, (0, 0, 0.06 * s), toon('hatband', '#c0392b'), root, 0)
    return root


# ================================================================ environments
def riverbank(water_level=-0.35, river_y=-8.0, seed=1, palms=True, far=True):
    """Sand ground sloping into a river at y < river_y. Returns dict."""
    sky()
    sand = toon('sand', '#e3c48c')
    bm = bmesh.new()
    n = 80
    size = 600
    verts = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x = (i / n - 0.5) * size
            yy = (j / n - 0.5) * size
            # denser near origin via mapping
            x = math.copysign(abs(x / (size / 2)) ** 2.2 * size / 2, x)
            yy = math.copysign(abs(yy / (size / 2)) ** 2.2 * size / 2, yy)
            t = min(max((river_y + 3 - yy) / 6.0, 0), 1)
            t = t * t * (3 - 2 * t)
            z = -2.6 * t + 0.25 * math.sin(x * 0.15) * math.sin(yy * 0.2) * (1 - t)
            if yy > 25:
                z += min((yy - 25) * 0.05, 6) * (0.6 + 0.4 * math.sin(x * 0.04))
            verts[(i, j)] = bm.verts.new((x, yy, z))
    for i in range(n):
        for j in range(n):
            bm.faces.new((verts[(i, j)], verts[(i + 1, j)], verts[(i + 1, j + 1)], verts[(i, j + 1)]))
    g = _mesh_obj('ground', bm, sand, None, smooth=True)
    water = toon('water', ('#2f8fbf', '#3f9ccb'), tex=('ripY', 0.5), thresh=0.02)
    w = plane('water', 1200, 600, (0, river_y - 300 + 6, water_level), water)
    # add animated ripple via driver on wave phase
    nt = water.node_tree
    for nd in nt.nodes:
        if nd.type == 'TEX_WAVE':
            nd.inputs['Distortion'].default_value = 2.0
            nd.inputs['Detail'].default_value = 1.0
            fc = nd.inputs['Phase Offset'].driver_add('default_value')
            fc.driver.expression = 'frame*0.08'
    rnd = random.Random(seed)
    stuff = []
    if palms:
        for i in range(14):
            x = rnd.uniform(-60, 60)
            yy = rnd.uniform(6, 50)
            if abs(x) < 8 and yy < 14:
                continue
            stuff.append(palm(f'palm{i}', (x, yy, 0), rnd.uniform(6, 9), rnd.uniform(-10, 10), rnd.uniform(0, 360), i))
        for i in range(16):
            x = rnd.uniform(-70, 70)
            yy = rnd.uniform(-2, 40)
            if abs(x) < 9 and yy < 10:
                continue
            stuff.append(bush(f'bush{i}', (x, yy, 0), rnd.uniform(0.8, 1.6), rnd.choice(['#5aa042', '#6aae4a', '#4e9440']), i))
        # far bank vegetation
        for i in range(18):
            x = rnd.uniform(-120, 120)
            stuff.append(palm(f'fpalm{i}', (x, river_y - 70 - rnd.uniform(0, 20), -0.3), rnd.uniform(7, 10), rnd.uniform(-8, 8), rnd.uniform(0, 360), 50 + i))
    if far:
        fb = toon('farbank', '#c9b48a')
        plane('farbank', 900, 300, (0, river_y - 220, -0.25), fb)
        hm = toon('hills', '#c8a98c', shadow_tint=(0.75, 0.75, 0.9, 1))
        for i in range(9):
            sphere(f'hill{i}', (-300 + i * 75 + rnd.uniform(-20, 20), -330 + rnd.uniform(-30, 30), -10),
                   (rnd.uniform(50, 80), 40, rnd.uniform(18, 34)), hm, None, 0.6, 20)
            sphere(f'nhill{i}', (-300 + i * 75 + rnd.uniform(-20, 20), 260 + rnd.uniform(-30, 30), -10),
                   (rnd.uniform(50, 80), 40, rnd.uniform(18, 34)), hm, None, 0.6, 20)
        for i in range(7):
            cloud(f'cloud{i}', (rnd.uniform(-300, 300), rnd.choice([-1, 1]) * rnd.uniform(250, 380), rnd.uniform(60, 110)), rnd.uniform(8, 14))
    return dict(ground=g, water=w, stuff=stuff)


def void(color='#ffcc33', burst='#ffd95e', spin=True, f1=200):
    """Flat colour background with spinning sunburst (for number cards / montage)."""
    sky(color, color, ambient=0.25)
    root = empty('burst', (0, 30, 0))
    root.rotation_euler = (R(90), 0, 0)
    m = flat('burst' + burst, burst)
    m2 = flat('burstbg' + color, color)
    plane('burst_bg', 400, 400, (0, 0, -0.1), m2, root)
    n = 16
    for i in range(n):
        a = i / n * math.tau
        bm = bmesh.new()
        v0 = bm.verts.new((0, 0, 0))
        v1 = bm.verts.new((math.cos(a) * 200, math.sin(a) * 200, 0))
        a2 = a + math.tau / n / 2
        v2 = bm.verts.new((math.cos(a2) * 200, math.sin(a2) * 200, 0))
        bm.faces.new((v0, v1, v2))
        _mesh_obj(f'ray{i}', bm, m, root, smooth=False)
    if spin:
        key(root, 'rotation_euler', 0, (R(90), R(0), 0), 'LINEAR')
        key(root, 'rotation_euler', f1, (R(90), R(f1 * 0.25), 0), 'LINEAR')
    return root


def museum(wall='#efe2c4', floor='#8a5a3a'):
    sky('#2a2420', '#2a2420', ambient=0.2)
    fm = toon('floor', (floor, _shade(floor, 0.85)), tex=('planksX', 0.6))
    wm = toon('wall', wall)
    plane('mfloor', 80, 60, (0, 0, 0), fm)
    box('mwall_back', (80, 0.5, 18), (0, 16, 9), wm, None, 0)
    box('mwall_l', (0.5, 60, 18), (-24, 0, 9), wm, None, 0)
    box('mwall_r', (0.5, 60, 18), (24, 0, 9), wm, None, 0)
    box('mceil', (80, 60, 0.5), (0, 0, 16), toon('ceil', '#d8c9a8'), None, 0)
    pm = toon('pillar', '#f4ead2')
    for x in (-18, -9, 9, 18):
        cyl(f'pillar{x}', 0.9, 0.9, 16, (x, 14.5, 0), pm, None, 0.06, 20)
        box(f'pcap{x}', (2.4, 2.4, 0.6), (x, 14.5, 15.5), pm, None, 0.05)
        box(f'pbase{x}', (2.4, 2.4, 0.6), (x, 14.5, 0.3), pm, None, 0.05)
    # skirting + windows
    box('skirt', (80, 0.6, 0.6), (0, 15.6, 0.3), toon('skirt', '#6b4a32'), None, 0)
    for x in (-13.5, 13.5):
        box(f'win{x}', (4, 0.2, 6), (x, 15.7, 9), flat('window', '#bfe3ff'), None, 0.05)
    # pedestal
    ped = box('pedestal', (13, 4.5, 0.8), (0, 0, 0.4), toon('ped', '#7b6a5a'), None, 0.05, bevel=0.05)
    return dict(pedestal=ped)
