"""The new world: open sea with moving waves, ice floes with bite marks, icebergs, the deep blue below, and a land of clouds above."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise, Matrix
import rcore, jungle2, river
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint
from sculpt import melt, co, nor, setco, sink, upd
import anim
WL = -.085                                                                                               # sea level; the top of the ice is z = 0
MOOD = {
 'ice':  dict(sky=[(-.10, '#8fc4dc'), (.02, '#dff1f6'), (.12, '#a9dcf2'), (.38, '#4aa3e2'), (.85, '#1c62bc')], key=(38, 34, 5.0, '#ffedd0'), fill=(1.7, '#d6e6ff'), water=('#0f7fa3', '#06405f'), fog=(9, 75, .66), expo=.12, cloud=('#ffffff', .9)),
 'gold': dict(sky=[(-.10, '#e8b070'), (.02, '#ffe3a4'), (.12, '#ffcf8e'), (.35, '#8fc6d8'), (.85, '#3f86bf')], key=(66, 24, 5.6, '#ffd08a'), fill=(1.5, '#a8cdf8'), water=('#1f7d92', '#0c3f58'), fog=(8, 65, .72), expo=.12, cloud=('#fff0cf', .9)),
 'pink': dict(sky=[(-.10, '#d8708e'), (.02, '#ffb48a'), (.12, '#ff98a0'), (.34, '#b878c8'), (.62, '#6a62c4'), (.95, '#2f3a90')], key=(140, 20, 5.4, '#ffae78'), fill=(2.4, '#c8c4ff'), water=('#4a4c98', '#23245e'), fog=(8, 60, .72), expo=.18, cloud=('#ffd0b4', .95)),
 'dusk': dict(sky=[(-.10, '#26415a'), (.02, '#e88a5a'), (.09, '#8a6276'), (.30, '#30445f'), (.9, '#111a2e')], key=(128, 24, 4.4, '#ffb486'), fill=(2.3, '#9cc0f0'), water=('#17506a', '#08202f'), fog=(7, 48, .78), expo=.42, cloud=('#0c1420', .95)),
 'above': dict(sky=[(-.10, '#ffd9a0'), (.04, '#ffeec4'), (.16, '#ffd79c'), (.40, '#86c2ea'), (.85, '#2f7fd0')], key=(118, 24, 6.0, '#ffd99a'), fill=(1.9, '#bcd8ff'), water=None, fog=(16, 120, .60), expo=.05, cloud=('#ffffff', .55)),
 'deep': dict(sky=[(-.95, '#021426'), (-.40, '#053050'), (-.05, '#0a5a86'), (.25, '#1a90b8'), (.60, '#5fd0dc'), (.95, '#d8fff6')], key=(35, 72, 3.6, '#cffaff'), fill=(2.0, '#7fc0e8'), water=None, fog=(2.2, 17, .90), expo=.35, cloud=('#ffffff', 0)),
}
def base(mood):
    q = MOOD[mood]; DEEP[0] = mood == 'deep'; sc = bpy.context.scene; jungle2.SKY[:] = q['sky']; az, el, e, col = q['key']; jungle2.sky2(); nt = sc.world.node_tree; cl = [n for n in nt.nodes if n.type == 'MIX'][0]; cl.inputs[7].default_value = lin(q['cloud'][0]); mu = [n for n in nt.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY'][0]
    k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = q['cloud'][1]; nt.links.new(mu.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], cl.inputs[0]); s = sun(az, el, e, col, 3.0); s.name = 'keysun'; fill(az + 180, 30, *q['fill']).name = 'fillsun'
    sc['fog'] = q['fog']; jungle2.look_nodes(); sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = q['expo']; return q
DEEP = [False]
_ramp = jungle2.sky_ramp
def ramp2(nt, z):
    if not DEEP[0]: return _ramp(nt, z)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1; nt.links.new(z, mr.inputs['Value']); rp = nt.nodes.new('ShaderNodeValToRGB'); rcore.set_ramp(rp.color_ramp, [((q + 1) / 2, c) for q, c in jungle2.SKY]); nt.links.new(mr.outputs[0], rp.inputs['Fac']); return rp.outputs['Color']
jungle2.sky_ramp = ramp2
CLOCK = []                                                                                               # value nodes that run with the film
def tick(f):
    for s_, k in CLOCK: s_.default_value = f * k
def seamat(deep, dark, alpha=.90):
    m = bpy.data.materials.new('sea'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new; tc, v, cb, a1, a2, n1, n2, n3, m1, m2, bp, lw, mx, fo, fr, m3 = [N('ShaderNode' + k) for k in ('TexCoord', 'Value', 'CombineXYZ', 'VectorMath', 'VectorMath', 'TexNoise', 'TexNoise', 'TexNoise', 'Math', 'Math', 'Bump', 'LayerWeight', 'Mix', 'Mix', 'MapRange', 'Math')]
    b.inputs['Roughness'].default_value = .09; b.inputs['Specular IOR Level'].default_value = .5; b.inputs['Alpha'].default_value = alpha; L(v.outputs[0], cb.inputs[0]); L(v.outputs[0], cb.inputs[1]); a2.operation = 'SUBTRACT'
    for a in (a1, a2): L(tc.outputs['Object'], a.inputs[0]); L(cb.outputs[0], a.inputs[1])
    n1.inputs['Scale'].default_value = 1.6; n2.inputs['Scale'].default_value = 6.5; n3.inputs['Scale'].default_value = 19; n1.inputs['Detail'].default_value = 3; L(a1.outputs[0], n1.inputs['Vector']); L(a2.outputs[0], n2.inputs['Vector']); L(a1.outputs[0], n3.inputs['Vector']); m1.operation = 'MULTIPLY_ADD'; m1.inputs[1].default_value = .30; L(n2.outputs['Fac'], m1.inputs[0]); L(n1.outputs['Fac'], m1.inputs[2]); m2.operation = 'MULTIPLY_ADD'; m2.inputs[1].default_value = .09; L(n3.outputs['Fac'], m2.inputs[0]); L(m1.outputs[0], m2.inputs[2]); L(m2.outputs[0], bp.inputs['Height']); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .16; L(bp.outputs[0], b.inputs['Normal'])
    lw.inputs[0].default_value = .35; mx.data_type = 'RGBA'; mx.inputs[6].default_value = lin(dark); mx.inputs[7].default_value = lin(deep); L(m1.outputs[0], fr.inputs['Value']); fr.inputs['From Min'].default_value = .52; fr.inputs['From Max'].default_value = .86; L(fr.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs['Base Color']); anim.EXTRA.append((v.outputs[0], None)); CLOCK.append((v.outputs[0], .010)); return m
def wave(x, y): r = math.hypot(x, y); k = ss(.5, 3.5, r); return WL + k * (.030 * math.sin(x * .9 + y * .6) + .026 * math.sin(y * 1.5 - x * .5 + 1) + .05 * noise.noise(Vector((x * .35, y * .35, 4))))
def bergmat(): 
    m = vmat('berg', rough=.42, spec=.4, trans=.16, fine=.5, fscale=7); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (.05, .15, .25); return m
def snowmat(): m = vmat('snowtop', rough=.62, spec=.3, trans=.18, fine=.35, fscale=46); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (.02, .04, .06); return m
def berg(name, seed, r=1.0, h=1.4):
    """Real broken ice: a few big cut planes, soft snow cap, blue at the foot."""
    rng = random.Random(seed); n, m = 72, 46; cuts = [(Vector((math.cos(a), math.sin(a), rng.uniform(.10, .9))).normalized(), rng.uniform(.50, .85)) for a in [rng.uniform(0, 6.28) for _ in range(17)]]; V_, C_ = [], []; W_, B_, D_ = C3('#f4fbff'), C3('#7fcbe8'), C3('#2f8fbf')
    for i in range(m + 1):
        ph = -.35 + (math.pi / 2 + .35) * i / m
        for j in range(n):
            a = j / n * math.tau; d = Vector((math.cos(ph) * math.cos(a), math.cos(ph) * math.sin(a), math.sin(ph))); q = min([c / max(.05, d.dot(nn)) for nn, c in cuts if d.dot(nn) > .05] + [1.35]); q *= 1 + .05 * noise.noise(d * 3 + Vector((seed, 0, 0))) + .018 * noise.noise(d * 11); p = Vector((d.x * r * q, d.y * r * q, d.z * h * q)); V_.append(tuple(p)); t = p.z / h; c = mix(D_, B_, ss(-.05, .16, t)); c = mix(c, W_, ss(.16, .55, t + .30 * noise.noise(d * 2.5) + .10 * math.sin(p.z * 26 / h + 3 * d.x))); C_.append(c)
    o = raw(name, V_, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)], C_, bergmat(), None); return o
def slab(name, R0=.62, bites=(), seed=1, th=.26, sq=1.0, rim=.045):
    """Flat ice floe, top at z=0. bites = (angle in degrees, radius of the bite, how deep): round pieces taken out, with tooth marks."""
    n, V_, C_ = 420, [], []; WH, SH_, BL, DP = C3('#fbfdff'), C3('#cfe6f6'), C3('#74cdea'), C3('#1f86b4'); rad, bt = [], []
    for j in range(n):
        a = j / n * math.tau; r = R0 * (1 + .10 * noise.noise(Vector((math.cos(a) * 1.4 + seed, math.sin(a) * 1.4, 0))) + .035 * noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, seed)))); b_ = 0
        for ba, br, bd in bites:
            c = Vector((math.cos(R(ba)), math.sin(R(ba)))) * (R0 + br - bd); d = Vector((math.cos(a), math.sin(a))); t = c.dot(d); q = br * br - (c.length_squared - t * t)
            if t > 0 and q > 0:
                e = t - math.sqrt(q); ang = math.atan2(d.cross(c.normalized()) if False else d.x * c.y - d.y * c.x, 1) * 1.0; e -= .020 * abs(math.sin((a - R(ba)) * R0 / .040)) ** .6
                if e < r: r, b_ = max(.05, e), 1
        rad.append(r); bt.append(b_)
    rows = [(0, 0)] + [(k / 12, 0) for k in range(1, 12)] + [(.97, -.004), (1.0, -.020), (1.008, -.055), (1.0, -.10), (.985, -.15), (.95, -th), (.70, -th * 1.25), (.3, -th * 1.4), (0.001, -th * 1.45)]
    for k, (f_, z) in enumerate(rows):
        for j in range(n):
            a = j / n * math.tau; r = rad[j] * f_ if f_ <= .98 else rad[j] * (f_ if not bt[j] else min(f_, 1)); p = Vector((math.cos(a) * r, math.sin(a) * r * sq, z)); u = .014 * noise.noise(p * 5 + Vector((0, 0, seed))) * ss(1, .8, f_) if z == 0 and f_ < 1 else (.010 * math.sin(z * 120 + 4 * noise.noise(p * 4)) + .012 * noise.noise(p * 16)) * (f_ > .9); q = p + (Vector((0, 0, u)) if z == 0 else Vector((math.cos(a) * u, math.sin(a) * u, 0))); V_.append(tuple(q))
            c = mix(WH, SH_, ss(-.1, .5, noise.noise(p * 3 + Vector((seed, 1, 1)))) * .8) if z > -.012 else mix(mix(SH_, BL, ss(-.015, -.06, z)), DP, ss(-.09, -.24, z)); c = c * (1 + .10 * math.sin(z * 150)) if z < -.02 else c; c = mix(c, BL * 1.05, .55 * bt[j] * ss(.86, .97, f_)) if z > -.03 else c; C_.append(c)
    F_ = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j)[::-1] for k in range(len(rows) - 1) for j in range(n)]; o = raw('mv_' + name, V_, F_, C_, snowmat(), None); o['rad'] = max(rad); return o
def foam(name, R0, seed=1, y=0, x=0, col='#ffffff', a=.42, sq=1.0): return river.ripples(x, y, WL + .012, [(R0 * 1.04, .045), (R0 * 1.18, .030), (R0 * 1.38, .020)], col, a, sq, seed)
def sea(mood='ice', bergs=16, seed=5, clear=5.0, floes=14, snow=46, near=-7, alpha=.92):
    """Open water with waves, far icebergs, small floes, drifting snow. Returns step(f)."""
    q = base(mood); rng = random.Random(seed); nx, ny = 150, 190; V_, F_ = [], []
    for j in range(ny + 1):
        t = j / ny; y = near * (1 - t / .3) ** 1.6 if t < .3 else 150 * ((t - .3) / .7) ** 2.6
        for i in range(nx + 1): u = i / nx * 2 - 1; x = 100 * abs(u) ** 2.3 * (1 if u > 0 else -1); V_.append((x, y, wave(x, y)))
    F_ = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; w = raw('terrain_sea', V_, F_, [(1, 1, 1)] * len(V_), seamat(*q['water'], alpha), None); w.visible_shadow = False; src = [berg(f'src_b{k}', 20 + k, 1, (1.5, 1.0, 1.9)[k]) for k in range(3)]; done = []
    for s_ in src: s_.hide_render = s_.hide_viewport = True
    c = 0
    for _ in range(900):
        if c >= bergs: break
        y = rng.uniform(9, 62) if c > 3 else rng.uniform(8, 20); x = rng.choice((-1, 1)) * rng.uniform(clear * .7 + .05 * y, clear + .46 * y); r = rng.uniform(1.0, 2.2) * (1 + y * .045)
        if any((x - a) ** 2 + (y - b) ** 2 < (r + g) ** 2 * .9 for a, b, g in done): continue
        done.append((x, y, r)); o = inst(src[c % 3], f'con_b{c}', (x, y, WL - .05 * r), (0, 0, rng.uniform(0, 6.28)), r); o.hide_render = o.hide_viewport = False; o.visible_shadow = False; c += 1
    fs = [slab(f'sf{k}', rng.uniform(.30, .42), (), 40 + k, .16) for k in range(3)]
    for o in fs: o.location.z = -50
    k = 0
    for _ in range(500):
        if k >= floes: break
        y = rng.uniform(1.6, 18); x = rng.gauss(0, 1.5 + .4 * y)
        if math.hypot(x, y - .2) < 2.1 or any((x - a) ** 2 + (y - b) ** 2 < (r + .5) ** 2 for a, b, r in done): continue
        s_ = rng.uniform(.6, 1.7) * (1 + .05 * y); done.append((x, y, s_ * .4)); o = inst(fs[k % 3], f'con_f{k}', (x, y, wave(x, y) + .055 * s_), (0, 0, rng.uniform(0, 6.28)), s_); k += 1
    sn = []; sm = emission('snow_nofog', '#ffffff', .95)
    for i in range(snow): o = sphere(f'fx_sn{i}', (0, 0, -9), (rng.uniform(.004, .009),) * 3, sm, None, 8); o.visible_shadow = False; sn.append((o, rng.uniform(-1.6, 1.6), rng.uniform(-1.4, 2.6), rng.uniform(0, 2.2), rng.uniform(.6, 1.4)))
    def st(f, at=(0, 0, 0)):
        tick(f)
        for o, x, y, z, v in sn: o.location = (at[0] + (x + .010 * v * f + 1.6) % 3.2 - 1.6 + .04 * math.sin(f * .07 + z * 9), at[1] + y, at[2] + (z - .008 * v * f) % 2.2 - .1)
    return st
def bob(f, a=1.0): return .010 * a * math.sin(f * .11), 1.3 * a * math.sin(f * .09 + 1), 1.0 * a * math.sin(f * .075)      # z, roll x, roll y of a floating thing

def under(seed=3, surf=2.2, bubbles=70, rays_=9, floor=False):
    """Below the surface: bright moving ceiling, sun rays, dust, bubbles. z up; surface at z = surf. Returns step(f)."""
    base('deep'); rng = random.Random(seed); m = bpy.data.materials.new('ceil_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; tc, v, cb, ad, vo, nz_, rp, em, ou, ln, sb, mp, tr, mx = [N('ShaderNode' + k) for k in ('TexCoord', 'Value', 'CombineXYZ', 'VectorMath', 'TexVoronoi', 'TexNoise', 'ValToRGB', 'Emission', 'OutputMaterial', 'VectorMath', 'MapRange', 'Mix', 'BsdfTransparent', 'MixShader')]
    L(v.outputs[0], cb.inputs[2]); L(v.outputs[0], cb.inputs[0]); L(tc.outputs['Object'], ad.inputs[0]); L(cb.outputs[0], ad.inputs[1]); nz_.inputs['Scale'].default_value = .9; L(ad.outputs[0], nz_.inputs['Vector']); mp.data_type = 'VECTOR'; mp.inputs[0].default_value = .35; L(ad.outputs[0], mp.inputs[4]); L(nz_.outputs['Color'], mp.inputs[5]); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.5; L(mp.outputs[1], vo.inputs['Vector']); rcore.set_ramp(rp.color_ramp, [(0, '#f4fffb'), (.05, '#a8f0ee'), (.22, '#48b8d0'), (.6, '#1f88ae')]); L(vo.outputs['Distance'], rp.inputs[0]); L(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.0
    ln.operation = 'LENGTH'; L(tc.outputs['Object'], ln.inputs[0]); sb.inputs['From Min'].default_value = 2; sb.inputs['From Max'].default_value = 15; L(ln.outputs['Value'], sb.inputs['Value']); L(sb.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; anim.EXTRA.append((v.outputs[0], None)); CLOCK.append((v.outputs[0], .012))
    c = raw('terrain_ceil', [(-16, -14, 0), (16, -14, 0), (16, 18, 0), (-16, 18, 0)], [(0, 3, 2, 1)], [(1, 1, 1)] * 4, m, None); c.location.z = surf; c.visible_shadow = False; river.rays((0, 1.5, surf), rays_, 6.5, 2.6, .30, '#bff8ff', .20, (.22, -.05), seed); bm = pbr('bubble', '#dffbff', rough=.02, spec=1, alpha=.30); bb = []
    for i in range(bubbles): r = rng.uniform(.006, .022) if i % 5 else rng.uniform(.02, .045); o = sphere(f'fx_bu{i}', (0, 0, -90), (r,) * 3, bm, None, 14); o.visible_shadow = False; bb.append((o, rng.uniform(-1.8, 1.8), rng.uniform(-1.2, 3), rng.uniform(0, 5), rng.uniform(.6, 1.4), r))
    dm = emission('dust_nofog', '#a8e8ee', .55); du = [sphere(f'fx_du{i}', (rng.uniform(-2, 2), rng.uniform(-1.5, 3), surf - rng.uniform(.1, 4)), (rng.uniform(.002, .005),) * 3, dm, None, 6) for i in range(90)]
    for o in du: o.visible_shadow = False
    def st(f, at=(0, 0, 0)):
        tick(f)
        for o, x, y, z, v_, r in bb: zz = (z + .022 * v_ * f) % 5; o.location = (at[0] + x + .05 * math.sin(f * .15 + z * 7), at[1] + y, min(surf - .02, surf - 5 + zz)); o.scale = (1, 1, 1)
    return st
def cloudmat():
    m = bpy.data.materials.get('cloud')
    if m: return m
    m = vmat('cloud', rough=1.0, spec=0, trans=.35); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Radius'].default_value = (.5, .4, .35); return m
def cloud(name, seed, n=26, flat=.45):
    """One fat puffy cloud, melted from many balls and roughened: cauliflower edges, flat foot."""
    rng = random.Random(seed); P = []
    for i in range(n): a = rng.uniform(0, 6.28); d = rng.random() ** .6; r = (.52 - .30 * d) * rng.uniform(.8, 1.2); P.append(sphere('q', (math.cos(a) * d * 1.25, math.sin(a) * d * .75, r * .55 + rng.uniform(0, .5) * (1 - d)), (r,) * 3, None, None, 20))
    for q in P: q.data.materials.clear()
    upd(); o = melt(name, P, .055, 2, cloudmat()); c, nn = co(o), nor(o); h = np.array([.085 * abs(noise.noise(Vector(p) * 3.4 + Vector((seed, 0, 0)))) ** .7 * 2 + .035 * abs(noise.noise(Vector(p) * 9)) * 2 for p in c]); c = c + nn * h[:, None]; c[:, 2] = np.where(c[:, 2] < 0, c[:, 2] * flat, c[:, 2]); setco(o, c); W_, B_ = C3('#ffffff'), C3('#cfdcf2'); paint(o, lambda p: mix(B_, W_, ss(-.1, .5, p.z))); o.hide_render = o.hide_viewport = True; return o
def heaven(seed=4, n=95, z=-3.0, mood='above', clear=2.6, near=-6):
    """Sea of clouds under the hero and towers far away. Returns the list of cloud sources."""
    base(mood); rng = random.Random(seed); src = [cloud(f'src_cl{k}', seed + k) for k in range(4)]; fl = raw('terrain_mist', [(-160, -40, z - .9), (160, -40, z - .9), (160, 220, z - .9), (-160, 220, z - .9)], [(0, 1, 2, 3)], [C3('#fbe6cf')] * 4, cloudmat(), None); fl.visible_shadow = False
    for i in range(n):
        t = i / n; y = near + 110 * t ** 2.2; x = rng.uniform(-1, 1) * (3.2 + .75 * max(0, y + 3)); s_ = rng.uniform(1.6, 3.0) * (1 + .035 * max(0, y)); o = inst(src[i % 4], f'con_c{i}', (x, y, z - .55 + rng.uniform(-.3, .3) + (rng.uniform(.0, .08) * y if y > 25 and i % 3 == 0 else 0)), (0, 0, rng.uniform(0, 6.28)), s_); o.hide_render = o.hide_viewport = False; o.visible_shadow = y < 14
    return src
