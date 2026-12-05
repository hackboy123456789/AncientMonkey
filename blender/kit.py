"""Shared gag helpers and extra sets."""
import math, random
import bpy, bmesh
from mathutils import Vector, Euler
from core import *
from core import _mesh_obj
from cast import *

R = math.radians
RIVER_Y = -8.0


def ground_z(x, y):
    t = min(max((RIVER_Y + 3 - y) / 6.0, 0), 1)
    t = t * t * (3 - 2 * t)
    z = -2.6 * t + 0.25 * math.sin(x * 0.15) * math.sin(y * 0.2) * (1 - t)
    if y > 25:
        z += min((y - 25) * 0.05, 6) * (0.6 + 0.4 * math.sin(x * 0.04))
    return z


def wp(o, f=None):
    if f is not None:
        bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    return o.matrix_world.translation.copy()


def spino(name='spino', **kw):
    a = dict(color='#6f9a4a', sail='#e0703a')
    a.update(kw)
    return Dino(name, 'spino', **a)


def roll_hips(sp, f, ang, base, heading, ip='BEZIER'):
    """Roll the whole dino about its forward axis around hip height (floating tip-over)."""
    h = sp.hip_z * sp.root.scale.z
    a = R(ang)
    hd = R(heading)
    off = Vector((0, h * math.sin(a), h * (1 - math.cos(a))))
    off.rotate(Euler((0, 0, hd)))
    key(sp.root, 'location', f, tuple(Vector(base) + off), ip)
    key(sp.root, 'rotation_euler', f, (a, 0, hd), ip)


def slap(sp, f_hit, cam=None, side=-1, fish_color='#e8a33c', jolt=25, name='slapfish', start_off=(2.5, 0, -3.5), annoyed=True):
    """A fish leaps from below, slaps the dino's face at f_hit and falls back."""
    head = wp(sp.skull, f_hit)
    fwd = Vector((math.cos(sp.root.rotation_euler.z), math.sin(sp.root.rotation_euler.z), 0))
    sidev = Vector((-fwd.y, fwd.x, 0)) * side
    target = head + fwd * 1.6 + sidev * 0.6 + Vector((0, 0, 0.1))
    start = target + fwd * start_off[0] + sidev * 1.5 + Vector((0, 0, start_off[2]))
    root, tail = fish(name, start, 1.3, fish_color)
    yaw = math.atan2(-(target - start).y, -(target - start).x)
    f0 = f_hit - 12
    vis(root, f0 - 1)
    for i in range(13):
        u = i / 12
        p = start.lerp(target, u) + Vector((0, 0, 1.6 * math.sin(math.pi * u * 0.9)))
        key(root, 'location', f0 + i, tuple(p), 'LINEAR')
    key(root, 'rotation_euler', f0, (0, R(-50), yaw + math.pi))
    key(root, 'rotation_euler', f_hit - 2, (R(90), R(10), yaw + math.pi))
    key(root, 'rotation_euler', f_hit, (R(90), R(-20), yaw + math.pi + R(70)), 'LINEAR')
    fish_swim(tail, f0, f_hit + 20, 4, 40)
    away = target + sidev * 1.2 + Vector((0, 0, -5))
    key(root, 'location', f_hit + 2, tuple(target + sidev * 0.3 + Vector((0, 0, 0.6))))
    key(root, 'location', f_hit + 18, tuple(away))
    key(root, 'rotation_euler', f_hit + 18, (R(200), R(40), yaw))
    vis(root, f0 - 1, f_hit + 18)
    # reaction
    hr = sp.head.rotation_euler.copy()
    key(sp.head, 'rotation_euler', f_hit - 1, tuple(hr))
    key(sp.head, 'rotation_euler', f_hit + 2, (hr.x - R(side * 12), hr.y, hr.z - R(side * jolt)), 'LINEAR')
    key(sp.head, 'rotation_euler', f_hit + 14, (hr.x, hr.y, hr.z - R(side * jolt * 0.35)))
    if sp.eyes:
        sp.eyes.lidk(f_hit, -100)
        sp.eyes.lidk(f_hit + 2, 92, 'LINEAR')
        sp.eyes.lidk(f_hit + 6, 92)
        sp.eyes.lidk(f_hit + 12, 35 if annoyed else -100)
    splash = dust_burst(name + 'sp', tuple(target), f_hit, 6, 0.25, 1.2, '#d6f1ff', 7, 12)
    if cam:
        cam.shake(f_hit, 0.12, 8)
    return target


