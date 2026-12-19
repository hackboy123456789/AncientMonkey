"""Ankylosaurus (+ Zuul / Borealopelta variants) and props for 'Why It Sucked to Be an Ankylosaurus'."""
import bpy, bmesh, math, random
from mathutils import Vector
from rcore import *
from rcast import TRex, dust

TAIL_N = 6

# torso profile: (x, z-centre, half-width, half-height)
_PROF = [(-2.3, 1.0, 0.5, 0.4), (-1.6, 1.2, 1.1, 0.62), (-0.6, 1.3, 1.3, 0.72),
         (0.4, 1.3, 1.25, 0.7), (1.3, 1.2, 0.95, 0.58), (1.9, 1.05, 0.5, 0.38)]


def _prof(x):
    P = _PROF
    if x <= P[0][0]:
        return P[0][1:]
    for a, b in zip(P, P[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    return P[-1][1:]


def _surf(x, ang):
    """Point + outward normal on the armoured back. ang in degrees: 0 = top, +-90 = flank."""
    zc, ry, rz = _prof(x)
    a = math.radians(ang)
    p = Vector((x, ry * math.sin(a), zc + rz * math.cos(a)))
    n = Vector((0, math.sin(a) / max(ry, 1e-3), math.cos(a) / max(rz, 1e-3))).normalized()
    return p, n


def _rot_to(n):
    return n.to_track_quat('Z', 'X').to_euler()


class Ankylo:
    """Low, wide armoured quadruped facing +X, ground z=0. ~7 m long at scale 1.
    kind: 'anky' (Ankylosaurus), 'zuul' (darker cousin), 'nodo' (Borealopelta: shoulder spikes, no club)."""

    def __init__(self, name='anky', loc=(0, 0, 0), heading=0, scale=0.8, baby=False, kind='anky', tone=0):
        S = scale
        self.S = S
        self.name = name
        self.kind = kind
        if kind == 'nodo':
            cols = ('#5a2f1c', '#87502f', '#d2b394', '#3e1f12')
            ost = ('#7a4a2e', '#3a2014')
        elif kind == 'zuul':
            cols = ('#3a3226', '#5e5038', '#a59878', '#28221a')
            ost = ('#6e604a', '#2a241a')
        else:
            cols = [('#4a3e2c', '#72603f', '#b6a582', '#33291c'),
                    ('#423a2e', '#6c5e44', '#ad9e80', '#2e271d')][tone % 2]
            ost = ('#8c7a5a', '#3a2e20')
        bk, md, bl, mo = cols
        self.skin = skin_mat(name + '_skin', bk, md, bl, z0=0.55 * S, z1=1.9 * S, scale=max(S, 0.7) * 1.6, mottle=mo, bump=0.7)
        self.osteo = horn_mat(name + '_osteo', ost[0], ost[1], axis='Z', rough=0.6)
        self.eyem = pbr('eye_wet', '#0b0806', rough=0.05, spec=0.9)
        self.beakm = pbr(name + '_beak', '#2a2219', rough=0.4, spec=0.5)
        self.toothm = pbr('anky_tooth', '#e2d6b6', rough=0.4, spec=0.5)
        sk, om = self.skin, self.osteo
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, 0), self.root)
        b = self.body
        # ---- torso: very wide, low barrel + the 'great belly'
        pts = [(p[0], 0, p[1]) for p in _PROF]
        rad = [(p[2], p[3]) for p in _PROF]
        self.torso = limb(name + '_torso', pts, rad, sk, b, seg=28)
        self.belly = sphere(name + '_belly', (-0.2, 0, 0.84), (1.72, 1.22, 0.6), sk, b, 24)
        # ---- back armour: rows of keeled osteoderms + flank spikes
        rng = random.Random(7)
        nx = 7 if baby else 11
        angs = (-50, 0, 50) if baby else (-72, -48, -24, 0, 24, 48, 72)
        xs = [-2.05 + i * (3.75 / (nx - 1)) for i in range(nx)]
        k = 0
        for i, x in enumerate(xs):
            for ang in angs:
                a2 = ang + (12 if i % 2 else 0) * (1 if ang >= 0 else -1) * (0 if ang == 0 else 1)
                p, n = _surf(x, a2)
                r = (0.13 if abs(ang) < 60 else 0.11) * (0.8 + 0.4 * rng.random())
                cone(f'{name}_os{k}', r, r * 0.25, r * (0.5 if baby else 0.9), tuple(p - n * 0.03), om, b, 7, rot=_rot_to(n))
                k += 1
            if not baby:
                for sd in (1, -1):
                    p, n = _surf(x, 88 * sd)
                    d = (n + Vector((-0.35, 0, 0.1))).normalized()
                    ln = 0.3 if kind != 'nodo' else 0.22
                    cone(f'{name}_sp{k}{sd}', 0.11, 0.0, ln, tuple(p - d * 0.04), om, b, 8, rot=_rot_to(d))
            k += 1
        if kind == 'nodo':  # Borealopelta's big shoulder spikes
            for sd in (1, -1):
                for j, (x, ln) in enumerate(((1.0, 0.55), (1.45, 0.75))):
                    p, n = _surf(x, 82 * sd)
                    d = (n + Vector((0.45, 0, 0.25))).normalized()
                    cone(f'{name}_shsp{j}{sd}', 0.16, 0.0, ln, tuple(p - d * 0.05), om, b, 10, rot=_rot_to(d))
        # ---- legs: short, stout, slightly splayed
        self.legs = {}
        for side in (1, -1):
            for front in (True, False):
                if front:
                    piv = empty(f'{name}_legF{side}', (1.05, 0.92 * side, 1.03), b)
                    up_p, up_r, kn = [(0, 0, 0.2), (0.02, 0.05 * side, -0.32), (0.05, 0.08 * side, -0.6)], \
                        [(0.4, 0.42), (0.33, 0.34), (0.27, 0.27)], (0.05, 0.08 * side, -0.6)
                    lo_p, lo_r, fz = [(0, 0, 0.05), (0.03, 0, -0.32)], [(0.27, 0.27), (0.25, 0.25)], -0.36
                else:
                    piv = empty(f'{name}_legH{side}', (-1.25, 0.98 * side, 1.15), b)
                    up_p, up_r, kn = [(0, 0, 0.25), (0.06, 0.03 * side, -0.4), (0.1, 0.05 * side, -0.7)], \
                        [(0.52, 0.56), (0.42, 0.42), (0.3, 0.3)], (0.1, 0.05 * side, -0.7)
                    lo_p, lo_r, fz = [(0, 0, 0.05), (-0.03, 0, -0.34)], [(0.3, 0.3), (0.27, 0.27)], -0.38
                limb(piv.name + '_u', up_p, up_r, sk, piv)
                knee = empty(piv.name + '_k', kn, piv)
                limb(piv.name + '_l', lo_p, lo_r, sk, knee)
                sphere(piv.name + '_ft', (0.08, 0, fz), (0.32, 0.3, 0.1), sk, knee, 16)
                for t in range(3):
                    a = (t - 1) * 0.45
                    cone(piv.name + f'_n{t}', 0.06, 0.0, 0.14, (0.3 + 0.05 * math.cos(a), 0.17 * math.sin(a), fz - 0.03),
                         self.beakm, knee, 7, rot=(0, R(95), a))
                self.legs[(front, side)] = (piv, knee)
        # ---- neck + head (wide, triangular, horned)
        self.neck = empty(name + '_neck', (1.95, 0, 1.08), b)
        limb(name + '_neckm', [(-0.35, 0, 0.0), (0.15, 0, -0.03), (0.5, 0, -0.06)], [(0.52, 0.42), (0.47, 0.38), (0.42, 0.34)], sk, self.neck)
        for j, x in enumerate((-0.05, 0.3)):   # cervical half-rings
            for t in range(5):
                a = -60 + t * 30
                aa = math.radians(a)
                p = Vector((x, 0.47 * math.sin(aa), 0.38 * math.cos(aa)))
                n = Vector((0, math.sin(aa), math.cos(aa))).normalized()
                cone(f'{name}_ring{j}{t}', 0.11, 0.02, 0.12, tuple(p - n * 0.03), om, self.neck, 7, rot=_rot_to(n))
        self.head = empty(name + '_head', (0.55, 0, -0.06), self.neck)
        h = self.head
        hs = 1.15 if baby else 1.0
        h.scale = (hs, hs, hs)
        limb(name + '_skull', [(-0.08, 0, 0.04), (0.28, 0, 0.04), (0.58, 0, -0.02), (0.82, 0, -0.1)],
             [(0.43, 0.3), (0.41, 0.28), (0.3, 0.22), (0.17, 0.15)], sk, h)
        for t in range(6):   # head armour tiles
            x = 0.05 + 0.13 * (t % 3)
            y = (0.13 if t < 3 else -0.13)
            sphere(f'{name}_hd{t}', (x, y, 0.3), (0.1, 0.09, 0.04), om, h, 10)
        for side in (1, -1):
            d = Vector((-0.65, 0.75 * side, 0.12)).normalized()
            cone(f'{name}_sqh{side}', 0.12, 0.0, 0.32, (0.0, 0.38 * side, 0.14), om, h, 10, rot=_rot_to(d))
            d = Vector((-0.25, 0.55 * side, -0.8)).normalized()
            cone(f'{name}_qjh{side}', 0.1, 0.0, 0.26, (0.15, 0.36 * side, -0.14), om, h, 10, rot=_rot_to(d))
            sphere(f'{name}_eye{side}', (0.33, 0.3 * side, 0.1), (0.06, 0.04, 0.05), self.eyem, h, 14)
            sphere(f'{name}_brow{side}', (0.32, 0.29 * side, 0.17), (0.12, 0.07, 0.05), om, h, 10, rot=(R(12 * side), 0, 0))
            sphere(f'{name}_nare{side}', (0.78, 0.09 * side, -0.02), (0.05, 0.035, 0.03), self.beakm, h, 10)
        cone(name + '_beakU', 0.15, 0.06, 0.12, (0.84, 0, -0.14), self.beakm, h, 14, rot=(0, R(90), 0))
        self.jaw = empty(name + '_jaw', (0.08, 0, -0.14), h)
        limb(name + '_jawm', [(-0.06, 0, 0.0), (0.4, 0, -0.06), (0.74, 0, -0.06)], [(0.31, 0.12), (0.25, 0.1), (0.14, 0.07)], sk, self.jaw)
        for t in range(6):
            for side in (1, -1):
                x = 0.42 + 0.06 * t
                cone(f'{name}_tooth{t}{side}', 0.016, 0.006, 0.035, (x, (0.2 - 0.03 * t) * side, -0.16), self.toothm, h, 6, rot=(R(180), 0, 0))
        # ---- tail chain with a stiff 'handle' and the club
        self.tail = []
        parent = b
        tl = [0.6, 0.55, 0.5, 0.47, 0.44, 0.42]
        tr = [0.48, 0.38, 0.3, 0.23, 0.18, 0.15, 0.13]
        for i in range(TAIL_N):
            p = empty(f'{name}_tail{i}', (-2.2, 0, 1.0) if i == 0 else (-tl[i - 1], 0, 0), parent)
            limb(p.name + '_m', [(0.25, 0, 0), (-tl[i] * 0.5, 0, 0), (-tl[i] - 0.15, 0, 0)],
                 [(tr[i] * 1.2, tr[i]), ((tr[i] + tr[i + 1]) * 0.6, (tr[i] + tr[i + 1]) / 2), (tr[i + 1] * 1.2, tr[i + 1])], sk, p, seg=16)
            if i < 4 and not baby:
                for sd in (1, -1):
                    d = Vector((-0.5, sd, 0.15)).normalized()
                    cone(f'{p.name}_sp{sd}', 0.08, 0.0, 0.22 - 0.03 * i, (-tl[i] * 0.5, tr[i] * 1.15 * sd, 0.02), om, p, 7, rot=_rot_to(d))
            self.tail.append(p)
            parent = p
        self.tail_rest = [-5, -3, -1, 0, 1, 1]
        for p, a in zip(self.tail, self.tail_rest):
            p.rotation_euler = (0, R(a), 0)
        self.club = None
        if kind != 'nodo':
            cs = 0.3 if baby else 1.3
            self.club = empty(name + '_club', (-tl[-1] - 0.2, 0, 0), self.tail[-1])
            self.club.scale = (cs, cs, cs)
            sphere(name + '_clubc', (-0.2, 0, 0), (0.34, 0.2, 0.17), om, self.club, 20)
            for sd in (1, -1):
                sphere(f'{name}_clubl{sd}', (-0.18, 0.2 * sd, 0), (0.3, 0.22, 0.19), om, self.club, 20, rot=(0, 0, R(12 * sd)))
            sphere(name + '_clubt', (-0.44, 0, 0), (0.12, 0.1, 0.09), om, self.club, 12)

    # ---------------------------------------------------------- animation API
    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def head_rot(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.neck, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def jawk(self, f, ang, ip='BEZIER'):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0), ip)

    def munch(self, f0, f1, period=8, ang=14):
        for f in range(f0, f1, period):
            self.jawk(f, 1)
            self.jawk(f + period // 2, ang)
        self.jawk(f1, 0)

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def body_loc(self, f, dx=0, dz=0, dy=0, ip='BEZIER'):
        key(self.body, 'location', f, (dx, dy, dz), ip)

    def stand(self, f):
        for (front, side), (piv, knee) in self.legs.items():
            key(piv, 'rotation_euler', f, (0, 0, 0))
            key(knee, 'rotation_euler', f, (0, 0, 0))
        key(self.body, 'location', f, (0, 0, 0))
        key(self.body, 'rotation_euler', f, (0, 0, 0))

    def walk(self, f0, f1, period=26, amp=20, bob=0.04, lift=26):
        """Waddling diagonal-pair walk with body roll."""
        phases = {(True, 1): 0.0, (False, -1): 0.0, (True, -1): 0.5, (False, 1): 0.5}
        q = max(2, period // 6)
        for (front, side), (piv, knee) in self.legs.items():
            ph = phases[(front, side)]
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                swing = math.sin(t * math.tau)
                key(piv, 'rotation_euler', f, (0, R(-amp * swing), 0))
                lifting = max(0.0, math.cos(t * math.tau))
                key(knee, 'rotation_euler', f, (0, R(lift * lifting * (1 if front else -1)), 0))
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period
            key(self.body, 'location', f, (0, 0, bob * math.sin(t * 2 * math.tau)))
            key(self.body, 'rotation_euler', f, (R(3.0 * math.sin(t * math.tau)), 0, R(2.0 * math.sin(t * math.tau))))
        for f in range(f0, f1 + q, q):   # tail swings with the waddle
            t = (f - f0) / period
            for i, p in enumerate(self.tail):
                key(p, 'rotation_euler', f, (0, R(self.tail_rest[i]), R(-4 * math.sin((t - 0.1 * i) * math.tau))))

    def breathe(self, f0, f1, period=60, amt=0.018):
        for f in range(f0, f1 + period, period // 2):
            s = 1 + amt * (1 if ((f - f0) // (period // 2)) % 2 else 0)
            key(self.belly, 'scale', f, (1, s, s))

    def tail_pose(self, f, yaw=0.0, lift=0.0, ip='BEZIER'):
        for i, p in enumerate(self.tail):
            key(p, 'rotation_euler', f, (0, R(self.tail_rest[i] + lift / TAIL_N), R(yaw / TAIL_N)), ip)

    def tail_sway(self, f0, f1, period=60, amp=24, phase=0.0):
        q = max(2, period // 4)
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period + phase
            for i, p in enumerate(self.tail):
                key(p, 'rotation_euler', f, (0, R(self.tail_rest[i]), R(amp / TAIL_N * math.sin((t - 0.08 * i) * math.tau))))

    def tail_swing(self, f, side=1, amp=110, wind=8, dur=7):
        """Wind up to the other side, then a fast hit swing: impact frame ~ f."""
        for i, p in enumerate(self.tail):
            w = (0.6 + 0.4 * i / TAIL_N)
            key(p, 'rotation_euler', f - wind - 8, (0, R(self.tail_rest[i]), 0))
            key(p, 'rotation_euler', f - dur, (0, R(self.tail_rest[i] - 2), R(-side * amp * 0.45 * w / TAIL_N)))
            key(p, 'rotation_euler', f + i // 2, (0, R(self.tail_rest[i]), R(side * amp * w / TAIL_N)), 'LINEAR')
            key(p, 'rotation_euler', f + 10 + i, (0, R(self.tail_rest[i]), R(side * amp * 0.75 * w / TAIL_N)))
            key(p, 'rotation_euler', f + 26 + i, (0, R(self.tail_rest[i]), 0))
        key(self.body, 'rotation_euler', f - dur, (0, 0, R(side * 6)))
        key(self.body, 'rotation_euler', f + 2, (0, 0, R(-side * 10)))
        key(self.body, 'rotation_euler', f + 24, (0, 0, 0))

    def club_world(self, f):
        bpy.context.scene.frame_set(f)
        return wpos(self.club if self.club else self.tail[-1])

    def on_back(self, f, ip='BEZIER'):
        """Belly-up pose (rotate 180 about the body axis, lift so the back rests on the ground)."""
        key(self.body, 'rotation_euler', f, (R(180), 0, 0), ip)
        key(self.body, 'location', f, (0, 0, 1.95), ip)

    def kick(self, f0, f1, period=8, amp=30):
        """Helpless leg paddling (for belly-up)."""
        ph = {(True, 1): 0.0, (False, -1): 0.25, (True, -1): 0.5, (False, 1): 0.75}
        q = max(2, period // 4)
        for (front, side), (piv, knee) in self.legs.items():
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph[(front, side)]) % 1.0
                key(piv, 'rotation_euler', f, (R(10 * side), R(amp * math.sin(t * math.tau)), 0))
                key(knee, 'rotation_euler', f, (0, R(25 * max(0, math.cos(t * math.tau))), 0))

    def head_world(self, f):
        bpy.context.scene.frame_set(f)
        return wpos(self.head)


def stone(root, color='#8f8370', dark='#4a4236'):
    """Turn a model into a fossil 'statue' (Borealopelta)."""
    m = bone_mat('statue_rock', color, dark, rough=0.85)
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(m)
    return m


# =================================================================== PROPS
def delivery_truck(name='truck', loc=(0, 0, 0), heading=0):
    root = empty(name, loc)
    root.rotation_euler = (0, 0, R(heading))
    white = pbr(name + '_w', '#e9e7e1', rough=0.35)
    dark = pbr(name + '_d', '#1c1c1e', rough=0.5)
    glass = pbr(name + '_g', '#202a33', rough=0.08, spec=0.9)
    brown = pbr(name + '_b', '#7a4f2a', rough=0.45)
    box(name + '_box', (5.0, 2.4, 2.7), (-0.8, 0, 2.0), white, root)
    box(name + '_cab', (1.8, 2.3, 2.0), (2.6, 0, 1.55), white, root)
    box(name + '_win', (0.05, 2.0, 0.9), (3.52, 0, 2.05), glass, root)
    box(name + '_stripe', (5.02, 2.42, 0.35), (-0.8, 0, 1.2), brown, root)
    for x in (-2.4, 2.4):
        for sd in (1, -1):
            cone(f'{name}_wh{x}{sd}', 0.5, 0.5, 0.34, (x, 1.05 * sd, 0.5), dark, root, 20, rot=(R(90), 0, 0))
    return root


def asteroid(name='rock', loc=(0, 0, 0), r=4.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r)
    o = mesh_obj(name, bm, bone_mat('ast_rock', '#5a514a', '#2a2420', rough=0.9), None, loc)
    displace_mesh(o, r * 0.25, 1.0 / r, seed=3)
    glow = emission('ast_fire', '#ff8a2a', 14.0)
    tail = cone(name + '_trail', r * 1.05, r * 0.2, r * 7, (0, 0, 0), glow, o, 24, rot=(R(-90), 0, 0))
    tail.location = (0, 0, 0)
    return o, tail


def tooth_prop(name='tooth', loc=(0, 0, 0), s=1.0, parent=None):
    """Leaf-shaped ankylosaur tooth (flattened, serrated crown)."""
    m = pbr('tooth_big', '#e6dcc0', rough=0.35, spec=0.5)
    root = empty(name, loc, parent)
    root.scale = (s, s, s)
    sphere(name + '_crown', (0, 0, 0.55), (0.42, 0.14, 0.55), m, root, 20)
    for k in range(7):
        a = (k - 3) / 3.0
        sphere(f'{name}_ser{k}', (0.42 * a * 0.9, 0, 0.55 + 0.5 * (1 - abs(a)) ** 0.6), (0.07, 0.06, 0.08), m, root, 8)
    limb(name + '_root', [(0, 0, 0.1), (0, 0, -0.5)], [(0.22, 0.12), (0.12, 0.08)], pbr('tooth_root', '#b9a27a', rough=0.6), root)
    return root


def fern_bush(name, loc, s=1.0, color='#3f6a2a', parent=None):
    m = leaf_mat(name + '_lm', color, '#2c4a1c')
    root = empty(name, loc, parent)
    rng = random.Random(hash(name) & 0xffff)
    for k in range(9):
        a = k / 9 * math.tau + rng.random() * 0.3
        d = Vector((math.cos(a), math.sin(a), 0.9 + rng.random() * 0.4)).normalized()
        sphere(f'{name}_l{k}', tuple(d * 0.45 * s), (0.5 * s, 0.14 * s, 0.05 * s), m, root, 10, rot=_rot_to(d))
    return root


def helmet_miner(name='miner', loc=(0, 0, 0), heading=0):
    from qcast import human
    r = human(name, loc, heading, shirt='#e07b1a', pants='#2f3a4a', skin='#c79470', hat=False)
    hat = pbr(name + '_hat', '#f2c21a', rough=0.35)
    # human() heads sit near z~1.7 (see qcast); a hard hat with a lamp
    sphere(name + '_helm', (0, 0, 1.72), (0.13, 0.12, 0.1), hat, r, 16)
    sphere(name + '_lamp', (0.12, 0, 1.75), (0.035, 0.05, 0.035), emission('lamp', '#fff6c8', 8.0), r, 10)
    return r
