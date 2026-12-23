"""All 27 camera shots of the duck Short. Frames inside a clip are counted from the start of its SCENE, so they match the spoken words."""
import bpy, math, random
from rcore import *
import duck, river, look2
from look2 import C3, mix, ss, vmat, raw
from anim import *
CL = [('d1a', 'd1_pond', 0, 50), ('d1b', 'd1_pond', 50, 101), ('d2a', 'd2_river', 0, 34), ('d2b', 'd2_river', 34, 75), ('d2c', 'd2_river', 75, 120), ('d2d', 'd2_river', 120, 151),
 ('d3a', 'd3_snout', 0, 60), ('d3b', 'd3_snout', 60, 97), ('d3c', 'd3_snout', 97, 146), ('d3d', 'd3_snout', 146, 187), ('d3e', 'd3_snout', 187, 223), ('d4a', 'd4_bones', 0, 38), ('d4b', 'd4_bones', 38, 73), ('d4c', 'd4_bones', 73, 123), ('d4d', 'd4_bones', 123, 171),
 ('d5a', 'd5_tail', 0, 32), ('d5b', 'd5_tail', 32, 76), ('d5c', 'd5_tail', 76, 98), ('d6a', 'd6_sail', 0, 31), ('d6b', 'd6_sail', 31, 85), ('d6c', 'd6_sail', 85, 145),
 ('d7a', 'd7_quack', 0, 47), ('d7b', 'd7_quack', 47, 108), ('d7c', 'd7_quack', 108, 166), ('d7d', 'd7_quack', 166, 228), ('d7e', 'd7_quack', 228, 251), ('d7f', 'd7_quack', 251, 281),
 ('d8a', 'd8_argue', 0, 45), ('d8b', 'd8_argue', 45, 86), ('d8c', 'd8_argue', 86, 126), ('d9a', 'd9_sahara', 0, 45), ('d9b', 'd9_sahara', 45, 66), ('d9c', 'd9_sahara', 66, 124)]
EYE = [None, 1]                                                                                          # gaze object the camera dives into, its side
ARCS = dict(d1b=.40, d2c=.38, d3c=-.28, d3d=-.55, d3e=-.42, d4b=-.18, d4c=-.38, d6c=.36, d7b=-.26, d7c=.36, d7d=.28, d7e=-.62, d8a=-.36, d8c=.35, d9a=-1.2, d9b=2.6, d9c=-.95)          # camera swing per clip, degrees per frame
FL = -.115                                                                                               # root height when he floats at z = 0
def drops(): return pbr('dropm', '#dff6ff', rough=.05, spec=.9)
def bubm(): return pbr('bubble', '#e8ffff', rough=.05, spec=.9, alpha=.35)
def rip(x, y, z, R_, col='#ffffff', a=.7, seed=1): return river.ripples(x, y, z, R_, col, a, .85, seed)
def V2(a, b, u): return tuple(p + (q - p) * u for p, q in zip(a, b))

def bubbles(n, at, f0, f1, spread=.05, seed=1, r=.010):
    """Stream of bubbles rising from a moving point at(f) between f0 and f1."""
    rr = random.Random(seed); o = [river.noshadow(sphere(f'fx_bb{seed}_{i}', (0, 0, -9), (1, 1, 1), bubm(), None, 12)) for i in range(n)]; t0 = [f0 + (f1 - f0) * (i + rr.random()) / n for i in range(n)]; q = [(rr.gauss(0, spread), rr.gauss(0, spread), rr.uniform(.4, 1.6) * r, rr.uniform(.018, .034), rr.uniform(0, 6)) for _ in range(n)]
    def go(f):
        for b, t, (dx, dy, s, v, ph) in zip(o, t0, q):
            if f < t: b.scale = (1e-5,) * 3; continue
            p = Vector(at(t)); k = f - t; b.location = (p.x + dx + .014 * math.sin(k * .5 + ph), p.y + dy, p.z + v * k); b.scale = (s * min(1, k / 3),) * 3
    return go

def deepset(**k):
    H = river.make('deep', half=5, bank_h=1.2, **k); river.rays((0, 1.5, 2.6), 13, 3.6, 2.0, .16, '#c9fff4', .34)
    al = bpy.data.lights.new('deepfill', 'AREA'); al.energy, al.size, al.color = 26, 1.2, (1.0, .90, .76); ao = bpy.data.objects.new('deepfill', al); bpy.context.scene.collection.objects.link(ao); ao.location = (-.5, -1.7, 1.0); ao.rotation_euler = (R(62), 0, R(-16)); return H          # warm light on his face, he was a dark shape

# ---------------------------------------------------------------- 1 pond
def pond():
    river.make('noon', pond=.42, clear=1.6, plants=1.1); return drops()
def spinoshadow():
    """The joke of frame 1: a tiny duck throws the shadow of a Spinosaurus. A walking Spinosaurus pressed flat on the sand."""
    e = empty('shd_flat', (0, 0, 0)); g = duck.Spino('shd'); bpy.context.view_layer.update(); m = emission('shadow_nofog', '#a18a63', .62)
    for o in g.root.children_recursive:
        if o.type == 'MESH':
            o.visible_shadow = False
            for i in range(len(o.data.materials)): o.data.materials[i] = m
    p = empty('shd_lay', (0, 0, 0), e, rot=(R(90), 0, 0)); g.root.parent = p; return g, e
def d1a():
    m = pond(); sg, se = spinoshadow(); d = duck.Duck(); g = duck.ring('mv_ring', d.body, (0, 0, -.045), .150, .040, (0, 4, 0)); v = View(30, 4, d.head); sp = [Splash('sa', 46, m, (0, .02, .0), 35, .062, .020, .009, seed=1), Splash('sb', 26, m, (0, .02, .0), 36, .036, .030, .007, seed=2)]; rp = [rip(0, .02, -.012, [(.20, .012)], a=.9, seed=i) for i in range(3)]
    def st(f):
        u = tk(f, (0, .10, 'l'), (23, .72, 'l'), (35, 1.0, 'l')); x, y = .95 * (1 - u), .02 + .85 * (1 - u); j = max(0, (f - 23) / 12) if f < 35 else 0; z = tk(f, (0, .02), (23, .0), (35, -.055)) + 1.15 * j * (1 - j) if f < 35 else -.055 + hit(f, 35, -.02, 12)
        pose(d, f, x, y, z, hd=tk(f, (0, -138), (24, -138), (35, -66, 'out')), p=tk(f, (18, 0), (25, -16), (32, 14), (35, 6), (39, 0)), sq=tk(f, (19, 0), (23, .14), (26, -.14), (34, -.08), (36, .26), (41, -.06), (46, 0)), hp=tk(f, (0, -4), (24, -4), (30, -20), (36, 10), (42, -8)), hr=tk(f, (38, 0), (46, 10)), jaw=tk(f, (0, 14), (23, 16), (27, 30), (34, 32), (38, 8), (44, 20)), lid=tk(f, (0, .1), (30, -.2), (36, .9), (41, .45)), gy=tk(f, (0, 8), (36, 0), (44, -12)), walk=f / 3.6 if f < 24 else None, amp=34, legs=(-50, -50) if f >= 24 else None, wl=tk(f, (0, 20), (22, 24)) + (38 * abs(math.sin(f * 1.1)) if f < 36 else tk(f, (36, 50), (44, 0))), wr=tk(f, (0, 20), (22, 24)) + (38 * abs(math.sin(f * 1.1)) if f < 36 else tk(f, (36, 50), (44, 0))))
        k = tk(f, (0, 1), (13, 1), (19, 0, 'in')); pose(sg, f, 0, 0, 0, hd=0, walk=f / 3.6, amp=26, np_=-16, hp=12 + 5 * math.sin(f * .7), jaw=tk(f, (0, 10), (8, 34), (14, 8), (22, 30)), wag=(0, 10 * math.sin(f * .5)), s=max(Z, .36 * k)); se.location = (x, y, .022); se.rotation_euler = (0, 0, R(tk(f, (0, -17), (22, 4)))); se.scale = (-.44, .98, .002)
        for q in sp: q(f)
        for i, o in enumerate(rp): t = (f - 35 - 5 * i) / 16; o.scale = (.75 + 1.15 * t, .75 + 1.15 * t, 1) if 0 < t < 1 else (Z,) * 3
        v(f, tk(f, (0, (.52, -.22, .46)), (22, (.12, -1.12, .38)), (50, (.02, -1.06, .36))), tk(f, (0, (.80, .72, .12)), (22, (.20, .2, .24)), (35, (.02, .06, .22)), (50, (.02, .06, .22))), 30, shake=hit(f, 35, .018, 9))
    return st
def d1b():
    m = pond(); d = duck.Duck(); duck.ring('mv_ring', d.body, (0, 0, -.045), .150, .040, (0, 4, 0)); L_ = duck.bigleg('leg', (-.80, 1.05, 0)); L2 = duck.bigleg('leg2', (-1.9, 3.6, 0)); v = View(27, 6, d.head); sp = Splash('sa', 40, m, (0, .02, .0), 90, .055, .024, .009, seed=5); du = Splash('dd', 60, pbr('dustm', '#d8b988', rough=1), (-.72, .85, .02), 89, .030, .055, .020, .0028, seed=6); rp = rip(0, .02, -.012, [(.24, .012), (.33, .010)], a=.9)
    def st(f):
        z = -.055 + (.30 * max(0, 1 - ((f - 94) / 5.0) ** 2) if 89 <= f <= 99 else 0)
        pose(d, f, 0, .02, z, hd=-66, r=hit(f, 89, 9, 12), sq=tk(f, (88, 0), (90, .16), (94, -.10), (99, .14), (101, .05)), hy=tk(f, (50, -8), (56, 14), (62, -4), (68, 0)), hp=tk(f, (50, -8), (56, -8), (74, -46), (88, -46), (91, -20)), ny=tk(f, (60, 0), (72, 24)), jaw=tk(f, (50, 20), (54, 3), (70, 3), (78, 16), (88, 18), (91, 40)), lid=tk(f, (50, .45), (56, .40), (60, .1), (72, -.2), (88, -.3), (91, -.6)) + blink(f, 63), ew=tk(f, (86, 1), (91, 1.16)), gp=tk(f, (60, 0), (72, -14)), wl=tk(f, (88, 0), (91, 70)), wr=tk(f, (88, 0), (91, 70)), legs=(-50, -50))
        L_.location.z = tk(f, (50, 4.2), (76, 4.2), (89, 0, 'in')); L2.location.z = tk(f, (50, 0), (62, 0), (76, 1.4), (90, 1.6)); L2.location.x = -1.9 + tk(f, (62, 0), (90, .8)); sp(f); du(f)
        v(f, tk(f, (50, (.10, -1.06, .30)), (58, (.10, -1.10, .28)), (76, (.24, -1.62, .13)), (90, (.20, -1.42, .13)), (101, (.17, -1.24, .15))), tk(f, (50, (0, .05, .27)), (58, (0, .05, .27)), (76, (-.10, .4, .56)), (90, (-.10, .4, .34)), (96, (-.08, .4, .30)), (101, (-.07, .4, .60))), 27, shake=hit(f, 89, .06, 12))
    return st