def flash_card(cam, f, dur=6, color='#ffffff', strength=4.0, hold=2):
    """Camera-locked white flash."""
    m = D.materials.new('flash')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(color)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = 'BLENDED'
    em.inputs['Strength'].default_value = strength
    p = plane('flashp', 4, 4, (0, 0, -0.2), m, cam.cam)
    fac = mx.inputs[0]
    fac.default_value = 0
    fac.keyframe_insert('default_value', frame=f - 1)
    fac.default_value = 1
    fac.keyframe_insert('default_value', frame=f)
    fac.keyframe_insert('default_value', frame=f + hold)
    fac.default_value = 0
    fac.keyframe_insert('default_value', frame=f + hold + dur)
    return p


def black_card(cam, f_on, f_off=None):
    p = plane('blackp', 4, 4, (0, 0, -0.2), flat('blackc', '#000000'), cam.cam)
    vis(p, f_on, f_off)
    return p


def number_card(C, digit, bg, burst, peek_expr='half'):
    N = C.N
    void(bg, burst, f1=N)
    sun(az=-30, el=50)
    m = toon('num' + digit, '#ffffff', thresh=0.05, shadow_tint=(0.85, 0.85, 0.95, 1))
    shm = flat('numshadow', '#000000', alpha=0.25)
    t = text_obj('num', digit, 8.0, 0.8, m, None, (0, 0, 0), 0.12)
    t.rotation_euler = (R(90), 0, 0)
    sh = text_obj('numsh', digit, 8.0, 0.8, shm, None, (0.35, 1.2, -0.35), 0)
    sh.rotation_euler = (R(90), 0, 0)
    if digit == '1':  # the font's 1 is a plain bar: add a flag so it doesn't read as "I"
        xs = [v.co.x for v in t.data.vertices]
        ys = [v.co.y for v in t.data.vertices]
        zs = [v.co.z for v in t.data.vertices]
        x0, y1, zc = min(xs), max(ys), (min(zs) + max(zs)) / 2
        w = max(xs) - x0
        for o, mm, ink in ((t, m, 0.12), (sh, shm, 0)):
            box(o.name + 'flag', (w * 1.9, w * 0.95, max(zs) - min(zs)), (x0 - w * 0.55, y1 - w * 0.75, zc), mm, o, ink, (0, 0, R(32)))
    fl = 5
    for o in (t, sh):
        key(o, 'scale', 0, (4, 4, 4))
        key(o, 'scale', fl, (0.85, 0.85, 1.3), 'LINEAR')
        key(o, 'scale', fl + 3, (1.1, 1.1, 0.9))
        key(o, 'scale', fl + 7, (1, 1, 1))
        key(o, 'rotation_euler', 0, (R(90), 0, R(-25)))
        key(o, 'rotation_euler', fl, (R(90), 0, R(4)), 'LINEAR')
        key(o, 'rotation_euler', fl + 8, (R(90), 0, 0))
        key(o, 'rotation_euler', N, (R(90), 0, R(-3)))
    cam = Cam(35)
    cam.at(0, (0, -22, 0.5), (0, 0, 0.3))
    cam.at(N, (0, -19.5, 0.6), (0, 0, 0.3))
    cam.shake(fl, 0.25, 8)
    # Spino peeking from the right
    sp = spino('peek', loc=(8.5, 3, -6.5), heading=180)
    sp.place(0, (11, 3, -10))
    sp.place(fl + 4, (11, 3, -10))
    sp.place(fl + 14, (9.0, 3, -7.4))
    sp.place(N, (8.8, 3, -7.3))
    sp.head_rot(0, pitch=18, yaw=25)
    lid = {'half': 35, 'open': -100, 'det': 15}[peek_expr]
    sp.eyes.lidk(0, lid)
    sp.eyes.look(0, yaw=-60)
    blinks(sp.eyes, fl + 14, N, 5, (30, 60), lid)
    return cam


