"""Therizinosaurus + props for 'Why It Sucked to Be a Therizinosaurus' (6 Shorts)."""
import bpy, bmesh, math, random
from mathutils import Vector
from rcore import *
from rcast import TRex, dust


def fluff_mat(name, color='#7a5434', tip='#b08a5e'):
    """Soft, slightly translucent fuzz: noise-mixed colour, full roughness, sheen-ish rim."""
    m = pbr(name, color, rough=1.0, spec=0.2)
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 55.0
    nz.inputs['Detail'].default_value = 10.0
    nz.inputs['Roughness'].default_value = 0.7
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    set_ramp(ramp.color_ramp, [(0.35, color), (0.75, tip)])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    for k in ('Sheen Weight', 'Sheen'):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 0.12
            break
    return m


def _fuzz_ball(name, loc, sc, mat, parent, seed):
    o = sphere(name, loc, sc, mat, parent, 16)
    displace_mesh(o, 0.1 * max(sc), 6.0, seed)
    return o


class Theri:
    """Biped facing +X, ground z=0. ~10 m long at scale 1, hips ~2.9 m, head up to ~5.6 m.
    Upright, pot-bellied, long neck, tiny beaked head, long arms with three huge curved claws, short tail."""

    def __init__(self, name='theri', loc=(0, 0, 0), heading=0, scale=0.8, fluff=0.35, tone=0):
        S = scale
        self.S = S
        self.name = name
        bk, md, bl, mo = [('#5a3e26', '#8a6440', '#d6c09a', '#3a2818'), ('#4a4a34', '#76704a', '#cfc6a0', '#30301e')][tone % 2]
        self.skin = skin_mat(name + '_skin', bk, md, bl, z0=1.6 * S, z1=3.6 * S, scale=max(S, 0.7) * 1.4, mottle=mo, bump=0.5)
        self.clawm = horn_mat(name + '_claw', '#ece2c8', '#3a2e20', axis='Z', rough=0.35)
        self.beakm = pbr(name + '_beak', '#2a2219', rough=0.35, spec=0.6)
        self.eyem = pbr('eye_wet', '#0b0806', rough=0.05, spec=0.9)
        self.fluffm = fluff_mat(name + '_fluff')
        sk = self.skin
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, 0), self.root)
        b = self.body
        # ---- torso: tail base -> hips -> pot belly -> chest -> shoulders (body tilted up toward the front)
        pts = [(-0.9, 0, 3.05), (-0.2, 0, 3.0), (0.6, 0, 2.85), (1.3, 0, 3.15), (1.8, 0, 3.7), (2.05, 0, 4.15)]
        rad = [(0.55, 0.55), (0.85, 0.85), (1.05, 1.0), (0.85, 0.8), (0.6, 0.55), (0.42, 0.4)]
        self.torso = limb(name + '_torso', pts, rad, sk, b, seg=26)
        self.belly = sphere(name + '_belly', (0.55, 0, 2.35), (1.35, 1.12, 1.1), sk, b, 24)
        # ---- tail: short, 3 segments
        self.tail = []
        parent = b
        tl = [0.9, 0.8, 0.7]
        tr = [0.5, 0.36, 0.22, 0.08]
        for i in range(3):
            p = empty(f'{name}_tail{i}', (-0.9, 0, 3.05) if i == 0 else (-tl[i - 1], 0, 0), parent)
            limb(p.name + '_m', [(0.2, 0, 0), (-tl[i] * 0.5, 0, 0), (-tl[i] - 0.12, 0, 0)],
                 [(tr[i], tr[i]), ((tr[i] + tr[i + 1]) / 2,) * 2, (tr[i + 1], tr[i + 1])], sk, p, seg=14)
            p.rotation_euler = (0, R(6 + 3 * i), 0)
            self.tail.append(p)
            parent = p
        # ---- legs: stocky, 4 toes
        self.legs = {}
        for side in (1, -1):
            piv = empty(f'{name}_leg{side}', (0.0, 0.68 * side, 2.75), b)
            limb(piv.name + '_th', [(0, 0, 0.3), (0.15, 0, -0.5), (0.3, 0, -1.15)], [(0.6, 0.65), (0.46, 0.48), (0.3, 0.3)], sk, piv)
            knee = empty(piv.name + '_k', (0.3, 0, -1.15), piv)
            limb(knee.name + '_sh', [(0, 0, 0.05), (-0.15, 0, -0.5), (-0.28, 0, -0.95)], [0.3, 0.24, 0.18], sk, knee)
            ank = empty(knee.name + '_a', (-0.28, 0, -0.95), knee)
            limb(ank.name + '_mt', [(0, 0, 0.03), (0.04, 0, -0.3), (0.08, 0, -0.55)], [0.17, 0.15, 0.14], sk, ank)
            for k in range(4):
                a_ = (k - 1.5) * 0.32
                limb(ank.name + f'_toe{k}', [(0.08, 0, -0.55), (0.08 + 0.25 * math.cos(a_), 0.2 * math.sin(a_), -0.6),
                                            (0.08 + 0.45 * math.cos(a_), 0.36 * math.sin(a_), -0.62)], [0.1, 0.08, 0.06], sk, ank)
                cone(ank.name + f'_cl{k}', 0.06, 0, 0.14, (0.08 + 0.52 * math.cos(a_), 0.4 * math.sin(a_), -0.62),
                     self.beakm, ank, 8, rot=(0, R(100), a_))
            self.legs[side] = (piv, knee, ank)
        # ---- arms: long, hanging forward, three huge curved claws (biggest ~1 m)
        self.arms = {}
        self.claw_tips = {}
        for side in (1, -1):
            sh = empty(f'{name}_arm{side}', (1.75, 0.62 * side, 3.6), b)
            limb(sh.name + '_up', [(0, 0, 0.05), (0.25, 0.04 * side, -0.5), (0.4, 0.06 * side, -0.95)], [0.26, 0.2, 0.15], sk, sh)
            el = empty(sh.name + '_el', (0.4, 0.06 * side, -0.95), sh)
            limb(el.name + '_lo', [(0, 0, 0.03), (0.25, 0, -0.4), (0.42, 0, -0.78)], [0.15, 0.12, 0.1], sk, el)
            hd = empty(el.name + '_hand', (0.42, 0, -0.8), el)
            sphere(hd.name + '_palm', (0.06, 0, -0.06), (0.16, 0.12, 0.12), sk, hd, 14)
            tips = []
            for k, ln in enumerate((1.25, 0.95, 0.7)):
                yy = (k - 1) * 0.09
                path = curve_pts((0.12, yy, -0.08), (0.12 + 0.25 * ln, yy, -0.08 - ln), bend=(0.32 * ln, 0, 0.12 * ln), n=9)
                rr = [0.085 - 0.085 * (i / 8) ** 1.3 + 0.004 for i in range(9)]
                tube(f'{hd.name}_claw{k}', [tuple(p) for p in path], [(r * 0.75, r) for r in rr], self.clawm, hd, seg=10)
                tips.append(empty(f'{hd.name}_tip{k}', tuple(path[-1]), hd))
            self.arms[side] = (sh, el, hd)
            self.claw_tips[side] = tips
        # ---- neck: long, rising; tiny head with a beak
        self.neck = empty(name + '_neck', (2.05, 0, 4.15), b)
        limb(name + '_neckm', [(-0.2, 0, -0.1), (0.25, 0, 0.45), (0.55, 0, 0.95), (0.8, 0, 1.3)],
             [(0.38, 0.36), (0.3, 0.29), (0.24, 0.23), (0.2, 0.19)], sk, self.neck)
        self.head = empty(name + '_head', (0.85, 0, 1.33), self.neck)
        h = self.head
        limb(name + '_skull', [(-0.12, 0, 0.0), (0.12, 0, 0.02), (0.36, 0, -0.04), (0.55, 0, -0.1)],
             [(0.2, 0.19), (0.18, 0.16), (0.11, 0.1), (0.06, 0.05)], sk, h)
        for side in (1, -1):
            sphere(f'{name}_eye{side}', (0.1, 0.15 * side, 0.08), (0.05, 0.03, 0.045), self.eyem, h, 14)
            sphere(f'{name}_hl{side}', (0.125, 0.165 * side, 0.1), (0.012, 0.008, 0.012), emission('eye_hl', '#ffffff', 6), h, 8)
        cone(name + '_beakU', 0.08, 0.01, 0.16, (0.58, 0, -0.1), self.beakm, h, 12, rot=(0, R(98), 0))
        self.jaw = empty(name + '_jaw', (0.0, 0, -0.09), h)
        limb(name + '_jawm', [(-0.06, 0, 0.0), (0.25, 0, -0.04), (0.5, 0, -0.05)], [(0.14, 0.06), (0.1, 0.05), (0.05, 0.03)], sk, self.jaw)
        cone(name + '_beakL', 0.05, 0.01, 0.1, (0.52, 0, -0.05), self.beakm, self.jaw, 10, rot=(0, R(95), 0))
        # ---- fluff: fuzz clumps on neck, back, arms, thighs, tail. Scale group via self.fluff root.
        self.fluff = []
        rng = random.Random(hash(name) & 0xffff)
        spots = []
        for t in range(9):     # neck
            u = t / 8
            spots.append((self.neck, (-0.1 + 0.85 * u, 0, 0.0 + 1.25 * u + 0.1), 0.32 - 0.12 * u))
        for t in range(12):    # back ridge + shoulders
            u = t / 11
            spots.append((b, (-0.8 + 2.8 * u, 0, 3.55 + 0.75 * u * u), 0.6 - 0.18 * u))
            if 0.15 < u < 0.85:
                for sd in (1, -1):
                    spots.append((b, (-0.6 + 2.4 * u, 0.45 * sd, 3.35 + 0.6 * u * u), 0.45))
        for side in (1, -1):
            sh, el, hd = self.arms[side]
            spots += [(sh, (0.2, 0.1 * side, -0.4), 0.3), (el, (0.15, 0.05 * side, -0.3), 0.24)]   # arm 'wings'
            piv = self.legs[side][0]
            spots += [(piv, (0.05, 0.25 * side, -0.1), 0.5)]
            for k in range(3):
                spots.append((b, (0.2 + 0.6 * k, 0.75 * side, 2.9 + 0.35 * k), 0.45))
        for i, tp in enumerate(self.tail):
            spots.append((tp, (-0.4, 0, 0.1), 0.42 - 0.1 * i))
        for k, (par, p, r) in enumerate(spots):
            o = _fuzz_ball(f'{name}_fz{k}', p, (r * rng.uniform(1.1, 1.4), r * rng.uniform(0.9, 1.1), r * rng.uniform(0.9, 1.15)),
                           self.fluffm, par, k)
            self.fluff.append((o, tuple(o.scale)))
        self.set_fluff(0, fluff, ip='CONSTANT')

    # ---------------------------------------------------------- animation API
    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def set_fluff(self, f, amt, ip='BEZIER'):
        """amt 0 = bald, 0.35 = light fuzz (default), 1 = full fluffball."""
        k = 0.001 if amt <= 0 else 0.45 + 0.75 * amt
        for o, s0 in self.fluff:
            key(o, 'scale', f, tuple(v * k for v in s0), ip)

    def poof(self, f, amt=1.0, dur=6, frm=0.35):
        self.set_fluff(f - 1, frm)
        self.set_fluff(f + dur, amt * 1.15)
        self.set_fluff(f + dur + 5, amt)

    def head_rot(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.neck, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def look(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.head, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def jawk(self, f, ang, ip='BEZIER'):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0), ip)

    def munch(self, f0, f1, period=8, ang=16):
        for f in range(f0, f1, period):
            self.jawk(f, 0)
            self.jawk(f + period // 2, ang)
        self.jawk(f1, 0)

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def body_loc(self, f, dx=0, dz=0, dy=0, ip='BEZIER'):
        key(self.body, 'location', f, (dx, dy, dz), ip)

    def arm(self, f, side, sh=0, el=0, hand=0, spread=0, ip='BEZIER'):
        """sh/el/hand: pitch in degrees (negative = raise forward/up). spread: swing outward."""
        a, e, h = self.arms[side]
        key(a, 'rotation_euler', f, (R(spread * side), R(sh), 0), ip)
        key(e, 'rotation_euler', f, (0, R(el), 0), ip)
        key(h, 'rotation_euler', f, (0, R(hand), 0), ip)

    def arms_rest(self, f, ip='BEZIER'):
        for s in (1, -1):
            self.arm(f, s, 0, 0, 0, 0, ip)

    def arms_up(self, f, ip='BEZIER'):
        """Threat display: arms raised and spread, claws forward."""
        for s in (1, -1):
            self.arm(f, s, -95, -35, -20, 28, ip)

    def reach(self, f, side=1, ip='BEZIER'):
        """Reach up to a branch above and in front of the head."""
        self.arm(f, side, -150, -10, -30, 8, ip)

    def pull(self, f, side=1, ip='BEZIER'):
        self.arm(f, side, -60, -40, 10, 4, ip)

    def stand(self, f):
        for side, (piv, knee, ank) in self.legs.items():
            for o in (piv, knee, ank):
                key(o, 'rotation_euler', f, (0, 0, 0))

    def breathe(self, f0, f1, period=60, amt=0.02):
        for f in range(f0, f1 + period, period // 2):
            k = 1 + (amt if ((f - f0) // (period // 2)) % 2 else 0)
            key(self.belly, 'scale', f, (1.35 * k, 1.12 * k, 1.1 * k))

    def walk(self, f0, f1, period=34, amp=16, bob=0.07, waddle=6.0):
        """Slow walk with a side-to-side waddle (body roll)."""
        q = max(2, period // 4)
        for side, (piv, knee, ank) in self.legs.items():
            ph = 0.0 if side == 1 else 0.5
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                s = math.sin(t * math.tau)
                lifting = max(0.0, math.cos(t * math.tau))
                key(piv, 'rotation_euler', f, (0, R(-amp * s), 0))
                key(knee, 'rotation_euler', f, (0, R(-24 * lifting), 0))
                key(ank, 'rotation_euler', f, (0, R(20 * lifting), 0))
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period
            key(self.body, 'location', f, (0, 0, bob * math.sin(t * 2 * math.tau)))
            key(self.body, 'rotation_euler', f, (R(waddle * math.sin(t * math.tau)), 0, R(2.5 * math.sin(t * math.tau))))

    def head_world(self, f):
        bpy.context.scene.frame_set(f)
        return self.head.matrix_world.translation.copy()

    def claw_world(self, f, side=1, k=0):
        bpy.context.scene.frame_set(f)
        return self.claw_tips[side][k].matrix_world.translation.copy()

    def hand_world(self, f, side=1):
        bpy.context.scene.frame_set(f)
        return self.arms[side][2].matrix_world.translation.copy()


def tarbosaurus(name='tarbo', loc=(0, 0, 0), heading=0, scale=0.75):
    """A TRex rig re-skinned (darker, banded) as Tarbosaurus."""
    r = TRex(name, loc, heading, scale)
    m = skin_mat(name + '_tskin', '#3a3428', '#6a5a40', '#b0a080', z0=2.2 * scale, z1=4.4 * scale, scale=scale, mottle='#241e16')
    for o in [r.root] + list(r.root.children_recursive):
        if o.type == 'MESH' and o.data.materials and 'skin' in o.data.materials[0].name:
            o.data.materials[0] = m
    return r


# =================================================================== PROPS
def big_claw(name, loc=(0, 0, 0), length=1.0, parent=None, rot=(0, 0, 0), mat=None):
    """A single giant curved claw standing on its base (for close-ups / fossil finds)."""
    root = empty(name, loc, parent, rot)
    m = mat or horn_mat(name + '_m', '#ece2c8', '#3a2e20', axis='Z', rough=0.35)
    path = curve_pts((0, 0, 0), (0.45 * length, 0, length), bend=(-0.25 * length, 0, 0.05), n=12)
    rr = [0.11 * length * (1 - (i / 11) ** 1.2) + 0.004 for i in range(12)]
    tube(name + '_c', [tuple(p) for p in path], [(r * 0.7, r) for r in rr], m, root, seg=12)
    return root


def ruler(name, loc, length=1.0, parent=None, rot=(0, 0, 0)):
    root = empty(name, loc, parent, rot)
    y = pbr(name + '_y', '#f2c81c', rough=0.5)
    k = pbr(name + '_k', '#1a1a1a', rough=0.6)
    box(name + '_b', (length, 0.08, 0.02), (length / 2, 0, 0), y, root)
    for i in range(11):
        box(f'{name}_t{i}', (0.008, 0.05 if i % 5 else 0.08, 0.025), (length * i / 10, 0.0, 0.005), k, root)
    return root


def turtle(name='turtle', loc=(0, 0, 0), heading=0, s=1.0, scythe=True):
    """Cartoon giant turtle with scythe claws (Maleev's 1954 idea)."""
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (s, s, s)
    shell = pbr(name + '_sh', '#4f6a3a', rough=0.5)
    rim = pbr(name + '_rim', '#c9b67a', rough=0.6)
    skn = pbr(name + '_sk', '#8aa05a', rough=0.6)
    o = sphere(name + '_shell', (0, 0, 0.9), (2.0, 1.6, 0.9), shell, root, 28)
    sphere(name + '_plast', (0, 0, 0.55), (2.0, 1.55, 0.3), rim, root, 24)
    for k in range(6):
        a = k / 6 * math.tau
        sphere(f'{name}_scute{k}', (0.9 * math.cos(a), 0.75 * math.sin(a), 1.55), (0.42, 0.36, 0.1), pbr(name + '_sc', '#5f7c44', rough=0.5), root, 12)
    sphere(name + '_scute_c', (0, 0, 1.78), (0.5, 0.45, 0.1), pbr(name + '_sc', '#5f7c44', rough=0.5), root, 12)
    neck = empty(name + '_neck', (1.9, 0, 0.8), root)
    limb(name + '_nk', [(0, 0, 0), (0.5, 0, 0.25), (0.9, 0, 0.35)], [0.32, 0.27, 0.25], skn, neck)
    hd = empty(name + '_head', (1.0, 0, 0.38), neck)
    sphere(name + '_hd', (0.15, 0, 0), (0.42, 0.33, 0.3), skn, hd, 18)
    for sd in (1, -1):
        sphere(f'{name}_eyew{sd}', (0.3, 0.2 * sd, 0.15), (0.11, 0.08, 0.11), pbr('t_eyew', '#ffffff', rough=0.3), hd, 12)
        sphere(f'{name}_eyep{sd}', (0.38, 0.24 * sd, 0.15), (0.05, 0.04, 0.06), pbr('eye_wet', '#0b0806', rough=0.05), hd, 10)
    claws = []
    for sx in (1, -1):
        for sd in (1, -1):
            leg = empty(f'{name}_leg{sx}{sd}', (1.2 * sx, 1.3 * sd, 0.55), root)
            limb(leg.name + '_m', [(0, 0, 0), (0.25 * sx, 0.3 * sd, -0.25), (0.35 * sx, 0.45 * sd, -0.5)], [0.3, 0.26, 0.22], skn, leg)
            if scythe and sx == 1:
                c = big_claw(f'{name}_sc{sd}', (0.45, 0.45 * sd, -0.45), 1.4, leg, rot=(R(90 * sd), R(70), 0))
                claws.append(c)
    return root, neck, claws


def scythe(name, loc, parent=None, rot=(0, 0, 0), s=1.0):
    root = empty(name, loc, parent, rot)
    root.scale = (s, s, s)
    wood = pbr(name + '_w', '#7a5a34', rough=0.7)
    steel = pbr(name + '_s', '#c8ccd2', rough=0.2, metal=1.0)
    cone(name + '_h', 0.04, 0.04, 1.8, (0, 0, 0.9), wood, root, 10)
    path = curve_pts((0, 0, 1.75), (1.0, 0, 1.4), bend=(0.1, 0, 0.25), n=10)
    rr = [(0.012, 0.09 * (1 - i / 9) + 0.01) for i in range(10)]
    tube(name + '_b', [tuple(p) for p in path], rr, steel, root, seg=8)
    return root


def dinner_table(name, loc, heading=0, s=1.0):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (s, s, s)
    wood = pbr(name + '_w', '#6a4424', rough=0.6)
    cloth = pbr(name + '_c', '#e8e0d0', rough=0.8)
    box(name + '_top', (5.0, 1.8, 0.12), (0, 0, 1.0), wood, root)
    box(name + '_cloth', (5.1, 1.9, 0.02), (0, 0, 1.07), cloth, root)
    for sx in (1, -1):
        for sy in (1, -1):
            box(f'{name}_l{sx}{sy}', (0.12, 0.12, 1.0), (2.3 * sx, 0.75 * sy, 0.5), wood, root)
    return root


def plate_dish(name, loc, parent=None, food='steak'):
    root = empty(name, loc, parent)
    sphere(name + '_pl', (0, 0, 0.02), (0.36, 0.36, 0.03), pbr('china', '#f4f4f0', rough=0.25, spec=0.7), root, 20)
    if food == 'steak':
        o = sphere(name + '_st', (0, 0, 0.08), (0.26, 0.18, 0.06), pbr('steak', '#7a2a1a', rough=0.45, spec=0.6), root, 16)
        displace_mesh(o, 0.02, 6, 3)
        cone(name + '_bone', 0.03, 0.03, 0.34, (0.0, 0.05, 0.12), pbr('bone_w', '#efe6d0', rough=0.5), root, 8, rot=(0, R(90), R(20)))
    else:
        sphere(name + '_bowl', (0, 0, 0.12), (0.26, 0.26, 0.12), pbr('bowl', '#d8a060', rough=0.4), root, 18)
        lm = leaf_mat('fernleaf', '#4f8a3a', '#7ab04a')
        for k in range(7):
            a = k / 7 * math.tau
            cone(f'{name}_f{k}', 0.05, 0.0, 0.45, (0.05 * math.cos(a), 0.05 * math.sin(a), 0.2), lm, root, 6,
                 rot=(R(30) * math.sin(a), R(30) * math.cos(a), a))
    return root


def door(name, loc, heading=0, s=1.0):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (s, s, s)
    wood = pbr(name + '_w', '#8a5a30', rough=0.6)
    fr = pbr(name + '_f', '#e6dcc8', rough=0.6)
    box(name + '_fl', (0.2, 0.3, 4.4), (0, -1.3, 2.2), fr, root)
    box(name + '_fr', (0.2, 0.3, 4.4), (0, 1.3, 2.2), fr, root)
    box(name + '_ft', (0.2, 2.8, 0.25), (0, 0, 4.4), fr, root)
    box(name + '_wall', (0.3, 12, 6), (0.1, -7.4, 3), pbr(name + '_wl', '#c8b896', rough=0.8), root)
    box(name + '_wall2', (0.3, 12, 6), (0.1, 7.4, 3), pbr(name + '_wl', '#c8b896', rough=0.8), root)
    hinge = empty(name + '_hinge', (0, -1.2, 0), root)
    box(name + '_d', (0.12, 2.4, 4.3), (0, 1.2, 2.15), wood, hinge)
    sphere(name + '_knob', (0.12, 2.1, 2.1), (0.08, 0.08, 0.08), pbr('brass', '#c8a040', rough=0.2, metal=1.0), hinge, 10)
    return root, hinge


def pear(name, loc, s=1.0, parent=None):
    root = empty(name, loc, parent)
    root.scale = (s, s, s)
    m = pbr(name + '_m', '#b8c83a', rough=0.45, spec=0.5)
    sphere(name + '_b', (0, 0, 0.35), (0.38, 0.38, 0.36), m, root, 22)
    sphere(name + '_t', (0, 0, 0.75), (0.22, 0.22, 0.28), m, root, 18)
    cone(name + '_stem', 0.02, 0.015, 0.16, (0, 0, 1.08), pbr('stem', '#5a3a1a', rough=0.7), root, 6)
    return root


def snail(name, loc, heading=0, s=1.0):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (s, s, s)
    shell = pbr(name + '_sh', '#b07a3a', rough=0.4)
    body = pbr(name + '_b', '#c8b890', rough=0.5, spec=0.6)
    limb(name + '_foot', [(-0.3, 0, 0.05), (0.1, 0, 0.06), (0.4, 0, 0.12)], [0.08, 0.09, 0.06], body, root)
    sphere(name + '_shell', (-0.05, 0, 0.25), (0.22, 0.12, 0.22), shell, root, 16)
    for sd in (1, -1):
        cone(f'{name}_ant{sd}', 0.012, 0.008, 0.16, (0.42, 0.04 * sd, 0.16), body, root, 6, rot=(0, R(-30), 0))
    return root


def fossil_slab(name, loc, parent=None, rot=(0, 0, 0)):
    """Beipiaosaurus-style slab: grey rock, dark bone outline, feather filaments around it."""
    root = empty(name, loc, parent, rot)
    rockm = pbr(name + '_r', '#8a8478', rough=0.9)
    bonem = pbr(name + '_bn', '#4a3a2a', rough=0.7)
    fm = pbr(name + '_f', '#6a5a48', rough=0.9)
    box(name + '_slab', (2.6, 1.8, 0.15), (0, 0, 0), rockm, root)
    spine = [(-1.0, 0.0), (-0.5, 0.1), (0.0, 0.15), (0.5, 0.25), (0.8, 0.5), (0.9, 0.7)]
    tube(name + '_sp', [(x, y, 0.08) for x, y in spine], [0.035] * len(spine), bonem, root, seg=6)
    for x, y in [(-0.1, 0.15), (0.3, 0.2)]:
        tube(name + f'_lg{x}', [(x, y, 0.08), (x - 0.15, y - 0.4, 0.08), (x + 0.05, y - 0.75, 0.08)], [0.03, 0.025, 0.02], bonem, root, seg=6)
    rng = random.Random(7)
    for k in range(60):
        i = rng.randrange(len(spine) - 1)
        x, y = spine[i]
        a = rng.uniform(0.4, 2.7)
        L = rng.uniform(0.15, 0.32)
        tube(f'{name}_fil{k}', [(x, y, 0.08), (x + L * math.cos(a) * 0.5, y + L * math.sin(a) * 0.5, 0.085), (x + L * math.cos(a), y + L * math.sin(a), 0.08)],
             [0.006, 0.005, 0.002], fm, root, seg=4)
    return root


def dig_tent(name, loc, heading=0):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    can = pbr(name + '_c', '#c8b88a', rough=0.85)
    wood = pbr(name + '_w', '#6a4a2a', rough=0.7)
    for sd in (1, -1):
        box(f'{name}_side{sd}', (3.0, 0.05, 2.4), (0, 1.0 * sd, 1.0), can, root, rot=(R(-35 * sd), 0, 0))
    for sx in (1, -1):
        cone(f'{name}_pole{sx}', 0.04, 0.04, 2.1, (1.5 * sx, 0, 1.05), wood, root, 8)
    return root


def map_board(name, loc, heading=0, parent=None):
    """Flat stylised map: sandy Mongolia blob with a red pin."""
    root = empty(name, loc, parent, rot=(0, 0, R(heading)))
    box(name + '_sea', (8, 5, 0.05), (0, 0, 0), pbr(name + '_s', '#3a6a9a', rough=0.6), root)
    o = sphere(name + '_land', (0, 0, 0.06), (3.2, 1.6, 0.04), pbr(name + '_l', '#d8b878', rough=0.8), root, 24)
    displace_mesh(o, 0.25, 1.2, 4)
    pin = empty(name + '_pin', (0.4, 0.2, 0.08), root)
    cone(name + '_pn', 0.03, 0.0, 0.6, (0, 0, 0.3), pbr('pinm', '#d0281c', rough=0.3), pin, 8, rot=(R(180), 0, 0))
    sphere(name + '_ph', (0, 0, 0.62), (0.14, 0.14, 0.14), pbr('pinm', '#d0281c', rough=0.3), pin, 12)
    return root, pin


def meter(name, loc, heading=0):
    """'Fluff-o-meter': dial on a post with a needle (needle empty rotates on Y)."""
    root = empty(name, loc, rot=(0, 0, R(heading)))
    wood = pbr(name + '_w', '#5a4028', rough=0.7)
    face = pbr(name + '_f', '#f2ead8', rough=0.6)
    box(name + '_post', (0.12, 0.12, 1.6), (0, 0, 0.8), wood, root)
    cone(name + '_dial', 0.6, 0.6, 0.06, (0, 0, 2.1), face, root, 28, rot=(0, R(90), 0))
    for k, c in enumerate(('#7ac04a', '#f2c81c', '#e05a2a')):
        cone(f'{name}_band{k}', 0.06, 0.06, 0.02, (0.04, -0.35 + 0.35 * k, 2.35 - 0.12 * abs(k - 1)), pbr(f'{name}_b{k}', c, rough=0.6), root, 10, rot=(0, R(90), 0))
    nd = empty(name + '_needle', (0.05, 0, 2.1), root)
    box(name + '_nd', (0.02, 0.03, 0.5), (0, 0, 0.25), pbr('needle', '#c0201c', rough=0.4), nd)
    return root, nd


def branch(name, loc, parent=None, rot=(0, 0, 0), length=3.0):
    """Leafy branch hanging from above (for claw pulls)."""
    root = empty(name, loc, parent, rot)
    bark = pbr(name + '_bk', '#5a4028', rough=0.8)
    lm = leaf_mat(name + '_lf', '#4f7a2e', '#7aa040')
    tube(name + '_t', [(0, 0, 0), (length * 0.5, 0, -0.15), (length, 0, -0.1)], [0.12, 0.08, 0.04], bark, root, seg=8)
    rng = random.Random(len(name))
    for k in range(26):
        x = rng.uniform(0.6, length)
        o = sphere(f'{name}_lf{k}', (x, rng.uniform(-0.4, 0.4), rng.uniform(-0.35, 0.15)), (0.28, 0.14, 0.05), lm, root, 8,
                   rot=(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 3)))
    return root