# ---------------------------------------------------------------- 2 the river has teeth
def mist(**k): return river.make('mist', half=4.2, plants=1.0, **k)
def d2a():
    mist(); c = duck.Croc(scale=1.5, teeth=1.5, wide=1.45); d = duck.Duck(); v = View(27, 5, d.head); rp = [rip(0, 0, 0, [(.24, .012)], '#d9fff6', .6, i) for i in range(3)]
    def st(f):
        croc(c, f, 0, 1.55, -1.3, -90, 0, 4); y = tk(f, (0, .95, 'l'), (34, .30, 'l')); x = .05 * math.sin(f * .12)
        pose(d, f, x, y, FL + .008 * math.sin(f * .5), hd=-82 + 6 * math.sin(f * .16), r=3 * math.sin(f * .5), hp=-6 + 5 * math.sin(f * .5), hy=tk(f, (0, 26), (14, -24), (26, 10)), hr=6 * math.sin(f * .2), jaw=tk(f, (0, 6), (8, 18), (20, 16)), lid=tk(f, (0, .35), (30, .30)) + blink(f, 20), gy=tk(f, (0, 10), (14, -10)))
        for i, o in enumerate(rp): t = ((f + 6 * i) % 18) / 18; o.location = (x, y + .10 * t, .004); o.scale = (.7 + 1.0 * t, .7 + 1.0 * t, 1)
        v(f, tk(f, (0, (.52, -.42, .50)), (14, (.34, -.56, .38)), (34, (.12, -.70, .27))), tk(f, (0, (.02, .75, .16)), (14, (.02, .60, .20)), (34, (0, .30, .24))), 27)
    return st
def d2b():
    mist(); m = drops(); c = duck.Croc(scale=1.5, teeth=1.5, wide=1.45); d = duck.Duck(scale=1.15); v = View(24, 5.6, d.head); sp = [Splash('sa', 60, m, (0, .3, .1), 37, .10, .055, .014, seed=1), Splash('sb', 40, m, (0, 1.2, .1), 35, .12, .06, .016, seed=3)]; rp = [rip(0, .9, 0, [(1.05, .04)], '#d9fff6', .6, i) for i in range(3)]; bg = random.Random(3); dr = [(sphere(f'fx_dr{i}', (0, 0, 0), (1, 1, 1), m, None, 10), bg.uniform(-.42, .42), bg.uniform(-.25, .5), bg.uniform(0, 14)) for i in range(16)]
    def st(f):
        cz = tk(f, (34, -1.0), (47, .23, 'out'), (53, .20)); croc(c, f, 0, 1.55, cz, -90, tk(f, (34, 30), (50, 35), (75, 32)), 3); dz = max(FL, cz - .015); fz = f - 47
        pose(d, f, .0, .16, dz + (.05 * max(0, 1 - ((f - 49) / 3) ** 2) if 46 < f < 52 else 0), hd=-80, s=1.15, r=hit(f, 38, 10, 14), sq=tk(f, (45, 0), (48, .14), (53, 0)), hp=tk(f, (34, -8), (40, 6), (56, 4)), hy=tk(f, (52, 0), (58, 0), (62, 38), (66, 38), (70, -34), (75, -34)), np_=tk(f, (50, 0), (56, -8)), jaw=tk(f, (34, 16), (40, 5), (72, 4)) + (1.6 * math.sin(f * 2.4) if f > 56 else 0), lid=tk(f, (34, .3), (42, .3), (48, -.4), (75, -.5)) + (blink(f, 55) if f < 60 else 0), ew=tk(f, (50, 1), (56, 1.12)), gy=tk(f, (52, 0), (56, 14), (62, 0)), gp=tk(f, (54, 0), (57, 8)), wl=tk(f, (36, 0), (40, 45), (52, 6)), wr=tk(f, (36, 0), (40, 45), (52, 6)), walk=None)
        for q in sp: q(f)
        for i, o in enumerate(rp): t = ((f - 38 + 7 * i) % 21) / 21 if f > 38 else 0; o.scale = (.8 + .9 * t,) * 2 + (1,) if f > 38 else (Z,) * 3
        for o, x, y, t0 in dr: k = (f + t0) % 14; o.location = (x, y, cz + .95 - .0042 * k * k); o.scale = (.011,) * 3 if f > 46 else (1e-5,) * 3
        v(f, tk(f, (34, (.14, -1.02, .34)), (46, (.12, -1.42, .50)), (75, (.05, -1.18, .47))), tk(f, (34, (0, .3, .25)), (46, (0, .5, .60)), (75, (0, .45, .53))), 24, roll=tk(f, (34, 0), (46, -4), (75, 2)), shake=hit(f, 37, .05, 14))
    return st