# ---------------------------------------------------------------- other animals
class Penguin:
    def __init__(self, name, loc, heading=0, s=1.0):
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (s, s, s)
        bk = toon('peng_b', '#22252e')
        wh = toon('peng_w', '#f4f1ea', thresh=0.08)
        sphere(name + '_body', (0, 0, 0.55), (0.38, 0.36, 0.6), bk, self.root, 0.025)
        sphere(name + '_belly', (0.14, 0, 0.5), (0.28, 0.3, 0.48), wh, self.root, 0.02)
        self.head = empty(name + '_head', (0, 0, 1.1), self.root)
        sphere(name + '_skull', (0, 0, 0.12), (0.26, 0.25, 0.24), bk, self.head, 0.025)
        cyl(name + '_beak', 0.07, 0.0, 0.25, (0.2, 0, 0.1), toon('beak', '#f0a030'), self.head, 0.012, 8, rot=(0, R(90), 0))
        for sd in (1, -1):
            sphere(f'{name}_e{sd}', (0.2, sd * 0.1, 0.18), (0.035, 0.035, 0.045), flat('pupil', '#0d0b10'), self.head, 0)
            sphere(f'{name}_fl{sd}', (0, sd * 0.38, 0.6), (0.1, 0.06, 0.35), bk, self.root, 0.02, rot=(R(15 * sd), 0, 0))
            sphere(f'{name}_ft{sd}', (0.12, sd * 0.13, 0.03), (0.14, 0.08, 0.04), toon('beak', '#f0a030'), self.root, 0.012)


class Hippo:
    def __init__(self, name, loc, heading=0, s=1.0):
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (s, s, s)
        m = toon('hippo', '#9a84a8')
        sphere(name + '_body', (0, 0, 1.2), (1.7, 1.0, 0.95), m, self.root, 0.04)
        for i, (x, y) in enumerate([(1, .6), (1, -.6), (-1, .6), (-1, -.6)]):
            cyl(f'{name}_l{i}', 0.32, 0.3, 0.6, (x, y, 0), m, self.root, 0.03)
        self.head = empty(name + '_head', (1.5, 0, 1.5), self.root)
        sphere(name + '_skull', (0.6, 0, 0), (0.85, 0.7, 0.6), m, self.head, 0.035)
        sphere(name + '_snout', (1.25, 0, -0.15), (0.55, 0.75, 0.45), toon('hippo2', '#b39dc0'), self.head, 0.03)
        for sd in (1, -1):
            sphere(f'{name}_ew{sd}', (0.55, sd * 0.35, 0.5), (0.16, 0.16, 0.16), toon('eyewhite', '#f6f3ea', thresh=0.05), self.head, 0.015)
            sphere(f'{name}_ep{sd}', (0.68, sd * 0.38, 0.52), (0.06, 0.06, 0.07), flat('pupil', '#0d0b10'), self.head, 0)
            sphere(f'{name}_ear{sd}', (0.25, sd * 0.4, 0.55), (0.1, 0.08, 0.15), m, self.head, 0.015)
            sphere(f'{name}_nos{sd}', (1.7, sd * 0.2, 0.15), (0.05, 0.05, 0.04), flat('pupil', '#0d0b10'), self.head, 0)


class Sauropod:
    """Small nervous plant-eater."""

    def __init__(self, name, loc, heading=0, s=1.0, color='#b8c96a'):
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, R(heading))
        self.root.scale = (s, s, s)
        m = toon(name + 'm', color)
        self.body = skin(name + '_body', [(-1.6, 0, 1.5), (0, 0, 1.7), (1.0, 0, 1.8)], [0.2, 0.9, 0.7], m, self.root)
        skin(name + '_tail', [(-1.4, 0, 1.6), (-3.0, 0, 1.0), (-4.2, 0, 0.6)], [0.4, 0.2, 0.05], m, self.root)
        self.neck = empty(name + '_neckp', (1.0, 0, 1.9), self.root)
        skin(name + '_neck', [(0, 0, 0), (0.8, 0, 1.4), (1.2, 0, 2.6)], [0.4, 0.28, 0.22], m, self.neck)
        self.head = empty(name + '_head', (1.2, 0, 2.7), self.neck)
        sphere(name + '_skull', (0.25, 0, 0), (0.42, 0.28, 0.25), m, self.head, 0.025)
        self.eyes = []
        for sd in (1, -1):
            sphere(f'{name}_ew{sd}', (0.35, sd * 0.2, 0.12), (0.12, 0.12, 0.13), toon('eyewhite', '#f6f3ea', thresh=0.05), self.head, 0.012)
            sphere(f'{name}_ep{sd}', (0.43, sd * 0.27, 0.12), (0.03, 0.03, 0.035), flat('pupil', '#0d0b10'), self.head, 0)
        self.legs = []
        for i, (x, y) in enumerate([(0.7, .5), (0.7, -.5), (-0.8, .5), (-0.8, -.5)]):
            lp = empty(f'{name}_lp{i}', (x, y, 1.4), self.root)
            cyl(f'{name}_l{i}', 0.24, 0.22, 1.4, (0, 0, -1.4), m, lp, 0.03)
            self.legs.append(lp)



