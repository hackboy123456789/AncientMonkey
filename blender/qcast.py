"""Quetzalcoatlus + comparison props (giraffe, human, small plane, pigeon, lizard)."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix
from rcore import *

D = bpy.data


def R(d):
    return math.radians(d)


def nrm(*v):
    return Vector(v).normalized()


# ------------------------------------------------------------------ materials
def fuzz_mat(name, top='#8f8a80', side='#d6d1c6', under='#ece8de', fuzz=1.0, rough=0.85):
    """Pycnofibre 'fuzz': normal-based top/belly shading (orientation independent), soft noisy bump."""
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.15
    b.inputs['Sheen Weight'].default_value = 0.6 * fuzz
    b.inputs['Sheen Roughness'].default_value = 0.4
    b.inputs['Subsurface Weight'].default_value = 0.05
    geo = N('ShaderNodeNewGeometry')
    sep = N('ShaderNodeSeparateXYZ')
    L(geo.outputs['Normal'], sep.inputs[0])
    mr = N('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -0.8
    mr.inputs['From Max'].default_value = 0.9
    L(sep.outputs['Z'], mr.inputs['Value'])
    ramp = N('ShaderNodeValToRGB')
    set_ramp(ramp.color_ramp, [(0.0, under), (0.5, side), (1.0, top)])
    L(mr.outputs[0], ramp.inputs['Fac'])
    tc = N('ShaderNodeTexCoord')
    nz = N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 5
    L(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N('ShaderNodeMixRGB')
    mx.blend_type = 'MULTIPLY'
    mrn = N('ShaderNodeMapRange')
    mrn.inputs['From Min'].default_value = 0.35
    mrn.inputs['From Max'].default_value = 0.75
    mrn.inputs['To Min'].default_value = 0.0
    mrn.inputs['To Max'].default_value = 0.35
    L(nz.outputs['Fac'], mrn.inputs['Value'])
    L(mrn.outputs[0], mx.inputs[0])
    L(ramp.outputs['Color'], mx.inputs[1])
    mx.inputs[2].default_value = (0.55, 0.5, 0.45, 1)
    L(mx.outputs[0], b.inputs['Base Color'])
    # fine fibre bump (stretched noise)
    nz2 = N('ShaderNodeTexNoise')
    nz2.inputs['Scale'].default_value = 140.0
    nz2.inputs['Detail'].default_value = 3
    L(tc.outputs['Object'], nz2.inputs['Vector'])
    bm = N('ShaderNodeBump')
    bm.inputs['Strength'].default_value = 0.35 * fuzz
    bm.inputs['Distance'].default_value = 0.004
    L(nz2.outputs['Fac'], bm.inputs['Height'])
    L(bm.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0])
    return m


def membrane_mat(name, color='#4a3226', edge='#2a1a12', trans=0.35):
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Specular IOR Level'].default_value = 0.35
    tc = N('ShaderNodeTexCoord')
    # veins: stretched wave pattern
    wv = N('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 2.5
    wv.inputs['Distortion'].default_value = 6.0
    wv.inputs['Detail'].default_value = 3
    L(tc.outputs['Object'], wv.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    set_ramp(ramp.color_ramp, [(0.0, edge), (0.55, color), (1.0, color)])
    L(wv.outputs['Fac'], ramp.inputs['Fac'])
    L(ramp.outputs['Color'], b.inputs['Base Color'])
    tr = N('ShaderNodeBsdfTranslucent')
    tr.inputs['Color'].default_value = lin('#c0603a')
    mix = N('ShaderNodeMixShader')
    mix.inputs[0].default_value = trans
    L(b.outputs[0], mix.inputs[1])
    L(tr.outputs[0], mix.inputs[2])
    bm = N('ShaderNodeBump')
    bm.inputs['Strength'].default_value = 0.25
    L(wv.outputs['Fac'], bm.inputs['Height'])
    L(bm.outputs['Normal'], b.inputs['Normal'])
    L(mix.outputs[0], out.inputs[0])
    m.use_backface_culling = False
    return m


# ------------------------------------------------------------------ wing geometry
SEG = dict(hum=0.6, fore=0.8, meta=1.35, fing=2.1)
NS = dict(hum=4, fore=5, meta=7, fing=11)   # samples per segment
NV = 7                                       # membrane rows (leading -> trailing)
ARM_SEG = 10
FIN_SEG = 8


def _ucols():
    tot = sum(SEG.values())
    us = [0.0]
    acc = 0.0
    for k in ('hum', 'fore', 'meta', 'fing'):
        for i in range(1, NS[k] + 1):
            us.append((acc + SEG[k] * i / NS[k]) / tot)
        acc += SEG[k]
    return us


UCOL = _ucols()
I_K = NS['hum'] + NS['fore'] + NS['meta']            # chain index of the knuckle
U_K = UCOL[I_K]


def _quad(p0, p1, bend, n):
    c = (p0 + p1) / 2 + bend
    return [((1 - t) ** 2) * p0 + 2 * (1 - t) * t * c + t * t * p1 for t in [i / n for i in range(1, n + 1)]]


def _chain(S, E, W, K, T, fbend):
    pts = [S]
    for a, b, k in ((S, E, 'hum'), (E, W, 'fore'), (W, K, 'meta')):
        for i in range(1, NS[k] + 1):
            pts.append(a.lerp(b, i / NS[k]))
    pts += _quad(K, T, fbend, NS['fing'])
    return pts


HIP = Vector((-0.95, 0.24, -0.5))


def pose_fold(dx=0.0, dz=0.0, flare=0.0):
    """Standing quadrupedal pose; dx/dz move the hand (stepping)."""
    S = Vector((0, 0.35, 0))
    K = Vector((0.18 + dx, 0.88 + flare * 0.3, -2.4 + dz))
    E = Vector((-0.22 + dx * 0.25, 0.72 + flare, -0.25 + dz * 0.2))
    W = Vector((0.08 + dx * 0.6, 0.82 + flare * 0.6, -1.05 + dz * 0.6))
    T = K + Vector((-0.45 - dx * 0.4, 0.06 + flare * 0.4, 2.05 - dz * 0.3))
    ch = _chain(S, E, W, K, T, Vector((-0.12, 0.12, 0)))
    fing = ch[I_K:]  # K..T
    tr = []
    for i, u in enumerate(UCOL):
        if i <= I_K:
            t = (U_K - u) / U_K
            j = t * (len(fing) - 1)
            a = fing[int(j)]
            b = fing[min(int(j) + 1, len(fing) - 1)]
            p = a.lerp(b, j - int(j)) + Vector((-0.1, 0.06, 0))
            tr.append(p)
        else:
            tr.append(ch[i] + Vector((-0.06, 0.03, 0.0)))
    return ch, tr, Vector((1, 0, -0.3)).normalized()


def pose_push(lift=0.32):
    S = Vector((0, 0.35, 0))
    E = Vector((0.04, 0.45, -0.58))
    W = Vector((0.1, 0.52, -1.37))
    K = Vector((0.14, 0.58, -2.4 - lift))
    T = K + Vector((-0.35, 0.1, 2.05))
    ch = _chain(S, E, W, K, T, Vector((-0.1, 0.1, 0)))
    fing = ch[I_K:]
    tr = []
    for i, u in enumerate(UCOL):
        if i <= I_K:
            t = (U_K - u) / U_K
            j = t * (len(fing) - 1)
            p = fing[int(j)].lerp(fing[min(int(j) + 1, len(fing) - 1)], j - int(j)) + Vector((-0.1, 0.06, 0))
            tr.append(p)
        else:
            tr.append(ch[i] + Vector((-0.06, 0.03, 0)))
    return ch, tr, Vector((1, 0, -0.3)).normalized()


def pose_spread(flap=0.0, sweep=0.0, curl=0.0, billow=0.18):
    """Spread wing. flap: deg (+ up), sweep: deg (+ tips back), curl: tip droop deg."""
    S = Vector((0, 0.35, 0))
    E = S + nrm(-0.25, 0.96, 0.08) * SEG['hum']
    W = E + nrm(0.15, 0.98, 0.04) * SEG['fore']
    K = W + nrm(0.08, 1.0, 0.0) * SEG['meta']
    T = K + nrm(-0.38 - sweep / 60, 0.92, -0.02 - curl / 60) * SEG['fing']
    ch = _chain(S, E, W, K, T, Vector((0.1, 0, 0.03)))
    tr = []
    for i, u in enumerate(UCOL):
        off = (HIP - S) * (1 - u) ** 1.25 + Vector((-0.62, 0, 0)) * (4 * u * (1 - u)) ** 0.9
        tr.append(ch[i] + off)
    # flap rotation about the shoulder (x axis), weighted from the body outwards
    if flap or curl:
        out_c, out_t = [], []
        for i, u in enumerate(UCOL):
            w = min(1.0, u / 0.12)
            a = R(flap) * w + R(curl) * max(0.0, (u - 0.55) / 0.45) ** 1.5 * (1 if flap >= 0 else 1)
            m = Matrix.Rotation(a, 3, 'X')
            out_c.append(S + m @ (ch[i] - S))
            out_t.append(S + m @ (tr[i] - S))
        ch, tr = out_c, out_t
    return ch, tr, Vector((1, 0.3, 0)).normalized(), billow


def _frames(pts, ref):
    """Parallel-transport frames along a polyline."""
    T = []
    for i in range(len(pts)):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        T.append(t.normalized() if t.length > 1e-6 else Vector((0, 1, 0)))
    n = ref - T[0] * ref.dot(T[0])
    n = n.normalized() if n.length > 1e-4 else T[0].orthogonal().normalized()
    out = []
    for i in range(len(pts)):
        if i > 0:
            n = n - T[i] * n.dot(T[i])
            n = n.normalized() if n.length > 1e-4 else T[i].orthogonal().normalized()
        out.append((T[i], n, T[i].cross(n)))
    return out


ARM_R = [0.13, 0.12, 0.1, 0.1, 0.11] + [0.1, 0.085, 0.08, 0.08, 0.085] + [0.075, 0.06, 0.055, 0.05, 0.05, 0.05, 0.065]
FIN_R = [0.065, 0.05, 0.045, 0.04, 0.036, 0.032, 0.027, 0.022, 0.017, 0.012, 0.008, 0.003]


def wing_verts(pose, side):
    if len(pose) == 4:
        ch, tr, fwd, billow = pose
    else:
        ch, tr, fwd = pose
        billow = 0.0
    V = []
    arm = ch[:I_K + 1]
    for (t, n, b), p, r in zip(_frames(arm, Vector((0, 0, 1))), arm, ARM_R):
        for k in range(ARM_SEG):
            a = k / ARM_SEG * math.tau
            V.append(p + n * math.cos(a) * r + b * math.sin(a) * r * 1.1)
    fin = ch[I_K:]
    for (t, n, b), p, r in zip(_frames(fin, Vector((0, 0, 1))), fin, FIN_R):
        for k in range(FIN_SEG):
            a = k / FIN_SEG * math.tau
            V.append(p + n * math.cos(a) * r + b * math.sin(a) * r)
    # membrane
    for i, u in enumerate(UCOL):
        for j in range(NV):
            v = j / (NV - 1)
            p = ch[i].lerp(tr[i], v)
            if billow:
                p = p + Vector((0, 0, billow * math.sin(math.pi * v) * (1 - u) ** 0.4 * min(1, u * 8)))
            V.append(p)
    # hand claws (3 short fingers from the knuckle)
    K = ch[I_K]
    for c in range(3):
        d = (fwd + Vector((0, (c - 1) * 0.35, 0))).normalized()
        base = K + Vector((0, 0, 0.02))
        for s, rr in ((0.0, 0.035), (0.12, 0.03), (0.22, 0.012)):
            q = base + d * s
            for k in range(5):
                a = k / 5 * math.tau
                V.append(q + Vector((0, math.cos(a) * rr, math.sin(a) * rr)))
    if side < 0:
        V = [Vector((v.x, -v.y, v.z)) for v in V]
    return V


def wing_faces():
    F = []
    na = I_K + 1
    for i in range(na - 1):
        for k in range(ARM_SEG):
            a, b = i * ARM_SEG, (i + 1) * ARM_SEG
            F.append((a + k, a + (k + 1) % ARM_SEG, b + (k + 1) % ARM_SEG, b + k))
    off = na * ARM_SEG
    nf = len(UCOL) - I_K
    for i in range(nf - 1):
        for k in range(FIN_SEG):
            a, b = off + i * FIN_SEG, off + (i + 1) * FIN_SEG
            F.append((a + k, a + (k + 1) % FIN_SEG, b + (k + 1) % FIN_SEG, b + k))
    moff = off + nf * FIN_SEG
    for i in range(len(UCOL) - 1):
        for j in range(NV - 1):
            a = moff + i * NV + j
            b = moff + (i + 1) * NV + j
            F.append((a, a + 1, b + 1, b))
    coff = moff + len(UCOL) * NV
    mem_range = (moff, coff)
    for c in range(3):
        o = coff + c * 15
        for r in range(2):
            for k in range(5):
                a, b = o + r * 5, o + (r + 1) * 5
                F.append((a + k, a + (k + 1) % 5, b + (k + 1) % 5, b + k))
    return F, mem_range, (0, moff)


POSES = {
    'stepA': lambda: pose_fold(0.32, 0.0),
    'stepB': lambda: pose_fold(-0.32, 0.0),
    'lift': lambda: pose_fold(0.05, 0.3),
    'flare': lambda: pose_fold(0.0, 0.0, flare=0.35),
    'push': lambda: pose_push(),
    'spread': lambda: pose_spread(),
    'up': lambda: pose_spread(42, 0.0, -10, 0.12),
    'down': lambda: pose_spread(-32, -6.0, 14, 0.26),
    'glide': lambda: pose_spread(6, 4.0, -4, 0.2),
    'brake': lambda: pose_spread(55, -14.0, -20, 0.3),
    'flop': lambda: pose_spread(-14, 10.0, 16, 0.04),
}


def make_wing(name, side, parent, bone_m, mem_m):
    F, mr, (b0, b1) = wing_faces()
    V0 = wing_verts(pose_fold(), side)
    me = D.meshes.new(name)
    me.from_pydata([tuple(v) for v in V0], [], [f if side > 0 else tuple(reversed(f)) for f in F])
    me.update()
    me.materials.append(bone_m)
    me.materials.append(mem_m)
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 1 if all(mr[0] <= v < mr[1] for v in p.vertices) else 0
    o = D.objects.new(name, me)
    link(o, parent)
    o.shape_key_add(name='Basis', from_mix=False)
    for k, fn in POSES.items():
        sk = o.shape_key_add(name=k, from_mix=False)
        for i, v in enumerate(wing_verts(fn(), side)):
            sk.data[i].co = v
    return o


# ================================================================== QUETZALCOATLUS
class Quetz:
    """Facing +X. Shoulder ~2.4 m, head ~4.7 m when standing, ~10.4 m wingspan. Ground z=0 at root."""
    SH = 2.4

    def __init__(self, name='q', loc=(0, 0, 0), heading=0, scale=1.0, baby=False, fossil=False, colors=None):
        self.name = name
        S = scale
        c = colors or {}
        if fossil:
            fm = bone_mat(name + '_bone', '#d8c8a8', '#7a6a50')
            self.fur = self.wingbone = self.beakm = self.crestm = fm
            self.mem = pbr(name + '_memx', '#000000', alpha=0.0)
        else:
            self.fur = fuzz_mat(name + '_fur', c.get('top', '#8b857a'), c.get('side', '#d2ccc0'), c.get('under', '#ebe6db'))
            self.wingbone = fuzz_mat(name + '_wb', '#4d3d31', '#6e5a4a', '#8a7562', fuzz=0.6)
            self.mem = membrane_mat(name + '_mem', c.get('mem', '#4e3426'))
            self.beakm = horn_mat(name + '_beak', '#d9cfb8', '#2a241e', rough=0.35)
            self.crestm = pbr(name + '_crest', c.get('crest', '#b4442a'), rough=0.5, spec=0.4)
        self.eyem = pbr('q_eye', '#080604', rough=0.03, spec=1.0)
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (S, S, S)
        self.body = empty(name + '_body', (0, 0, self.SH), self.root)
        fu = self.fur
        # torso (short, deep chest, sloping down to the hips) + tail stub
        self.torso = limb(name + '_torso', [(0.42, 0, 0.0), (0.15, 0, 0.05), (-0.35, 0, -0.18), (-0.85, 0, -0.45), (-1.15, 0, -0.6), (-1.35, 0, -0.7)],
                          [(0.3, 0.34), (0.38, 0.42), (0.36, 0.38), (0.28, 0.28), (0.18, 0.16), (0.03, 0.03)], fu, self.body)
        # shoulders
        for side in (1, -1):
            sphere(f'{name}_sh{side}', (0.02, 0.33 * side, 0.0), (0.2, 0.17, 0.2), fu, self.body, 16)
        # ---- wings
        self.wings = [make_wing(f'{name}_wing{s}', s, self.body, self.wingbone, self.mem) for s in (1, -1)]
        # ---- hind legs
        self.legs = {}
        for side in (1, -1):
            piv = empty(f'{name}_leg{side}', (HIP.x, HIP.y * side, HIP.z), self.body)
            limb(piv.name + '_th', [(0, 0, 0.12), (0.12, 0, -0.35), (0.22, 0, -0.75)], [(0.17, 0.2), (0.12, 0.12), (0.075, 0.075)], fu, piv)
            knee = empty(piv.name + '_k', (0.22, 0, -0.75), piv)
            limb(knee.name + '_sh', [(0, 0, 0.03), (-0.1, 0, -0.5), (-0.2, 0, -0.98)], [0.07, 0.05, 0.04], self.wingbone, knee)
            ank = empty(knee.name + '_a', (-0.2, 0, -0.98), knee)
            for k in range(4):
                a = (k - 1.5) * 0.18
                limb(ank.name + f'_toe{k}', [(-0.05, 0, 0.02), (0.15 * math.cos(a), 0.15 * math.sin(a), -0.07), (0.3 * math.cos(a), 0.3 * math.sin(a), -0.1)],
                     [0.04, 0.03, 0.012], self.wingbone, ank)
            self.legs[side] = (piv, knee, ank)
        # ---- neck (stiff, long) + head
        hs = 1.35 if baby else 1.0
        self.neck = empty(name + '_neck', (0.35, 0, 0.12), self.body)
        self.NL = 2.8 * (0.8 if baby else 1.0)
        NL = self.NL
        self.neckm = limb(name + '_neckm', [(-0.15, 0, 0), (0.6, 0, 0.02), (1.5, 0, 0.03), (2.3, 0, 0.0), (NL, 0, -0.02)],
                          [(0.24, 0.27), (0.17, 0.19), (0.135, 0.15), (0.12, 0.13), (0.11, 0.12)], fu, self.neck)
        self.head = empty(name + '_head', (NL, 0, 0), self.neck)
        self.head.scale = (hs, hs, hs)
        h = self.head
        # cranium + upper beak
        limb(name + '_skull', [(-0.32, 0, 0.0), (-0.1, 0, 0.04), (0.25, 0, 0.0), (0.8, 0, -0.06), (1.5, 0, -0.1), (2.25, 0, -0.13)],
             [(0.13, 0.17), (0.14, 0.19), (0.11, 0.17), (0.075, 0.11), (0.045, 0.065), (0.008, 0.01)], fu, h)
        tube(name + '_beakU', [(0.55 + i * 0.17, 0, -0.07 - i * 0.0055) for i in range(11)],
             [((0.068 - i * 0.0062), (0.085 - i * 0.0078)) for i in range(11)], self.beakm, h, 14)
        self.jaw = empty(name + '_jaw', (-0.05, 0, -0.1), h)
        limb(name + '_jawm', [(-0.15, 0, 0.0), (0.4, 0, -0.03), (1.2, 0, -0.04), (2.12, 0, -0.04)],
             [(0.1, 0.06), (0.08, 0.05), (0.045, 0.03), (0.006, 0.006)], self.beakm, self.jaw)
        # crest
        cr = sphere(name + '_crest', (-0.05, 0, 0.2), (0.42, 0.018, 0.17), self.crestm, h, 24, rot=(0, R(10), 0))
        for side in (1, -1):
            sphere(f'{name}_eye{side}', (-0.05, 0.12 * side, 0.06), (0.04, 0.03, 0.035), self.eyem, h, 14)
            sphere(f'{name}_lid{side}', (-0.05, 0.115 * side, 0.09), (0.055, 0.035, 0.025), fu, h, 12)
        # gulp bulge (hidden until used)
        self.bulge = sphere(name + '_bulge', (NL, 0, -0.02), (0.22, 0.2, 0.2), fu, self.neck, 16)
        self.bulge.scale = (0.01, 0.01, 0.01)
        self.stand(0)

    # ---------------------------------------------------------- posing
    def place(self, f, loc=None, heading=None, ip='BEZIER'):
        if loc is not None:
            key(self.root, 'location', f, loc, ip)
        if heading is not None:
            key(self.root, 'rotation_euler', f, (0, 0, R(heading)), ip)

    def neck_rot(self, f, pitch=-55, yaw=0, roll=0, ip='BEZIER'):
        key(self.neck, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def head_rot(self, f, pitch=85, yaw=0, roll=0, ip='BEZIER'):
        key(self.head, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def jawk(self, f, ang, ip='BEZIER'):
        key(self.jaw, 'rotation_euler', f, (0, R(ang), 0), ip)

    def body_rot(self, f, pitch=0, roll=0, yaw=0, ip='BEZIER'):
        key(self.body, 'rotation_euler', f, (R(roll), R(pitch), R(yaw)), ip)

    def body_loc(self, f, dx=0, dz=0, dy=0, ip='BEZIER'):
        key(self.body, 'location', f, (dx, dy, self.SH + dz), ip)

    def wing(self, f, ip='LINEAR', side=0, **vals):
        """Key wing shape values; unspecified poses are set to 0."""
        for w, s in zip(self.wings, (1, -1)):
            if side and s != side:
                continue
            for kb in w.data.shape_keys.key_blocks[1:]:
                kb.value = vals.get(kb.name, 0.0)
                kb.keyframe_insert('value', frame=f)
                fc = w.data.shape_keys.animation_data.action.fcurves.find(f'key_blocks["{kb.name}"].value')
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - f) < 1e-3:
                        kp.interpolation = ip

    def leg(self, f, side, hip=0, knee=0, ank=0, ip='BEZIER'):
        piv, kn, an = self.legs[side]
        key(piv, 'rotation_euler', f, (0, R(hip), 0), ip)
        key(kn, 'rotation_euler', f, (0, R(knee), 0), ip)
        key(an, 'rotation_euler', f, (0, R(ank), 0), ip)

    def stand(self, f, neck=-55, head=85):
        self.wing(f)
        for s in (1, -1):
            self.leg(f, s)
        self.body_loc(f)
        self.body_rot(f)
        self.neck_rot(f, neck)
        self.head_rot(f, head)
        self.jawk(f, 0)

    def fly_pose(self, f, wing='spread', w=1.0, neck=6, head=12, ip='BEZIER'):
        self.wing(f, **{wing: w})
        for s in (1, -1):
            self.leg(f, s, 78, -25, 30, ip)
        self.body_rot(f, -12)
        self.neck_rot(f, neck, ip=ip)
        self.head_rot(f, head, ip=ip)

    # ---------------------------------------------------------- actions
    def walk(self, f0, f1, period=32, bob=0.07, head_bob=4.0, neck=-55, head=85):
        """Quadrupedal walk: hands via shape keys, feet via leg pivots. Diagonal pairs."""
        def hand_cycle(side, ph):
            w = self.wings[0 if side > 0 else 1]
            for f in range(f0, f1 + 1):
                pass
            step = max(2, period // 8)
            f = f0
            while f <= f1 + step:
                t = ((f - f0) / period + ph) % 1.0
                if t < 0.6:      # stance: front -> back
                    s = t / 0.6
                    vals = dict(stepA=max(0.0, 1 - 2 * s), stepB=max(0.0, 2 * s - 1))
                else:            # swing: back -> front, lifted
                    s = (t - 0.6) / 0.4
                    vals = dict(stepA=max(0.0, 2 * s - 1), stepB=max(0.0, 1 - 2 * s), lift=math.sin(math.pi * s))
                for kb in w.data.shape_keys.key_blocks[1:]:
                    kb.value = vals.get(kb.name, 0.0)
                    kb.keyframe_insert('value', frame=f)
                f += step
        hand_cycle(1, 0.0)
        hand_cycle(-1, 0.5)
        q = max(2, period // 8)
        for side, ph in ((1, 0.5), (-1, 0.0)):
            for f in range(f0, f1 + q, q):
                t = ((f - f0) / period + ph) % 1.0
                sw = math.sin(t * math.tau)
                lifting = max(0.0, math.cos(t * math.tau))
                self.leg(f, side, -22 * sw, -25 * lifting, 15 * lifting, 'LINEAR')
        for f in range(f0, f1 + q, q):
            t = (f - f0) / period
            self.body_loc(f, dz=bob * math.cos(t * 2 * math.tau), ip='LINEAR')
            self.body_rot(f, 1.5 * math.sin(t * 2 * math.tau), 2.5 * math.sin(t * math.tau), 2 * math.sin(t * math.tau), 'LINEAR')
            self.neck_rot(f, neck + head_bob * math.sin(t * 2 * math.tau + 1.0), ip='LINEAR')
            self.head_rot(f, head - head_bob * 0.6 * math.sin(t * 2 * math.tau + 1.0), ip='LINEAR')

    def flap(self, f0, f1, period=22, amp=1.0):
        f = f0
        while f < f1:
            self.wing(f, 'BEZIER', up=amp, spread=1 - amp)
            self.wing(f + period // 2, 'BEZIER', down=amp, spread=1 - amp)
            key(self.body, 'location', f, (0, 0, self.SH - 0.12 * amp))
            key(self.body, 'location', f + period // 2, (0, 0, self.SH + 0.12 * amp))
            f += period
        self.wing(f, 'BEZIER', up=amp, spread=1 - amp)

    def soar(self, f0, f1, period=60, amt=0.25):
        f = f0
        while f < f1:
            self.wing(f, 'BEZIER', glide=amt, spread=1 - amt)
            self.wing(f + period // 2, 'BEZIER', spread=1.0)
            f += period
        self.wing(f, 'BEZIER', glide=amt, spread=1 - amt)

    def vault(self, f, base, fly_dir=(1, 0, 0), climb=6.0, dist=10.0, flaps=2):
        """Pole-vault launch at frame f from ground point base. Returns frame of the last keyed flap."""
        base = Vector(base)
        self.stand(f)
        # crouch
        self.body_loc(f + 8, dz=-0.45, dx=-0.1)
        self.body_rot(f + 8, 10)
        self.neck_rot(f + 8, -35)
        self.head_rot(f + 8, 75)
        self.wing(f + 8, flare=0.4)
        for s in (1, -1):
            self.leg(f + 8, s, -25, 40, -15)
        # hind kick
        for s in (1, -1):
            self.leg(f + 13, s, 35, 0, 0)
        self.body_loc(f + 13, dz=-0.15, dx=0.1)
        self.body_rot(f + 13, -5)
        # arm push: hands on ground, body launched
        self.wing(f + 16, push=1.0)
        self.body_loc(f + 16, dz=0.35, dx=0.25)
        self.body_rot(f + 16, -22)
        self.neck_rot(f + 16, -30)
        self.head_rot(f + 16, 40)
        d = Vector(fly_dir).normalized()
        self.place(f + 16, tuple(base), ip='BEZIER')
        self.place(f + 22, tuple(base + d * 1.2 + Vector((0, 0, 1.0))))
        # wings snap open, first big downstroke
        self.wing(f + 22, 'BEZIER', up=1.0)
        for s in (1, -1):
            self.leg(f + 22, s, 70, -20, 20)
        self.body_rot(f + 22, -18)
        self.neck_rot(f + 22, -15)
        self.head_rot(f + 22, 20)
        self.wing(f + 30, 'BEZIER', down=1.0)
        self.body_loc(f + 30, dz=0.15)
        self.place(f + 30, tuple(base + d * 3.0 + Vector((0, 0, 2.4))))
        fa = f + 30
        p = base + d * 3.0 + Vector((0, 0, 2.4))
        for i in range(flaps):
            self.wing(fa + 10, 'BEZIER', up=1.0)
            self.wing(fa + 20, 'BEZIER', down=1.0)
            fa += 20
            p = p + d * (dist / max(flaps, 1)) * 0.6 + Vector((0, 0, climb / max(flaps, 1) * 0.6))
            self.place(fa, tuple(p))
        self.body_rot(fa, -10)
        return fa

    def trip(self, f, dur=10):
        """Faceplant: body pitches forward, beak hits the dirt, wings flop."""
        self.body_rot(f + dur // 2, 35, 8)
        self.body_loc(f + dur // 2, dx=0.6, dz=-0.6)
        self.neck_rot(f + dur // 2, 5)
        self.head_rot(f + dur // 2, 40)
        self.wing(f + dur // 2, 'BEZIER', flop=0.7, spread=0.0)
        self.body_rot(f + dur, 42, 14, 6)
        self.body_loc(f + dur, dx=1.0, dz=-1.45)
        self.neck_rot(f + dur, 22, 8, 10)
        self.head_rot(f + dur, 10)
        self.wing(f + dur, 'BEZIER', flop=1.0)
        for s in (1, -1):
            self.leg(f + dur, s, -40, 30, 0)

    def gulp(self, f, dur=16, size=1.0):
        """Swallow: bulge travels down the neck from the head."""
        b = self.bulge
        key(b, 'scale', f - 1, (0.01, 0.01, 0.01), 'CONSTANT')
        key(b, 'location', f, (self.NL - 0.1, 0, -0.03))
        key(b, 'scale', f, (size, size * 0.9, size * 0.9))
        key(b, 'location', f + dur, (0.1, 0, -0.02))
        key(b, 'scale', f + dur, (size * 0.8, size * 0.85, size * 0.85))
        key(b, 'scale', f + dur + 3, (0.01, 0.01, 0.01))
        self.jawk(f - 6, 0)
        self.jawk(f - 3, 18)
        self.jawk(f, 0)


# ================================================================== PROPS
def giraffe(name='giraffe', loc=(0, 0, 0), heading=0, scale=1.0):
    m = D.materials.new(name + '_m')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.8
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 5.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
    rmp = nt.nodes.new('ShaderNodeValToRGB')
    set_ramp(rmp.color_ramp, [(0.0, '#f0dcb0'), (0.06, '#f0dcb0'), (0.09, '#8a4a1c'), (1.0, '#7a3e16')])
    nt.links.new(vor.outputs['Distance'], rmp.inputs['Fac'])
    nt.links.new(rmp.outputs['Color'], b.inputs['Base Color'])
    dark = pbr(name + '_dk', '#3a2618', rough=0.7)
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (scale,) * 3
    limb(name + '_body', [(-1.0, 0, 2.0), (-0.3, 0, 2.1), (0.5, 0, 2.3), (0.9, 0, 2.4)], [(0.45, 0.5), (0.5, 0.55), (0.5, 0.58), (0.42, 0.5)], m, root)
    for x, y in ((0.75, 0.25), (0.75, -0.25), (-0.85, 0.25), (-0.85, -0.25)):
        limb(f'{name}_leg{x}{y}', [(x, y, 2.0), (x + 0.02, y, 1.1), (x, y, 0.1)], [0.11, 0.07, 0.06], m, root)
        sphere(f'{name}_hoof{x}{y}', (x + 0.04, y, 0.06), (0.1, 0.08, 0.07), dark, root, 10)
    limb(name + '_neck', [(0.8, 0, 2.5), (1.2, 0, 3.4), (1.55, 0, 4.3), (1.75, 0, 4.85)], [(0.3, 0.4), (0.2, 0.26), (0.15, 0.18), (0.13, 0.15)], m, root)
    limb(name + '_head', [(1.65, 0, 4.95), (1.95, 0, 4.9), (2.25, 0, 4.75)], [(0.15, 0.17), (0.12, 0.14), (0.09, 0.09)], m, root)
    for s in (1, -1):
        cone(f'{name}_oss{s}', 0.035, 0.03, 0.22, (1.68, 0.07 * s, 5.05), m, root, 8)
        sphere(f'{name}_ossk{s}', (1.68, 0.07 * s, 5.28), (0.05, 0.05, 0.05), dark, root, 8)
        sphere(f'{name}_ear{s}', (1.62, 0.16 * s, 5.0), (0.1, 0.03, 0.04), m, root, 8, rot=(0, 0, R(30 * s)))
        sphere(f'{name}_eye{s}', (1.85, 0.12 * s, 4.98), (0.035, 0.03, 0.03), pbr('g_eye', '#050403', rough=0.05), root, 8)
    limb(name + '_mane', [(0.85, 0, 2.75), (1.25, 0, 3.6), (1.62, 0, 4.6)], [(0.03, 0.12), (0.03, 0.08), (0.02, 0.06)], dark, root)
    limb(name + '_tail', [(-1.4, 0, 2.2), (-1.55, 0, 1.6), (-1.6, 0, 1.1)], [0.05, 0.03, 0.02], m, root)
    return root


def human(name='human', loc=(0, 0, 0), heading=0, shirt='#c45a2a', pants='#3a4a6a', skin='#c8906a', hat=False):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    sm, pm, km = pbr(name + '_s', shirt, rough=0.85), pbr(name + '_p', pants, rough=0.85), pbr(name + '_k', skin, rough=0.55)
    hm = pbr(name + '_hair', '#2a1c12', rough=0.7)
    for s in (1, -1):
        limb(f'{name}_leg{s}', [(0, 0.1 * s, 0.92), (0.02, 0.1 * s, 0.48), (0, 0.1 * s, 0.06)], [0.085, 0.065, 0.055], pm, root)
        sphere(f'{name}_shoe{s}', (0.06, 0.1 * s, 0.05), (0.13, 0.055, 0.05), pbr('shoe', '#222222', rough=0.6), root, 10)
        limb(f'{name}_arm{s}', [(0, 0.22 * s, 1.42), (0.03, 0.26 * s, 1.15), (0.06, 0.27 * s, 0.88)], [0.05, 0.042, 0.038], sm, root)
        sphere(f'{name}_hand{s}', (0.07, 0.27 * s, 0.82), (0.045, 0.035, 0.06), km, root, 10)
    limb(name + '_torso', [(0, 0, 0.95), (0, 0, 1.2), (0, 0, 1.45)], [(0.16, 0.11), (0.17, 0.11), (0.21, 0.12)], sm, root, up=(1, 0, 0))
    limb(name + '_neckh', [(0, 0, 1.45), (0, 0, 1.55)], [0.05, 0.05], km, root)
    sphere(name + '_head', (0.01, 0, 1.65), (0.1, 0.085, 0.12), km, root, 16)
    sphere(name + '_hair', (-0.01, 0, 1.7), (0.105, 0.09, 0.1), hm, root, 16)
    if hat:
        hm2 = pbr(name + '_hat', '#8a6a3a', rough=0.8)
        cone(name + '_brim', 0.24, 0.24, 0.015, (0, 0, 1.74), hm2, root, 20)
        cone(name + '_crown', 0.11, 0.09, 0.11, (0, 0, 1.75), hm2, root, 16)
    return root


def small_plane(name='plane', loc=(0, 0, 0), heading=0, color='#e8e8ea', stripe='#c0302a'):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    wm = pbr(name + '_w', color, rough=0.3, spec=0.6)
    sm = pbr(name + '_st', stripe, rough=0.35)
    gm = pbr(name + '_gl', '#1a2a3a', rough=0.05, spec=1.0)
    km = pbr(name + '_tire', '#151515', rough=0.8)
    limb(name + '_fus', [(-4.2, 0, 1.75), (-2.5, 0, 1.6), (-0.5, 0, 1.55), (1.0, 0, 1.45), (2.2, 0, 1.3)],
         [(0.12, 0.18), (0.4, 0.45), (0.6, 0.7), (0.6, 0.6), (0.38, 0.35)], wm, root)
    limb(name + '_cab', [(-0.6, 0, 1.9), (0.3, 0, 2.05), (0.9, 0, 1.85)], [(0.5, 0.25), (0.55, 0.3), (0.45, 0.15)], gm, root)
    box(name + '_wing', (1.5, 11.0, 0.12), (0.0, 0, 2.35), wm)
    D.objects[name + '_wing'].parent = root
    box(name + '_stripe', (1.52, 11.02, 0.05), (0.0, 0, 2.33), sm).parent = root
    for s in (1, -1):
        limb(f'{name}_strut{s}', [(0.3, 0.55 * s, 1.35), (0.15, 2.4 * s, 2.3)], [0.04, 0.035], wm, root)
        limb(f'{name}_gear{s}', [(0.3, 0.4 * s, 1.1), (0.4, 1.0 * s, 0.32)], [0.04, 0.035], wm, root)
        sphere(f'{name}_tire{s}', (0.4, 1.05 * s, 0.3), (0.3, 0.12, 0.3), km, root, 14)
    sphere(name + '_ntire', (2.0, 0, 0.27), (0.25, 0.1, 0.25), km, root, 12)
    box(name + '_hstab', (0.9, 3.4, 0.08), (-3.9, 0, 1.8), wm).parent = root
    box(name + '_fin', (1.1, 0.08, 1.3), (-3.9, 0, 2.4), sm, rot=(0, R(-20), 0)).parent = root
    cone(name + '_spin', 0.2, 0.02, 0.35, (2.35, 0, 1.3), sm, root, 14, rot=(0, R(90), 0))
    prop = empty(name + '_prop', (2.45, 0, 1.3), root)
    box(name + '_blade', (0.05, 1.9, 0.12), (0, 0, 0), pbr('prop', '#202020', rough=0.4), prop)
    return root, prop


def pigeon(name='pigeon', loc=(0, 0, 0), heading=0, scale=1.0):
    """~0.32 m tall rock pigeon."""
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (scale,) * 3
    grey = fuzz_mat(name + '_g', '#6c7280', '#8e94a2', '#9aa0ad', fuzz=0.8)
    dark = fuzz_mat(name + '_d', '#3e4250', '#4d5260', '#5a5f6c', fuzz=0.8)
    irid = pbr(name + '_irid', '#4e7a5e', rough=0.25, spec=0.8, metal=0.3)
    legm = pbr(name + '_leg', '#c4505a', rough=0.5)
    body = empty(name + '_body', (0, 0, 0.13), root)
    limb(name + '_torso', [(0.08, 0, 0.04), (0.0, 0, 0.02), (-0.1, 0, 0.0), (-0.2, 0, 0.01)], [(0.07, 0.07), (0.085, 0.08), (0.07, 0.065), (0.035, 0.02)], grey, body)
    for s in (1, -1):
        limb(f'{name}_wing{s}', [(0.05, 0.075 * s, 0.04), (-0.08, 0.08 * s, 0.03), (-0.2, 0.05 * s, 0.02)], [(0.02, 0.05), (0.02, 0.05), (0.01, 0.03)], grey, body)
        for k in range(2):
            box(f'{name}_bar{s}{k}', (0.03, 0.006, 0.05), (-0.04 - 0.05 * k, 0.098 * s, 0.03), dark, body, rot=(0, R(15), 0))
        limb(f'{name}_leg{s}', [(0.0, 0.03 * s, -0.02), (0.0, 0.03 * s, -0.13)], [0.008, 0.007], legm, root.children[0] if False else body)
        for k in range(3):
            a = (k - 1) * 0.5
            limb(f'{name}_toe{s}{k}', [(0, 0.03 * s, -0.13), (0.04 * math.cos(a), 0.03 * s + 0.04 * math.sin(a), -0.13)], [0.006, 0.004], legm, body)
    limb(name + '_tail', [(-0.18, 0, 0.02), (-0.3, 0, 0.0)], [(0.04, 0.008), (0.045, 0.006)], dark, body)
    neck = empty(name + '_neck', (0.08, 0, 0.06), body)
    limb(name + '_neckm', [(0, 0, -0.02), (0.02, 0, 0.05), (0.03, 0, 0.1)], [0.055, 0.045, 0.035], irid, neck)
    head = empty(name + '_head', (0.035, 0, 0.12), neck)
    sphere(name + '_skull', (0, 0, 0), (0.042, 0.035, 0.038), dark, head, 14)
    cone(name + '_beak', 0.01, 0.002, 0.035, (0.035, 0, -0.005), pbr('pbk', '#2a2a2a', rough=0.4), head, 8, rot=(0, R(95), 0))
    sphere(name + '_cere', (0.035, 0, 0.005), (0.012, 0.01, 0.007), pbr('cere', '#e8e4dc', rough=0.6), head, 8)
    for s in (1, -1):
        sphere(f'{name}_eye{s}', (0.015, 0.03 * s, 0.01), (0.011, 0.006, 0.011), pbr('peye', '#d0601a', rough=0.05, spec=0.9), head, 10)
        sphere(f'{name}_pup{s}', (0.019, 0.034 * s, 0.01), (0.005, 0.003, 0.005), pbr('ppup', '#050505', rough=0.05), head, 8)
    return root, body, neck, head


def pigeon_bob(neck, f0, f1, period=10, amp=0.04):
    f = f0
    while f < f1:
        key(neck, 'location', f, (0.08 + amp, 0, 0.06), 'BEZIER')
        key(neck, 'location', f + period // 2, (0.08 - amp * 0.5, 0, 0.06), 'BEZIER')
        f += period


def lizard(name='lizard', loc=(0, 0, 0), heading=0, scale=1.0, color='#5a6a3a'):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (scale,) * 3
    m = skin_mat(name + '_m', '#3e4a28', color, '#a8a878', z0=-10, z1=10, scale=0.1, mottle='#2a3018')
    limb(name + '_b', [(0.18, 0, 0.05), (0.1, 0, 0.05), (0, 0, 0.05), (-0.12, 0, 0.04), (-0.3, 0, 0.02), (-0.45, 0, 0.01)],
         [(0.025, 0.02), (0.035, 0.025), (0.04, 0.03), (0.035, 0.025), (0.015, 0.012), (0.003, 0.003)], m, root)
    for x in (0.08, -0.1):
        for s in (1, -1):
            limb(f'{name}_l{x}{s}', [(x, 0.02 * s, 0.04), (x + 0.02, 0.07 * s, 0.03), (x + 0.04, 0.08 * s, 0.0)], [0.01, 0.008, 0.006], m, root)
    return root