def holo():
    m = bpy.data.materials.new('holo_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, em, tr, mx, ou, mp, tc, wv, ad = [N('ShaderNode' + k) for k in ('LayerWeight', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'MapRange', 'TexCoord', 'TexWave', 'Math')]
    lw.inputs[0].default_value = .35; em.inputs[0].default_value = lin('#7dfbff'); em.inputs[1].default_value = 2.4; mp.inputs['To Min'].default_value = .10; mp.inputs['To Max'].default_value = .85; L(lw.outputs['Facing'], mp.inputs[0]); L(mp.outputs[0], ad.inputs[0]); ad.operation = 'MULTIPLY'; ad.inputs[1].default_value = 1.0; L(ad.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; EXTRA.append((ad.inputs[1], 0)); return m, ad.inputs[1]
def d2c():
    mist(); c = duck.Croc(scale=1.0, teeth=1.3, wide=1.1); d = duck.Duck(); g = duck.Spino('gh', scale=1.0); h, k = holo(); r = look2.Rex2('rx'); bpy.context.view_layer.update()
    for q in (g.root, r.root):
        for o in q.children_recursive:
            if o.type == 'MESH':
                o.visible_shadow = False
                for i in range(len(o.data.materials)): o.data.materials[i] = h
    lo, hi = bbox([o for o in r.root.children_recursive if o.type == 'MESH']); rl = max(hi[0] - lo[0], hi[1] - lo[1]); v = View(27, 8, d.head); print('REX', lo, hi)
    def st(f):
        k.default_value = tk(f, (75, 0), (82, .85), (84, .5), (87, .85), (117, .85), (120, 0)) * (1 + .12 * math.sin(f * 1.9)); croc(c, f, -1.12, .9, .12, -12, 31, 3, gy=20)
        pose(d, f, -.42, .76, .125, hd=-34, hp=tk(f, (75, 0), (82, -30)), ny=tk(f, (75, 0), (82, 34)), jaw=tk(f, (78, 4), (86, 22)), lid=tk(f, (75, -.4), (84, -.2)), hr=tk(f, (84, 0), (92, 8)))
        pose(g, f, tk(f, (75, -.05), (120, .10)), 3.6, 2.12, hd=-14, s=1.12 * tk(f, (75, .7), (84, 1.0, 'b')), walk=f / 9, amp=16, jaw=8, hp=-4, wag=(12 * math.sin(f * .15), 0)); sc_ = 1.12 * 2.95 * .84 / rl; r.root.location = (tk(f, (92, 3.8), (100, .28, 'out')), 3.75, .98); r.root.scale = (sc_ * tk(f, (90, .001), (92, 1)),) * 3; r.root.rotation_euler = (0, 0, R(-14))
        v(f, tk(f, (75, (.15, -2.1, .55)), (90, (.10, -3.1, .75)), (120, (.10, -2.90, .72))), tk(f, (75, (-.3, .8, .55)), (90, (-.02, 1.6, 1.12)), (120, (-.26, 1.5, 1.08))), 27)
    return st
def d2d():
    mist(); m = drops(); c = duck.Croc(scale=1.5, teeth=1.5, wide=1.45); d = duck.Duck(scale=1.15); v = View(24, 5.6, d.head); sw = [sphere(f'fx_sw{i}', (0, 0, 0), (1, 1, 1), m, None, 10) for i in range(5)]; sp = Splash('sa', 40, m, (0, -.3, .1), 146, .06, .05, .012, seed=2)
    def st(f):
        croc(c, f, 0, 1.55, .20, -90, tk(f, (120, 31), (141, 17), (143, 21), (147, 1.5, 'in')), tk(f, (120, 5), (141, 3), (147, 1)), roll=0); u = tk(f, (138, 0), (147, 1.0, 'in'))
        pose(d, f, .13 * u, .16 - .74 * u, .185 + 1.0 * u * (1 - u) + .10 * u, hd=-80 + 22 * u, s=1.15, sq=tk(f, (134, 0), (138, .16), (142, -.12)), hp=tk(f, (120, 4), (126, -22), (134, -26), (138, 0)), hy=tk(f, (120, 0), (128, 16), (134, -4)), jaw=tk(f, (120, 6), (134, 8), (138, 38)) + 2 * math.sin(f * 2.6), lid=tk(f, (120, -.4), (138, -.6)), ew=1.14, gp=tk(f, (120, 0), (125, -16), (134, -16), (137, 4)), np_=tk(f, (120, 0), (130, 12)), wl=(8 if f < 137 else 70 * abs(math.sin(f * 1.4))), wr=(8 if f < 137 else 70 * abs(math.sin(f * 1.4))), walk=f / 1.6 if f > 136 else None, amp=44)
        for i, o in enumerate(sw): t = (f - 120 - 4 * i) / 9; o.location = (.055 * (1 if i % 2 else -1), .08 - .02 * t, .53 + .03 * math.sin(i) - .004 * t * t); o.scale = (.0075, .0075, .010) if 0 < t < 5 and f < 138 else (1e-5,) * 3
        sp(f); v(f, tk(f, (120, (.05, -.92, .50)), (137, (.02, -.82, .49)), (147, (-.12, -1.75, .52))), tk(f, (120, (0, .3, .52)), (137, (0, .3, .52)), (147, (.05, .2, .42))), 25, roll=tk(f, (120, 2), (137, -2)), shake=hit(f, 147, .06, 8))
    return st
# ---------------------------------------------------------------- 3 snout
def bank(plants=1.1): river.make('morning', half=4.6, plants=plants, bar=.10)
def d3a():
    bank(); m = drops(); d = duck.Duck(); k = duck.Fish(scale=1.75); v = View(27, 7, d.head); sp = [Splash('sa', 60, m, (2.4, 2.7, 0), 11, .12, .05, .022, seed=1), Splash('sb', 70, m, (-1.9, 2.7, 0), 44, .13, .06, .024, seed=2)]
    def st(f):
        u = (f - 6) / 40; x = 2.9 - 5.4 * u; z = -.75 + 8.6 * u * (1 - u); fish(k, f, x, 2.7, z, 180, p=tk(f, (6, -42), (26, 0), (46, 42)), sw=1.6, wave=.5 if 18 < f < 34 else 0)
        # he beams at us, hungry; lunch flies over behind him; only his eyes follow; then the penny drops
        pose(d, f, .06, -.05 - .10 * tk(f, (44, 0), (50, 1, 'out')), .098 + .05 * hit(f, 44, 1, 9), hd=tk(f, (0, -58), (12, -74), (60, -80)), ny=tk(f, (12, 0), (18, 10), (30, 0), (42, -12), (52, 0)), hy=tk(f, (0, -14), (12, 0), (20, 16), (30, 2), (42, -26), (50, -8), (58, 0)), hp=tk(f, (0, -4), (8, 6), (16, -6), (28, -24), (42, -10), (52, 6)), hr=tk(f, (0, 0), (8, 9), (16, 0), (50, 0), (58, -7)), jaw=tk(f, (0, 16), (10, 22), (16, 4), (28, 12), (44, 26), (54, 38)), lid=tk(f, (0, .35), (10, .55), (16, .05), (24, -.45), (60, -.5)) + blink(f, 47), gy=tk(f, (10, 0), (16, 24), (28, 0), (40, -26), (50, 0)), gp=tk(f, (12, 0), (18, -10), (28, -24), (40, -12), (48, 0)), ew=tk(f, (40, 1), (52, 1.10)), wl=tk(f, (0, 10), (8, 34), (16, 4), (44, 0), (48, 40), (58, 14)), wr=tk(f, (0, 10), (8, 34), (16, 4), (44, 0), (48, 40), (58, 14)), sq=tk(f, (22, 0), (27, .10), (34, 0)) + hit(f, 44, -.10, 9))
        for q in sp: q(f)
        v(f, tk(f, (0, (.25, -1.55, .40)), (6, (.24, -1.48, .38)), (14, (.20, -1.16, .32)), (26, (.05, -1.42, .24)), (60, (-.10, -.98, .36))), tk(f, (0, (.12, .8, .40)), (26, (0, 1.0, .74)), (48, (.02, .6, .42)), (60, (.10, .3, .30))), 27, shake=hit(f, 26, .02, 10) + hit(f, 44, .03, 10))
    return st
def d3b():
    bank(); m = drops(); d = duck.Duck(); k = duck.Fish(scale=1.55); v = View(31, 6, d.head); sp = Splash('sa', 24, m, (.1, 0, .35), 80, .03, .02, .006, seed=1)
    def st(f):
        slap = tk(f, (84, 0), (88, 1, 'in'), (92, 0)); pull = tk(f, (70, 0), (80, 1), (82, 0, 'in')); fish(k, f, 1.72 - .05 * pull, .02, .42, -4 + 12 * math.sin(f * .5) * (f > 82) - 26 * slap, sw=.5 if f < 82 else 1.5)
        pose(d, f, tk(f, (60, -.62), (68, -.30, 'b'), (80, -.38), (84, -.55, 'out'), (88, -.55), (92, -.78, 'out')), 0, .098, hd=tk(f, (60, -14), (68, -4), (88, -4), (93, -28)), p=tk(f, (62, 0), (66, 14), (70, -4), (80, -20), (83, -34), (87, -6), (90, -24), (96, -8)), hp=tk(f, (60, 0), (66, -14), (70, 8), (82, 16), (86, -4)), jaw=tk(f, (60, 6), (65, 38), (68, 3), (80, 5), (82, 30), (86, 14), (89, 42), (96, 24)), hr=8 * math.sin(f * 1.3) * (70 < f < 81) + tk(f, (88, 0), (91, -34), (97, -18)), hy=tk(f, (88, 0), (91, -40), (97, -26)), lid=tk(f, (60, .3), (70, .62), (80, .75), (83, -.4), (88, -.2), (90, 1.0), (95, (.5))), bill=None, walk=f / 1.5 if 71 < f < 81 else None, amp=30, wl=30 * abs(math.sin(f * .9)) if 70 < f < 92 else 0, wr=30 * abs(math.sin(f * .9)) if 70 < f < 92 else 0)
        sp(f); v(f, tk(f, (60, (.20, -1.72, .40)), (80, (.06, -1.36, .38)), (97, (-.14, -1.12, .36))), tk(f, (60, (-.02, 0, .42)), (80, (-.04, 0, .40)), (86, (-.16, 0, .38)), (90, (-.34, 0, .34)), (97, (-.46, 0, .32))), 30, shake=hit(f, 82, .012, 7) + hit(f, 88, .035, 9))
    return st
def d3c():
    bank(); d = duck.Duck(snout=1.3, both=True); v = View(32, 4, d.head)
    def st(f):
        b = pumps(f, 1.0, (108, 1.45), (113, 1.95)); s_ = pumps(f, .36, (119, .62), (132, 1.0), (138, 1.06)); on = f >= 119; j = max(hit(f, a, 1, 8, 1.1) for a in (108, 113, 119, 132))
        pose(d, f, -.16 - .02 * (f > 119) - .03 * (f > 132), 0, .098, hd=-34, sq=tk(f, (104, 0), (108, .13), (110, -.10), (113, .06), (116, .14), (120, -.12), (128, .12), (133, -.14), (140, 0)), hp=tk(f, (97, 6), (106, 14), (109, -10), (117, 6), (121, -14), (129, 10), (134, -16), (143, 6)), hy=tk(f, (97, 0), (140, -6)), jaw=tk(f, (97, 4), (107, 2), (110, 12), (118, 3), (122, 18), (130, 5), (135, 26), (143, 12)), lid=tk(f, (97, .45), (105, .9), (109, -.4), (117, .6), (120, -.5), (130, .7), (133, -.6), (146, -.3)), cr=tk(f, (106, 0), (110, 22), (116, 0), (121, 26), (130, 8), (136, 30)), gp=tk(f, (106, 0), (110, 10)), wl=28 * max(0, j), wr=28 * max(0, j), bill=Z if on else (b, 1.0 - .10 * (b - 1), 1.0 - .12 * (b - 1)), snout=s_ if on else Z, cones=Z)
        v(f, tk(f, (97, (.05, -.92, .37)), (108, (.05, -.95, .37)), (112, (.08, -1.05, .37)), (119, (.08, -1.05, .37)), (123, (.10, -1.17, .38)), (132, (.10, -1.17, .38)), (137, (.13, -1.34, .40)), (146, (.12, -1.28, .40))), tk(f, (97, (-.04, 0, .34)), (119, (-.03, 0, .34)), (137, (.03, 0, .33)), (146, (.03, 0, .33))), 32, shake=hit(f, 108, .008, 6) + hit(f, 119, .012, 7) + hit(f, 132, .022, 9))
    return st
def d3d():
    bank(); d = duck.Duck(snout=1.3); v = View(28, 5, d.head)
    def st(f):
        pose(d, f, -.10, .10, .098, hd=-56, hp=tk(f, (146, -6), (152, -16), (187, -12)), hy=tk(f, (146, -8), (187, 8)), jaw=tk(f, (146, 6), (151, 34, 'b'), (180, 32), (184, 4, 'in')) + hit(f, 184, 5, 5) + (4 * math.sin(f * 2.1) if 160 < f < 181 else 0), lid=tk(f, (146, .1), (152, -.3), (162, .1), (180, .3)) + blink(f, 156), gp=tk(f, (152, 0), (160, 18), (187, 16)), cr=tk(f, (158, 0), (164, 30)), cones=lambda j: pumpc(f, 161 + 1.6 * j, 181), hr=tk(f, (160, 0), (168, -8), (180, 6)))
        v(f, tk(f, (146, (.62, -1.16, .44)), (160, (.40, -1.02, .30)), (187, (.0, -.80, .27))), tk(f, (146, (.05, -.12, .335)), (187, (.03, -.12, .32))), 30, shake=hit(f, 184, .010, 6))
    def pumpc(f, a, b): return Z if f < a or f > b else (1.15 * ease('b', min(1, (f - a) / 5)) if f < b - 3 else 1.15 * (b - f) / 3 + Z)
    return st
def d3e():
    bank(); d = duck.Duck(snout=1.3); v = View(30, 6, d.head); du = Splash('dd', 34, pbr('dustm', '#e0bd84', rough=1), (.36, -.06, .11), 207, .020, .022, .012, .0026, seed=6)
    def st(f):
        a = tk(f, (187, 0), (194, .28), (199, .12), (207, 1.0, 'in')); b = hit(f, 207, .07, 12, 1.1); lk = f / 1.4
        pose(d, f, -.24, 0, .098 + .055 * a + max(0, b) * .3, hd=-12, p=30 * a + 40 * b, np_=32 * a, hp=tk(f, (187, 4), (194, 10), (199, 2), (207, 14)) - 6 * b, jaw=tk(f, (187, 8), (205, 3), (209, 10), (214, 3)), lid=tk(f, (187, .2), (194, .0), (200, .2), (207, 1.0), (211, .25), (218, .55)), cr=tk(f, (187, 0), (197, 0), (209, 0), (214, 34)), gp=tk(f, (187, 10), (214, 4)), legs=(34 * a * math.sin(lk) if f > 206 else 0, -34 * a * math.sin(lk) if f > 206 else 0), wl=tk(f, (187, 0), (194, 34), (200, 10), (206, 60), (214, 24)) + (12 * math.sin(f * 1.5) if f > 206 else 0), wr=tk(f, (187, 0), (194, 34), (200, 10), (206, 60), (214, 24)) - (12 * math.sin(f * 1.5) if f > 206 else 0), sq=.10 * hit(f, 207, 1, 8))
        du(f); v(f, tk(f, (187, (.12, -1.34, .42)), (223, (.02, -1.52, .36))), tk(f, (187, (.03, 0, .32)), (207, (.0, 0, .26)), (223, (.0, 0, .25))), 31, shake=hit(f, 207, .030, 10))
    return st
# ---------------------------------------------------------------- 4 bones
SN = .85
def d4a():
    river.MOOD['noon']['water'] = ('#2fa7a6', 1.0)      # solid water: the see-through one was grainy with a hard line
    river.make('noon', half=5, plants=1.0); m = drops(); d = duck.Duck(snout=SN); v = View(30, 5, d.head); sp = [Splash('sa', 30, m, (.1, 0, 0), 11, .040, .020, .008, seed=1), Splash('sb', 44, m, (0, 0, 0), 25, .060, .026, .009, seed=2)]; rp = [rip(0, 0, 0, [(.24, .012)], '#ffffff', .8, i) for i in range(3)]
    def st(f):
        q = tk(f, (6, 0), (12, 1, 'in'), (22, .96), (26, 0, 'b')); z = FL + .012 * math.sin(f * .55) + tk(f, (4, 0), (7, .05), (12, .03), (22, .02), (27, .16, 'out'), (31, -.05), (35, .02), (38, 0))
        pose(d, f, 0, 0, z, hd=-48, p=108 * q + tk(f, (2, 0), (6, -16), (9, 0)), r=6 * math.sin(f * .55) * (1 - q), hp=tk(f, (0, 0), (6, 16), (24, 10), (28, -14), (34, 0)), jaw=tk(f, (0, 8), (6, 2), (25, 2), (28, 22), (34, 8)), lid=tk(f, (0, .3), (6, .9), (25, .9), (29, -.3), (34, .55)), walk=f / 1.3 if 9 < f < 25 else None, amp=48, legs=None if 9 < f < 25 else (-30, -30), wl=tk(f, (24, 0), (28, 50), (34, 0)), wr=tk(f, (24, 0), (28, 50), (34, 0)), hr=hit(f, 27, 14, 11))
        for s_ in sp: s_(f)
        for i, o in enumerate(rp): t = ((f + 5 * i) % 15) / 15; o.scale = (.7 + 1.1 * t, .7 + 1.1 * t, 1)
        v(f, tk(f, (0, (.10, -1.02, .20)), (38, (.04, -.92, .15))), tk(f, (0, (.04, 0, .13)), (38, (.05, 0, .15))), 27)
    return st
def d4b():
    deepset(); d = duck.Duck(snout=SN); k = duck.Fish(scale=.92); v = View(27, 6, d.head); bb = bubbles(26, lambda t: (0, 0, .78), 34, 73, .07, 1, .010); rp = rip(0, 0, .985, [(.22, .02), (.34, .02), (.5, .025), (.72, .03), (1.0, .04)], '#e6fff8', .8)
    def st(f):
        pose(d, f, .02, 0, .84 + .014 * math.sin(f * .5), hd=-40, r=5 * math.sin(f * .5), hp=tk(f, (38, 20), (44, 44), (73, 46)), np_=22, hy=tk(f, (38, -40), (56, 0), (73, 44)), jaw=tk(f, (44, 6), (56, 22), (60, 3), (64, 20), (67, 4)), lid=tk(f, (38, .1), (50, -.2), (66, .4)), gp=16, walk=f / 1.7, amp=52)
        fish(k, f, tk(f, (38, 1.75, 'l'), (52, .35), (64, -.05), (73, -1.0)), .42, .24 + .03 * math.sin(f * .2), 180 + tk(f, (44, 0), (54, 14), (64, 10)), sw=1.0, wave=1 if 52 < f < 66 else 0); bb(f)
        v(f, tk(f, (38, (.10, -1.12, .56)), (47, (.08, -1.18, .50)), (60, (.0, -1.42, .30)), (73, (-.04, -1.36, .28))), tk(f, (38, (.05, .1, .78)), (47, (.05, .1, .74)), (60, (0, .1, .57)), (73, (-.02, .1, .56))), 27)
    return st
def xraymat():
    m = bpy.data.materials.new('xray_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, em, tr, mx, ou, mp = [N('ShaderNode' + k) for k in ('LayerWeight', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'MapRange')]
    lw.inputs[0].default_value = .30; em.inputs[0].default_value = lin('#2f9fff'); em.inputs[1].default_value = .9; mp.inputs['To Min'].default_value = .03; mp.inputs['To Max'].default_value = .42; L(lw.outputs['Facing'], mp.inputs[0]); L(mp.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; return m
def d4c():
    river.MOOD['deep'].update(sky=[(-.30, '#02101f'), (-.05, '#04203c'), (.15, '#06345c'), (.45, '#0b5580'), (.9, '#2f9fbf')], expo=.35); deepset(); d = duck.Duck('dk', snout=SN); e = duck.Duck('xr', snout=SN); bm_ = emission('bone_nofog', '#e9fbff', 1.25); duck.skeleton(e, bm_, thick=0, sail=0, tail=0, snout=SN); xm = xraymat(); v = View(30, 7, d.head)
    for o in duck.flesh(e):
        if '_coat' in o.name or o.name.endswith(('_bc', '_nc', '_hc', '_tc', '_cov')) or '_prim' in o.name or '_fan' in o.name or '_curl' in o.name or '_t' in o.name.split('_snout')[0][-3:]: o.hide_render = True; continue
        o.visible_shadow = False
        for i in range(len(o.data.materials)): o.data.materials[i] = xm
    for t in e.thick: EXTRA.append((t, 'value'))
    fl = bpy.data.lights.new('xl', 'POINT'); fo = bpy.data.objects.new('xl', fl); bpy.context.scene.collection.objects.link(fo); fo.location = (.2, -.7, .6); EXTRA.append((fl, 'energy')); fr = tube('fx_scan', [(math.cos(a) * .40, 0, math.sin(a) * .40) for a in [i / 60 * math.tau for i in range(61)]], [.007] * 61, emission('scan_nofog', '#58e6ff', 4), None, 8); fr.location = (.02, -.05, .32)
    def st(f):
        x = 78 <= f < 119; T = max(0.0, pumps(f, 0.0, (88, .30), (96, .62), (106, 1.0))); j = sum(hit(f, a, 1, 8, 1.2) for a in (88, 96, 106)); K = dict(hd=-14, sq=.08 * j + .05 * T * (f > 106), bob=-.02 * T - .02 * j, hp=tk(f, (73, 0), (80, -8), (88, -4), (106, 6), (118, 12)), jaw=tk(f, (73, 6), (86, 3), (90, 18), (95, 4), (98, 18), (104, 4), (108, 26), (116, 5)), lid=tk(f, (73, .2), (78, -.3), (108, -.5), (120, .5)), legs=(6 * j, -6 * j), wl=20 * max(0, j), wr=20 * max(0, j), idle=.6, z=.16 + .02 * math.sin(f * .3) - .05 * T)
        pose(d, f, s=Z if x else 1, **K); pose(e, f, s=1 if x else Z, **K); fl.energy = 14 * max(0, 1 - abs(f - 78) / 2.5) + 14 * max(0, 1 - abs(f - 119) / 2.5)
        for t in e.thick: t.value = T
        fr.scale = (tk(f, (76, 1.6), (80, 1.0, 'b')),) * 3 if x else (Z,) * 3; v(f, tk(f, (73, (.12, -1.55, .33)), (88, (.12, -1.40, .33)), (123, (.12, -1.24, .32))), tk(f, (73, (.08, 0, .30)), (123, (.11, 0, .30))), 30, roll=tk(f, (73, 0), (123, 3)), shake=.010 * abs(j))
    return st
def d4d():
    deepset(); d = duck.Duck(snout=SN); k = duck.Fish(scale=.80); v = View(27, 5, d.head); bb = bubbles(60, lambda t: (.0, .02, zz(t) + .30), 121, 156, .07, 3, .012); b2 = bubbles(1, lambda t: (.17, -.05, -.10), 160, 161, 0, 4, .020); si = Splash('sl', 60, pbr('siltm', '#a9c6b4', rough=1, alpha=.45), (0, 0, -.42), 150, .020, .030, .020, .0010, -.46, seed=5, life=40); rp = rip(0, 0, -.425, [(.26, .05)], '#d9f2e2', .6)
    def zz(f): return tk(f, (123, 1.25, 'l'), (150, -.43, 'in')) if f < 150 else -.43 + max(0, hit(f, 150, .05, 10, .9))
    def st(f):
        pose(d, f, 0, 0, zz(f), hd=tk(f, (123, -90), (150, -66)), r=tk(f, (123, 0), (132, 7), (142, -7), (150, 0)), sq=tk(f, (149, 0), (151, .22), (156, -.05), (160, 0)), hp=8 + hit(f, 150, 14, 12), hy=tk(f, (156, 0), (162, 0), (166, -10)), jaw=2, lid=tk(f, (123, .5), (149, .5), (151, .95), (156, .52)) + blink(f, 163), legs=(0, 0), wl=tk(f, (123, 16), (149, 20), (153, 0)), wr=tk(f, (123, 16), (149, 20), (153, 0)), idle=.25)
        fish(k, f, tk(f, (123, .75), (171, .34)), 1.0, .42, 202, p=tk(f, (123, -24), (140, 0), (152, 12)), sw=.6); bb(f); b2(f); si(f); t = (f - 150) / 16; rp.scale = (.8 + 1.8 * t, .8 + 1.8 * t, 1) if 0 < t < 1 else (Z,) * 3; c = tk(f, (123, .95, 'l'), (150, -.14, 'in'))
        v(f, tk(f, (123, (.06, -1.62, .98)), (138, (.08, -1.62, .55), 'l'), (150, (.10, -1.50, -.12)), (171, (.06, -1.16, -.13))), tk(f, (123, (0, .1, .95)), (138, (0, .1, .55), 'l'), (150, (.02, .15, .05)), (171, (.02, .12, .0))), 27, shake=hit(f, 150, .05, 12))
    return st
# ---------------------------------------------------------------- 5 tail
def d5a():
    deepset(); d = duck.Duck(snout=SN); v = View(28, 6, d.head); W1, W2 = C3('#6a4a34'), C3('#3d2a20'); lg = limb('log', [(.52, -.9, -.30), (.50, 0, -.28), (.54, 1.2, -.26)], [.17, .16, .15], vmat('logm', rough=.9, spec=.1, fine=.8, fscale=30), None, seg=36, n_per=14); look2.paint(lg, lambda p: mix(W1, W2, .5 + .5 * math.sin(p.z * 60 + p.y * 3))); lg['mv'] = 1; bb = bubbles(8, lambda t: (.30, -.02, -.05), 18, 24, .02, 2, .012); st_ = [sphere(f'fx_star{i}', (0, 0, 0), (1, 1, 1), emission('star_nofog', '#ffe25a', 3), None, 8) for i in range(5)]
    def st(f):
        x = tk(f, (0, -.62, 'l'), (18, -.10, 'l'), (24, -.20, 'out')); w = f < 18
        pose(d, f, x, 0, -.43, hd=-6, walk=f / 5 if w else None, amp=24, p=hit(f, 18, -14, 12, .8), sq=tk(f, (17, 0), (19, .10), (24, 0)), np_=tk(f, (0, 0), (17, 4), (19, -18, 'out'), (27, 0)), hp=tk(f, (0, 4), (17, 6), (19, -16), (27, 4)), jaw=tk(f, (17, 2), (19, 16), (25, 3)), lid=tk(f, (0, .5), (17, .5), (18.5, 1), (22, .5), (28, .62)), cr=tk(f, (18, 0), (20, 20), (28, 6)), legs=None if w else (0, 0), gy=tk(f, (25, 0), (29, -30)))
        lg.rotation_euler = (0, 0, R(hit(f, 18, 1.5, 10))); bb(f)
        for i, o in enumerate(st_): a = f * .35 + i * 1.257; o.location = (x + .15 + .085 * math.cos(a), .085 * math.sin(a), .015 + .01 * math.sin(a * 2)); o.scale = (.010,) * 3 if f > 19 else (1e-5,) * 3
        v(f, tk(f, (0, (-.10, -1.80, -.08)), (18, (.14, -1.60, -.12)), (32, (.05, -1.40, -.12))), tk(f, (0, (-.12, 0, -.10)), (18, (.14, 0, -.12)), (32, (.07, 0, -.10))), 29, shake=hit(f, 18, .025, 8))
    return st
def d5b():
    deepset(); d = duck.Duck(snout=SN, tail=1.05, both=True); v = View(27, 6, None); bb = bubbles(34, lambda t: (.32, -.10, -.22), 41, 70, .10, 2, .012); d.hd['bill'].scale = (Z,) * 3
    def st(f):
        T = pumps(f, Z, (42, .40), (56, .74), (64, 1.05)); j = sum(hit(f, a, 1, 9, 1.1) for a in (42, 56, 64)); d.fan.scale = (max(Z, 1 - T * 2.2),) * 3; sw = tk(f, (66, 0), (70, 1)) * 34 * math.sin((f - 66) * .8)
        pose(d, f, -.10, 0, -.43, hd=204, p=-7 * j, r=3 * j, sq=.07 * j, bob=.012 * abs(j), ny=tk(f, (32, 0), (40, 52)), hy=tk(f, (32, 0), (40, 62)), hp=tk(f, (40, 0), (44, -10), (54, 8), (58, -12), (66, 0)), jaw=tk(f, (32, 3), (43, 18), (53, 4), (57, 20), (62, 8), (66, 26)), lid=tk(f, (32, .5), (40, .3), (43, -.4), (54, .1), (57, -.5), (76, -.2)), bill=Z, snout=1, cones=Z, tail=T, wag=(14 * j + sw, -6 * j), wl=14 * max(0, j), wr=14 * max(0, j)); bb(f)
        v(f, tk(f, (32, (.20, -1.10, -.10)), (42, (.24, -1.22, -.10)), (56, (.26, -1.40, -.08)), (76, (.14, -1.62, -.04))), tk(f, (32, (-.02, 0, -.18)), (56, (.10, 0, -.18)), (76, (.12, 0, -.17))), 28, shake=.012 * abs(j))
    return st
def sunset(**k):
    river.make('sunset', half=5.0, plants=.9, **k); sphere('sundisk', (6.6, 60, 9.0), (4.6,) * 3, emission('sundisk_nofog', '#ffc070', 4), None, 40); fill(-20, 22, 1.3, '#ffe0cc'); g = random.Random(6); V_, F_, C_ = [], [], []
    for _ in range(260): y = 1.8 + 26 * g.random() ** 1.6; x = .11 * y + g.gauss(0, .035 * y + .05); w = g.uniform(.02, .10) * (1 + .10 * y); h = .0035 * (1 + y); i = len(V_); V_ += [(x - w, y, .006), (x, y - h, .006), (x + w, y, .006), (x, y + h, .006)]; F_.append((i, i + 1, i + 2, i + 3)); C_ += [(.8,) * 3] * 4
    river.noshadow(raw('gl_glint', V_, F_, C_, river.glow('glint', '#ffd9a0', 2.2), None))
def boat(sail=0.0, **k):
    d = duck.Duck(snout=SN, tail=1.0, sail=sail); h = duck.captain(d.head); return d, h
def d5c():
    sunset(); m = pbr('dropm', '#ffd9c8', rough=.05, spec=.9); d, h = boat(); v = View(29, 5, d.head); wk = [rip(0, 0, 0, [(.16, .016)], '#ffe6d6', .8, i) for i in range(9)]; rr = random.Random(4); sy = [(sphere(f'fx_sy{i}', (0, 0, 0), (1, 1, 1), m, None, 10), rr.uniform(0, 8), rr.uniform(-1, 1), rr.uniform(.6, 1.3)) for i in range(40)]
    P = lambda f: tk(f, (74, (-1.75, 1.5), 'l'), (88, (-.05, .02), 'out'), (98, (.10, -.10)))
    def st(f):
        x, y = P(f); hd = tk(f, (76, -40), (88, -26), (98, -20)); sp = tk(f, (76, 1), (88, .25), (98, .1)); pose(d, f, x, y, FL + .02 * sp + .008 * math.sin(f * 1.1), hd=hd, p=-13 * sp, r=tk(f, (76, 8), (86, -8), (94, 0)), np_=8, hp=tk(f, (76, 10), (85, 4), (87, 12), (92, -4)), jaw=tk(f, (76, 14), (90, 8)), lid=tk(f, (76, .1), (88, .1), (92, .45)), wag=(34 * math.sin(f * 1.25) * (.4 + .6 * sp), -8), hr=tk(f, (88, 0), (95, -8)))
        h.location = (-.012, 0, .044 + tk(f, (76, .9), (85, 0, 'in')) + max(0, hit(f, 85, .02, 8, .9))); h.rotation_euler = (0, R(-8), R(tk(f, (76, 420), (85, 0, 'l'))))
        for i, o in enumerate(wk): t = f - 3 * i; px, py = P(t); o.location = (px - .10, py + .06, .004); o.scale = (.7 + .30 * i, .7 + .30 * i, 1)
        for o, a, b, c in sy: k = (f + a) % 8; px, py = P(f - k); o.location = (px - .28 + .02 * b, py + .12 + b * .012 * k, .02 + (.034 * k - .0046 * k * k) * c * (.3 + sp)); o.scale = (.009 * c,) * 3 if sp > .12 else (1e-5,) * 3
        v(f, tk(f, (76, (.35, -1.75, .42)), (98, (.20, -1.18, .27))), tk(f, (76, (-.45, .4, .22)), (88, (.06, .05, .20)), (98, (.17, 0, .20))), 29, shake=hit(f, 85, .012, 6))
    return st
# ---------------------------------------------------------------- 6 sail
def d6a():
    sunset(); d, h = boat(); v = View(31, 4, d.head); rp = [rip(0, 0, 0, [(.24, .010)], '#ffd9c0', .7, i) for i in range(3)]
    def st(f):
        pose(d, f, 0, 0, FL + .008 * math.sin(f * .4), hd=-30, r=3 * math.sin(f * .4), ny=tk(f, (4, 0), (12, 62), (24, 62), (29, 10)), hy=tk(f, (4, -4), (12, 66), (24, 66), (29, 0)), hp=tk(f, (0, 0), (12, 8), (18, -4), (30, -10)), jaw=tk(f, (0, 6), (18, 6), (21, 18), (26, 5)), lid=tk(f, (0, .4), (14, .5), (20, .1), (31, .2)), hr=tk(f, (12, 0), (18, 14), (26, 0)), wag=(8 * math.sin(f * .3), -8))
        for i, o in enumerate(rp): t = ((f + 6 * i) % 18) / 18; o.scale = (.8 + 1.2 * t,) * 2 + (1,)
        v(f, tk(f, (0, (.24, -1.22, .28)), (31, (-.10, -1.05, .30))), tk(f, (0, (.05, 0, .20)), (31, (-.03, 0, .19))), 31)
    return st
def d6b():
    sunset(); d, h = boat(1.7); v = View(29, 5, None); m = pbr('dropm', '#ffd9c8', rough=.05, spec=.9); sp = [Splash(f's{a}', 22, m, (0, 0, 0), a, .040, .024, .007, seed=a) for a in (40, 56, 66)]; rp = [rip(0, 0, 0, [(.24, .010)], '#ffd9c0', .8, i) for i in range(3)]
    def st(f):
        S = pumps(f, Z, (40, .34), (56, .68), (66, 1.0)); j = sum(hit(f, a, 1, 10, 1.0) for a in (40, 56, 66)); pose(d, f, 0, 0, FL - .030 * j, hd=tk(f, (31, -34), (85, -14)), sq=.10 * j, p=-4 * j, r=5 * j, ny=tk(f, (31, 0), (37, 40), (70, 30), (78, 0)), hy=tk(f, (31, 0), (37, 52), (70, 48), (78, -14)), hp=tk(f, (31, 0), (38, 4), (42, -20), (54, -8), (58, -28), (66, -34), (78, -6)), jaw=tk(f, (31, 4), (41, 20), (52, 6), (57, 24), (64, 10), (68, 34), (78, 10)), lid=tk(f, (31, .3), (41, -.3), (54, .1), (58, -.5), (72, -.4), (80, .42)), sail=S, wag=(10 * j, -10), wl=20 * max(0, j), wr=20 * max(0, j))
        for q in sp: q(f)
        for i, o in enumerate(rp): t = ((f + 6 * i) % 18) / 18; o.scale = (.8 + 1.3 * t,) * 2 + (1,)
        v(f, tk(f, (31, (-.42, -1.08, .20)), (40, (-.40, -1.10, .16)), (66, (.05, -1.42, .14)), (85, (.34, -1.60, .20))), tk(f, (31, (-.05, 0, .18)), (66, (.0, 0, .30)), (85, (.05, 0, .27))), 29, shake=.012 * abs(j))
    return st
def d6c():
    sunset(bar=.06); d, h = boat(1.7); F1, F2 = duck.Frog('fa', scale=.95), duck.Frog('fb', col='#c9a23a', scale=1.05); v = View(29, 5, d.head); fl = bpy.data.lights.new('fl', 'POINT'); fo = bpy.data.objects.new('fl', fl); bpy.context.scene.collection.objects.link(fo); fo.location = (.4, -1.2, .7); fl.shadow_soft_size = .02; EXTRA.append((fl, 'energy'))
    def st(f):
        y = tk(f, (85, 1.25, 'l'), (113, .10, 'l'), (117, .0)); w = f < 115; q = tk(f, (113, 0), (118, 1)); pose(d, f, .06 * math.sin(f * .2) * (1 - q), y, .058, hd=tk(f, (85, -90), (113, -90), (120, -34, 'b')), walk=(f - 85) / 5.2 if w else None, amp=30, legs=None if w else (0, 0), r=(9 * math.sin((f - 85) / 5.2 * math.pi) if w else tk(f, (115, 0), (120, -5))), hp=tk(f, (85, -10), (112, -8), (120, -16), (126, -6)), hy=tk(f, (85, 0), (94, 22), (104, -22), (112, 0), (120, -34), (145, -30)), hr=tk(f, (118, 0), (124, 12)), ny=tk(f, (113, 0), (120, -14)), jaw=tk(f, (85, 5), (118, 4), (126, 12)), lid=(tk(f, (85, .55), (127, .5), (130, 1), (136, 1), (139, .5)), tk(f, (85, .55), (127, .45), (130, .30), (139, .5))), wag=(16 * math.sin(f * .3), -10), sail=1 + .06 * hit(f, 119, 1, 12), wl=tk(f, (115, 4), (121, 30)), wr=tk(f, (115, 4), (121, 6)), s=1.0)
        for F_, x, t, s_ in ((F1, -.44, 131, -1), (F2, .47, 135, 1)):
            a = tk(f, (t, 0), (t + 7, 1, 'in')); F_.root.location = (x, .34, .06 + .012 * abs(math.sin(f * .4 + x)) * (1 - a)); F_.root.rotation_euler = (R(0), R(-86 * a), R(-90 - 28 * s_ + tk(f, (85, 0), (113, 0)) + (180 if f < 0 else 0))); F_.mouth.scale = (tk(f, (112, Z), (120, 1)),) * 3
            for r_, k in zip(F_.arms, (1, -1)): r_.rotation_euler = (0, R(tk(f, (112, 0), (120, -70)) + 30 * a), 0)
        fl.energy = sum(26 * max(0, 1 - abs(f - a - .5) / 1.6) for a in (122, 127, 133)); v(f, tk(f, (85, (.0, -.10, .17), 'l'), (113, (.03, -1.12, .20), 'l'), (145, (.14, -1.06, .27))), tk(f, (85, (0, 1.2, .30), 'l'), (113, (0, .1, .25), 'l'), (145, (.0, .05, .27))), 29)          # walks at us, camera backs away
    return st
# ---------------------------------------------------------------- 7 quack
def storm(ws=1.0, rain=420, y0=-1.0, **k):
    river.make('storm', half=6.0, plants=1.0, ws=ws, **k); rb = random.Random(3); V_, F_, C_ = [], [], []
    for _ in range(rain): x, y, z, l = rb.uniform(-2.4, 2.4), rb.uniform(y0, 5), rb.uniform(0, 8), rb.uniform(.10, .24); i = len(V_); V_ += [(x, y, z), (x + .003, y, z), (x + .003 + l * .16, y, z + l), (x + l * .16, y, z + l)]; F_.append((i, i + 1, i + 2, i + 3)); C_ += [(.34,) * 3] * 4
    ra = river.noshadow(raw('fx_rain', V_, F_, C_, river.glow('rain', '#cfe6ff', 1.0), None)); bo = empty('boltroot', (0, 0, 0)); p = Vector((-7.5, 40, 27)); pts = [p]
    for i in range(16): pts.append(pts[-1] + Vector((rb.uniform(-1.6, 1.7), 0, -1.65)))
    tube('bolt', [tuple(q) for q in pts], [.16 * (1 - i / 22) for i in range(17)], emission('bolt_nofog', '#dcecff', 22), bo, 8); tube('bolt2', [tuple(q) for q in [pts[6]] + [pts[6] + Vector((1.2 * k + rb.uniform(-.5, .5), 0, -1.4 * k)) for k in range(1, 7)]], [.08 * (1 - i / 8) for i in range(7)], emission('bolt_nofog', '#dcecff', 22), bo, 8)
    S_ = bpy.data.objects['keysun'].data; e0 = S_.energy; EXTRA.append((S_, 'energy'))
    def go(f, *at):
        ra.location.z = -((f * .27) % 3.6); ra.location.x = -((f * .27) % 3.6) * .16; b = max([0.0] + [(1.0 if a <= f < a + 2 else .15 if a + 2 <= f < a + 3 else .8 if a + 3 <= f < a + 5 else max(0, .5 - (f - a - 5) / 10)) for a in at if f >= a]); bo.scale = (1, 1, 1) if b > .45 else (1e-4,) * 3; S_.energy = e0 * (1 + 2.3 * b)
    return go
def d7a():
    w = storm(y0=-.2); d = duck.Duck(snout=SN, tail=1, sail=1.6); c = duck.Croc(scale=1.75, teeth=1.5, wide=1.4); v = View(24, 6, d.head); sp = Splash('sa', 60, drops(), (0, .7, 0), 5, .09, .07, .015, seed=1); rp = [rip(0, .5, 0, [(.9, .03)], '#d6ecff', .6, i) for i in range(3)]
    def st(f):
        w(f, 26); cz = tk(f, (0, -1.15), (24, .16, 'out')); croc(c, f, 0, 1.95, cz, -90, tk(f, (0, 16), (26, 33), (47, 35)), 4); pose(d, f, 0, -.14, FL + .010 * math.sin(f * .4), hd=tk(f, (0, -70), (32, -70), (44, -20)), r=3 * math.sin(f * .4), hp=tk(f, (0, -6), (26, 0), (32, 4)), hy=tk(f, (0, 10), (10, -14), (24, 0), (33, 0), (42, 60)), ny=tk(f, (34, 0), (43, 50)), jaw=tk(f, (0, 12), (20, 10), (27, 3), (44, 12)), lid=tk(f, (0, .45), (24, .4), (28, -.4), (47, -.5)) + blink(f, 12) * (f < 20), gy=tk(f, (26, 0), (31, 24)), ew=tk(f, (26, 1), (30, 1.1)), wag=(8 * math.sin(f * .3), -8)); sp(f)
        for i, o in enumerate(rp): t = ((f + 7 * i) % 21) / 21; o.scale = (.6 + 1.2 * t,) * 2 + (1,)
        v(f, tk(f, (0, (.10, -1.32, .30)), (24, (.08, -1.62, .46)), (47, (.02, -1.38, .46))), tk(f, (0, (0, 0, .24)), (24, (0, .5, .56)), (47, (0, .5, .56))), 24, shake=hit(f, 26, .02, 10))
    return st
def d7b():
    w = storm(y0=0); d = duck.Duck(snout=SN, tail=1, sail=1.6); c = duck.Croc(scale=1.0, teeth=1.3, wide=1.1); v = View(27, 9, None); m = drops(); sp = [Splash(f's{a}', 40, m, (0, .9, 0), a, .06 * k, .05 * k, .011 * k, seed=a) for a, k in ((54, 1), (73, 1.5), (92, 2.1))]; rp = [rip(0, .9, 0, [(.30, .02)], '#d6ecff', .7, i) for i in range(3)]
    def st(f):
        w(f, 54, 73, 92); S = pumps(f, 1.0, (54, 1.75), (73, 2.7), (92, 3.9)); j = sum(hit(f, a, 1, 11, .9) for a in (54, 73, 92)); a = tk(f, (54, 0), (95, 1)); pose(d, f, -.10 - .10 * a, .9 + .5 * a, (FL + .012 * math.sin(f * .3) - .01 * j) * S * .8, s=S, hd=tk(f, (47, -14), (108, -34)), sq=.09 * j, p=-5 * j, hp=tk(f, (47, 6), (54, 16), (58, -14), (72, 4), (77, -16), (91, 2), (97, -10)), hy=tk(f, (47, 0), (60, -10), (108, 2)), jaw=tk(f, (47, 8), (53, 3), (57, 22), (71, 4), (76, 24), (90, 4), (96, 14), (104, 5)), lid=tk(f, (47, -.4), (53, .8), (57, -.2), (71, .7), (75, .1), (90, .8), (96, .42)), gy=tk(f, (47, 0), (96, -6)), gp=tk(f, (54, 0), (96, 14)), wag=(14 * j + 5 * math.sin(f * .2), -8), wl=36 * max(0, j), wr=36 * max(0, j))
        croc(c, f, tk(f, (47, 1.42), (75, 1.42), (108, 1.62)), tk(f, (47, .35), (108, .0)), .10, tk(f, (47, 166), (108, 158)), tk(f, (47, 30), (56, 24), (73, 14), (80, 10), (92, 3)), 2, scared=tk(f, (56, 0), (76, .5), (96, 1)), roll=0)
        for q in sp: q(f)
        for i, o in enumerate(rp): t = ((f + 6 * i) % 18) / 18; o.location = (-.10 - .10 * a, .9 + .5 * a, .004); o.scale = (S * (.75 + .8 * t),) * 2 + (1,)
        v(f, tk(f, (47, (.20, -1.35, .40)), (54, (.20, -1.42, .40)), (60, (.20, -1.50, .40)), (73, (.18, -1.52, .40)), (81, (.16, -1.78, .38)), (91, (.14, -1.74, .34)), (100, (.10, -2.02, .24)), (108, (.06, -1.90, .22))), tk(f, (47, (.25, .6, .26)), (60, (.16, .6, .36)), (81, (.10, .6, .58)), (98, (.10, .6, .98)), (108, (.12, .6, 1.04))), 27, shake=.03 * abs(j))
    return st
def giant(ring=False):
    g = duck.Spino(scale=1.18)
    if ring: duck.ring('mv_ring', g.head, (.19, 0, -.012), .034, .0135, (0, 90, 0))
    return g
def d7c():
    w = storm(.42, y0=-1.6); g = giant(); c = duck.Croc(scale=.5, teeth=1.2); v = View(25, 9, None); m = drops(); sp = [Splash('sa', 70, m, (-.2, 1.1, 0), 113, .10, .06, .016, seed=1), Splash('sb', 30, m, (-.2, 1.1, 0), 137, .05, .05, .012, seed=2)]; rp = [rip(-.25, 1.1, 0, [(.42, .03)], '#d6ecff', .7, i) for i in range(3)]; rc = rip(.25, -1.1, 0, [(.40, .015), (.54, .012)], '#d6ecff', .5, 7)
    def st(f):
        w(f, 113, 139); S = pumps(f, 1.0, (113, 1.26), (139, 1.34)); j = hit(f, 113, 1, 14, .8) + .5 * hit(f, 139, 1, 12, .8); pose(g, f, -.25, 1.15, -.36, s=S, hd=tk(f, (108, -30), (166, -54)), sq=.07 * j, p=-6 * max(0, j), np_=tk(f, (108, 14), (116, -10), (166, -4)), hp=tk(f, (108, 14), (116, -16), (130, 4), (139, -8), (166, 6)), hy=tk(f, (108, 0), (150, -10)), jaw=tk(f, (108, 4), (115, 16), (124, 4), (139, 10), (150, 4)), lid=tk(f, (108, .9), (115, -.2), (126, .45), (166, .42)), gp=tk(f, (120, 0), (130, 14)), wag=(18 * math.sin(f * .13), -10), wl=20 * max(0, j), wr=20 * max(0, j), legs=(0, 0)); croc(c, f, .34 + .006 * math.sin(f * 1.9), -.70, .035, -128, 5 + 1.5 * math.sin(f * 2.2), 2, scared=1, gy=tk(f, (120, 0), (132, 24), (160, 10)))
        for q in sp: q(f)
        for i, o in enumerate(rp): t = ((f + 7 * i) % 21) / 21; o.scale = (.8 + 1.6 * t,) * 2 + (1,)
        v(f, tk(f, (108, (-.12, -2.02, 0.120)), (116, (-.10, -1.98, 0.110)), (137, (.16, -1.86, 0.170)), (144, (.30, -2.20, 0.200)), (166, (.70, -1.92, 0.280))), tk(f, (108, (.10, .9, 0.560)), (116, (.14, .9, 0.740)), (166, (.0, .8, 0.740))), 25, shake=.045 * abs(j))
    return st
def d7d():
    w = storm(.42, rain=520, y0=-1.6); g = giant(); c = duck.Croc(scale=.5, teeth=1.2); v = View(27, 7, g.head); rr = random.Random(9); lf = [(raw(f'fx_lf{i}', [(-.03, 0, 0), (0, .012, .008), (.035, 0, 0), (0, -.012, .008)], [(0, 1, 2, 3)], [C3('#6f9a4a') * rr.uniform(.6, 1.2)] * 4, vmat('leafv', rough=.55), None), rr.uniform(-.8, .8), rr.uniform(.2, 1.9), rr.uniform(0, 14), rr.uniform(.09, .16)) for i in range(26)]
    def st(f):
        w(f, 204); o_ = tk(f, (178, 0), (196, .62), (201, .55), (205, 1, 'b')); sh = tk(f, (203, 0), (206, 1), (228, .8)); pose(g, f, -.25, 1.15, -.36, s=1.26, hd=-54, np_=tk(f, (166, 0), (186, -16), (200, -22), (205, 12, 'b')), hp=tk(f, (166, 4), (186, -12), (200, -18), (205, -6)), hy=-6 + 1.5 * sh * math.sin(f * 2.1), jaw=5 + 40 * o_, lid=tk(f, (166, .4), (186, .7), (202, .85), (206, .55)), sq=tk(f, (166, 0), (200, -.10), (205, .05)), wl=tk(f, (180, 0), (202, 40)), wr=tk(f, (180, 0), (202, 40)), wag=(8 * math.sin(f * .2), -14), legs=(0, 0)); croc(c, f, .36 + .008 * math.sin(f * 2.3), -.55, .05, -140, 4 + 2 * math.sin(f * 2.6), 2, scared=1.15, gy=24)
        for o, x, z, t0, sp_ in lf: k = (f - 200 - t0 * .6); o.location = (-.6 + sp_ * k, -.2 + x, z + .05 * math.sin(k * .7)) if k > 0 else (0, 0, -9); o.rotation_euler = (k * .5, k * .7, k * .3)
        v(f, tk(f, (166, (.95, -1.75, 0.380)), (200, (.80, -1.30, 0.490)), (205, (.92, -1.62, 0.430)), (228, (.86, -1.50, 0.450))), tk(f, (166, (.22, .7, 0.750)), (200, (.30, .55, 0.930)), (205, (.34, .5, 0.810)), (228, (.34, .5, 0.810))), 25, roll=tk(f, (166, 0), (200, 4), (205, -3)), shake=.012 * sh)
    return st
def d7e():
    w = storm(.42, y0=-1.0); g = giant(); v = View(34, 7, g.head)
    def st(f):
        w(f); q = tk(f, (226, 1), (228, 0), (230, .55), (234, 0)); pose(g, f, -.25, 1.15, -.36, s=1.26, hd=-76, np_=tk(f, (227, 2), (230, 8), (236, 4)), hp=tk(f, (227, 10), (230, 2), (236, 10)), hy=-8, jaw=3 + 26 * q, lid=tk(f, (228, .3), (230, .05), (238, .35)) + blink(f, 242), gy=tk(f, (236, 0), (239, 26), (246, 26), (249, -20)), cr=0, idle=.4, legs=(0, 0)); v(f, tk(f, (228, (.42, -1.55, .66)), (251, (.36, -1.32, .68))), tk(f, (228, (-.04, .4, .84)), (251, (-.08, .4, .86))), 30, hand=.5)
    return st
def d7f():
    w = storm(.42, y0=-1.6); g = giant(); c = duck.Croc(scale=.5, teeth=1.2); v = View(25, 9, None); rc = [rip(0, 0, 0, [(.36, .015)], '#d6ecff', .6, i) for i in range(3)]
    def st(f):
        w(f); u = tk(f, (253, 0), (281, 1.7, 'in')) + tk(f, (251, 0), (281, .95, 'l')); x, y = .12 + u * .78, -1.15 + u * .62; croc(c, f, x, y, .035, -142, 4, 2, scared=tk(f, (251, .9), (256, .15), (281, .1)), gy=tk(f, (251, 0), (256, -10)))
        pose(g, f, -.25, 1.15, -.36, s=1.26, hd=-54, hp=tk(f, (251, 10), (262, 16)), np_=tk(f, (251, 0), (262, 16)), hy=tk(f, (251, -14), (260, -10), (281, 22)), hr=tk(f, (260, 0), (267, 16)), jaw=4, lid=tk(f, (251, .2), (264, .1)) + blink(f, 270), gy=tk(f, (251, -10), (281, 20)), wag=(8 * math.sin(f * .16), -10), legs=(0, 0))
        for i, o in enumerate(rc): t = ((f + 6 * i) % 18) / 18; o.location = (x - .1, y - .1, .004); o.scale = (.8 + 1.1 * t,) * 2 + (1,)
        v(f, tk(f, (251, (.16, -3.0, 0.330)), (281, (.34, -2.05, 0.400), 'l')), tk(f, (251, (-.02, .8, 0.670)), (281, (.10, .8, 0.700), 'l')), 25)      # steady push in: no sleepy pause
    return st
# ---------------------------------------------------------------- 8 scientists argue
def even(**k): river.make('evening', half=6.0, plants=1.0, ws=.42, **k)
def d8a():
    even(); g = giant(True); v = View(27, 7, g.head); rp = [rip(-.25, 1.1, 0, [(.42, .03)], '#ffe6dc', .6, i) for i in range(3)]
    def st(f):
        pose(g, f, -.25, 1.15, -.36, s=1.2, hd=tk(f, (0, -58), (45, -50)), np_=tk(f, (0, 0), (20, 14), (45, 12)), hp=tk(f, (0, 0), (14, 12), (32, 16), (45, 10)), hy=tk(f, (0, 0), (24, -14)), hr=tk(f, (18, 0), (28, 14), (40, -8)), jaw=tk(f, (0, 3), (32, 3)), lid=tk(f, (0, .3), (16, .1), (45, .15)) + blink(f, 30), cr=tk(f, (4, 0), (12, 34), (36, 34), (42, 4)), wag=(16 * math.sin(f * .14), -10), wl=tk(f, (18, 0), (28, 24)), wr=tk(f, (18, 0), (28, 24)), legs=(0, 0))
        for i, o in enumerate(rp): t = ((f + 7 * i) % 21) / 21; o.scale = (.8 + 1.5 * t,) * 2 + (1,)
        v(f, tk(f, (0, (.33, -2.05, 0.380)), (45, (.52, -1.25, 0.580))), tk(f, (0, (-.02, .8, 0.630)), (45, (.12, .7, 0.750))), 27)
    return st
def d8b():
    even(bar=.05); g = giant(); A, B = duck.Frog('fa', scale=1.25), duck.Frog('fb', col='#c9a23a', scale=1.25); v = View(29, 5, A.head); rr = random.Random(2); P = [(duck.paper(f'mv_p{i}', ('YES', 'NO')[i % 2], ('#1f8a3a', '#d1281f')[i % 2]), i, rr.uniform(-.05, .05), rr.uniform(.8, 1.2)) for i in range(10)]
    def st(f):
        pose(g, f, -.10, 2.0, -.10, s=1.25, hd=-74, np_=34, hp=26, hy=-10 + 26 * math.sin(f * .42), jaw=4, lid=.35, wag=(8, -8), legs=(0, 0))
        for F_, x, sg, ph in ((A, -.27, 1, 0), (B, .27, -1, 1.6)):
            h = abs(math.sin(f * .55 + ph)); F_.root.location = (x + .025 * math.sin(f * .55 + ph), .0, .055 + .035 * h); F_.root.rotation_euler = (0, R(6 * math.sin(f * .55 + ph)), R((0 if sg > 0 else 180) - 34 * sg)); F_.head.rotation_euler = (R(8 * math.sin(f * .9 + ph)), R(-8 * h), 0); F_.mouth.scale = (1, 1, .4 + 1.0 * abs(math.sin(f * 1.1 + ph)))
            for r_, k in zip(F_.arms, (0, math.pi)): r_.rotation_euler = (0, R(-40 - 62 * abs(math.sin(f * .55 + k / 2 + ph))), 0)
        for o, i, dy, q in P:
            t0 = 44 + 3.9 * i; t = (f - t0) / 11; sg = 1 if i % 2 == 0 else -1
            if t < 0: o.location = (0, 0, -9); continue
            u = min(1, t); x = sg * (-.20 + .40 * u); z = .34 + .55 * u * (1 - u) * q
            if t > 1: k = f - t0 - 11; x = sg * (.20 - .012 * k); z = max(.075 + .004 * i, .34 - .0045 * k * k)
            o.location = (x, -.06 + dy, z); o.rotation_euler = (R(tk(z, (.08, 78), (.2, 0), (.3, 0))), R(sg * (30 * math.sin(f * .7 + i))), R(18 * math.sin(f * .35 + i * 2)))
        v(f, tk(f, (45, (.10, -1.42, .32)), (86, (-.10, -1.18, .33))), tk(f, (45, (0, 0, .28)), (86, (0, 0, .28))), 28, shake=.004)
    return st
def d8c():
    even(); g = giant(); EYE[:] = [g.hd['gaze'][1], -1]; v = View(28, 5, g.hd['eyes'][1])
    def st(f):
        pose(g, f, -.25, 1.15, -.36, s=1.2, hd=-60, np_=tk(f, (86, 20), (94, 2)), hp=tk(f, (86, 26), (94, 6), (126, 8)), hy=tk(f, (86, -8), (94, 44, 'b'), (126, 46)), hr=tk(f, (98, 0), (108, -7)), jaw=2, lid=tk(f, (86, .3), (94, .1), (103, .12), (110, .56), (116, .60), (119, -.45, 'b'), (126, -.45)) + blink(f, 97), gy=tk(f, (86, 0), (94, -6)), gp=0, idle=.2, legs=(0, 0)); bpy.context.view_layer.update(); e = g.hd['eyes'][1].matrix_world.translation
        u = tk(f, (94, 0), (124, 1)); v(f, V2((.42, -1.85, .75), tuple(e + Vector((.06, -.62, .02))), u), V2((.05, .6, .80), tuple(e + Vector((.035, 0, -.006))), u), tk(f, (94, 28), (124, 36)), hand=.6)
    return st
# ---------------------------------------------------------------- 9 Sahara
def d9a():
    river.make('morning', half=6.0, plants=1.0, ws=.42); g = giant(); EYE[:] = [g.hd['gaze'][1], -1]; v = View(25, 9, None); rp = [rip(-.25, 1.1, 0, [(.42, .03)], '#fff0d8', .6, i) for i in range(3)]; k = duck.Fish(scale=.45); sp = Splash('sa', 30, drops(), (1.0, 2.2, 0), 14, .07, .03, .012, seed=1)
    def st(f):
        pose(g, f, tk(f, (0, -.55), (45, -.25)), 1.15, -.36, s=1.2, hd=tk(f, (0, -40), (45, -36)), walk=f / 9, amp=16, np_=-4, hp=tk(f, (0, -10), (20, -14), (45, -4)), hy=tk(f, (0, 26), (22, -16), (45, 6)), jaw=tk(f, (0, 6), (12, 14), (45, 10)), lid=tk(f, (0, -.45), (10, -.3), (16, .5), (45, .55)), wag=(20 * math.sin(f * .16), -10), wl=tk(f, (4, 0), (14, 40), (40, 30)), wr=tk(f, (4, 0), (14, 40), (40, 30))); u = (f - 10) / 22; fish(k, f, 1.4 - 1.1 * u, 2.2, -.3 + 3.0 * u * (1 - u) if 0 < u < 1 else -2, 180, p=-45 + 90 * u); sp(f)
        for i, o in enumerate(rp): t = ((f + 7 * i) % 21) / 21; o.location.x = g.root.location.x; o.scale = (.8 + 1.5 * t,) * 2 + (1,)
        v(f, tk(f, (0, (.55, -1.55, 0.200)), (12, (.48, -1.85, .24)), (45, (.10, -3.55, 1.55), 'l')), tk(f, (0, (-.15, .9, 0.570)), (12, (-.12, .9, .60)), (45, (.0, 1.3, 0.420), 'l')), tk(f, (0, 36), (13, 25)))
    return st
def d9b():
    H = river.make('morning', half=6.0, plants=1.0, ws=.42, bank_h=.3); g = giant(); v = View(26, 9, None); wa = bpy.data.objects['water']; wa['mv'] = 1; S_ = bpy.data.objects['keysun']; F_ = bpy.data.objects['fillsun'].data; EXTRA.extend([(S_.data, 'energy'), (F_, 'energy')]); az = S_.rotation_euler[2]; tr = [o for o in bpy.data.objects if o.name.startswith(('pal', 'tf', 'fr', 'con')) and o.parent is None and not o.hide_render]
    for o in tr: o['mv'] = 1
    s0 = {o: tuple(o.scale) for o in tr}
    def st(f):
        u = tk(f, (45, 0), (63, 1, 'l')); wa.location.z = -.62 * u; S_.rotation_euler[2] = az + R(-150 * ((u * 3) % 1) + 60); S_.data.energy = 5.2 * (.35 + .65 * abs(math.sin(u * 3 * math.pi + .8))); pose(g, f, -.25, 1.15, -.36 - .20 * u, s=1.2, hd=-36, np_=tk(f, (45, 0), (52, 26)), hp=tk(f, (45, -4), (52, 24)), hy=-10 + 14 * math.sin(f * .8), jaw=tk(f, (45, 8), (52, 24)), lid=-.4, legs=(0, 0), wl=30, wr=30)
        for i, o in enumerate(tr): k = max(.02, 1 - 1.25 * max(0, u * 1.35 - .35 * ((i * 37) % 10) / 10)); o.scale = (s0[o][0], s0[o][1], s0[o][2] * k)
        v(f, tk(f, (45, (.10, -3.55, 1.55), 'l'), (62, (.30, -2.75, .46), 'l'), (66, (.30, -2.75, .42))), tk(f, (45, (0, 1.3, .42)), (62, (0, .9, .56), 'l'), (66, (0, .9, .56))), tk(f, (45, 25), (60, 26)), shake=.010)
    return st
def d9c():
    H = river.make('desert'); g = giant(); ST = pbr('stone', '#fff4dc', rough=.7, spec=.3, emit='#fff0d8', emit_s=.12); duck.skeleton(g, ST, big=True, thick=.55)
    keep = set()
    for e in g.hd['eyes']: keep |= {o.name for o in e.children_recursive}
    for o in duck.flesh(g):
        if o.name not in keep: o.hide_render = True
    rg = duck.ring('mv_ring', None, (0, 0, 0), .16, .045); v = View(28, 7, g.head); rr = random.Random(5); V_, F_, C_ = [], [], []
    for _ in range(260): x, y, z, l = rr.uniform(-6, 6), rr.uniform(-2.2, 6), rr.uniform(.02, 1.5) ** 1.3, rr.uniform(.05, .28); i = len(V_); V_ += [(x, y, z), (x, y, z + .004), (x + l, y, z + .004), (x + l, y, z)]; F_.append((i, i + 1, i + 2, i + 3)); C_ += [(.42,) * 3] * 4
    dr = river.noshadow(raw('fx_drift', V_, F_, C_, river.glow('drift', '#ffe3b5', 1.0), None)); tb = tube('fx_tumble', [(math.sin(a * 5) * .10 * math.cos(a * 3), math.cos(a * 4) * .10, math.sin(a * 3 + 1) * .10) for a in [i / 160 * math.tau for i in range(161)]], [.0035] * 161, pbr('tumble', '#8a6236', rough=.9), None, 6)
    def st(f):
        on = f >= 101; pose(g, f, -.25, 1.0, -.16, s=1.2, hd=-44, np_=tk(f, (66, 22), (120, 22)), hp=tk(f, (99, 16), (102, 10), (110, 18), (124, 20)), hy=-6, jaw=tk(f, (66, 7), (112, 7), (115, 12), (118, 6)), lid=tk(f, (100, 1), (103, .05), (112, .30), (124, .45)) + blink(f, 106, 111), gy=tk(f, (101, 0), (104, 22), (108, -20), (113, -4)), idle=0, ew=1.05 if on else Z, legs=(0, 0), wag=(0, -10)); rg.location = (.62, .15, .035); rg.rotation_euler = (R(3), R(4), R(-138)); dr.location.x = (f * .16) % 3 - 1.5
        tb.location = (tk(f, (66, -2.4, 'l'), (100, 1.7, 'l')), .3, .12 + .10 * abs(math.sin(f * .3))); tb.rotation_euler = (0, f * .28, .2)
        u = tk(f, (111, 0), (123, 1)); ARC[0] = ARCS['d9c'] * (1 - u)                                      # last move lands on the ring exactly like frame 1 of the video: the loop closes on it
        v(f, tk(f, (66, (.30, -2.75, .42)), (96, (.62, -2.5, .62)), (103, (.62, -1.35, .78)), (111, (.60, -1.30, .79)), (123, (.185, -.920, .395))), tk(f, (66, (0, .9, .56)), (96, (.05, .7, .82)), (103, (.31, .55, .88)), (111, (.32, .55, .88)), (123, (.525, -.03, .105))), tk(f, (111, 27), (123, 30)))
    return st
