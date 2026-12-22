"""Cartoon 3D pigeon that morphs into a Velociraptor, part by part. Faces +X, ground z=0, base height ~0.35 m * size.
Morph parts are separate objects scaled from ~0 to 1 (grow beats). Big glossy cartoon eyes (reference style)."""
import math
from mathutils import Vector
from rcore import empty, sphere, cone, limb, tube, curve_pts, pbr, emission, key, R


def _feather(name, col, col2=None, sheen=0.35):
    """Soft cartoon feather coat: overlapping scale pattern (voronoi) + fine streak noise as colour and bump, sheen rim."""
    from rcore import lin
    m = pbr(name, col, rough=0.7, spec=0.3)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    for k in ('Sheen Weight', 'Sheen'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.6
            break
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (60, 60, 60)
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.feature = 'F1'
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 900.0
    nz.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], vo.inputs['Vector'])
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    c = lin(col)
    ramp.color_ramp.elements[0].color = (c[0] * 1.25, c[1] * 1.25, c[2] * 1.25, 1)
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = (c[0] * 0.7, c[1] * 0.7, c[2] * 0.75, 1)
    nt.links.new(vo.outputs['Distance'], ramp.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.25
    nt.links.new(ramp.outputs['Color'], mix.inputs[6])
    nt.links.new(nz.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    nt.links.new(vo.outputs['Distance'], add.inputs[0])
    nt.links.new(nz.outputs['Fac'], add.inputs[1])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.002
    nt.links.new(add.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


class PigeonRaptor:
    def __init__(self, name='pr', loc=(0, 0, 0), heading=0):
        self.name = name
        G = _feather(name + '_grey', '#7d8aa3')
        G2 = _feather(name + '_grey2', '#566179')
        NK = _feather(name + '_neck', '#4f9a7a', sheen=0.8)
        NK2 = _feather(name + '_neck2', '#8a5aa8', sheen=0.8)
        BK = pbr(name + '_beak', '#3a3434', rough=0.35, spec=0.5)
        CERE = pbr(name + '_cere', '#f1ece2', rough=0.6)
        LEG = pbr(name + '_leg', '#e0707a', rough=0.45)
        CLAW = pbr(name + '_claw', '#2a2420', rough=0.3, spec=0.6)
        TOOTH = pbr(name + '_tooth', '#f6f2e6', rough=0.25, spec=0.7)
        GUM = pbr(name + '_mouth', '#a8404a', rough=0.4)
        FE = _feather(name + '_feath', '#7d8796')
        self.root = empty(name, loc, rot=(0, 0, R(heading)))
        self.size = empty(name + '_size', (0, 0, 0), self.root)       # grow beat scales this
        self.body = empty(name + '_body', (0, 0, 0.17), self.size)
        b = self.body
        # torso (egg) + chest
        limb(name + '_torso', [(-0.12, 0, 0.02), (-0.02, 0, 0.03), (0.08, 0, 0.05), (0.13, 0, 0.09)],
             [(0.09, 0.085), (0.122, 0.115), (0.112, 0.106), (0.07, 0.07)], G, b, seg=24)
        # wings (pigeon): folded on the sides; become arms later
        self.wings = []
        for sd in (1, -1):
            w = empty(f'{name}_wing{sd}', (0.03, 0.085 * sd, 0.07), b)
            sphere(w.name + '_m', (-0.04, 0, -0.01), (0.12, 0.022, 0.05), G2, w, 18, rot=(0, R(10), 0))
            for k in range(2):
                sphere(f'{w.name}_bar{k}', (-0.02 - 0.05 * k, 0.012 * sd, 0.0), (0.03, 0.006, 0.035), pbr('wingbar', '#3a3f4a', rough=0.7), w, 10)
            for k in range(6):          # flight feathers: fan out at the tip, tucked along the flank when folded
                a = R(178 + 17 * k)
                L = 0.062 - 0.004 * k
                cx, cz = -0.115 + 0.022 * k + math.cos(a) * L * 0.55, -0.008 + math.sin(a) * L * 0.55
                sphere(f'{w.name}_pr{k}', (cx, 0.004 * sd * (k % 2), cz), (L, 0.007, 0.0165), G2 if k % 2 else FE, w, 12, rot=(0, -a, 0))
            self.wings.append(w)
        # tail fan (pigeon)
        self.fan = empty(name + '_fan', (-0.12, 0, 0.04), b)
        sphere(self.fan.name + '_m', (-0.07, 0, 0.0), (0.09, 0.045, 0.012), G2, self.fan, 16, rot=(0, R(-12), 0))
        sphere(self.fan.name + '_band', (-0.14, 0, -0.012), (0.025, 0.045, 0.011), pbr('tailband', '#30343d', rough=0.7), self.fan, 12)
        # long raptor tail (grows): stiff, slightly upturned
        self.tail = empty(name + '_tail', (-0.12, 0, 0.04), b)
        self.tail_segs = []
        par, x0 = self.tail, 0.0
        prof = [(0.0, 0.05, 0.055), (0.1, 0.044, 0.044), (0.2, 0.034, 0.03), (0.3, 0.026, 0.023), (0.4, 0.019, 0.017), (0.5, 0.012, 0.011), (0.57, 0.004, 0.004)]
        for i in range(3):
            if i:
                e = empty(f'{self.tail.name}_s{i}', (-0.2, 0, 0), par)
                self.tail_segs.append(e); par = e
            q = prof[2 * i:2 * i + 3]
            limb(f'{self.tail.name}_m{i}', [(-(r_[0] - 0.2 * i) + (0.02 if k == 0 else 0), 0, 0.0) for k, r_ in enumerate(q)], [(r_[1], r_[2]) for r_ in q], G, par, seg=16)
            for k in range(4):
                xx = 0.03 + 0.05 * k + 0.2 * i
                if xx > 0.12 and xx < 0.56:
                    for sd in (1, -1):       # frond feathers along both sides, swept back
                        sphere(f'{self.tail.name}_f{i}{k}{sd}', (-(xx - 0.2 * i) - 0.02, 0.024 * sd, 0.0), (0.042, 0.011, 0.005), FE if k % 2 else G2, par, 10, rot=(0, 0, R(28 * sd)))
        self.tail.scale = (0.001, 1, 1)
        # neck + head
        self.neck = empty(name + '_neckr', (0.11, 0, 0.07), b)
        limb(name + '_neckm', [(0, 0, 0), (0.035, 0, 0.06), (0.05, 0, 0.11)], [(0.06, 0.058), (0.048, 0.046), (0.04, 0.04)], NK, self.neck, seg=48)
        sphere(name + '_neckp', (0.035, 0.0, 0.07), (0.045, 0.05, 0.03), NK2, self.neck, 48)
        self.head = empty(name + '_head', (0.055, 0, 0.13), self.neck)
        h = self.head
        sphere(name + '_skull', (0, 0, 0), (0.06, 0.052, 0.054), G, h, 22)
        # beak (pigeon)
        self.beak = empty(name + '_beakr', (0.05, 0, -0.008), h)
        cone(self.beak.name + '_m', 0.017, 0.002, 0.056, (0, 0, 0), BK, self.beak, 10, rot=(0, R(95), 0))
        sphere(self.beak.name + '_cere', (0.004, 0, 0.011), (0.015, 0.014, 0.009), CERE, self.beak, 10)
        # toothy snout (grows)
        self.snout = empty(name + '_snout', (0.03, 0, -0.012), h)
        limb(self.snout.name + '_up', [(0, 0, 0.01), (0.06, 0, 0.004), (0.11, 0, -0.004)], [(0.032, 0.03), (0.022, 0.02), (0.011, 0.01)], G, self.snout)
        self.jaw = empty(name + '_jaw', (0.0, 0, -0.01), self.snout)
        limb(self.jaw.name + '_m', [(0, 0, 0), (0.06, 0, -0.004), (0.1, 0, -0.006)], [(0.026, 0.014), (0.018, 0.01), (0.009, 0.006)], G, self.jaw)
        sphere(self.snout.name + '_gum', (0.05, 0, -0.008), (0.05, 0.016, 0.004), GUM, self.snout, 10)
        for sd in (1, -1):
            for k in range(6):
                x = 0.02 + 0.015 * k
                cone(f'{self.snout.name}_t{sd}{k}', 0.004, 0.0, 0.012, (x, (0.019 - 0.0016 * k) * sd, -0.006), TOOTH, self.snout, 6, rot=(R(180), 0, 0))
        self.snout.scale = (0.001, 0.001, 0.001)
        # big cartoon eyes
        W = pbr('eye_white', '#fbfaf6', rough=0.12, spec=0.7)
        IR = pbr(name + '_iris', '#f08a24', rough=0.1, spec=0.8)
        PU = pbr('eye_pupil', '#090807', rough=0.05, spec=0.9)
        self.eyes, self.gaze, self.lids = [], [], []
        for sd in (1, -1):
            e = empty(f'{name}_eye{sd}', (0.014, 0.043 * sd, 0.022), h)
            e.scale = (1.35, 1.35, 1.35)
            sphere(e.name + '_w', (0, 0, 0), (0.024, 0.02, 0.026), W, e, 18)
            g = empty(e.name + '_g', (0, 0, 0), e)
            self.gaze.append(g)
            sphere(e.name + '_i', (0.008, 0.012 * sd, 0.0), (0.016, 0.012, 0.017), IR, g, 14)
            sphere(e.name + '_p', (0.013, 0.016 * sd, 0.0), (0.01, 0.008, 0.011), PU, g, 12)
            sphere(e.name + '_h', (0.018, 0.019 * sd, 0.008), (0.004,) * 3, emission('eye_hl', '#ffffff', 6), g, 8)
            self.lids.append(sphere(e.name + '_lid', (0.0, 0.0, 0.012), (0.0262, 0.0222, 0.016), G, e, 18))
            self.eyes.append(e)
        # raptor arms (grow out of the wings)
        self.arms = []
        for sd in (1, -1):
            a = empty(f'{name}_arm{sd}', (0.09, 0.07 * sd, 0.03), b)
            limb(a.name + '_m', [(0, 0, 0), (0.05, 0.01 * sd, -0.04), (0.11, 0.015 * sd, -0.05)], [0.018, 0.013, 0.01], G, a)
            for k in range(5):
                sphere(f'{a.name}_q{k}', (0.02 + 0.02 * k, 0.012 * sd, -0.05 - 0.004 * k), (0.022, 0.004, 0.03), FE, a, 8, rot=(0, R(-30), 0))
            for k, dy in enumerate((-0.008, 0.0, 0.008)):
                path = curve_pts((0.11, 0.015 * sd + dy, -0.05), (0.14, 0.015 * sd + dy, -0.075), bend=(0.012, 0, 0.008), n=6)
                tube(f'{a.name}_c{k}', [tuple(p) for p in path], [0.004 * (1 - i / 6) + 0.0008 for i in range(6)], CLAW, a, seg=6)
            a.scale = (0.001, 0.001, 0.001)
            self.arms.append(a)
        # legs + feet, with the sickle claw on toe II (grows)
        self.legs, self.sickles = {}, []
        self.stance = empty(name + '_stance', (0, 0, 0.17), self.size)
        for sd in (1, -1):
            piv = empty(f'{name}_leg{sd}', (0.0, 0.04 * sd, -0.06), self.stance)
            limb(piv.name + '_th', [(0, 0, 0.02), (0.01, 0, -0.03)], [0.045, 0.03], G, piv)
            limb(piv.name + '_sh', [(0.01, 0, -0.03), (-0.005, 0, -0.07), (0.0, 0, -0.108)], [0.014, 0.012, 0.011], LEG, piv)
            ft = empty(piv.name + '_ft', (0.0, 0, -0.108), piv)
            for k, a_ in enumerate((-0.4, 0.0, 0.4)):
                limb(f'{ft.name}_toe{k}', [(0, 0, 0), (0.035 * math.cos(a_), 0.035 * math.sin(a_), -0.002)], [0.006, 0.004], LEG, ft)
            limb(ft.name + '_back', [(0, 0, 0), (-0.025, 0, -0.002)], [0.005, 0.004], LEG, ft)
            sk = empty(ft.name + '_sickle', (0.008, 0.008 * sd, 0.004), ft)
            path = curve_pts((0, 0, 0), (0.022, 0, 0.032), bend=(0.016, 0, -0.004), n=8)
            tube(sk.name + '_m', [tuple(p) for p in path], [0.006 * (1 - i / 8) + 0.0008 for i in range(8)], CLAW, sk, seg=8)
            sk.scale = (0.001, 0.001, 0.001)
            self.sickles.append(sk)
            self.legs[sd] = (piv, ft)

    # ------------------------------------------------------------------ morph + animation
    def grow(self, f, obj, to=1.0, dur=8, frm=0.001, overshoot=1.18, axes=(0, 1, 2)):
        def sc(v):
            s = list(obj.scale)
            for a in axes:
                s[a] = v
            return tuple(s)
        key(obj, 'scale', f - 1, sc(frm))
        key(obj, 'scale', f + dur, sc(to * overshoot))
        key(obj, 'scale', f + dur + 6, sc(to))

    def shrink(self, f, obj, dur=6):
        key(obj, 'scale', f - 1)
        key(obj, 'scale', f + dur, (0.001, 0.001, 0.001))

    def set_size(self, f, s, ip='BEZIER'):
        key(self.size, 'scale', f, (s, s, s), ip)

    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def look(self, f, pitch=0, yaw=0, roll=0, ip='BEZIER'):
        key(self.head, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def bob(self, f0, f1, period=10, amt=0.02):
        for f in range(f0, f1, period):
            key(self.neck, 'location', f, (0.11, 0, 0.07))
            key(self.neck, 'location', f + period // 2, (0.11 + amt, 0, 0.07))

    def walk(self, f0, f1, period=12, amp=28):
        q = max(2, period // 4)
        for sd, (piv, ft) in self.legs.items():
            ph = 0.0 if sd == 1 else 0.5
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                key(piv, 'rotation_euler', f, (0, R(-amp * math.sin(t * math.tau)), 0))
        self.bob(f0, f1, period // 2 or 2)

    def jaw_open(self, f, ang=20):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0))

    def lid(self, f, v, ip='BEZIER'):
        """Eyelids: 0 = wide open, 0.5 = rest (half lid), 1 = shut."""
        A = ((0, 0, 0.027), (0.8, 0.8, 0.5)); B = ((0, 0, 0.012), (1, 1, 1)); S = ((0.001, 0, 0.0), (1.27, 1.55, 1.95))
        a, b, u = (A, B, v * 2) if v < 0.5 else (B, S, v * 2 - 1)
        import bpy
        for e in self.eyes:
            o = bpy.data.objects[e.name + '_lid']
            key(o, 'location', f, tuple(x + (y - x) * u for x, y in zip(a[0], b[0])), ip)
            key(o, 'scale', f, tuple(x + (y - x) * u for x, y in zip(a[1], b[1])), ip)

    def eye_size(self, f, k=1.0, ip='BEZIER'):
        for e in self.eyes:
            key(e, 'scale', f, (1.35 * k,) * 3, ip)

    def blink(self, f, rest=0.5):
        self.lid(f - 2, rest); self.lid(f, 1.0); self.lid(f + 1, 1.0); self.lid(f + 4, rest)

    def wing(self, f, flap=0, spread=0, sd=None, ip='BEZIER'):
        """Open wings: spread 0 folded .. 90 straight out; flap + is up."""
        for i, w in enumerate(self.wings):
            side = 1 if i == 0 else -1
            if sd is not None and sd != side:
                continue
            k = min(1.0, spread / 40.0)
            key(w, 'rotation_euler', f, (R(80 * k), R(flap), R(-spread * side)), ip)
            key(w, 'scale', f, (1 + 0.6 * k, 1 + 0.2 * k, 1 + 0.35 * k), ip)

    def leg(self, f, a, b=None, ip='BEZIER'):
        """Leg pitch in degrees for (+1, -1) sides; + swings the foot back."""
        for sd, v in ((1, a), (-1, a if b is None else b)):
            key(self.legs[sd][0], 'rotation_euler', f, (0, R(v), 0), ip)


def add_fuzz(p, length=0.012, count=2500, children=12):
    """Short feather fuzz (particle hair) on every feathered mesh of the hero."""
    import bpy
    for o in [p.root] + list(p.root.children_recursive):
        if o.type != 'MESH' or not o.data.materials:
            continue
        mn = o.data.materials[0].name
        if not any(k in mn for k in ('_grey', '_neck', '_feath')):
            continue
        area = sum(f.area for f in o.data.polygons)
        n = max(80, int(count * min(area / 0.05, 4)))
        ps = o.modifiers.new('fuzz', 'PARTICLE_SYSTEM').particle_system
        st = ps.settings
        st.type = 'HAIR'
        st.count = n
        st.hair_length = length
        st.child_type = 'INTERPOLATED'
        st.child_percent = children
        st.rendered_child_count = children
        st.root_radius = 0.0012
        st.tip_radius = 0.0002
        st.use_hair_bspline = True
        st.render_type = 'PATH'
        st.material = 1
        st.factor_random = 0.3
        st.roughness_2 = 0.02
        o.data.materials.append(o.data.materials[0])


def tufts(p, seed=3):
    """Feather tufts on the silhouette (head crest, cheeks, chest, back, thighs, wing edge) - reference-style fluff."""
    import random
    rnd = random.Random(seed)
    G = [m for m in bpy_data_mats() if m.name.endswith('_grey')][0]
    N = [m for m in bpy_data_mats() if m.name.endswith('_neck')][0]
    spots = [(p.head, (-0.02, 0, 0.05), 0.022, (R(-40), R(-60))), (p.head, (-0.035, 0, 0.04), 0.02, (0, R(-75))),
             (p.head, (0.0, 0, 0.055), 0.018, (0, R(-30)))]
    for sd in (1, -1):
        pass
    for k in range(10):     # chest ruff + back ridge
        a = k / 9
        spots.append((p.body, (0.14 - 0.02 * a, 0.0, 0.0 + 0.08 * a), 0.045, (0, R(70 - 20 * a))))
        spots.append((p.body, (-0.12 + 0.2 * a, 0.0, 0.115 + 0.01 * math.sin(a * 3)), 0.036, (0, R(-84 + 20 * a))))
    for (par, loc, r, (rx, ry)) in spots:
        for j in range(3):
            o = cone(f'{p.name}_tuft_{len(par.children)}_{j}', r * 0.45, 0.0, r * rnd.uniform(1.4, 2.0),
                     tuple(Vector(loc) + Vector((rnd.uniform(-0.006, 0.006), rnd.uniform(-0.006, 0.006), 0))),
                     N if par is p.neck else G, par, 6, rot=(rx + rnd.uniform(-0.3, 0.3), ry + rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6.28)))
            o.scale = (1, 0.45, 1)


def bpy_data_mats():
    import bpy
    return list(bpy.data.materials)
