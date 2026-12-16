"""Stegosaurus + props for 'Why It Sucked to Be a Stegosaurus' (6 Shorts)."""
import bpy, bmesh, math, random
from mathutils import Vector
from rcore import *
from rcast import TRex, dust

TAIL_N = 6

# torso profile (x, z-centre, half-width, half-height). Hips (rear, -x) much higher than shoulders.
_PROF = [(-2.0, 1.95, 0.42, 0.42), (-1.4, 2.1, 0.78, 0.78), (-0.5, 2.0, 0.88, 0.85),
         (0.4, 1.75, 0.8, 0.75), (1.2, 1.45, 0.6, 0.55), (1.8, 1.25, 0.38, 0.36)]


def _prof(x):
    P = _PROF
    if x <= P[0][0]:
        return P[0][1:]
    for a, b in zip(P, P[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    return P[-1][1:]


def _rot_to(n):
    return n.to_track_quat('Z', 'X').to_euler()


def plate(name, w, h, mat, parent, loc, lean=0.0, tilt=0.0):
    """Flat kite-shaped dorsal plate standing up (+Z), thin in Y."""
    bm = bmesh.new()
    prof = [(-0.5, 0.0), (-0.42, 0.35), (-0.15, 0.85), (0.05, 1.0), (0.28, 0.72), (0.5, 0.0)]
    rows = []
    for th in (-1, 1):
        rows.append([bm.verts.new((x * w, th * 0.035 * max(w, 0.3) * (1 - 0.7 * z), z * h)) for x, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[1])
    o = mesh_obj(name, bm, mat, parent, loc, rot=(R(tilt), 0, R(lean)))
    m = o.modifiers.new('sub', 'SUBSURF')
    m.levels = 2
    m.render_levels = 2
    return o


class Stego:
    """Quadruped facing +X, ground z=0, ~8 m long at scale 1. Hips ~2.1 m up, head near the ground."""

    def __init__(self, name='stego', loc=(0, 0, 0), heading=0, scale=0.8, baby=False, tone=0, plate_col=None):
        S = scale
        self.S = S
        self.name = name
        cols = [('#4b5a3a', '#7a8455', '#c9c09a', '#2f3a24'), ('#5a5236', '#8a7b4c', '#cfc29a', '#3a3322')][tone % 2]
        bk, md, bl, mo = cols
        self.skin = skin_mat(name + '_skin', bk, md, bl, z0=0.9 * S, z1=2.6 * S, scale=max(S, 0.7) * 1.5, mottle=mo, bump=0.6)
        pc = plate_col or ('#b8552c', '#e3a24a')
        self.platem = horn_mat(name + '_plate', pc[1], pc[0], axis='Z', rough=0.5)
        self.spikem = horn_mat(name + '_spike', '#e6dcc0', '#5a4a34', axis='X', rough=0.4)
        self.eyem = pbr('eye_wet', '#0b0806', rough=0.05, spec=0.9)
        self.beakm = pbr(name + '_beak', '#2a2219', rough=0.4, spec=0.5)
        sk = self.skin
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, 0), self.root)
        b = self.body
        pts = [(p[0], 0, p[1]) for p in _PROF]
        rad = [(p[2], p[3]) for p in _PROF]
        self.torso = limb(name + '_torso', pts, rad, sk, b, seg=26)
        self.belly = sphere(name + '_belly', (-0.4, 0, 1.55), (1.5, 0.82, 0.72), sk, b, 22)
        # ---- dorsal plates: two staggered rows, biggest over the hips
        self.plates = []
        xs = [1.75, 1.35, 0.95, 0.55, 0.15, -0.25, -0.65, -1.05, -1.45, -1.85]
        hs = [0.35, 0.5, 0.65, 0.8, 0.92, 1.0, 1.0, 0.92, 0.78, 0.6]
        k = 1.0 if not baby else 0.45
        for i, (x, hh) in enumerate(zip(xs, hs)):
            zc, ry, rz = _prof(x)
            sd = 1 if i % 2 else -1
            p = plate(f'{name}_pl{i}', 0.8 * hh * k + 0.12, 1.4 * hh * k + 0.15, self.platem, b,
                      (x + 0.1 * sd, 0.12 * sd, zc + rz - 0.2), lean=0, tilt=-8 * sd)
            self.plates.append(p)
        # ---- legs: long straight hind legs, short front legs
        self.legs = {}
        for side in (1, -1):
            for front in (True, False):
                if front:
                    piv = empty(f'{name}_legF{side}', (1.15, 0.5 * side, 1.25), b)
                    up_p, up_r, kn = [(0, 0, 0.15), (0.02, 0.02 * side, -0.4)], [(0.3, 0.3), (0.22, 0.22)], (0.02, 0.02 * side, -0.45)
                    lo_p, lo_r, fz = [(0, 0, 0.05), (0.02, 0, -0.62)], [(0.2, 0.2), (0.18, 0.18)], -0.73
                else:
                    piv = empty(f'{name}_legH{side}', (-1.2, 0.62 * side, 1.85), b)
                    up_p, up_r, kn = [(0, 0, 0.25), (0.08, 0.02 * side, -0.85)], [(0.5, 0.52), (0.3, 0.3)], (0.08, 0.02 * side, -0.9)
                    lo_p, lo_r, fz = [(0, 0, 0.05), (-0.04, 0, -0.83)], [(0.27, 0.27), (0.23, 0.23)], -0.92
                limb(piv.name + '_u', up_p, up_r, sk, piv)
                knee = empty(piv.name + '_k', kn, piv)
                limb(piv.name + '_l', lo_p, lo_r, sk, knee)
                sphere(piv.name + '_ft', (0.08, 0, fz), (0.28, 0.24, 0.09), sk, knee, 16)
                for t in range(3):
                    a = (t - 1) * 0.45
                    cone(piv.name + f'_n{t}', 0.05, 0.0, 0.12, (0.28 + 0.04 * math.cos(a), 0.14 * math.sin(a), fz - 0.02),
                         self.beakm, knee, 7, rot=(0, R(95), a))
                self.legs[(front, side)] = (piv, knee)
        # ---- neck curving down + tiny head
        self.neck = empty(name + '_neck', (1.75, 0, 1.25), b)
        limb(name + '_neckm', [(-0.3, 0, 0.0), (0.2, 0, -0.12), (0.6, 0, -0.3)], [(0.38, 0.36), (0.3, 0.28), (0.22, 0.21)], sk, self.neck)
        for j, x in enumerate((0.0, 0.35)):
            plate(f'{name}_npl{j}', 0.22, 0.3 - 0.06 * j, self.platem, self.neck, (x, 0.04 * (1 if j else -1), 0.3 - 0.13 * j), tilt=8 * (1 if j else -1))
        self.head = empty(name + '_head', (0.65, 0, -0.33), self.neck)
        h = self.head
        hs_ = 1.25 if baby else 1.0
        h.scale = (hs_, hs_, hs_)
        limb(name + '_skull', [(-0.05, 0, 0.02), (0.2, 0, 0.0), (0.45, 0, -0.06), (0.62, 0, -0.1)],
             [(0.2, 0.18), (0.18, 0.15), (0.12, 0.1), (0.07, 0.06)], sk, h)
        for side in (1, -1):
            sphere(f'{name}_eye{side}', (0.17, 0.15 * side, 0.07), (0.045, 0.03, 0.04), self.eyem, h, 14)
            sphere(f'{name}_brow{side}', (0.16, 0.14 * side, 0.12), (0.07, 0.04, 0.03), sk, h, 10)
        cone(name + '_beakU', 0.07, 0.02, 0.09, (0.64, 0, -0.12), self.beakm, h, 12, rot=(0, R(90), 0))
        self.jaw = empty(name + '_jaw', (0.05, 0, -0.09), h)
        limb(name + '_jawm', [(-0.04, 0, 0.0), (0.3, 0, -0.04), (0.55, 0, -0.04)], [(0.15, 0.06), (0.11, 0.05), (0.06, 0.04)], sk, self.jaw)
        # ---- tail chain, rising from the high hips then sloping down, plates on the first segments, thagomizer at the end
        self.tail = []
        parent = b
        tl = [0.65, 0.6, 0.55, 0.5, 0.45, 0.42]
        tr = [0.4, 0.32, 0.25, 0.19, 0.14, 0.1, 0.08]
        for i in range(TAIL_N):
            p = empty(f'{name}_tail{i}', (-2.05, 0, 1.95) if i == 0 else (-tl[i - 1], 0, 0), parent)
            limb(p.name + '_m', [(0.2, 0, 0), (-tl[i] * 0.5, 0, 0), (-tl[i] - 0.12, 0, 0)],
                 [(tr[i], tr[i]), ((tr[i] + tr[i + 1]) / 2,) * 2, (tr[i + 1], tr[i + 1])], sk, p, seg=14)
            if i < 3:
                sd = 1 if i % 2 else -1
                hh = [0.7, 0.5, 0.3][i] * k + 0.08
                plate(f'{p.name}_pl', hh * 0.75, hh, self.platem, p, (-tl[i] * 0.45, 0.06 * sd, tr[i] * 0.8), tilt=-8 * sd)
            self.tail.append(p)
            parent = p
        self.tail_rest = [-4, -3, -2, -1, 0, 0]
        for p, a in zip(self.tail, self.tail_rest):
            p.rotation_euler = (0, R(a), 0)
        self.thag = empty(name + '_thag', (-tl[-1] * 0.6, 0, 0), self.tail[-1])
        ln = 0.3 if baby else 1.0
        self.spikes = []
        for j, (dx, sd) in enumerate(((0.0, 1), (0.0, -1), (-0.28, 1), (-0.28, -1))):
            d = Vector((-0.55, 0.75 * sd, 0.45)).normalized()
            c = cone(f'{name}_spk{j}', 0.09, 0.0, ln, (dx, 0.05 * sd, 0.04), self.spikem, self.thag, 10, rot=_rot_to(d))
            self.spikes.append(c)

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

    def walk(self, f0, f1, period=28, amp=18, bob=0.05, lift=24):
        phases = {(True, 1): 0.0, (False, -1): 0.0, (True, -1): 0.5, (False, 1): 0.5}
        q = max(2, period // 6)
        for (front, side), (piv, knee) in self.legs.items():
            ph = phases[(front, side)]
            a_ = amp * (0.8 if front else 1.0)
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                key(piv, 'rotation_euler', f, (0, R(-a_ * math.sin(t * math.tau)), 0))
                key(knee, 'rotation_euler', f, (0, R(lift * max(0.0, math.cos(t * math.tau)) * (1 if front else -1)), 0))
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period
            key(self.body, 'location', f, (0, 0, bob * math.sin(t * 2 * math.tau)))
            key(self.body, 'rotation_euler', f, (R(2.0 * math.sin(t * math.tau)), 0, R(1.5 * math.sin(t * math.tau))))
            for i, p in enumerate(self.tail):
                key(p, 'rotation_euler', f, (0, R(self.tail_rest[i]), R(-5 * math.sin((t - 0.1 * i) * math.tau))))

    def breathe(self, f0, f1, period=60, amt=0.02):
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
        """Wind up, then a fast sideways thagomizer swing; impact ~ f."""
        for i, p in enumerate(self.tail):
            w = (0.6 + 0.4 * i / TAIL_N)
            key(p, 'rotation_euler', f - wind - 8, (0, R(self.tail_rest[i]), 0))
            key(p, 'rotation_euler', f - dur, (0, R(self.tail_rest[i] - 2), R(-side * amp * 0.45 * w / TAIL_N)))
            key(p, 'rotation_euler', f + i // 2, (0, R(self.tail_rest[i]), R(side * amp * w / TAIL_N)), 'LINEAR')
            key(p, 'rotation_euler', f + 10 + i, (0, R(self.tail_rest[i]), R(side * amp * 0.75 * w / TAIL_N)))
            key(p, 'rotation_euler', f + 26 + i, (0, R(self.tail_rest[i]), 0))
        key(self.body, 'rotation_euler', f - dur, (0, 0, R(side * 5)))
        key(self.body, 'rotation_euler', f + 2, (0, 0, R(-side * 8)))
        key(self.body, 'rotation_euler', f + 24, (0, 0, 0))

    def rear_up(self, f0, f1, ang=38, hold=30):
        """Rear up onto the hind legs, pivoting about the hips; hold; come back down."""
        hx, hz = -1.2, 1.85
        for f, a in ((f0, 0), (f1, ang), (f1 + hold, ang), (f1 + hold + 14, 0)):
            th = R(-a)
            rx = hx * math.cos(th) + hz * math.sin(th)
            rz = -hx * math.sin(th) + hz * math.cos(th)
            key(self.body, 'rotation_euler', f, (0, th, 0))
            key(self.body, 'location', f, (hx - rx, 0, hz - rz))
            for (front, side), (piv, knee) in self.legs.items():
                key(piv, 'rotation_euler', f, (0, R(a) if not front else R(-0.3 * a), 0))

    def head_world(self, f):
        bpy.context.scene.frame_set(f)
        return wpos(self.head)

    def thag_world(self, f):
        bpy.context.scene.frame_set(f)
        return wpos(self.thag)

    def hip_world(self, f):
        bpy.context.scene.frame_set(f)
        return wpos(self.legs[(False, 1)][0])


def allosaurus(name='allo', loc=(0, 0, 0), heading=0, scale=0.75):
    """A TRex rig re-skinned lighter/striped and smaller, used as Allosaurus."""
    r = TRex(name, loc, heading, scale)
    m = skin_mat(name + '_askin', '#5a3a26', '#8a5a3a', '#c9a888', z0=2.2 * scale, z1=4.4 * scale, scale=scale, mottle='#3a2418')
    for o in [r.root] + list(r.root.children_recursive):
        if o.type == 'MESH' and o.data.materials and 'skin' in o.data.materials[0].name:
            o.data.materials[0] = m
    # brow horns: Allosaurus' little crests above the eyes
    hm = horn_mat(name + '_crest', '#7a4a2e', '#3a2014', axis='Z')
    head = getattr(r, 'head', None)
    if head is not None:
        for sd in (1, -1):
            cone(f'{name}_crest{sd}', 0.12, 0.0, 0.22, (0.35, 0.22 * sd, 0.45), hm, head, 8)
    return r


# =================================================================== PROPS
def lime(name='lime', loc=(0, 0, 0), s=1.0, parent=None):
    root = empty(name, loc, parent)
    root.scale = (s, s, s)
    sphere(name + '_f', (0, 0, 0), (0.36, 0.3, 0.3), pbr(name + '_m', '#7cc230', rough=0.35, spec=0.5), root, 24)
    sphere(name + '_t', (0.36, 0, 0), (0.04, 0.04, 0.04), pbr(name + '_tm', '#4f7a1c', rough=0.6), root, 8)
    return root


def brain(name='brain', loc=(0, 0, 0), s=1.0, parent=None, color='#f2a0b4'):
    m = pbr(name + '_m', color, rough=0.35, spec=0.4)
    root = empty(name, loc, parent)
    root.scale = (s, s, s)
    rng = random.Random(5)
    for sd in (1, -1):
        sphere(f'{name}_h{sd}', (0, 0.17 * sd, 0), (0.42, 0.2, 0.28), m, root, 20)
        for k in range(7):   # gyri bumps
            a = k / 7 * math.pi
            sphere(f'{name}_g{sd}{k}', (0.36 * math.cos(a), 0.17 * sd + 0.12 * sd * math.sin(a) * 0.4, 0.2 * math.sin(a) + 0.04),
                   (0.1, 0.07, 0.07), m, root, 8, rot=(0, 0, rng.random()))
    return root


def roof_tiles(name, loc, w=3.0, d=1.6, parent=None):
    """A little pitched roof (for the 'roof lizard' gag)."""
    m = pbr(name + '_m', '#a8432c', rough=0.6)
    root = empty(name, loc, parent)
    for sd in (1, -1):
        for r in range(4):
            for c in range(6):
                box(f'{name}_{sd}{r}{c}', (w / 6 * 0.95, 0.32, 0.05),
                    (-w / 2 + (c + 0.5) * w / 6, sd * (0.18 + r * 0.3), 0.55 - r * 0.15 - 0.0),
                    m, root, rot=(R(28 * sd), 0, 0))
    return root


def billboard(name, loc, text_col='#ffe14a', parent=None, heading=0):
    root = empty(name, loc, parent)
    root.rotation_euler = (0, 0, R(heading))
    wood = pbr(name + '_w', '#6a4a2e', rough=0.7)
    board = pbr(name + '_b', '#f4f0e6', rough=0.5, emit='#fff7dc', emit_s=0.6)
    for y in (-1.2, 1.2):
        box(f'{name}_post{y}', (0.15, 0.15, 3.2), (0, y, 1.6), wood, root)
    box(name + '_board', (0.1, 3.4, 1.7), (0, 0, 3.2), board, root)
    return root


def newspaper(name, loc, parent=None, rot=(0, 0, 0)):
    """Folded newspaper prop (comic strip page)."""
    root = empty(name, loc, parent, rot)
    box(name + '_p', (1.0, 0.7, 0.02), (0, 0, 0), pbr(name + '_m', '#ece6d6', rough=0.8), root)
    ink = pbr(name + '_ink', '#2a2a2a', rough=0.8)
    for k in range(3):
        box(f'{name}_panel{k}', (0.28, 0.3, 0.005), (-0.32 + k * 0.32, 0.15, 0.012), pbr(f'{name}_pc{k}', ['#f6d96b', '#9ad0ec', '#f2a6a6'][k], rough=0.8), root)
    for k in range(5):
        box(f'{name}_ln{k}', (0.85, 0.025, 0.005), (0, -0.08 - k * 0.05, 0.012), ink, root)
    return root


def fossil_bone(name, loc, s=1.0, parent=None, hole=True):
    """Allosaurus tail vertebra with a spike-shaped hole."""
    m = bone_mat(name + '_m', '#d8c8a2', '#7a6444')
    root = empty(name, loc, parent)
    root.scale = (s, s, s)
    limb(name + '_c', [(0, -0.35, 0), (0, 0.35, 0)], [(0.32, 0.32), (0.3, 0.3)], m, root)
    cone(name + '_sp', 0.12, 0.05, 0.7, (0, 0, 0.25), m, root, 10)
    if hole:
        sphere(name + '_hole', (0.3, 0.0, 0.05), (0.04, 0.12, 0.12), pbr(name + '_h', '#1a120c', rough=0.9), root, 12)
    return root


def calendar_line(name, loc, length=30.0, parent=None):
    """Timeline bar on the ground for the 'time gap' part."""
    root = empty(name, loc, parent)
    box(name + '_bar', (length, 0.25, 0.08), (length / 2, 0, 0.04), pbr(name + '_m', '#f3f0e6', rough=0.5, emit='#ffffff', emit_s=0.4), root)
    return root
