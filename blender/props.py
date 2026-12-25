"""Things of the first-class passenger: suitcase, ticket, X-ray bones, ring, seesaw, giraffe, bus, moth, juice, sleeping mask."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise, Matrix
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint
from sculpt import *
from goat import bev, txt
import river, penguin, anim
YE = '#ffc21a'
def shirt(name, col, par=None, s=1.0):
    pts = [(-.05, -.07), (.05, -.07), (.05, .02), (.085, -.005), (.10, .03), (.045, .07), (.018, .07), (0, .055), (-.018, .07), (-.045, .07), (-.10, .03), (-.085, -.005), (-.05, .02)]; V = [(x * s, .006 * math.sin(x * 60) * s, y * s) for x, y in pts]; o = raw('mv_' + name, V, [tuple(range(len(V)))], [C3(col)] * len(V), vmat('cloth', rough=.8, spec=.1), par); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .008 * s; return o
def suitcase(name='mv_case', par=None, s=1.0, full=True):
    """Yellow hard case, .22 wide, .16 high, .075 deep; stands on z=0; front looks to -y. Returns root, lid pivot (hinge at the foot)."""
    e = empty(name, (0, 0, 0), par); e.scale = (s,) * 3; Y = pbr('casey', YE, rough=.24, spec=.6); K = pbr('casek', '#5a3318', rough=.42, spec=.4); G = pbr('caseg', '#e9edf2', rough=.18, metal=.9); L = empty(name + '_lid', (0, -.0385, .004), e)
    bev(box(name + '_b', (.22, .037, .16), (0, .0195, .084), Y, e), .012, 4); bev(box(name + '_f', (.22, .037, .16), (0, .0195, .080), Y, L), .012, 4); [bev(box(f'{name}_r{k}', (.012, .078, .163), (x, 0, .084), K, e), .004) for k, x in enumerate((-.062, .062))]
    tube(name + '_h', [(-.034, .01, .165), (-.032, .01, .186), (0, .01, .194), (.032, .01, .186), (.034, .01, .165)], [.0062] * 5, K, e, 12); [bev(box(f'{name}_k{k}', (.026, .012, .020), (x, -.002, .135), G, L), .003) for k, x in enumerate((-.085, .085))]
    for k, (x, z, w, h, c, t, r) in enumerate(((-.028, .045, .060, .042, '#e5432e', 'VIP', 8), (.030, .098, .054, .038, '#2d6fd2', 'ICE', -10), (.030, .036, .040, .040, '#ffffff', '1st', 5))): q = empty(f'{name}_st{k}', (x, .0002, z), L, rot=(0, R(r), 0)); bev(box(f'{name}_s{k}', (w, .003, h), (0, 0, 0), pbr('sticker' + c, c, rough=.4), q), .006); txt(f'{name}_t{k}', t, .024, pbr('stw', '#ffffff', rough=.5) if c != '#ffffff' else pbr('stk', '#1d1712', rough=.5), q, (0, -.003, 0), ext=.0006)
    return e, L
def ticket(name='mv_tick', par=None, s=1.0):
    e = empty(name, (0, 0, 0), par); e.scale = (s,) * 3; bev(box(name + '_b', (.13, .003, .062), (0, 0, 0), pbr('tkw', '#fff7e2', rough=.6), e), .006); box(name + '_l', (.13, .0036, .016), (0, 0, .020), pbr('tkr', '#e5432e', rough=.5), e); txt(name + '_a', 'FIRST CLASS', .0135, pbr('stw', '#ffffff', rough=.5), e, (0, -.003, .020), ext=.0004); txt(name + '_c', 'SEAT 1A', .025, pbr('stk', '#1d1712', rough=.5), e, (0, -.003, -.008), ext=.0004); return e
# ------------------------------------------------------------------ X-ray
def ghostmat():
    m = bpy.data.materials.get('ghost_nofog')
    if m: return m
    m = bpy.data.materials.new('ghost_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, rp, em, tr, mx, ou, mr, ge, ma, dk, m2 = [N('ShaderNode' + k) for k in ('LayerWeight', 'ValToRGB', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'MapRange', 'NewGeometry', 'Math', 'Emission', 'MixShader')]; lw.inputs[0].default_value = .35; set_ramp(rp.color_ramp, [(0, '#0b5480'), (.6, '#2fb0dc'), (1, '#d8fcff')]); L(lw.outputs['Facing'], rp.inputs[0]); L(rp.outputs[0], em.inputs[0]); mr.inputs['From Min'].default_value = .35; mr.inputs['From Max'].default_value = .95; L(lw.outputs['Facing'], mr.inputs['Value']); L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); dk.inputs[0].default_value = lin('#052a48'); L(ge.outputs['Backfacing'], m2.inputs[0]); L(mx.outputs[0], m2.inputs[1]); L(dk.outputs[0], m2.inputs[2]); L(m2.outputs[0], ou.inputs[0]); m.surface_render_method = 'DITHERED'; m.use_backface_culling = False; return m      # dark back wall, glass front: the bones shine in between
def rimmat(name, core, rim, ca, k=.4):
    m = bpy.data.materials.get(name + '_nofog')
    if m: return m
    m = bpy.data.materials.new(name + '_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, rp, em, tr, mx, ou, mr = [N('ShaderNode' + q) for q in ('LayerWeight', 'ValToRGB', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'MapRange')]; lw.inputs[0].default_value = k; set_ramp(rp.color_ramp, [(0, core), (.55, core), (.9, rim)]); L(lw.outputs['Facing'], rp.inputs[0]); L(rp.outputs[0], em.inputs[0]); mr.inputs['From Min'].default_value = .30; mr.inputs['From Max'].default_value = .62; mr.inputs['To Min'].default_value = ca; L(lw.outputs['Facing'], mr.inputs['Value']); L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED' if ca < 1 else 'DITHERED'; return m
class XRay:
    """Glass body with a full skeleton. show(on), hollow(list of 5 numbers 0..1): bone groups turn from solid to hollow."""
    def __init__(s, d):
        s.d = d; s.g = []; s.real = [o for o in d.root.children_recursive if o.type in ('MESH', 'CURVE', 'FONT') and not any(k in o.name for k in ('eye', '_tie', 'bk', 'foot', '_ft'))]; upd()
        for o in s.real: anim.EXTRA.append((o, 'hide_render'))
        for o in [o for o in s.real if o.name.endswith('_skin') or ('_fl' in o.name and '_flf' not in o.name)]: q = o.copy(); q.name = 'gh_' + o.name; bpy.context.scene.collection.objects.link(q); q.material_slots[0].link = 'OBJECT'; q.material_slots[0].material = ghostmat(); q.visible_shadow = False; anim.EXTRA.append((q, 'hide_render')); s.g.append(q)
        s.b = [[], [], [], [], []]; SO, HO, ST = rimmat('bsolid', '#eafcff', '#9fd8ea', 1.0), rimmat('bhollow', '#2aa0c8', '#f4ffff', .10, .5), emission('bstrut_nofog', '#ffe08a', 1.2); w = lambda o, p: o.matrix_world.inverted() @ Vector(p)
        def bone(g, par, pts, r, knob=1.35):
            c = sum((Vector(p) for p in pts), Vector()) / len(pts); e = empty(f'mv_bn{g}_{len(s.b[g])}', w(par, c), par); s.b[g].append(e); a = empty(e.name + 's', (0, 0, 0), e); h = empty(e.name + 'h', (0, 0, 0), e); n = len(pts); r *= 1.55; rr = [r * (knob if i in (0, n - 1) else 1) for i in range(n)]; P_ = [tuple(Vector(p) - c) for p in pts]
            for m, q, k in ((SO, a, 1.0), (HO, h, 1.28)): o = limb(q.name + 'm', P_, [(x * k, x * k) for x in rr], m, q, seg=14, n_per=4); o.visible_shadow = False
            for i in range(1, 4): t = i / 4; p = Vector(catmull(P_, 4)[int(t * (len(catmull(P_, 4)) - 1))]); tube(f'{h.name}t{i}', [tuple(p + Vector((-r * .6, 0, -r * .8))), tuple(p + Vector((r * .6, 0, r * .8)))], [r * .20] * 2, ST, h, 6)
            e['s'], e['h'] = a.name, h.name
        for sd in (1, -1): bone(0, d.legs[sd][0], [(.0, .060 * sd, .125), (.012, .064 * sd, .085), (.012, .064 * sd, .035)], .013)
        bone(1, d.body, [(-.05, 0, .115), (-.062, 0, .17), (-.055, 0, .235)], .016); bone(1, d.body, [(-.055, -.055, .125), (-.05, 0, .118), (-.055, .055, .125)], .015); bone(1, d.chest, [(-.052, 0, .245), (-.035, 0, .315), (-.012, 0, .385)], .014)
        for sd in (1, -1):
            for k in range(4): z = .315 - .034 * k; q = (.074, .090, .096, .090)[k]; bone(2, d.chest, [(-.046, .008 * sd, z), (-.02, q * .9 * sd, z - .004), (.045, q * .72 * sd, z - .018), (.082, .010 * sd, z - .028)], .0072, 1.1)
            bone(3, d.flip[sd][0], [(.0, .092 * sd, .325), (.0, .128 * sd, .262)], .012); bone(3, d.flip[sd][1], [(.0, .132 * sd, .250), (.007, .158 * sd, .180)], .0105); bone(3, d.flip[sd][1], [(.007, .160 * sd, .172), (.012, .184 * sd, .108)], .008)
        bone(4, d.head, [(-.045, 0, .47), (.0, 0, .505), (.05, 0, .49), (.075, 0, .462)], .020, 1.0); bone(4, d.head, [(-.03, 0, .43), (.03, 0, .425), (.075, 0, .445)], .012, 1.0); s.show(False)
    def show(s, on):
        for o in s.real: o.hide_render = bool(on)
        for o in s.g: o.hide_render = not on
        s.on = on
        if not on: s.hollow([0] * 5)
    def hollow(s, k):
        for g, L in enumerate(s.b):
            for e in L: a, h = bpy.data.objects[e['s']], bpy.data.objects[e['h']]; v = k[g]; e.scale = ((1 + .55 * math.sin(math.pi * min(1, v)) if 0 < v < 1 else 1) if s.on else 1e-4,) * 3; a.scale = (1 if v <= .15 else 1e-4,) * 3; h.scale = (1 if v > .15 else 1e-4,) * 3
# ------------------------------------------------------------------ jokes
def ring(name='mv_ring', par=None, s=1.0):
    """Gold ring around local x, one big diamond on top, price tag on a string. Returns root, tag pivot."""
    e = empty(name, (0, 0, 0), par); e.scale = (s,) * 3; G = pbr('gold', '#ffc83a', rough=.16, metal=.95); tube(name + '_g', [(0, math.cos(a) * .05, math.sin(a) * .05) for a in [i / 40 * math.tau for i in range(41)]], [.0095] * 41, G, e, 14); dm = pbr('diam', '#dff8ff', rough=.02, spec=1, emit='#bff0ff', emit_s=.35); n = 8; V = [(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r, z) for r, z in ((.026, .030), (.044, .014)) for i in range(n)] + [(0, 0, -.034)]
    F = [tuple(range(n))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [(n + i, 2 * n, n + (i + 1) % n) for i in range(n)]; o = raw(name + '_d', V, F, [(1, 1, 1)] * len(V), dm, e); o.location.z = .090; o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons)); cone(name + '_c', .012, .026, .024, (0, 0, .062), G, e, 12); t = empty(name + '_tag', (0, 0, -.052), e); tube(name + '_st', [(0, 0, 0), (0, 0, -.05)], [.0022] * 2, pbr('string', '#f4f0e6'), t, 6)
    bev(box(name + '_tb', (.17, .005, .075), (0, 0, -.088), pbr('tkw', '#fff7e2', rough=.6), t), .010); txt(name + '_tt', '$99,999,999', .0245, pbr('tkr', '#e5432e', rough=.5), t, (0, -.004, -.088), ext=.0006); return e, t
def vending(name='mv_vend', par=None):
    """Red snack machine, .42 wide, .80 high, .34 deep, front to -y."""
    e = empty(name, (0, 0, 0), par); RD = pbr('vred', '#e23a2e', rough=.25, spec=.6); K = pbr('vk', '#2a1f24', rough=.4); W_ = pbr('vlit', '#fff3d0', rough=.5, emit='#fff0c4', emit_s=.7); bev(box(name + '_b', (.42, .32, .80), (0, .02, .41), RD, e), .022, 4); box(name + '_in', (.27, .012, .50), (-.045, -.142, .49), W_, e); box(name + '_sl', (.27, .014, .07), (-.045, -.144, .135), K, e); box(name + '_kp', (.062, .014, .13), (.150, -.144, .52), K, e); rr = random.Random(3)
    for r in range(4):
        box(f'{name}_sh{r}', (.27, .03, .008), (-.045, -.155, .262 + .118 * r), pbr('chrome', '#d9dde2', rough=.2, metal=.9), e)
        for c in range(5): cone(f'{name}_c{r}{c}', .019, .019, .072, (-.152 + .0535 * c, -.158, .304 + .118 * r), pbr(f'can{(r * 5 + c) % 4}', ('#2d6fd2', '#ffc21a', '#2f9c66', '#e5432e')[(r + c) % 4], rough=.25, spec=.6), e, 16)
    txt(name + '_t', 'FISH', .085, pbr('stw', '#ffffff', rough=.5), e, (0, -.143, .765), ext=.004); return e
def seesaw(name='mv_saw'):
    """Plank 2.2 long on a log; returns root, plank pivot (turn around y)."""
    e = empty(name); WD = vmat('plank', rough=.7, spec=.25, fine=.5, fscale=30); g = limb(name + '_log', [(0, -.22, .085), (0, 0, .085), (0, .22, .085)], [(.085, .085)] * 3, WD, e, seg=24); paint(g, lambda p: C3('#7a5236') * (1 + .3 * noise.noise(p * 14))); p_ = empty(name + '_p', (0, 0, .175), e); b = bev(box(name + '_pl', (2.2, .30, .035), (0, 0, .018), WD, p_), .008); paint(b, lambda p: C3('#c08a52')); return e, p_
class Giraffe:
    """Cartoon giraffe, about 2.35 high at scale 1, faces +x. Pivots root, neck, head, jaw."""
    def __init__(s, name='gf'):
        s.root = empty(name); Hd = Vector((.72, 0, 2.05)); P = [limb('q', [(-.42, 0, .98), (-.15, 0, 1.02), (.18, 0, 1.08), (.36, 0, 1.12)], [(.16, .18), (.20, .22), (.21, .22), (.14, .15)], None, None, seg=28), limb('q', [(.22, 0, 1.08), (.40, 0, 1.40), (.54, 0, 1.75), (.62, 0, 2.02)], [(.17, .15), (.115, .10), (.088, .080), (.080, .075)], None, None, seg=28, up=(1, 0, 0)), sphere('q', tuple(Hd + Vector((-.03, 0, .03))), (.125, .105, .105), None, None, 28), limb('q', [tuple(Hd + Vector(v)) for v in ((0, 0, .01), (.14, 0, -.03), (.26, 0, -.065))], [(.085, .085), (.068, .066), (.062, .072)], None, None, seg=24)]
        for sd in (1, -1):
            for x, y in ((.24, .11), (-.36, .11)): P.append(limb('q', [(x, y * sd, 1.02), (x + .01, y * sd, .62), (x - .01, y * sd, .56), (x, y * sd, .10), (x, y * sd, .02)], [(.085, .075), (.046, .044), (.048, .046), (.032, .032), (.042, .040)], None, None, seg=18, up=(1, 0, 0)))
            P.append(limb('q', [tuple(Hd + Vector(v)) for v in ((-.06, .035 * sd, .09), (-.08, .045 * sd, .20))], [(.018, .018), (.015, .015)], None, None, seg=12)); P.append(sphere('q', tuple(Hd + Vector((-.082, .046 * sd, .212))), (.027,) * 3, None, None, 14)); P.append(limb('q', [tuple(Hd + Vector(v)) for v in ((-.07, .08 * sd, .05), (-.10, .17 * sd, .085), (-.115, .235 * sd, .075))], [(.020, .030), (.012, .040), (.004, .008)], None, None, seg=12))
        for q in P: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_sk', P, .013, 5, vmat('gfv', rough=.75, spec=.15, sheen=.2, fine=.2, fscale=200), s.root); rg = random.Random(2); A, B, W_ = C3('#f6dca0'), C3('#b0622a'), C3('#fff3da')
        def col(p):
            f, _ = noise.voronoi(p * (7.5 if p.z < 1.9 else 12)); e = f[1] - f[0]; c = mix(A, B, ss(.10, .16, e)); h = p - Hd
            if p.z < .50: c = mix(W_, c, ss(.40, .50, p.z))
            if p.z < .09: c = C3('#4a3026')
            if h.x > .08 and h.z < .1: c = mix(c, C3('#fff0d2'), ss(.08, .15, h.x))
            if h.z > .185 and h.x < 0 and abs(h.y) < .09: c = C3('#4a3026')
            return c
        paint(o, col); s.neck = empty(name + '_nk', (.26, 0, 1.15), s.root); s.head = empty(name + '_hd', tuple(Hd - Vector((.26, 0, 1.15))), s.neck); upd(); r = Rig(name, s.root); b0 = empty(name + '_b0', (0, 0, 1), s.root); upd(); r.add(b0, (-.3, 0, 1.0), (.15, 0, 1.05), .30).add(s.neck, (.34, 0, 1.30), (.58, 0, 1.90), .11).add(s.head, tuple(Hd + Vector((-.05, 0, .03))), tuple(Hd + Vector((.24, 0, -.06))), .12)
        for sd in (1, -1):
            for x in (.24, -.36): r.add(b0, (x, .11 * sd, .9), (x, .11 * sd, .05), .1)
        r.build().bind(o, 5); s.hd = dict(eyes=[]); j = s.hd['jaw'] = empty(name + '_jw', (.06, 0, -.075), s.head); m = limb(name + '_jm', [(-.02, 0, .0), (.10, 0, -.022), (.205, 0, -.038)], [(.052, .030), (.050, .026), (.034, .018)], vmat('gfv'), j, seg=20); paint(m, lambda p: C3('#a83348') if p.z > -.004 - .16 * p.x + .012 else C3('#fff0d2'))
        for sd in (1, -1): e = eye(f'{name}_e{sd}', s.head, .044, sd, ('#7a4a20', '#3a1e0c'), '#d9a45e', turn=46); e['root'].location = (.045, .078 * sd, .070); s.hd['eyes'].append(e); sphere(f'{name}_n{sd}', (.300, .030 * sd, -.040), (.010, .009, .007), pbr('nostril', '#2a1512', rough=.45), s.head, 10)
def bus(name='mv_bus', L=7.2):
    """Yellow bus of his own length, nose to +x, wheels at z=0."""
    e = empty(name); Y, K, GL, CH = pbr('busy', '#ffb81a', rough=.22, spec=.6), pbr('tyre', '#17171a', rough=.7), pbr('busgl', '#9fdcf0', rough=.06, spec=.9, emit='#8fd4ec', emit_s=.25), pbr('chrome', '#d9dde2', rough=.2, metal=.9); bev(box(name + '_b', (L, 1.45, 1.55), (0, 0, 1.12), Y, e), .16, 5); [box(f'{name}_s{k}', (L * .985, 1.47, .06), (0, 0, z), K, e) for k, z in enumerate((.78, 1.22))]; bev(box(name + '_ws', (.06, 1.15, .62), (L / 2 - .01, 0, 1.52), GL, e), .02)
    for sd in (1, -1):
        for k in range(8): bev(box(f'{name}_w{k}{sd}', (.66, .05, .46), (-L / 2 + .55 + k * .84, .71 * sd, 1.56), GL, e), .02)
        for k, x in enumerate((-L * .32, L * .34)): cone(f'{name}_wh{k}{sd}', .36, .36, .22, (x, .66 * sd, .36), K, e, 30, rot=(R(90), 0, 0)); cone(f'{name}_hb{k}{sd}', .18, .18, .24, (x, .67 * sd, .36), CH, e, 24, rot=(R(90), 0, 0))
        sphere(f'{name}_hl{sd}', (L / 2, .5 * sd, .72), (.06, .15, .15), pbr('hl', '#fff6d0', rough=.1, emit='#fff2b8', emit_s=3), e, 18); sphere(f'{name}_bl{sd}', (L / 2 - .1, .66 * sd, 1.0), (.09, .07, .07), pbr('bl', '#ff8a1a', rough=.2, emit='#ff7a10', emit_s=2), e, 14)
    txt(name + '_t', 'SCHOOL BUS', .20, K, e, (0, -.745, 1.0), ext=.01); return e
def napkin(par, s=1.0):
    """Red and white checked bib under the chin of the mosasaur (neck space)."""
    n = 26; V, F, Cc = [], [], []; A, B = C3('#ffffff'), C3('#e0382e')
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n, j / n; a = (u - .5) * R(170); w = 1 - .55 * v; r = .40 + .05 * v; V.append((.05 - .62 * v * s + .02 * math.sin(u * 20), math.sin(a * w) * r, -math.cos(a * w) * r * 1.02 + .02)); Cc.append(A if (int(u * 8) + int(v * 6)) % 2 else B)
    F = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]; o = raw('mv_nap', V, F, Cc, vmat('cloth', rough=.8, spec=.1), par); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .02; return o
def moth(name='mv_moth', s=1.0):
    e = empty(name); e.scale = (s,) * 3; M_ = vmat('mothv', rough=.9, spec=.05, sheen=.3); sphere(name + '_b', (0, 0, 0), (.030, .012, .012), pbr('mothb', '#d9c4a0', rough=.9), e, 12); w = []
    for sd in (1, -1): p = empty(f'{name}_w{sd}', (0, 0, 0), e); V = [(0, 0, 0), (.035, .03 * sd, 0), (.028, .075 * sd, 0), (-.005, .07 * sd, 0), (-.012, .045 * sd, 0), (-.035, .055 * sd, 0), (-.040, .02 * sd, 0)]; o = raw(f'{name}_m{sd}', V, [tuple(range(7))], [mix(C3('#fff0cf'), C3('#c79a62'), abs(v[1]) * 12) for v in V], M_, p); w.append(p)
    def go(f, at, hd=0): e.location = at; e.rotation_euler = (0, 0, R(hd)); a = 55 * math.sin(f * 2.1); w[0].rotation_euler = (R(a), 0, 0); w[1].rotation_euler = (R(-a), 0, 0)
    return e, go
def beam(name, par, L=1.6, r=.42, col='#ffe9a0', k=.34, at=(0, 0, 0)):
    """Lamp light: a soft cone along +x of its parent."""
    n, m = 40, 14; V, C_ = [], []
    for i in range(m + 1):
        t = i / m
        for j in range(n): a = j / n * math.tau; q = .03 + r * t; V.append((L * t, math.cos(a) * q, math.sin(a) * q)); C_.append((k * (1 - t) ** 1.3 * ss(0, .05, t),) * 3)
    e = empty('mv_' + name, at, par); o = raw('mv_' + name + 'm', V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)], C_, river.glow('beam', col, 1.2), e); o.visible_shadow = False; return e
def juice(par, at, s=1.0):
    """Glass of tomato juice with a straw and a lemon, foot at z=0."""
    e = empty('mv_cup', at, par); e.scale = (s,) * 3; cone('mv_cupj', .034, .042, .085, (0, 0, .047), pbr('tomato', '#e02a1c', rough=.25, spec=.6), e, 28); cone('mv_cupg', .039, .050, .122, (0, 0, .062), pbr('glass', '#eefaff', rough=.03, spec=1, alpha=.22), e, 28); tube('mv_cups', [(.01, 0, .01), (-.02, 0, .15), (-.045, 0, .175)], [.0055] * 3, pbr('straw', '#ffffff', rough=.4), e, 10); q = cone('mv_cupl', .026, .026, .007, (.046, 0, .118), pbr('lemon', '#ffd92e', rough=.4), e, 24, rot=(R(90), 0, 0)); return e
def sleepmask(par, at, s=1.0, rot=(0, 0, 0)):
    """Violet sleeping mask with sewn-shut eyes, looks to +x."""
    e = empty('mv_mask', at, par, rot=rot); e.scale = (s,) * 3; M_ = vmat('satin', rough=.33, spec=.5, sheen=.35, fine=.12, fscale=300)
    for sd in (1, -1): o = sphere(f'mv_mk{sd}', (0, .055 * sd, 0), (.022, .072, .056), M_, e, 26); paint(o, lambda p: C3('#7a4ac8')); tube(f'mv_ml{sd}', [(.021, .055 * sd + .038 * math.cos(a), -.006 + .024 * math.sin(a)) for a in [R(200 + 14 * k) for k in range(11)]], [.0045] * 11, pbr('stw', '#ffffff', rough=.5), e, 8)
    return e