def shiver(o, f0, f1, amp=0.04, axis=1, step=2):
    base = Vector(o.location)
    f, i = f0, 0
    while f < f1:
        d = [0, 0, 0]
        d[axis] = amp * (1 if i % 2 else -1)
        key(o, 'location', f, tuple(base + Vector(d)), 'LINEAR')
        f += step
        i += 1
    key(o, 'location', f, tuple(base))


# ---------------------------------------------------------------- sets
def underwater(top='#2a7fb5', bottom='#7cc8e6'):
    sky(bottom, top, ambient=0.2)
    fl = toon('riverbed', ('#c9b07a', '#bba26c'), tex=('ripX', 0.4))
    bm = bmesh.new()
    n = 60
    vs = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x = (i / n - 0.5) * 200
            y = (j / n - 0.5) * 200
            z = 0.4 * math.sin(x * 0.3) * math.cos(y * 0.25) + 0.25 * math.sin(x * 0.9 + y)
            vs[(i, j)] = bm.verts.new((x, y, z))
    for i in range(n):
        for j in range(n):
            bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
    _mesh_obj('bed', bm, fl, None)
    rnd = random.Random(4)
    wm = toon('weed', '#3f9a5a')
    for i in range(26):
        x, y = rnd.uniform(-30, 30), rnd.uniform(2, 30)
        h = rnd.uniform(2, 5)
        root = empty(f'weed{i}', (x, y, 0))
        pts = [(0, 0, 0), (0.3, 0, h * .35), (-0.2, 0, h * .7), (0.15, 0, h)]
        skin(f'weedm{i}', pts, [(0.18, 0.06), (0.16, 0.05), (0.12, 0.04), 0.03], wm, root, ink=0.03, sub=1)
        root.rotation_euler = (0, 0, rnd.uniform(0, 6))
        a = rnd.uniform(4, 9)
        key(root, 'rotation_euler', 0, (R(a), 0, root.rotation_euler.z))
        for k in range(1, 12):
            key(root, 'rotation_euler', k * 40, (R(a * (1 if k % 2 == 0 else -1)), 0, root.rotation_euler.z))
    for i in range(14):
        rock(f'urock{i}', (rnd.uniform(-30, 30), rnd.uniform(-5, 30), 0), rnd.uniform(0.4, 1.5), '#8f8f80')
    # light rays
    rm = flat('ray', '#e9fbff', 1.0, alpha=0.18)
    for i in range(6):
        p = plane(f'lray{i}', 2.5, 40, (rnd.uniform(-20, 20), rnd.uniform(5, 25), 14), rm, None, rot=(R(90), R(rnd.uniform(-25, -10)), 0))
    # surface
    plane('surface', 400, 400, (0, 0, 16), flat('surf', '#bfeaff', 1.0, alpha=0.6), None, rot=(R(180), 0, 0))
    sun(az=-20, el=70, strength=3.0)


