"""The river world: wide water, sand banks, plants from the old forest set, and one light mood per scene."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
import rcore, rcast, jungle2
from rcore import *
from look2 import C3, mix, ss, vmat, raw
from jungle2 import M

# sky = colours from below the horizon to the top; key light: az (90 = from the camera's right side), el, strength, colour
MOOD = {
 'noon':   dict(sky=[(-.10, '#9fd0d8'), (.03, '#cfe9e6'), (.18, '#8fd0ec'), (.45, '#3f9fe0'), (.85, '#1f6fc4')], key=(60, 52, 5.0, '#fff0cc'), fill=(1.3, '#bfe2ff'), water=('#3fb9b2', .55), sand=('#e3c78e', '#b8935c'), fog=(9, 60, .62), expo=.25, cloud=('#ffffff', .75)),
 'mist':   dict(sky=[(-.10, '#5f8f95'), (.05, '#8fb9b8'), (.25, '#7aa9ad'), (.6, '#4f7f8c'), (.9, '#34606f')], key=(150, 32, 2.6, '#d6fff2'), fill=(1.7, '#d8f0ea'), water=('#2f6f70', 1.0), sand=('#7f8a78', '#525f55'), fog=(3.4, 20, .92), expo=.15, cloud=('#c9e6e0', .4)),
 'morning': dict(sky=[(-.10, '#f3d6a8'), (.04, '#ffe6c0'), (.18, '#f7d6c0'), (.45, '#9fcbe0'), (.85, '#6ba6cf')], key=(75, 26, 4.6, '#ffe2b4'), fill=(1.2, '#a9c9f0'), water=('#5f9a9a', 1.0), sand=('#e2c79a', '#b0906a'), fog=(9, 60, .58), expo=.15, cloud=('#fff1d8', .7)),
 'sunset': dict(sky=[(-.10, '#c8486a'), (.02, '#ff9a5c'), (.12, '#ff7f7a'), (.32, '#c85fa6'), (.60, '#6a4bb0'), (.95, '#2f2f80')], key=(158, 13, 5.5, '#ff9550'), fill=(2.3, '#ffc9b8'), water=('#3a3470', 1.0), sand=('#c58068', '#7a4a55'), fog=(8, 60, .72), expo=.25, cloud=('#ffc08a', .95)),
 'dusk':   dict(sky=[(-.10, '#8a6a9a'), (.02, '#ffc09a'), (.12, '#f59aa0'), (.32, '#a878c0'), (.60, '#5f5fb4'), (.95, '#2f3a80')], key=(150, 20, 4.6, '#ffc49a'), fill=(2.0, '#c9bfff'), water=None, sand=('#b09488', '#75605f'), fog=(8, 60, .66), expo=.25, cloud=('#ffd0b0', .9), grass='#557f4a', grass2='#8fa860', hill='#6a5a94'),
 'storm':  dict(sky=[(-.10, '#2c3d4e'), (.03, '#6f8d98'), (.14, '#48606f'), (.4, '#283849'), (.9, '#141d2b')], key=(140, 38, 3.4, '#cfe6ff'), fill=(2.1, '#b4c8e8'), water=('#24404c', 1.0), sand=('#7d786c', '#504e48'), grass='#4d7048', grass2='#7f9560', fog=(7, 45, .80), expo=.45, cloud=('#0f1722', .95)),
 'evening': dict(sky=[(-.10, '#4f6fa0'), (.03, '#f0b9a0'), (.12, '#b99cc8'), (.35, '#5f7fc4'), (.9, '#24407f')], key=(65, 26, 3.8, '#ffd2a6'), fill=(1.8, '#8fb0ff'), water=('#3f5f9c', 1.0), sand=('#a99a9c', '#6a6478'), fog=(8, 60, .72), expo=.25, cloud=('#ffd9cc', .8)),
 'forest': dict(sky=[(-.10, '#b9c98a'), (.03, '#e9edb8'), (.18, '#cfe4b4'), (.45, '#93cbd0'), (.85, '#4f9fd0')], key=(62, 47, 5.4, '#ffe9b0'), fill=(1.5, '#cfe8f2'), water=None, track=1.0, sand=('#b98a5a', '#6f4a2e'), fog=(12, 60, .50), expo=-.12, cloud=('#ffffff', .6), grass='#4a7430', grass2='#7f9a44', hill='#7fa87a'),
 'gold':   dict(sky=[(-.10, '#d9c98a'), (.03, '#f6e7b4'), (.16, '#f0d9a0'), (.42, '#9cc6c8'), (.85, '#5a9cc0')], key=(118, 26, 5.6, '#ffd98c'), fill=(1.4, '#cfe0d8'), water=None, sand=('#d6b478', '#9a7446'), fog=(8, 55, .74), expo=.15, cloud=('#fff6dc', .7), grass='#8aa03a', grass2='#d2c45c', hill='#7f9a6a'),
 'shade':  dict(sky=[(-.10, '#4f7688'), (.04, '#7fa6ae'), (.2, '#6a96a8'), (.5, '#3f6f8f'), (.9, '#2a4f74')], key=(150, 40, 2.4, '#d0ecff'), fill=(1.6, '#b8d8ee'), water=None, sand=('#86806a', '#575240'), fog=(5, 34, .85), expo=.2, cloud=('#c9dce6', .5), grass='#3f6f3f', grass2='#6f9a55', hill='#3f6a78'),
 'red':    dict(sky=[(-.10, '#7a2430'), (.03, '#ffa468'), (.14, '#ef7350'), (.4, '#9c4458'), (.9, '#3a2048')], key=(200, 26, 4.6, '#ffd8b8'), fill=(3.4, '#c4d2ff'), water=None, sand=('#a08c7c', '#665450'), fog=(9, 60, .62), expo=.2, cloud=('#ffb070', .9), grass='#4f7a3c', grass2='#8a9c50', hill='#6a3040'),
 'desert': dict(sky=[(-.10, '#e58b3c'), (.03, '#ffd08a'), (.16, '#ffb765'), (.45, '#f08c48'), (.9, '#c45a34')], key=(70, 30, 5.6, '#ffd9a0'), fill=(1.2, '#ffa870'), water=None, sand=('#f0a856', '#c06f30'), fog=(9, 70, .80), expo=.1, cloud=('#ffe2b0', .25)),
 'deep':   dict(sky=[(-.30, '#052a4c'), (-.05, '#0a4a78'), (.15, '#1577a8'), (.45, '#3fb6cf'), (.9, '#c6fbf2')], key=(30, 70, 3.4, '#bff6ff'), fill=(1.9, '#a8dcf0'), water=None, sand=('#7fa89a', '#3f6f78'), fog=(2.6, 17, .93), expo=.25, cloud=('#ffffff', 0)),
}


def noshadow(o): o.visible_shadow = False; return o


def watermat(col, alpha, bump=.30):
    m = bpy.data.materials.new('river_water'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = .07; b.inputs['Specular IOR Level'].default_value = .55; b.inputs['Alpha'].default_value = alpha
    tc, mp, n1, n2, ad, bp = [N('ShaderNode' + k) for k in ('TexCoord', 'Mapping', 'TexNoise', 'TexNoise', 'Math', 'Bump')]; mp.inputs['Scale'].default_value = (1.0, .45, 1); n1.inputs['Scale'].default_value = 2.6; n2.inputs['Scale'].default_value = 11; n1.inputs['Detail'].default_value = 2; ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .22
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], n1.inputs['Vector']); L(mp.outputs[0], n2.inputs['Vector']); L(n2.outputs['Fac'], ad.inputs[0]); L(n1.outputs['Fac'], ad.inputs[2]); L(ad.outputs[0], bp.inputs['Height']); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .10; L(bp.outputs[0], b.inputs['Normal']); return m


def make(mood, half=3.2, near=-8, bend=0.0, seed=3, plants=1.0, ws=1.0, pond=None, wl=0.0, bank_h=.30, trees=True, clear=1.0, bar=0.0, land=False, hills=True, flowers=1.0):
    """River runs away from the camera along +y, |x| < half. pond: only a puddle of that radius at the origin, sand all around.
    ws: plant scale (small = our hero is huge). Returns ground(x, y)."""
    q = MOOD[mood]; sc = bpy.context.scene; rng = random.Random(seed); jungle2.SKY[:] = q['sky']; az, el, e, col = q['key']
    jungle2.sky2(); cl = [n for n in sc.world.node_tree.nodes if n.type == 'MIX'][0]; cl.inputs[7].default_value = lin(q['cloud'][0]); mu = [n for n in sc.world.node_tree.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY'][0]
    k = sc.world.node_tree.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = q['cloud'][1]; sc.world.node_tree.links.new(mu.outputs[0], k.inputs[0]); sc.world.node_tree.links.new(k.outputs[0], cl.inputs[0])
    s = sun(az, el, e, col, 3.0); s.name = 'keysun'; fill(az + 180, 30, *q['fill']).name = 'fillsun'; S1, S2 = C3(q['sand'][0]), C3(q['sand'][1])
    fb = lambda x, y, f, o=3: noise.fractal(Vector((x * f, y * f, seed)), 1.0, 2.0, o); mid = lambda y: bend * math.sin(y * .10) * 3
    def H(x, y):
        if FLAT[0]: return .035 * fb(x, y, .35) + (.45 * (fb(x, y, .11) + .45) + .02 * max(0, abs(x) - half)) * ss(4.5, 14, abs(x))
        if land: r = math.hypot(x, y); return .05 * fb(x, y, .35) * ss(1.0, 4, r) + (.30 * (fb(x, y, .11) + .45) + .02 * max(0, abs(x) - half)) * ss(4, 14, r)
        if pond: r = math.hypot(x, y); return .035 * fb(x, y, .8) * ss(pond, pond * 3, r) + .10 * ss(2, 8, r) * (fb(x, y, .25) + .6) - .035 * (1 - ss(pond * .55, pond * 1.05, r))
        if mood == 'desert': return .22 * abs(noise.noise(Vector((x * .22, y * .12, 2)))) ** .7 * 4 * ss(1.5, 9, math.hypot(x, y)) + .012 * math.sin(x * 6 + 3 * fb(x, y, .35)) + .5 * ss(10, 40, math.hypot(x, y)) * (fb(x, y, .06) + .6) * 4
        if bar and (x / 1.9) ** 2 + ((y - .35) / 1.25) ** 2 < 6: return max(-.45 + (.45 + bar) * ss(1.25, .55, math.hypot(x / 1.9, (y - .35) / 1.25) + .10 * fb(x, y, .9)) + .012 * fb(x, y, 2.5), -.45 if abs(x) < half * .8 else -9)
        d = abs(x - mid(y)) - half * (1 + .16 * fb(0, y + (50 if x > 0 else 0), .35)); return (-.45 + (.45 + .06) * ss(-1.2 * ws, .10, d) + bank_h * ss(.1, 3.2, d) + .10 * fb(x, y, .5) * ss(0, 1, d) + .07 * max(0, d - 3)) + (wl if mood != 'deep' else 0)
    nx, ny = 230, 260; V_, C_ = [], []; W = 46
    for j in range(ny + 1):
        t = j / ny; y = near * (1 - t / .35) ** 1.7 if t < .35 else 84 * ((t - .35) / .65) ** 2.5
        for i in range(nx + 1):
            u = i / nx * 2 - 1; x = W * (abs(u) ** 2.0) * (1 if u > 0 else -1); z = H(x, y); V_.append((x, y, z)); n1, n2 = fb(x, y, 1.4), fb(x + 30, y, 7, 2); c = mix(S2, S1, ss(-.4, .4, n1 + .5 * n2)) * (1 + .08 * n2)
            if not pond and mood not in ('desert', 'deep'): d = z - wl; c = mix(c * .55, c, ss(.0, .06, d)); c = mix(c, C3('#6f8f45') * (.55 if mood in ('mist', 'storm') else 1), ss(.12, .34, d + .12 * n1) * .75)
            if land:                                                                                 # mown-looking meadow with a worn dirt path
                g_ = mix(C3(q.get('grass', '#6fa03c')), C3(q.get('grass2', '#9cc257')), ss(-.5, .5, n1 + .4 * n2)); pa = abs(x - PX[0](y)) / (q.get('track', .50) + .14 * fb(x, y, .9)); c = mix(c * .92, g_ * (1 + .12 * n2), ss(.75, 1.25, pa + .25 * n2) if q.get('path', True) else 1)
            if pond: c = mix(c * .55, c, ss(pond * .95, pond * 1.35, math.hypot(x, y) + .02 * n2))
            C_.append(c)
    F_ = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    raw('terrain', V_, F_, C_, vmat('ground_v', rough=.92 if mood != 'mist' else .6, spec=.15, fine=.6, fscale=34), None)
    if q['water'] and not land:
        wm = watermat(*q['water'], .10 if pond else .30); R0 = pond * 1.6 if pond else 80
        if pond: me = [(R0 * math.cos(a), R0 * math.sin(a), -.012) for a in [i / 60 * math.tau for i in range(60)]]; raw('water', me, [tuple(range(60))], [(1, 1, 1)] * 60, wm, None)
        else: raw('water', [(-80, near - 4, wl), (80, near - 4, wl), (80, 95, wl), (-80, 95, wl)], [(0, 1, 2, 3)], [(1, 1, 1)] * 4, wm, None)
    if trees and mood not in ('desert', 'deep'):
        leaf = vmat('leafv', rough=.55, spec=.25, trans=.12); src = dict(con=[jungle2.conifer(f'src_c{i}', 50 + i, 13 + 3 * i, leaf, .22, 15, 8) for i in range(2)], far=[jungle2.conifer(f'src_d{i}', 50 + i, 13 + 3 * i, leaf, .22, 12, 6) for i in range(2)], pal=[jungle2.palm(f'src_p{i}', 70 + i, 6.2 + i, leaf) for i in range(3)], tf=[jungle2.treefern(f'src_t{i}', 80 + i, 1.0 + .5 * i, leaf) for i in range(2)], fr=[jungle2.fernbush(f'src_f{i}', 90 + i, leaf) for i in range(3)])
        done = []
        def put(kind, n, d0, d1, y0, y1, s0, s1, gap):
            c = 0
            for _ in range(n * 20):
                if c >= n: break
                sd = rng.choice((-1, 1)); y = rng.uniform(y0, y1); x = (mid(y) + sd * (half + rng.uniform(d0, d1))) if not pond and not land else sd * rng.uniform(clear + d0, clear + d1 + 4 + .22 * y)
                if any((x - a) ** 2 + (y - b) ** 2 < (gap + g) ** 2 * .25 for a, b, g in done): continue
                done.append((x, y, gap)); s_ = rng.uniform(s0, s1) * ws; o = inst(src[kind][c % len(src[kind])], f'{kind}{c}_{y0}', (x, y, H(x, y) - .02), (rng.uniform(-.05, .05), rng.uniform(-.05, .05), rng.uniform(0, 6.28)), s_); o.hide_render = False; o.hide_viewport = False; o.visible_shadow = y > 1.5 and mood in ('noon', 'morning'); c += 1
        P_ = plants
        put('pal', int(14 * P_), .9, 3.5, 3, 14, .55, .95, 1.5 * ws); put('pal', int(26 * P_), 1.2, 8, 13, 38, .8, 1.4, 1.9 * ws); put('con', int(34 * P_), 4, 14, 14, 50, .7, 1.25, 2.4 * ws); put('far', int(40 * P_), 0, 24, 48, 78, 1.0, 1.7, 2.6 * ws)
        put('tf', int(22 * P_), .5, 3.0, 1.5, 14, .5, 1.0, 1.0 * ws); put('fr', int(70 * P_), .35, 3.0, .2, 14, .35, .9, .5 * ws); put('fr', int(90 * P_), .4, 6, 12, 34, .9, 1.8, .9 * ws)
        reeds = M()
        for _ in range(int(260 * P_) if not land else 0):
            sd = rng.choice((-1, 1)); y = rng.uniform(.4, 16); x = mid(y) + sd * (half + rng.uniform(-.35, .25)) if not pond else sd * rng.uniform(clear, clear + 2)
            for _k in range(5): b = rng.uniform(0, 6.28); reeds.leaf(Vector((x + rng.gauss(0, .06), y + rng.gauss(0, .06), H(x, y) - .02)), Vector((math.cos(b) * .16, math.sin(b) * .16, 1)), Vector((math.cos(b), math.sin(b), 0)), rng.uniform(.35, .85) * ws, .024 * ws, mix(C3('#5f9440'), C3('#c2cc6a'), rng.random()), droop=.05)
        if reeds.v: reeds.obj('ground_reeds', leaf)
        if land: meadow(H, q, rng, leaf, ws, flowers)
    if land and hills:
        for k, (y_, h_, c1) in enumerate(((95, 15, .55), (120, 27, .75))):                               # blue hills and one smoking mountain far away
            hv, hf, hc = [], [], []; n = 160; A_, B_ = C3(q.get('hill', '#5f8f7a')), C3(q['sky'][1][1])
            for i in range(n + 1):
                x = (i / n - .5) * 260; t = h_ * (.45 + .5 * fb(x, k * 40, .022, 4)) + (24 * max(0, 1 - abs(x - 34) / 34) ** 1.25 if k == 1 else 0); t = min(t, 33 + .8 * math.sin(x)) if k == 1 else t
                for j in range(9): v = j / 8; hv.append((x, y_ + 6 * (1 - v) * -1, t * v - 2)); hc.append(mix(mix(A_, B_, c1), B_, .35 * (1 - v)) * (1 + .10 * noise.noise(Vector((x * .3, v * 4, k)))))
            hf = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(n) for j in range(8)]; m_ = bpy.data.materials.new(f'hill{k}_nofog'); m_.use_nodes = True; nt = m_.node_tree; nt.nodes.clear(); a_, e_, o_ = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial'); a_.attribute_name = 'Col'; nt.links.new(a_.outputs['Color'], e_.inputs[0]); nt.links.new(e_.outputs[0], o_.inputs[0]); noshadow(raw(f'ground_hill{k}', hv, hf, hc, m_, None))
    peb = M()
    for i in range(260):
        x, y = rng.gauss(0, 1.6), rng.uniform(-1.6, 4.5); z = H(x, y); e_ = rng.uniform(.005, .022)
        if HOLE and abs(x) < HOLE[0] and HOLE[1] < y < HOLE[2]: continue
        if (not pond and z < wl + .01 and mood != 'deep') or (pond and math.hypot(x, y) < pond * 1.2): continue
        i0 = len(peb.v); c = mix(S1 * 1.05, S2 * .6, rng.random()); ph = rng.uniform(0, 6)
        for k_, (zz, rr) in enumerate(((-.2, 1.0), (.25, 1.0), (.55, .72), (.68, .3))):
            for j in range(9): t = j / 9 * math.tau; w = rr * (1 + .16 * math.sin(2 * t + ph)); peb.v.append((x + math.cos(t) * e_ * w * 1.2, y + math.sin(t) * e_ * w, z + e_ * zz)); peb.c.append(c)
        peb.f += [(i0 + k_ * 9 + j, i0 + k_ * 9 + (j + 1) % 9, i0 + (k_ + 1) * 9 + (j + 1) % 9, i0 + (k_ + 1) * 9 + j) for k_ in range(3) for j in range(9)] + [tuple(i0 + 27 + j for j in range(9))]
    if peb.v: peb.obj('ground_pebbles', vmat('rockv', rough=.8, spec=.2, fine=.4, fscale=22))
    sc['fog'] = q['fog']; jungle2.look_nodes(); sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = q['expo']; return H


FLAT = [False]; PX = [lambda y: .55 * math.sin(y * .45 + 1) + .1]
HOLE = []                                   # (x half width, y0, y1): no grass, stones or leaves in there
def meadow(H, q, rng, leaf, ws, flowers):
    """Thick short grass near the hero, taller tufts and flowers further out. One mesh."""
    m = M(); G1, G2 = C3(q.get('grass', '#6fa03c')), C3(q.get('grass2', '#9cc257')); pal = [C3(c) for c in q.get('flowers', ('#f7f3e6', '#f2c13a', '#d95f8a', '#8f6fd0'))]
    path = lambda x, y: abs(x - PX[0](y)) / q.get('track', .5) if q.get('path', True) else 9
    for i in range(5200):
        y = -2.2 + 13 * rng.random() ** 1.25; x = rng.gauss(0, 1.3 + .28 * max(0, y)); pa = path(x, y)
        if pa < 1.0 and rng.random() < .93: continue
        if HOLE and abs(x) < HOLE[0] and HOLE[1] < y < HOLE[2]: continue
        r = math.hypot(x, y); h = rng.uniform(.035, .085) * (1 + .22 * min(6, max(0, r - 1.6))) * ws ** .5; z = H(x, y); g = mix(G1, G2, rng.random())
        for _ in range(5): b = rng.uniform(0, 6.28); m.leaf(Vector((x + rng.gauss(0, .022), y + rng.gauss(0, .022), z - .006)), Vector((math.cos(b) * .42, math.sin(b) * .42, 1)), Vector((math.cos(b), math.sin(b), 0)), h * rng.uniform(.7, 1.2), .012 * ws ** .5 * (1 + .1 * r), g * rng.uniform(.85, 1.1), mix(g, G2, .6), droop=.25)
    for i in range(int(260 * flowers)):
        y = -1.6 + 11 * rng.random() ** 1.2; x = rng.gauss(0, 1.5 + .28 * max(0, y))
        if path(x, y) < 1.15 or (HOLE and abs(x) < HOLE[0] and HOLE[1] < y < HOLE[2]): continue
        z = H(x, y); h = rng.uniform(.06, .15) * ws ** .5; c = pal[int(rng.random() * 3.99)]; p = Vector((x, y, z)); t = p + Vector((rng.gauss(0, .01), rng.gauss(0, .01), h)); m.tube([p, t], [.0022, .0018], [G1] * 2, 4); s = rng.uniform(.013, .021) * ws ** .5
        for k in range(6): b = k / 6 * 6.28; m.leaf(t, Vector((math.cos(b), math.sin(b), .35)), Vector((0, 0, 1)), s, s * .8, c * .95, c)
        m.leaf(t + Vector((0, 0, .003)), Vector((0, .3, 1)), Vector((0, 1, 0)), s * .35, s * .5, C3('#e0a020'))
    m.obj('ground_meadow', leaf)


def glow(name, col, strength, soft=True):
    """See-through light: opacity from the vertex colour."""
    m = bpy.data.materials.get(name + '_nofog')
    if m: return m
    m = bpy.data.materials.new(name + '_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; at, em, tr, mx, ou = [N('ShaderNode' + k) for k in ('Attribute', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial')]
    at.attribute_name = 'Col'; em.inputs['Color'].default_value = lin(col); em.inputs['Strength'].default_value = strength; L(at.outputs['Fac'], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; return m


def ripples(x, y, z, radii, col='#ffffff', a=.7, sq=1.0, seed=1):
    """Foam rings on the water."""
    V_, F_, C_ = [], [], []; n = 90
    for r, w in radii:
        i0 = len(V_)
        for i in range(n):
            t = i / n * math.tau; b = 1 + .05 * noise.noise(Vector((math.cos(t) * 2, math.sin(t) * 2, seed + r * 9))); k = a * (.45 + .55 * ss(-.2, .3, noise.noise(Vector((math.cos(t) * 3, math.sin(t) * 3, seed + r * 5)))))
            for d, o in ((-1, 0), (0, k), (1, 0)): q = r * b + d * w; V_.append((q * math.cos(t), q * math.sin(t) * sq, 0)); C_.append((o,) * 3)
        F_ += [(i0 + i * 3 + j, i0 + ((i + 1) % n) * 3 + j, i0 + ((i + 1) % n) * 3 + j + 1, i0 + i * 3 + j + 1) for i in range(n) for j in (0, 1)]
    o = noshadow(raw(f'fx_rip{x:.2f}{y:.2f}{seed}', V_, F_, C_, glow('foam', col, 1.0), None)); o.location = (x, y, z + .004); return o


def rays(at, n, L_, spread, wd, col, k, lean=(.25, .1), seed=2, name='ray'):
    rng = random.Random(seed)
    for i in range(n):
        p = Vector(at) + Vector((rng.uniform(-1, 1) * spread, rng.uniform(-.4, 1) * spread, 0)); w = wd * rng.uniform(.4, 1.3); V_, C_ = [], []; d = Vector((-lean[0], -lean[1], -1))
        for v in range(9):
            for u in range(7): t, e = v / 8, u / 3 - 1; V_.append(tuple(p + d * L_ * t + Vector((w * e * (.5 + t), 0, 0)))); C_.append((k * max(0, 1 - e * e) ** 1.5 * (1 - t) ** 1.2 * ss(0, .06, t),) * 3)
        noshadow(raw(f'fx_{name}{i}', V_, [(v * 7 + u, v * 7 + u + 1, v * 7 + u + 8, v * 7 + u + 7) for v in range(8) for u in range(6)], C_, glow(name, col, 1.0), None))


def balls(name, pts, mat, seg=10):
    return [noshadow(sphere(f'fx_{name}{i}', p, (r,) * 3 if not isinstance(r, tuple) else r, mat, None, seg)) for i, (p, r) in enumerate(pts)]
