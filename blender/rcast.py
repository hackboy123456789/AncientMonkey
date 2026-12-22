"""Characters (Triceratops, T. rex, skeleton) and Late Cretaceous environment."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, noise
from rcore import *


# =================================================================== TRICERATOPS
class Trike:
    """Quadruped facing +X, ground z=0. ~9 m long at scale 1."""

    def __init__(self, name='trike', loc=(0, 0, 0), heading=0, scale=1.0, baby=False, display=False, tone=0):
        self.name = name
        S = scale
        self.S = S
        tones = [('#3d3628', '#6b5d43', '#a69a7d', '#2c271d'),
                 ('#433a2a', '#7a6646', '#b3a283', '#312a1e'),
                 ('#38382a', '#64603f', '#9f9a78', '#28281c')]
        bk, md, bl, mo = tones[tone % 3]
        self.skin = skin_mat(name + '_skin', bk, md, bl, z0=0.9 * S, z1=2.9 * S, scale=S, mottle=mo)
        self.frill_m = skin_mat(name + '_frill', '#3e3122', '#6a4e34', '#86684a', z0=1.5 * S, z1=4.0 * S, scale=S * 0.7,
                                mottle='#2e2014', pattern=(('#5a2a14', '#d9a23a'), 1.0 if display else 0.0))
        self.hornm = horn_mat(name + '_horn', '#d2c39f', '#2d261c')
        self.beakm = pbr(name + '_beak', '#2a241c', rough=0.35, spec=0.5)
        self.eyem = pbr('eye_wet', '#0b0806', rough=0.05, spec=0.9)
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, 0), self.root)
        sk = self.skin
        # body + tail (one skin)
        pts = [(-5.8, 0, 0.95), (-4.4, 0, 1.3), (-3.0, 0, 1.75), (-1.6, 0, 2.1), (-0.2, 0, 2.15), (1.1, 0, 1.95), (2.1, 0, 1.7), (2.6, 0, 1.6)]
        rad = [(0.05, 0.06), (0.22, 0.28), (0.45, 0.55), (0.95, 0.95), (1.12, 1.0), (0.98, 0.92), (0.7, 0.68), (0.58, 0.58)]
        self.torso = limb(name + '_torso', pts, rad, sk, self.body)
        # tail pivot for sway: separate small tail tip? keep torso rigid; sway the whole body subtly instead
        # ---- legs (pillar legs, overlapping into the body)
        self.legs = {}
        for side in (1, -1):
            for front in (True, False):
                if front:
                    piv = empty(f'{name}_legF{side}', (1.2, 0.72 * side, 1.7), self.body)
                    limb(piv.name + '_u', [(0, 0, 0.3), (-0.02, 0.04 * side, -0.35), (-0.1, 0.08 * side, -0.75)],
                         [(0.44, 0.5), (0.36, 0.38), (0.27, 0.28)], sk, piv)
                    knee = empty(piv.name + '_k', (-0.1, 0.08 * side, -0.75), piv)
                    limb(piv.name + '_l', [(0, 0, 0.05), (0.04, 0, -0.4), (0.08, 0, -0.8)], [(0.27, 0.27), (0.23, 0.23), (0.22, 0.22)], sk, knee)
                    ft_z = -0.83
                else:
                    piv = empty(f'{name}_legH{side}', (-1.6, 0.72 * side, 2.0), self.body)
                    limb(piv.name + '_u', [(0, 0, 0.35), (0.08, 0, -0.35), (0.15, 0, -0.95)],
                         [(0.6, 0.7), (0.48, 0.5), (0.32, 0.32)], sk, piv)
                    knee = empty(piv.name + '_k', (0.15, 0, -0.95), piv)
                    limb(piv.name + '_l', [(0, 0, 0.05), (-0.04, 0, -0.45), (-0.05, 0, -0.85)], [(0.31, 0.31), (0.26, 0.26), (0.24, 0.24)], sk, knee)
                    ft_z = -0.9
                limb(piv.name + '_f', [(-0.08, 0, ft_z + 0.12), (0.12, 0, ft_z - 0.0), (0.3, 0, ft_z - 0.04)],
                     [(0.26, 0.16), (0.3, 0.12), (0.26, 0.08)], sk, knee)
                for k in range(3):
                    a = (k - 1) * 0.4
                    cone(piv.name + f'_t{k}', 0.06, 0.0, 0.13, (0.3 + 0.12 * math.cos(a), 0.2 * math.sin(a), ft_z - 0.06),
                         self.hornm, knee, 8, rot=(0, R(95), a))
                self.legs[(front, side)] = (piv, knee)
        # ---- head
        self.neck = empty(name + '_neck', (2.45, 0, 1.62), self.body)
        self.head = empty(name + '_head', (0.25, 0, 0), self.neck)
        self.head.scale = (1.25, 1.25, 1.25)
        h = self.head
        limb(name + '_skull', [(-0.3, 0, 0.1), (0.5, 0, 0.05), (1.1, 0, -0.2), (1.55, 0, -0.45), (1.85, 0, -0.65)],
             [(0.45, 0.5), (0.42, 0.46), (0.32, 0.37), (0.22, 0.27), (0.12, 0.15)], sk, h)
        # beak (upper)
        tube(name + '_beakU', curve_pts((1.62, 0, -0.42), (2.12, 0, -0.95), (0.08, 0, 0.02), 8),
             [(0.2, 0.26), (0.19, 0.24), (0.17, 0.21), (0.15, 0.18), (0.12, 0.14), (0.09, 0.1), (0.05, 0.06), (0.01, 0.01)],
             self.beakm, h, 14)
        # lower jaw
        self.jaw = empty(name + '_jaw', (0.45, 0, -0.3), h)
        limb(name + '_jawm', [(-0.05, 0, 0.05), (0.7, 0, -0.15), (1.3, 0, -0.38)], [(0.28, 0.17), (0.22, 0.14), (0.13, 0.09)], sk, self.jaw)
        tube(name + '_beakL', curve_pts((1.2, 0, -0.38), (1.6, 0, -0.55), (0, 0, -0.03), 6),
             [(0.15, 0.12), (0.13, 0.1), (0.1, 0.08), (0.07, 0.06), (0.04, 0.03), (0.01, 0.01)], self.beakm, self.jaw, 12)
        # eyes + brow ridge
        for side in (1, -1):
            sphere(f'{name}_eye{side}', (0.72, 0.37 * side, 0.08), (0.075, 0.06, 0.06), self.eyem, h, 16)
            sphere(f'{name}_brow{side}', (0.7, 0.36 * side, 0.17), (0.17, 0.09, 0.07), sk, h, 14, rot=(R(10 * side), 0, 0))
            # cheek horn
            cone(f'{name}_jug{side}', 0.12, 0.0, 0.3, (0.55, 0.42 * side, -0.38), sk, h, 12,
                 rot=(R(120 * side), 0, R(-10)))
        # brow horns (curve: babies backward)
        hl = 0.45 if baby else 1.05
        bend = (-0.25, 0, 0.1) if baby else (0.15, 0, 0.28)
        self.horns = []
        for side in (1, -1):
            base = Vector((0.55, 0.3 * side, 0.32))
            tip = base + (Vector((-0.25, 0.04 * side, 0.4)) if baby else Vector((1.0, 0.12 * side, 0.36))) * (hl / (0.47 if baby else 1.0))
            pts_ = curve_pts(base, tip, bend, 10)
            rr = [0.15 * (1 - i / 9) ** 0.8 + 0.01 for i in range(10)]
            hn = tube(f'{name}_hornB{side}', [p - base for p in pts_], rr, self.hornm, h, 14, loc=tuple(base))
            self.horns.append(hn)
        # nasal horn
        nb = Vector((1.42, 0, -0.18))
        tube(name + '_hornN', [p - nb for p in curve_pts(nb, nb + Vector((0.18, 0, 0.32 if not baby else 0.12)), (0.05, 0, 0), 7)],
             [0.11, 0.09, 0.07, 0.05, 0.03, 0.015, 0.005], self.hornm, h, 12, loc=tuple(nb))
        # frill: curved shield
        fs = 0.6 if baby else 1.3
        self.frill = empty(name + '_frillp', (-0.3, 0, 0.15), h)
        self.frill.rotation_euler = (0, R(-34), 0)
        bmf = bmesh.new()
        bmesh.ops.create_uvsphere(bmf, u_segments=40, v_segments=20, radius=1.0)
        for v in bmf.verts:
            x, y, z = v.co
            v.co = Vector((x * 0.09, y * 1.0, z * 0.85))
            # cup it forward at edges
            v.co.x -= 0.18 * (y * y + max(z, 0) * max(z, 0))
        bmesh.ops.scale(bmf, vec=(fs, fs, fs), verts=bmf.verts)
        bmesh.ops.translate(bmf, vec=(0, 0, 0.62 * fs), verts=bmf.verts)
        mesh_obj(name + '_frill', bmf, self.frill_m, self.frill)
        # epoccipitals around rim
        for k in range(17):
            a = math.pi * (k / 16) - math.pi / 2  # -90..90 deg (left..over..right)
            yy = math.sin(a) * 0.98 * fs
            zz = math.cos(a) * 0.83 * fs + 0.62 * fs
            xx = -0.18 * (math.sin(a) ** 2 + max(math.cos(a), 0) ** 2) * fs
            d = Vector((0, math.sin(a), math.cos(a)))
            cone(f'{name}_epo{k}', 0.07 * fs, 0.0, 0.14 * fs, (xx, yy, zz), self.hornm, self.frill, 8,
                 rot=d.to_track_quat('Z', 'X').to_euler())
        self.base_heading = heading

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

    def chew(self, f0, f1, period=10, ang=12):
        for f in range(f0, f1, period):
            self.jawk(f, 0)
            self.jawk(f + period // 2, ang)
        self.jawk(f1, 0)

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def stand(self, f):
        for (front, side), (piv, knee) in self.legs.items():
            key(piv, 'rotation_euler', f, (0, 0, 0))
            key(knee, 'rotation_euler', f, (0, 0, 0))
        key(self.body, 'location', f, (0, 0, 0))

    def walk(self, f0, f1, period=28, amp=22, bob=0.05, lift=30):
        """Diagonal-pair walk cycle (keys every quarter period)."""
        phases = {(True, 1): 0.0, (False, -1): 0.0, (True, -1): 0.5, (False, 1): 0.5}
        q = max(2, period // 4)
        for (front, side), (piv, knee) in self.legs.items():
            ph = phases[(front, side)]
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                swing = math.sin(t * math.tau)
                key(piv, 'rotation_euler', f, (0, R(-amp * swing), 0))
                lifting = max(0.0, math.cos(t * math.tau))  # forward swing phase
                key(knee, 'rotation_euler', f, (0, R(lift * lifting * (1 if front else -1)), 0))
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period
            key(self.body, 'location', f, (0, 0, bob * math.sin(t * 2 * math.tau)))
            key(self.body, 'rotation_euler', f, (R(1.2 * math.sin(t * math.tau)), 0, R(1.5 * math.sin(t * math.tau))))

    def breathe(self, f0, f1, period=60, amt=0.012):
        for f in range(f0, f1 + period, period // 2):
            s = 1 + amt * (1 if ((f - f0) // (period // 2)) % 2 else 0)
            key(self.torso, 'scale', f, (1, s, s))

    def display(self, f, val):
        n = self.frill_m.node_tree.nodes.get('pattern_mix')
        if n:
            n.outputs[0].default_value = val
            n.outputs[0].keyframe_insert('default_value', frame=f)


# =================================================================== T. REX
class TRex:
    """Biped facing +X, ground z=0, ~12 m long, hip ~3.2 m."""

    def __init__(self, name='trex', loc=(0, 0, 0), heading=0, scale=1.0):
        S = scale
        self.S = S
        self.skin = skin_mat(name + '_skin', '#2d2a24', '#5a5140', '#9a8f78', z0=2.2 * S, z1=4.4 * S, scale=S, mottle='#1e1c18')
        self.toothm = pbr('rex_tooth', '#e3d6b8', rough=0.35, spec=0.6)
        self.eyem = pbr('rex_eye', '#c48a1c', rough=0.05, spec=0.9)
        self.pupm = pbr('rex_pupil', '#050403', rough=0.05)
        self.mouthm = pbr('rex_mouth', '#5a1e1a', rough=0.4)
        self.clawm = horn_mat('rex_claw', '#3a3026', '#141110')
        sk = self.skin
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, 0), self.root)
        pts = [(-7.0, 0, 2.7), (-5.0, 0, 3.05), (-3.0, 0, 3.35), (-1.0, 0, 3.45), (0.8, 0, 3.55), (1.9, 0, 3.95), (2.6, 0, 4.35)]
        rad = [(0.05, 0.06), (0.3, 0.38), (0.55, 0.7), (0.8, 0.95), (0.82, 1.0), (0.55, 0.62), (0.45, 0.5)]
        self.torso = limb(name + '_torso', pts, rad, sk, self.body)
        # arms
        for side in (1, -1):
            a = empty(f'{name}_arm{side}', (1.3, 0.65 * side, 3.0), self.body)
            limb(a.name + '_m', [(0, 0, 0), (0.35, 0, -0.35), (0.6, 0, -0.3)], [0.12, 0.08, 0.05], sk, a)
            for k in range(2):
                cone(a.name + f'_c{k}', 0.03, 0, 0.12, (0.62, (k - 0.5) * 0.06, -0.3), self.clawm, a, 6, rot=(0, R(100), 0))
        # legs
        self.legs = {}
        for side in (1, -1):
            piv = empty(f'{name}_leg{side}', (-0.7, 0.62 * side, 3.1), self.body)
            limb(piv.name + '_th', [(0, 0, 0.35), (0.25, 0, -0.6), (0.45, 0, -1.4)], [(0.8, 0.95), (0.62, 0.62), (0.36, 0.34)], sk, piv)
            knee = empty(piv.name + '_k', (0.45, 0, -1.4), piv)
            limb(knee.name + '_sh', [(0, 0, 0.05), (-0.22, 0, -0.6), (-0.45, 0, -1.15)], [0.34, 0.25, 0.16], sk, knee)
            ank = empty(knee.name + '_a', (-0.45, 0, -1.15), knee)
            limb(ank.name + '_mt', [(0, 0, 0.03), (0.06, 0, -0.25), (0.12, 0, -0.5)], [0.14, 0.12, 0.11], sk, ank)
            for k in range(3):
                a_ = (k - 1) * 0.35
                limb(ank.name + f'_toe{k}', [(0.12, 0, -0.5), (0.12 + 0.3 * math.cos(a_), 0.2 * math.sin(a_), -0.53), (0.12 + 0.55 * math.cos(a_), 0.4 * math.sin(a_), -0.56)], [0.09, 0.07, 0.05], sk, ank)
                cone(ank.name + f'_cl{k}', 0.05, 0, 0.16, (0.12 + 0.62 * math.cos(a_), 0.45 * math.sin(a_), -0.55),
                     self.clawm, ank, 8, rot=(0, R(100), a_))
            self.legs[side] = (piv, knee, ank)
        # head
        self.neck = empty(name + '_neck', (2.75, 0, 4.4), self.body)
        h = self.head = empty(name + '_head', (0.1, 0, 0), self.neck)
        limb(name + '_skull', [(-0.2, 0, 0.1), (0.6, 0, 0.05), (1.3, 0, -0.1), (1.85, 0, -0.25), (2.05, 0, -0.32)],
             [(0.42, 0.55), (0.44, 0.5), (0.36, 0.38), (0.26, 0.28), (0.15, 0.17)], sk, h)
        # brow bosses
        for side in (1, -1):
            sphere(f'{name}_boss{side}', (0.5, 0.33 * side, 0.45), (0.22, 0.1, 0.09), sk, h, 14)
            sphere(f'{name}_eye{side}', (0.55, 0.42 * side, 0.3), (0.06, 0.05, 0.05), self.eyem, h, 14)
            sphere(f'{name}_pup{side}', (0.6, 0.465 * side, 0.3), (0.01, 0.012, 0.035), self.pupm, h, 10)
        # upper teeth
        for side in (1, -1):
            for k in range(11):
                x = 0.45 + k * 0.14
                y = (0.4 - k * 0.018) * side
                cone(f'{name}_tu{side}{k}', 0.045, 0.004, 0.17 - k * 0.006, (x, y, -0.32 - k * 0.02), self.toothm, h, 8, rot=(R(180), 0, 0))
        # mouth interior
        sphere(name + '_mouth', (1.0, 0, -0.35), (0.85, 0.32, 0.08), self.mouthm, h, 16)
        # jaw
        self.jaw = empty(name + '_jaw', (0.0, 0, -0.32), h)
        limb(name + '_jawm', [(0.0, 0, 0.0), (0.9, 0, -0.12), (1.85, 0, -0.1)], [(0.36, 0.26), (0.3, 0.19), (0.17, 0.11)], sk, self.jaw)
        for side in (1, -1):
            for k in range(10):
                x = 0.5 + k * 0.13
                y = (0.33 - k * 0.016) * side
                cone(f'{name}_tl{side}{k}', 0.04, 0.004, 0.14, (x, y, 0.02), self.toothm, self.jaw, 8)

    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def head_rot(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.neck, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def jawk(self, f, ang, ip='BEZIER'):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0), ip)

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def roar(self, f, dur=30, ang=38):
        self.jawk(f - 4, 0)
        self.jawk(f + 4, ang)
        self.jawk(f + dur - 4, ang * 0.9)
        self.jawk(f + dur + 4, 0)
        self.head_rot(f - 4, 0)
        self.head_rot(f + 6, -14)
        for i in range(f + 6, f + dur, 2):
            self.head_rot(i, -14 + (1.5 if (i // 2) % 2 else -1.5), roll=(2 if (i // 2) % 2 else -2))
        self.head_rot(f + dur + 6, 0)

    def stand(self, f):
        for side, (piv, knee, ank) in self.legs.items():
            for o in (piv, knee, ank):
                key(o, 'rotation_euler', f, (0, 0, 0))

    def walk(self, f0, f1, period=30, amp=24, bob=0.12):
        q = max(2, period // 4)
        for side, (piv, knee, ank) in self.legs.items():
            ph = 0.0 if side == 1 else 0.5
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                s = math.sin(t * math.tau)
                lifting = max(0.0, math.cos(t * math.tau))
                key(piv, 'rotation_euler', f, (0, R(-amp * s), 0))
                key(knee, 'rotation_euler', f, (0, R(-30 * lifting), 0))
                key(ank, 'rotation_euler', f, (0, R(25 * lifting), 0))
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period
            key(self.body, 'location', f, (0, 0, bob * math.sin(t * 2 * math.tau)))
            key(self.body, 'rotation_euler', f, (R(2.5 * math.sin(t * math.tau)), 0, R(2 * math.sin(t * math.tau))))


# =================================================================== FOSSIL SKELETON / SKULL
def fossil_skull(name, loc=(0, 0, 0), heading=0, scale=1.0, broken_horn=False, parent=None):
    """A bone-coloured Triceratops skull (re-using Trike head geometry with bone materials)."""
    t = Trike(name, loc, heading, scale)
    bm_ = bone_mat('bone')
    dk = bone_mat('bone_dark', '#8f7a5a', '#3f3426')
    keep = set([t.neck] + list(t.neck.children_recursive))
    for o in [t.root] + list(t.root.children_recursive):
        if o.type == 'MESH':
            if o not in keep:
                D.objects.remove(o, do_unlink=True)
                continue
            o.data.materials.clear()
            o.data.materials.append(dk if 'eye' in o.name else bm_)
    if broken_horn:
        h = t.horns[0]
        h.scale = (0.45, 1, 1)
    t.neck.location = (-2.6, 0, 0)
    t.neck.rotation_euler = (0, R(-12), 0)
    if parent:
        t.root.parent = parent
    else:
        mn, mx = bbox(t.neck.children_recursive)
        t.root.location.z += (loc[2] - mn.z) + 0.02
    return t


def skeleton(name, loc=(0, 0, 0), heading=0, scale=1.0):
    """Stylised mounted skeleton: vertebrae, ribs, limb bones, fossil skull."""
    root = empty(name, loc)
    root.rotation_euler = (0, 0, R(heading))
    root.scale = (scale,) * 3
    bm_ = bone_mat('bone')
    spine = [(-6.0, 0, 1.0), (-4.6, 0, 1.45), (-3.2, 0, 2.0), (-1.6, 0, 2.6), (0.0, 0, 2.75), (1.3, 0, 2.5), (2.3, 0, 2.2)]
    pts = curve_pts(spine[0], spine[-1], (0, 0, 0.8), 2)
    # vertebrae along polyline
    path = []
    for a, b in zip(spine[:-1], spine[1:]):
        for t in range(6):
            path.append(Vector(a).lerp(Vector(b), t / 6))
    path.append(Vector(spine[-1]))
    for i, p in enumerate(path):
        r = 0.12 if p.x > -3 else 0.12 * max(0.25, (p.x + 6.2) / 3.2)
        sphere(f'{name}_v{i}', tuple(p), (r * 0.9, r, r), bm_, root, 10)
        cone(f'{name}_sp{i}', r * 0.4, 0.01, r * 2.6, tuple(p + Vector((0, 0, r * 0.6))), bm_, root, 6, rot=(0, R(-15), 0))
    # ribs
    for i, p in enumerate([q for q in path if -1.9 < q.x < 1.5]):
        for side in (1, -1):
            depth = 1.0 + 0.25 * math.cos((p.x + 0.2) * 1.4)
            rp = curve_pts(tuple(p), tuple(p + Vector((0.15, 0.7 * side, -depth))), (0, 0.55 * side, 0.15), 8)
            tube(f'{name}_rib{i}{side}', rp, [0.05 - 0.004 * k for k in range(8)], bm_, root, 6)
    # pelvis + scapula
    sphere(name + '_pelvis', (-1.5, 0, 2.35), (0.9, 0.7, 0.35), bm_, root, 18)
    for side in (1, -1):
        tube(f'{name}_scap{side}', curve_pts((1.6, 0.6 * side, 2.4), (1.1, 0.75 * side, 1.4), (0.1, 0.1 * side, 0), 6),
             [0.14, 0.15, 0.13, 0.1, 0.08, 0.06], bm_, root, 8)
    # limbs
    for side in (1, -1):
        for front, x, hz in ((True, 1.2, 1.65), (False, -1.55, 2.0)):
            y = 0.78 * side
            knee = (x + (0.05 if front else -0.1), y, hz * 0.5)
            tube(f'{name}_l1{front}{side}', [(x, y, hz), knee], [0.13, 0.1], bm_, root, 10)
            tube(f'{name}_l2{front}{side}', [knee, (x + 0.05, y, 0.12)], [0.1, 0.08], bm_, root, 10)
            sphere(f'{name}_ft{front}{side}', (x + 0.15, y, 0.06), (0.28, 0.22, 0.06), bm_, root, 12)
    sk = fossil_skull(name + '_skull', (2.3 + 0.0, 0, 0), 0, 1.0, parent=root)
    sk.neck.location = (0.25, 0, 2.1 - 0.0)
    sk.neck.rotation_euler = (0, R(18), 0)
    return root


# =================================================================== ENVIRONMENT
def terrain(size=500, res=160, amp=6.0, flat_r=35, seed=1, mat=None, center=(0, 0), z=0.0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2)
    off = Vector((seed * 31.7, seed * 17.3, 0))
    cx, cy = center
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        d = math.hypot(x - cx, y - cy)
        k = min(1.0, max(0.0, (d - flat_r) / (flat_r * 1.8)))
        n = noise.fractal(Vector((x * 0.012, y * 0.012, 0)) + off, 1.0, 2.0, 5) * amp
        n2 = noise.noise(Vector((x * 0.08, y * 0.08, 3)) + off) * 0.25
        v.co.z = z + n * (0.12 + 0.88 * k) + n2
    o = mesh_obj('terrain', bm, mat or ground_mat('ground'))
    return o


_BVH = {}


def ground_z(o, x, y):
    """Raycast down onto terrain object o."""
    from mathutils.bvhtree import BVHTree
    t = _BVH.get(o.name)
    if t is None:
        t = _BVH[o.name] = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])
    loc = t.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))[0]
    return loc.z if loc is not None else 0.0


def _fern_mesh(name, fronds=9, length=1.3, seed=0):
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(fronds):
        az = i / fronds * math.tau + rnd.uniform(-0.2, 0.2)
        el = rnd.uniform(25, 55)
        L = length * rnd.uniform(0.75, 1.15)
        n = 9
        prev = None
        for k in range(n):
            t = k / (n - 1)
            # arching frond
            r = L * t
            h = math.sin(math.radians(el)) * r - 0.55 * (r ** 2) / L
            c = Vector((math.cos(az) * r * math.cos(math.radians(el * 0.5)), math.sin(az) * r * math.cos(math.radians(el * 0.5)), h + 0.05))
            w = 0.16 * math.sin(math.pi * min(1, t * 1.15 + 0.05)) * L
            side = Vector((-math.sin(az), math.cos(az), 0)) * w
            a = bm.verts.new(c + side)
            b = bm.verts.new(c - side)
            m_ = bm.verts.new(c + Vector((0, 0, 0.02)))
            if prev:
                pa, pb, pm = prev
                bm.faces.new((pa, pm, m_, a))
                bm.faces.new((pm, pb, b, m_))
            prev = (a, b, m_)
    return bm


def fern(src_cache, name, loc, scale=1.0, rot=0.0, seed=0):
    key_ = 'fern%d' % (seed % 4)
    if key_ not in src_cache:
        src_cache[key_] = mesh_obj('src_' + key_, _fern_mesh(key_, seed=seed), leaf_mat('fern', '#3f5a22', '#5f7a2c'))
        src_cache[key_].hide_render = True
        src_cache[key_].hide_viewport = True
    return inst(src_cache[key_], name, loc, (0, 0, rot), scale)


def _cycad(name, seed=0):
    rnd = random.Random(seed)
    trunk_m = skin_mat('trunk', '#4a3c2a', '#5e4c35', '#6b5840', z0=0, z1=2, scale=0.4, mottle='#2e251a', bump=1.2)
    root = empty(name)
    h = rnd.uniform(0.8, 1.6)
    limb(name + '_trunk', [(0, 0, 0), (0, 0, h)], [0.38, 0.3], trunk_m, root)
    lm = leaf_mat('cycad', '#36521f', '#4f6a24')
    for i in range(12):
        az = i / 12 * math.tau + rnd.uniform(-0.15, 0.15)
        L = rnd.uniform(1.4, 2.0)
        el = rnd.uniform(20, 50)
        p0 = Vector((0, 0, h))
        p1 = p0 + Vector((math.cos(az) * L, math.sin(az) * L, math.sin(math.radians(el)) * L * 0.5 - 0.3))
        pts_ = curve_pts(p0, p1, (0, 0, 0.35), 8)
        tube(f'{name}_fr{i}', pts_, [(0.05, 0.22 * math.sin(math.pi * min(1, k / 7 * 1.1 + 0.08)) + 0.02) for k in range(8)], lm, root, 4)
    return root


def conifer(name, loc, h=14, seed=0, parent=None):
    rnd = random.Random(seed)
    bark = skin_mat('bark', '#3a2c20', '#4a3828', '#4f3c2a', z0=0, z1=20, scale=0.5, mottle='#24190f', bump=1.5)
    fol = leaf_mat('conifer', '#1f3418', '#2e4a20', rough=0.8, trans=0.1)
    root = empty(name, loc, parent)
    limb(name + '_t', [(0, 0, -0.5), (0, 0, h * 0.95)], [0.35 * h / 14, 0.08], bark, root)
    tiers = 9
    for i in range(tiers):
        z = h * (0.25 + 0.72 * i / tiers)
        r = h * 0.2 * (1 - i / tiers) + 0.5
        for k in range(3):
            a = rnd.uniform(0, 6.28)
            o = sphere(f'{name}_f{i}_{k}', (math.cos(a) * r * 0.35, math.sin(a) * r * 0.35, z + rnd.uniform(-0.3, 0.3)),
                       (r * 0.75, r * 0.75, h * 0.07), fol, root, 12)
            displace_mesh(o, 0.4 * r, 1.4, seed * 31 + i * 3 + k)
    return root


def palm_tree(name, loc, h=7, seed=0):
    rnd = random.Random(seed)
    bark = skin_mat('palmbark', '#5a4a36', '#6b5940', '#77644a', z0=0, z1=8, scale=0.3, mottle='#3a2e20', bump=1.6)
    lm = leaf_mat('palmleaf', '#3a5a1e', '#5a7a2a')
    root = empty(name, loc)
    lean = rnd.uniform(-0.12, 0.12)
    top = Vector((lean * h, rnd.uniform(-0.1, 0.1) * h, h))
    limb(name + '_t', [p for p in curve_pts((0, 0, 0), tuple(top), (0.3, 0, 0), 5)], [0.28, 0.24, 0.22, 0.2, 0.18], bark, root)
    for i in range(10):
        az = i / 10 * math.tau
        L = rnd.uniform(2.5, 3.4)
        p1 = top + Vector((math.cos(az) * L, math.sin(az) * L, -0.6))
        tube(f'{name}_l{i}', curve_pts(tuple(top), tuple(p1), (0, 0, 0.9), 9),
             [(0.03, 0.32 * math.sin(math.pi * min(1, k / 8 * 1.05 + 0.06)) + 0.02) for k in range(9)], lm, root, 4)
    return root


def rock(name, loc, s=1.0, seed=0, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    o = mesh_obj(name, bm, mat or skin_mat('rock', '#5c564c', '#77705f', '#8a8270', z0=-1, z1=3, scale=0.8, mottle='#3a362f', rough=0.85, bump=1.4), None, loc)
    displace_mesh(o, 0.35, 1.3, seed)
    o.scale = (s * random.Random(seed).uniform(0.8, 1.4), s, s * 0.6)
    return o


def forest(ter, center=(0, 0), radius=(30, 140), n_trees=50, n_ferns=120, n_cycads=10, n_palms=8, n_rocks=10, seed=3,
           fern_r=(4, 40), keep_clear=None, fern_scale=1.0):
    """Scatter vegetation on terrain. keep_clear: list of (x, y, r) circles to avoid."""
    rnd = random.Random(seed)
    cx, cy = center
    cache = {}

    def ok(x, y, extra=0):
        for (kx, ky, kr) in (keep_clear or []):
            if math.hypot(x - kx, y - ky) < kr + extra:
                return False
        return True

    def pos(rmin, rmax):
        for _ in range(30):
            a = rnd.uniform(0, math.tau)
            r = math.sqrt(rnd.uniform(rmin ** 2, rmax ** 2))
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            if ok(x, y, 2):
                return x, y
        return None

    for i in range(n_trees):
        p = pos(*radius)
        if p:
            conifer(f'tree{i}', (p[0], p[1], ground_z(ter, *p)), rnd.uniform(10, 22), seed + i)
    for i in range(n_palms):
        p = pos(radius[0] * 0.5, radius[1] * 0.6)
        if p:
            palm_tree(f'palm{i}', (p[0], p[1], ground_z(ter, *p)), rnd.uniform(5, 9), seed + i)
    for i in range(n_cycads):
        p = pos(fern_r[0] * 1.5, fern_r[1])
        if p:
            c = _cycad(f'cyc{i}', seed + i)
            c.location = (p[0], p[1], ground_z(ter, *p))
            c.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    for i in range(n_ferns):
        p = pos(*fern_r)
        if p:
            f = fern(cache, f'fern{i}', (p[0], p[1], ground_z(ter, *p) - 0.05), rnd.uniform(0.7, 1.6) * fern_scale, rnd.uniform(0, 6.28), i)
            if i % 3 == 0:
                wobble(f, 'rotation_euler', 0, 0.04, 30, i)
    for i in range(n_rocks):
        p = pos(fern_r[0], radius[1] * 0.5)
        if p:
            rock(f'rock{i}', (p[0], p[1], ground_z(ter, *p)), rnd.uniform(0.4, 1.8), seed + i)
    return cache


def mountains(dist=420, n=9, h=(50, 120), seed=5, color='#6f7684'):
    rnd = random.Random(seed)
    m = pbr('mount', color, rough=0.95)
    for i in range(n):
        a = rnd.uniform(0, math.tau)
        d = dist * rnd.uniform(0.85, 1.2)
        o = sphere(f'mtn{i}', (math.cos(a) * d, math.sin(a) * d, -10), (rnd.uniform(90, 180), rnd.uniform(60, 120), rnd.uniform(*h)), m, None, 24)
        displace_mesh(o, 12, 0.02, seed + i)


def dust(name, loc, f, n=10, s=0.8, spread=2.5, color='#a8987a', life=36, seed=0):
    """Expanding, fading dust puffs (emission-free translucent spheres)."""
    rnd = random.Random(seed)
    m = pbr('dust' + color, color, rough=1.0, alpha=0.14)
    root = empty(name, loc)
    for i in range(n):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.2, 0.8))).normalized()
        o = sphere(f'{name}{i}', (0, 0, 0), (1, 1, 1), m, root, 12)
        displace_mesh(o, 0.3, 1.5, seed + i)
        key(o, 'scale', f - 1, (0.01, 0.01, 0.01))
        key(o, 'scale', f, (s * 0.3,) * 3)
        key(o, 'location', f, (0, 0, 0.2))
        key(o, 'scale', f + life, (s * rnd.uniform(1.2, 2.0),) * 3)
        key(o, 'location', f + life, tuple(d * spread * rnd.uniform(0.6, 1.2)))
        key(o, 'scale', f + life + 1, (0.001,) * 3, 'CONSTANT')
    return root
