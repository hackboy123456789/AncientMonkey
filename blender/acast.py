"""Argentinosaurus (titanosaur sauropod), Mapusaurus and props for 'Why It Sucked to Be an Argentinosaurus'."""
import bpy, bmesh, math, random
from mathutils import Vector
from rcore import *
from rcast import TRex, dust

NECK_N = 6
TAIL_N = 7


class Argento:
    """Quadruped facing +X, ground z=0. ~33 m long, ~7 m at the shoulder at scale 1.
    Neck/tail are chains of pivots so they can curve (neck pitch < 0 = raise)."""

    def __init__(self, name='argo', loc=(0, 0, 0), heading=0, scale=1.0, baby=False, tone=0):
        S = scale
        self.S = S
        self.name = name
        tones = [('#4a4434', '#7d7258', '#b5a88a', '#36301f'),
                 ('#4f4536', '#86745a', '#bfae8e', '#3a3022')]
        bk, md, bl, mo = tones[tone % 2]
        self.skin = skin_mat(name + '_skin', bk, md, bl, z0=2.5 * S, z1=7.5 * S, scale=S * 0.5, mottle=mo, bump=0.8)
        self.eyem = pbr('eye_wet', '#0b0806', rough=0.05, spec=0.9)
        self.toothm = pbr('peg_tooth', '#ddd2b4', rough=0.4, spec=0.5)
        self.mouthm = pbr('argo_mouth', '#5a2a24', rough=0.45)
        self.nailm = horn_mat(name + '_nail', '#5a5040', '#2a241a')
        sk = self.skin
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, 0), self.root)
        # ---- torso (hips at x=-3.5, shoulders at x=+3.8; titanosaurs have broad, barrel bodies)
        pts = [(-5.0, 0, 5.6), (-3.4, 0, 6.3), (-1.2, 0, 6.6), (1.2, 0, 6.8), (3.4, 0, 7.0), (4.9, 0, 6.9)]
        rad = [(1.3, 1.25), (2.0, 1.85), (2.45, 2.3), (2.5, 2.35), (2.1, 2.0), (1.45, 1.4)]
        self.torso = limb(name + '_torso', pts, rad, sk, self.body, seg=28)
        # belly sag
        sphere(name + '_belly', (0.2, 0, 5.0), (3.6, 2.1, 1.5), sk, self.body, 24)
        # ---- legs: elephant-like pillars
        self.legs = {}
        for side in (1, -1):
            for front in (True, False):
                if front:
                    piv = empty(f'{name}_legF{side}', (3.6, 1.55 * side, 6.0), self.body)
                    up_pts, up_r = [(0, 0, 0.6), (0.05, 0, -1.4), (0.0, 0, -3.0)], [(0.9, 1.0), (0.7, 0.72), (0.55, 0.55)]
                    kz, low = -3.0, 2.9
                else:
                    piv = empty(f'{name}_legH{side}', (-3.4, 1.6 * side, 5.7), self.body)
                    up_pts, up_r = [(0, 0, 0.8), (0.15, 0, -1.3), (0.25, 0, -2.8)], [(1.15, 1.3), (0.9, 0.9), (0.62, 0.62)]
                    kz, low = -2.8, 2.8
                limb(piv.name + '_u', up_pts, up_r, sk, piv)
                knee = empty(piv.name + '_k', (up_pts[-1][0], 0, kz), piv)
                limb(piv.name + '_l', [(0, 0, 0.2), (0.0, 0, -low * 0.5), (0.02, 0, -low + 0.15)],
                     [(0.55, 0.55), (0.48, 0.48), (0.5, 0.5)], sk, knee)
                # flat round foot pad + claws
                sphere(piv.name + '_ft', (0.05, 0, -low + 0.18), (0.7, 0.66, 0.25), sk, knee, 20)
                for k in range(3):
                    a = (k - 1) * 0.5
                    cone(piv.name + f'_n{k}', 0.12, 0.0, 0.3, (0.55 + 0.1 * math.cos(a), 0.4 * math.sin(a), -low + 0.12),
                         self.nailm, knee, 8, rot=(0, R(100), a))
                self.legs[(front, side)] = (piv, knee)
        self.foot_drop = 6.0  # leg pivot height above ground (approx)
        # ---- neck chain
        self.neck = []
        seg_len = 2.15
        parent = self.body
        base = (4.6, 0, 7.1)
        r0, r1 = 1.3, 0.5
        for i in range(NECK_N):
            p = empty(f'{name}_neck{i}', base if i == 0 else (seg_len, 0, 0), parent)
            ra = r0 + (r1 - r0) * (i / NECK_N)
            rb = r0 + (r1 - r0) * ((i + 1) / NECK_N)
            limb(p.name + '_m', [(-0.25, 0, 0), (seg_len * 0.5, 0, 0), (seg_len + 0.3, 0, 0)],
                 [(ra, ra * 1.08), ((ra + rb) / 2, (ra + rb) / 2 * 1.08), (rb, rb * 1.08)], sk, p, seg=20)
            self.neck.append(p)
            parent = p
        # neck rest pose: rises at ~30 deg then levels out slightly
        self.neck_rest = [-34, -2, 0, 4, 6, 8]
        for p, a in zip(self.neck, self.neck_rest):
            p.rotation_euler = (0, R(a), 0)
        # ---- head
        self.head = empty(name + '_head', (seg_len + 0.15, 0, 0), self.neck[-1])
        h = self.head
        h.scale = (1.45, 1.45, 1.45)
        limb(name + '_skull', [(-0.25, 0, 0.05), (0.3, 0, 0.12), (0.8, 0, 0.02), (1.2, 0, -0.12)],
             [(0.36, 0.4), (0.38, 0.42), (0.3, 0.3), (0.22, 0.2)], sk, h)
        sphere(name + '_nares', (0.35, 0, 0.42), (0.32, 0.22, 0.16), sk, h, 14)
        self.jaw = empty(name + '_jaw', (0.05, 0, -0.18), h)
        limb(name + '_jawm', [(-0.1, 0, 0.0), (0.55, 0, -0.08), (1.1, 0, -0.04)], [(0.3, 0.17), (0.25, 0.14), (0.18, 0.1)], sk, self.jaw)
        sphere(name + '_mouth', (0.7, 0, -0.12), (0.5, 0.2, 0.05), self.mouthm, h, 12)
        for k in range(7):
            ang = (k - 3) / 3.0
            y = 0.17 * ang
            x = 1.13 - 0.08 * abs(ang) ** 2 * 3
            cone(f'{name}_tooth{k}', 0.025, 0.02, 0.1, (x, y, -0.22), self.toothm, h, 6, rot=(R(180), 0, 0))
        for side in (1, -1):
            sphere(f'{name}_eye{side}', (0.18, 0.33 * side, 0.18), (0.07, 0.05, 0.06), self.eyem, h, 14)
            sphere(f'{name}_lid{side}', (0.18, 0.31 * side, 0.24), (0.12, 0.07, 0.05), sk, h, 12)
        # ---- tail chain
        self.tail = []
        parent = self.body
        tl = [2.0, 2.0, 1.9, 1.8, 1.6, 1.4, 1.3]
        tr = [1.25, 1.0, 0.78, 0.58, 0.42, 0.28, 0.17, 0.06]
        for i in range(TAIL_N):
            p = empty(f'{name}_tail{i}', (-4.8, 0, 5.6) if i == 0 else (-tl[i - 1], 0, 0), parent)
            limb(p.name + '_m', [(0.3, 0, 0), (-tl[i] * 0.5, 0, 0), (-tl[i] - 0.25, 0, 0)],
                 [(tr[i], tr[i] * 1.1), ((tr[i] + tr[i + 1]) / 2,) * 2, (tr[i + 1], tr[i + 1] * 1.05)], sk, p, seg=18)
            self.tail.append(p)
            parent = p
        self.tail_rest = [-9, -4, -3, -2, -1, 0, 1]
        for p, a in zip(self.tail, self.tail_rest):
            p.rotation_euler = (0, R(a), 0)

    # ---------------------------------------------------------- animation API
    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def neck_pose(self, f, pitch=0.0, yaw=0.0, curl=0.0, roll=0.0, ip='BEZIER'):
        """pitch: extra raise(<0)/lower(>0) spread over the base; yaw: total side bend spread along the chain;
        curl: extra bend toward the head (positive = head down)."""
        for i, p in enumerate(self.neck):
            wp = (0.6, 0.25, 0.1, 0.05, 0.0, 0.0)[i]
            a = self.neck_rest[i] + pitch * wp + curl * (i / NECK_N)
            key(p, 'rotation_euler', f, (R(roll / NECK_N), R(a), R(yaw / NECK_N)), ip)

    def head_rot(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.head, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def jawk(self, f, ang, ip='BEZIER'):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0), ip)

    def munch(self, f0, f1, period=10, ang=16):
        for f in range(f0, f1, period):
            self.jawk(f, 2)
            self.jawk(f + period // 2, ang)
        self.jawk(f1, 0)

    def tail_pose(self, f, yaw=0.0, lift=0.0, ip='BEZIER'):
        for i, p in enumerate(self.tail):
            key(p, 'rotation_euler', f, (0, R(self.tail_rest[i] + lift / TAIL_N), R(yaw / TAIL_N)), ip)

    def tail_sway(self, f0, f1, period=72, amp=18, phase=0.0):
        q = max(2, period // 4)
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period + phase
            for i, p in enumerate(self.tail):
                lag = i * 0.08
                key(p, 'rotation_euler', f, (0, R(self.tail_rest[i]), R(amp / TAIL_N * math.sin((t - lag) * math.tau))))

    def tail_whip(self, f, side=1, amp=70, dur=16):
        """Big swing to one side and back (tail as a weapon)."""
        self.tail_pose(f - 6)
        for i, p in enumerate(self.tail):
            key(p, 'rotation_euler', f + i, (0, R(self.tail_rest[i]), R(side * amp / TAIL_N)))
            key(p, 'rotation_euler', f + dur + i, (0, R(self.tail_rest[i]), R(-side * amp * 0.25 / TAIL_N)))
            key(p, 'rotation_euler', f + dur * 2 + i, (0, R(self.tail_rest[i]), 0))

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def body_loc(self, f, dx=0, dz=0, dy=0, ip='BEZIER'):
        key(self.body, 'location', f, (dx, dy, dz), ip)

    def stand(self, f):
        for (front, side), (piv, knee) in self.legs.items():
            key(piv, 'rotation_euler', f, (0, 0, 0))
            key(knee, 'rotation_euler', f, (0, 0, 0))
        key(self.body, 'location', f, (0, 0, 0))

    def walk(self, f0, f1, period=40, amp=14, bob=0.12, lift=18):
        """Slow lateral-sequence walk."""
        phases = {(False, 1): 0.0, (True, 1): 0.25, (False, -1): 0.5, (True, -1): 0.75}
        q = max(2, period // 8)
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
            key(self.body, 'rotation_euler', f, (R(1.5 * math.sin(t * math.tau)), 0, R(0.8 * math.sin(t * math.tau))))

    def breathe(self, f0, f1, period=72, amt=0.015):
        for f in range(f0, f1 + period, period // 2):
            s = 1 + amt * (1 if ((f - f0) // (period // 2)) % 2 else 0)
            key(self.torso, 'scale', f, (1, s, s))

    def head_world(self, f):
        bpy.context.scene.frame_set(f)
        return wpos(self.head)


# =================================================================== MAPUSAURUS
class Mapu(TRex):
    """Carcharodontosaurid: re-uses the big theropod rig with a longer, narrower skull look and warmer striped skin."""

    def __init__(self, name='mapu', loc=(0, 0, 0), heading=0, scale=0.9, tone=0):
        super().__init__(name, loc, heading, scale)
        cols = [('#3b2a1e', '#7a4e32', '#b8946e', '#24170f'), ('#33291f', '#6d5236', '#a99272', '#1e160e')][tone % 2]
        m = skin_mat(name + '_mskin', *cols[:3], z0=2.2 * scale, z1=4.4 * scale, scale=scale, mottle=cols[3],
                     pattern=(('#2a1a10', '#6a3a22'), 0.22))
        for o in bpy.data.objects:
            if o.name.startswith(name + '_') and o.type == 'MESH' and o.data.materials and o.data.materials[0] == self.skin:
                o.data.materials[0] = m
        self.skin = m
        # smaller arms read better for a carcharodontosaur; slim the head a touch
        self.head.scale = (1.12, 0.86, 0.92)
        sphere(name + '_crest', (0.9, 0, 0.32), (0.75, 0.06, 0.08), m, self.head, 12)


# =================================================================== PROPS
def elephant(name='eleph', loc=(0, 0, 0), heading=0, scale=1.0):
    """~3.2 m at the shoulder African elephant."""
    m = skin_mat(name + '_m', '#5a5652', '#77726c', '#8a857e', z0=0, z1=3.5, scale=0.6, mottle='#4a4642', rough=0.85, bump=1.2)
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (scale,) * 3
    limb(name + '_body', [(-1.6, 0, 2.3), (-0.6, 0, 2.5), (0.6, 0, 2.6), (1.3, 0, 2.5)],
         [(0.95, 1.0), (1.15, 1.15), (1.1, 1.15), (0.8, 0.9)], m, root)
    for x, y in ((1.0, 0.55), (1.0, -0.55), (-1.2, 0.55), (-1.2, -0.55)):
        limb(f'{name}_leg{x}{y}', [(x, y, 2.0), (x, y, 1.0), (x, y, 0.15)], [0.38, 0.32, 0.34], m, root)
        sphere(f'{name}_ft{x}{y}', (x + 0.05, y, 0.1), (0.38, 0.36, 0.12), m, root, 14)
    sphere(name + '_head', (1.85, 0, 2.95), (0.75, 0.62, 0.72), m, root, 20)
    limb(name + '_trunk', [(2.45, 0, 2.7), (2.75, 0, 1.9), (2.8, 0, 1.0), (2.95, 0, 0.55)], [0.28, 0.2, 0.14, 0.1], m, root)
    tm = pbr(name + '_tusk', '#efe6d0', rough=0.35)
    for s in (1, -1):
        sphere(f'{name}_ear{s}', (1.55, 0.72 * s, 2.95), (0.55, 0.08, 0.8), m, root, 16, rot=(0, 0, R(-25 * s)))
        limb(f'{name}_tusk{s}', [(2.3, 0.28 * s, 2.45), (2.65, 0.35 * s, 2.0), (3.05, 0.32 * s, 1.95)], [0.09, 0.07, 0.02], tm, root)
        sphere(f'{name}_eye{s}', (2.25, 0.45 * s, 3.15), (0.05, 0.04, 0.04), pbr('e_eye', '#050403', rough=0.1), root, 8)
    limb(name + '_tail', [(-2.4, 0, 2.6), (-2.6, 0, 1.8), (-2.62, 0, 1.3)], [0.07, 0.05, 0.03], m, root)
    return root


def school_bus(name='bus', loc=(0, 0, 0), heading=0):
    """12 m yellow school bus, facing +X."""
    root = empty(name, loc, rot=(0, 0, R(heading)))
    y = pbr(name + '_y', '#f2b10f', rough=0.4, spec=0.5)
    k = pbr(name + '_k', '#151515', rough=0.6)
    g = pbr(name + '_g', '#22323e', rough=0.05, spec=1.0)
    box(name + '_body', (11.0, 2.5, 2.6), (-0.5, 0, 1.9), y, root)
    box(name + '_hood', (1.4, 2.3, 1.2), (5.6, 0, 1.2), y, root)
    for s in (1, -1):
        box(f'{name}_stripe{s}', (11.02, 0.02, 0.12), (-0.5, 1.26 * s, 1.55), k, root)
        box(f'{name}_stripe2{s}', (11.02, 0.02, 0.12), (-0.5, 1.26 * s, 2.0), k, root)
        for i in range(9):
            box(f'{name}_win{s}{i}', (0.9, 0.02, 0.7), (-5.2 + i * 1.12, 1.27 * s, 2.6), g, root)
        for x in (4.6, -3.6):
            sphere(f'{name}_wh{s}{x}', (x, 1.15 * s, 0.5), (0.5, 0.18, 0.5), k, root, 16)
    box(name + '_wind', (0.02, 2.3, 1.0), (5.0, 0, 2.7), g, root)
    box(name + '_bump', (0.2, 2.5, 0.25), (6.35, 0, 0.75), k, root)
    return root


def grandma(name='granny', loc=(0, 0, 0), heading=0):
    """Power-walking grandma: lilac tracksuit, white hair bun, handbag."""
    root = empty(name, loc, rot=(0, 0, R(heading)))
    sm, pm = pbr(name + '_s', '#9b7fc2', rough=0.8), pbr(name + '_p', '#7a62a6', rough=0.8)
    km, hm = pbr(name + '_k', '#e0b49a', rough=0.55), pbr(name + '_h', '#eeeeee', rough=0.7)
    legs, arms = [], []
    for s in (1, -1):
        lp = empty(f'{name}_legp{s}', (0, 0.1 * s, 0.9), root)
        limb(f'{name}_leg{s}', [(0, 0, 0.02), (0.02, 0, -0.42), (0, 0, -0.84)], [0.08, 0.062, 0.052], pm, lp)
        sphere(f'{name}_shoe{s}', (0.06, 0, -0.85), (0.13, 0.055, 0.05), pbr('sneaker', '#f4f4f4', rough=0.6), lp, 10)
        ap = empty(f'{name}_armp{s}', (0, 0.22 * s, 1.38), root)
        limb(f'{name}_arm{s}', [(0, 0, 0), (0.03, 0.03 * s, -0.25), (0.08, 0.04 * s, -0.5)], [0.05, 0.042, 0.038], sm, ap)
        sphere(f'{name}_hand{s}', (0.09, 0.04 * s, -0.55), (0.045, 0.035, 0.05), km, ap, 10)
        legs.append(lp)
        arms.append(ap)
    limb(name + '_torso', [(0, 0, 0.92), (0, 0, 1.15), (0.02, 0, 1.4)], [(0.18, 0.13), (0.18, 0.13), (0.2, 0.12)], sm, root, up=(1, 0, 0))
    sphere(name + '_head', (0.03, 0, 1.58), (0.1, 0.085, 0.115), km, root, 16)
    sphere(name + '_hair', (0.0, 0, 1.63), (0.105, 0.092, 0.095), hm, root, 16)
    sphere(name + '_bun', (-0.06, 0, 1.73), (0.06, 0.06, 0.06), hm, root, 12)
    gm = pbr(name + '_gl', '#30302a', rough=0.3, metal=0.6)
    for s in (1, -1):
        cone(f'{name}_lens{s}', 0.025, 0.025, 0.006, (0.12, 0.035 * s, 1.6), gm, root, 12, rot=(0, R(90), 0))
    bag = pbr(name + '_bag', '#8a2a3a', rough=0.5)
    box(name + '_bag', (0.2, 0.08, 0.16), (0.09, 0.0, -0.7), bag, arms[0])
    return root, legs, arms


def power_walk(legs, arms, f0, f1, period=12, amp=32):
    q = max(1, period // 4)
    for f in range(f0, f1 + q, q):
        t = (f - f0) / period
        for i, (lp, ap) in enumerate(zip(legs, arms)):
            s = math.sin((t + 0.5 * i) * math.tau)
            key(lp, 'rotation_euler', f, (0, R(-amp * s), 0))
            key(ap, 'rotation_euler', f, (0, R(amp * 1.3 * s), 0))


def farmer(name='farmer', loc=(0, 0, 0), heading=0):
    """1987 Patagonian farmer: checked shirt, jeans, straw hat (re-uses qcast.human)."""
    from qcast import human
    return human(name, loc, heading, shirt='#a83a2a', pants='#34507a', skin='#c08a62', hat=True)


def shell_mat(name='eggshell'):
    return skin_mat(name, '#b8a888', '#cbbd9e', '#d8cbb0', z0=-1, z1=1, scale=0.08, mottle='#b8a888', rough=0.7, bump=0.3)


def egg(name='egg', loc=(0, 0, 0), r=0.075, parent=None):
    """Titanosaur egg ~15 cm (coconut-sized): near-spherical."""
    return sphere(name, loc, (r, r, r * 0.97), shell_mat(), parent, 20)


def coconut(name='coco', loc=(0, 0, 0), r=0.08, parent=None):
    m = skin_mat('coconut', '#4a3220', '#6a4a2e', '#7a5a38', z0=-1, z1=1, scale=0.05, mottle='#3a2616', rough=0.95, bump=2.0)
    return sphere(name, loc, (r, r * 0.92, r * 0.92), m, parent, 18)


def vertebra(name='vert', loc=(0, 0, 0), heading=0, scale=1.0, mat=None, parent=None):
    """Dorsal vertebra ~1.6 m tall (centrum + neural arch + spine + transverse processes)."""
    m = mat or bone_mat(name + '_bm', '#b8a07a', '#6a5236')
    root = empty(name, loc, parent, rot=(0, 0, R(heading)))
    root.scale = (scale,) * 3
    limb(name + '_cent', [(-0.22, 0, 0.3), (0.0, 0, 0.3), (0.22, 0, 0.3)], [(0.27, 0.27), (0.22, 0.22), (0.28, 0.28)], m, root)
    limb(name + '_arch', [(0, 0, 0.5), (0, 0, 0.95)], [(0.16, 0.13), (0.11, 0.1)], m, root)
    limb(name + '_spine', [(0, 0, 0.95), (-0.04, 0, 1.3), (-0.06, 0, 1.62)], [(0.06, 0.16), (0.05, 0.13), (0.07, 0.11)], m, root)
    for s in (1, -1):
        limb(f'{name}_tp{s}', [(0, 0.12 * s, 1.0), (0, 0.5 * s, 1.18), (0, 0.78 * s, 1.24)], [0.12, 0.1, 0.09], m, root)
        limb(f'{name}_lam{s}', [(0, 0.12 * s, 0.75), (-0.02, 0.06 * s, 1.35)], [0.05, 0.035], m, root)
    displace_mesh(bpy.data.objects[name + '_cent'], 0.008, 3, 3)
    return root


def big_bone(name='bigbone', loc=(0, 0, 0), heading=0, length=1.6, mat=None, parent=None):
    """Long limb bone (the 'log'): shaft with knobbly ends, lying on its side along X."""
    m = mat or bone_mat(name + '_bm', '#a08868', '#5a4630')
    root = empty(name, loc, parent, rot=(0, 0, R(heading)))
    L = length
    limb(name + '_shaft', [(-L / 2, 0, 0.0), (-L / 4, 0, 0.02), (L / 4, 0, 0.02), (L / 2, 0, 0.0)],
         [(0.2, 0.18), (0.13, 0.12), (0.13, 0.12), (0.22, 0.19)], m, root)
    sphere(name + '_e1', (-L / 2 - 0.05, 0.05, 0.0), (0.2, 0.26, 0.2), m, root, 14)
    sphere(name + '_e2', (L / 2 + 0.06, -0.04, 0.02), (0.22, 0.24, 0.21), m, root, 14)
    for o in (name + '_shaft', name + '_e1', name + '_e2'):
        displace_mesh(bpy.data.objects[o], 0.03, 4, hash(o) % 50)
    return root


def gas_puffs(name, loc, f, n=7, s=1.6, spread=4.0, life=40, seed=0, color='#8fbf4a', parent=None, rise=1.5, dirv=None):
    """Cartoon green fart clouds (soft emissive-tinted translucent blobs)."""
    rnd = random.Random(seed)
    m = pbr('gas' + color, color, rough=1.0, alpha=0.32, emit=color, emit_s=0.35)
    root = empty(name, loc, parent)
    for i in range(n):
        if dirv is not None:
            side = Vector((-dirv.y, dirv.x, 0))
            d = (Vector(dirv) * rnd.uniform(0.6, 1.0) + side * rnd.uniform(-0.6, 0.6) + Vector((0, 0, rnd.uniform(0.0, 0.4)))).normalized()
        else:
            d = Vector((rnd.uniform(-1.0, -0.2), rnd.uniform(-1, 1), rnd.uniform(0.1, 0.7))).normalized()
        o = sphere(f'{name}{i}', (0, 0, 0), (1, 1, 1), m, root, 14)
        displace_mesh(o, 0.25, 1.2, seed + i)
        fi = f + i * 2
        key(o, 'scale', fi - 1, (0.01,) * 3)
        key(o, 'scale', fi + 2, (s * 0.4,) * 3)
        key(o, 'location', fi, (0, 0, 0))
        key(o, 'scale', fi + life, (s * rnd.uniform(1.2, 1.9),) * 3)
        key(o, 'location', fi + life, tuple(d * spread * rnd.uniform(0.6, 1.2) + Vector((0, 0, rise))))
        key(o, 'scale', fi + life + 1, (0.001,) * 3, 'CONSTANT')
    return root


def bug(name='bug', loc=(0, 0, 0), parent=None):
    """Small buzzing insect (dragonfly-ish) ~12 cm."""
    root = empty(name, loc, parent)
    bm = pbr(name + '_b', '#2a3a2a', rough=0.3, spec=0.7, metal=0.3)
    wm = pbr(name + '_w', '#d8e8f0', rough=0.1, alpha=0.35)
    limb(name + '_body', [(-0.07, 0, 0), (0.0, 0, 0), (0.04, 0, 0)], [0.008, 0.012, 0.014], bm, root)
    sphere(name + '_hd', (0.05, 0, 0), (0.014, 0.016, 0.013), pbr(name + '_e', '#7a1a10', rough=0.1), root, 10)
    wings = []
    for s in (1, -1):
        w = empty(f'{name}_wp{s}', (0.01, 0.01 * s, 0.006), root)
        sphere(f'{name}_wing{s}', (0, 0.045 * s, 0), (0.016, 0.045, 0.002), wm, w, 10)
        wings.append(w)
    return root, wings


def buzz(root, wings, f0, f1):
    for f in range(f0, f1, 1):
        a = 45 if f % 2 else -30
        for i, w in enumerate(wings):
            key(w, 'rotation_euler', f, (R(a * (1 if i == 0 else -1)), 0, 0), 'CONSTANT')


def footprint_pit(name, loc, ter_mat=None, r=1.3, depth=0.8):
    """Deep muddy sauropod footprint: glossy dark mud surface, slightly sunken, with a low lumpy rim."""
    mud = pbr(name + '_mud', '#3a2a1a', rough=0.18, spec=0.7)
    rim = ter_mat or pbr('pitrim', '#5e4a32', rough=0.95)
    root = empty(name, loc)
    cone(name + '_pit', r, r, 0.04, (0, 0, -0.04), mud, root, 32)
    for k in range(9):
        a = k / 9 * math.tau
        o = sphere(f'{name}_lump{k}', (math.cos(a) * r * 1.08, math.sin(a) * r * 1.08, -0.06), (r * 0.42, r * 0.3, 0.16), rim, root, 12,
                   rot=(0, 0, a))
        displace_mesh(o, 0.05, 2, k)
    return root


def keychain(name='keychain', loc=(0, 0, 0), parent=None):
    """Tourist souvenir keychain: ring + chain + tiny sauropod silhouette tag."""
    met = pbr(name + '_met', '#d8d0b8', rough=0.2, metal=1.0)
    tag = pbr(name + '_tag', '#3a8ac8', rough=0.3, spec=0.6)
    root = empty(name, loc, parent)
    bmr = bmesh.new()
    bmesh.ops.create_circle(bmr, cap_ends=False, segments=32, radius=0.35)
    o = mesh_obj(name + '_ring', bmr, met, root)
    mod = o.modifiers.new('sk', 'SKIN')
    for v in o.data.skin_vertices[0].data:
        v.radius = (0.03, 0.03)
    for i in range(4):
        sphere(f'{name}_ch{i}', (0, 0, -0.4 - i * 0.1), (0.035, 0.012, 0.05), met, root, 8)
    box(name + '_tag', (0.9, 0.06, 0.55), (0, 0, -1.2), tag, root)
    return root