def cafe():
    sky('#5b8fd6', '#cfe0f2')
    sun(az=-40, el=50)
    g = toon('cobble', ('#d8c3a0', '#ccb592'), tex=('tilesX', 0.8))
    plane('street', 200, 200, (0, 0, 0), g)
    wall = toon('cafewall', '#e8cfa0')
    box('bld1', (40, 6, 9), (0, 9, 4.5), wall, None, 0.05)
    box('bld2', (12, 6, 12), (-24, 9, 6), toon('cafewall2', '#d9a77a'), None, 0.05)
    box('bld3', (12, 6, 11), (24, 9, 5.5), toon('cafewall3', '#cfd6b4'), None, 0.05)
    aw = toon('awning', ('#c8463a', '#f2ece0'), tex=('stripeX', 2.0))
    a = box('awning', (30, 3, 0.15), (0, 5.2, 3.8), aw, None, 0.04, rot=(R(-18), 0, 0))
    for x in (-12, -6, 0, 6, 12):
        box(f'door{x}', (1.6, 0.2, 2.6), (x, 5.95, 1.3), toon('door', '#5a3a28'), None, 0.04)
        box(f'win{x}', (1.6, 0.2, 1.4), (x + 3, 5.95, 2.0), flat('cwin', '#9fd0ee'), None, 0.04)
    # tables
    tm = toon('table', '#f5f0e6')
    for i, x in enumerate((-8, -3, 2, 7)):
        cyl(f'tleg{i}', 0.07, 0.07, 1.0, (x, 1.5, 0), toon('metal', '#555a60'), None, 0.02)
        cyl(f'ttop{i}', 0.6, 0.6, 0.06, (x, 1.5, 1.0), tm, None, 0.02, 20)
        cyl(f'cup{i}', 0.08, 0.07, 0.14, (x + 0.15, 1.4, 1.06), toon('cup', '#ffffff'), None, 0.012, 10)
    for i in range(4):
        palm(f'cpalm{i}', (-30 + i * 20, 20, 0), 8, 5, i * 40, i)


def stage():
    sky('#1d1520', '#1d1520', ambient=0.12)
    sun(az=0, el=60, strength=3.5)
    fl = toon('stagefloor', ('#8a5a36', '#7a4e2e'), tex=('planksX', 0.7))
    box('stagef', (30, 14, 1.2), (0, 2, 0.6), fl, None, 0.05)
    cur = toon('curtain', ('#b3202a', '#8e1820'), tex=('foldsX', 1.4))
    box('curtain_back', (30, 0.4, 16), (0, 9, 8), cur, None, 0)
    for sd in (-1, 1):
        box(f'curtain_side{sd}', (5, 0.6, 16), (sd * 13, 7, 8), cur, None, 0.05)
    box('valance', (30, 0.8, 2.4), (0, 7.5, 14.5), cur, None, 0.05)
    spot = flat('spot', '#fff3c4', 1.0, alpha=0.35)
    cyl('spotpool', 4.0, 4.0, 0.02, (0, 1.5, 1.21), spot, None, 0, 40)
    beam = flat('beam', '#fff6d8', 1.0, alpha=0.08)
    cyl('beamcone', 4.0, 0.3, 18, (0, 1.5, 1.2), beam, None, 0, 32)
    # audience heads (foreground silhouettes)
    hm = flat('audience', '#0e0a10')
    rnd = random.Random(2)
    for i in range(14):
        x = -14 + i * 2.1 + rnd.uniform(-.4, .4)
        sphere(f'aud{i}', (x, -9 + rnd.uniform(-.5, .5), 0.4 + rnd.uniform(-.2, .2)), (0.55, 0.5, 0.65), hm, None, 0)
        sphere(f'audb{i}', (x, -9.1, -0.8), (0.9, 0.6, 0.8), hm, None, 0)


def bone_prop(name, loc, length=1.6, parent=None):
    root = empty(name, loc, parent)
    m = toon('bone', '#efe6cf', thresh=0.1)
    cyl(name + '_s', 0.12, 0.12, length, (0, 0, 0), m, root, 0.025, 12, rot=(0, R(90), 0), base=False)
    for sd in (1, -1):
        for k in (1, -1):
            sphere(f'{name}_k{sd}{k}', (sd * length / 2, k * 0.12, 0), (0.18, 0.18, 0.18), m, root, 0.02, 12)
    return root


def tomato(name, start, end, f0, f1, splat_scale=0.35):
    t = sphere(name, start, (0.28, 0.28, 0.26), toon('tomato', '#d8392b'), None, 0.025, 14)
    vis(t, f0)
    for i in range(f1 - f0 + 1):
        u = i / (f1 - f0)
        p = Vector(start).lerp(Vector(end), u) + Vector((0, 0, 2.5 * math.sin(math.pi * u)))
        key(t, 'location', f0 + i, tuple(p), 'LINEAR')
    key(t, 'scale', f1, (1, 1, 1))
    key(t, 'scale', f1 + 2, (1.6, 1.6, 0.35))
    return t
