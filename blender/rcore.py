"""Realistic-ish core: scene setup (EEVEE Next + AgX + compositor grade), PBR materials, mesh helpers, keys, camera."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix, noise

FPS = 24
D = bpy.data
R = math.radians


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, 1.0)


# ------------------------------------------------------------------ scene
def reset(res=1.0, samples=16):
    for o in list(D.objects):
        D.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = int(1920 * res)
    sc.render.resolution_y = int(1080 * res)
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    ee.shadow_ray_count = 2
    ee.shadow_step_count = 6
    ee.use_raytracing = False
    try:
        ee.use_volumetric_shadows = False
        ee.volumetric_samples = 32
    except Exception:
        pass
    sc.render.film_transparent = False
    vs = sc.view_settings
    try:
        vs.view_transform = 'AgX'
        vs.look = 'AgX - Medium High Contrast'
    except Exception:
        vs.view_transform = 'Filmic'
        vs.look = 'Medium High Contrast'
    vs.exposure = 0.0
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 30
    sc.frame_start = 0
    return sc


def grade(fog='#a9b4bd', mist_start=25, mist_depth=220, fog_amt=0.75, glare=True, vignette=0.0,
          lift=(1.0, 1.0, 1.0), gain=(1.0, 1.0, 1.0), sat=1.05):
    """Compositor: mist haze, glare, colour balance, vignette."""
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    vl.use_pass_environment = True
    sc.render.film_transparent = True
    w = sc.world
    if w:
        w.mist_settings.start = mist_start
        w.mist_settings.depth = mist_depth
        w.mist_settings.falloff = 'QUADRATIC'
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    rl = N('CompositorNodeRLayers')
    out = N('CompositorNodeComposite')
    # haze
    fogc = N('CompositorNodeRGB')
    fogc.outputs[0].default_value = lin(fog)
    mm = N('CompositorNodeMath')
    mm.operation = 'MULTIPLY'
    mm.inputs[1].default_value = fog_amt
    L(rl.outputs['Mist'], mm.inputs[0])
    # fog only where geometry: fac = mist*amt*alpha ; premultiplied fog colour
    ma = N('CompositorNodeMath')
    ma.operation = 'MULTIPLY'
    L(mm.outputs[0], ma.inputs[0])
    ma.inputs[1].default_value = 1.0
    fogp = N('CompositorNodeMixRGB')
    fogp.blend_type = 'MULTIPLY'
    fogp.inputs[0].default_value = 1.0
    L(fogc.outputs[0], fogp.inputs[1])
    L(rl.outputs['Alpha'], fogp.inputs[2])
    mix = N('CompositorNodeMixRGB')
    L(ma.outputs[0], mix.inputs[0])
    L(rl.outputs['Image'], mix.inputs[1])
    L(fogp.outputs[0], mix.inputs[2])
    sa = N('CompositorNodeSetAlpha')
    sa.mode = 'REPLACE_ALPHA'
    L(mix.outputs[0], sa.inputs['Image'])
    L(rl.outputs['Alpha'], sa.inputs['Alpha'])
    ao = N('CompositorNodeAlphaOver')
    ao.use_premultiply = False
    ao.premul = 1.0
    L(rl.outputs['Env'] if 'Env' in rl.outputs else rl.outputs['Environment'], ao.inputs[1])
    L(sa.outputs[0], ao.inputs[2])
    cur = ao.outputs[0]
    if glare:
        g = N('CompositorNodeGlare')
        g.glare_type = 'FOG_GLOW'
        g.quality = 'MEDIUM'
        g.threshold = 0.85
        g.size = 7
        g.mix = -0.75
        L(cur, g.inputs[0])
        cur = g.outputs[0]
    cb = N('CompositorNodeColorBalance')
    cb.correction_method = 'LIFT_GAMMA_GAIN'
    cb.lift = lift
    cb.gain = gain
    L(cur, cb.inputs[1])
    cur = cb.outputs[0]
    hs = N('CompositorNodeHueSat')
    hs.inputs['Saturation'].default_value = sat
    L(cur, hs.inputs['Image'])
    cur = hs.outputs[0]
    if vignette:
        el = N('CompositorNodeEllipseMask')
        el.width = 0.95
        el.height = 0.92
        bl = N('CompositorNodeBlur')
        bl.filter_type = 'FAST_GAUSS'
        bl.use_relative = True
        bl.factor_x = 0.35
        bl.factor_y = 0.35
        L(el.outputs[0], bl.inputs[0])
        mr = N('CompositorNodeMapRange')
        mr.inputs['To Min'].default_value = 1 - vignette
        L(bl.outputs[0], mr.inputs[0])
        vm = N('CompositorNodeMixRGB')
        vm.blend_type = 'MULTIPLY'
        vm.inputs[0].default_value = 1.0
        L(cur, vm.inputs[1])
        L(mr.outputs[0], vm.inputs[2])
        cur = vm.outputs[0]
    L(cur, out.inputs[0])


def world(top='#6b9bd6', horizon='#d8dfe2', strength=0.9, sun_dir=None, sun_col='#fff2d6', sun_size=0.03, sun_glow=6.0,
          ground='#4a4436'):
    """Gradient sky with a sun disc / glow, also used as ambient light."""
    w = D.worlds.new('world')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputWorld')
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Generated'], sep.inputs[0])
    # Generated for world = view direction; z in [-1,1]
    ramp = N('ShaderNodeValToRGB')
    set_ramp(ramp.color_ramp, [(0.46, ground), (0.5, horizon), (0.6, top)])
    # z -> 0..1
    mr = N('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -1
    mr.inputs['From Max'].default_value = 1
    L(sep.outputs['Z'], mr.inputs['Value'])
    L(mr.outputs[0], ramp.inputs['Fac'])
    col = ramp.outputs['Color']
    if sun_dir is not None:
        sd = Vector(sun_dir).normalized()
        dot = N('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = tuple(sd)
        L(tc.outputs['Generated'], dot.inputs[0])
        # disc
        disc = N('ShaderNodeMapRange')
        disc.inputs['From Min'].default_value = 1 - sun_size * 0.02
        disc.inputs['From Max'].default_value = 1 - sun_size * 0.012
        L(dot.outputs['Value'], disc.inputs['Value'])
        glow = N('ShaderNodeMath')
        glow.operation = 'POWER'
        clamp = N('ShaderNodeMath')
        clamp.operation = 'MAXIMUM'
        clamp.inputs[1].default_value = 0.0
        L(dot.outputs['Value'], clamp.inputs[0])
        L(clamp.outputs[0], glow.inputs[0])
        glow.inputs[1].default_value = 40.0
        g2 = N('ShaderNodeMath')
        g2.operation = 'MULTIPLY'
        g2.inputs[1].default_value = 0.6
        L(glow.outputs[0], g2.inputs[0])
        add = N('ShaderNodeMath')
        add.operation = 'ADD'
        d2 = N('ShaderNodeMath')
        d2.operation = 'MULTIPLY'
        d2.inputs[1].default_value = sun_glow
        L(disc.outputs[0], d2.inputs[0])
        L(d2.outputs[0], add.inputs[0])
        L(g2.outputs[0], add.inputs[1])
        sc_ = N('ShaderNodeMixRGB')
        sc_.blend_type = 'ADD'
        L(add.outputs[0], sc_.inputs[0])
        L(col, sc_.inputs[1])
        sc_.inputs[2].default_value = lin(sun_col)
        col = sc_.outputs[0]
    bg = N('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    L(col, bg.inputs['Color'])
    L(bg.outputs[0], out.inputs[0])
    return w


def sun(az=-35, el=35, strength=4.0, color='#fff1d8', angle=1.5):
    ld = D.lights.new('sun', 'SUN')
    ld.energy = strength
    ld.color = lin(color)[:3]
    ld.angle = math.radians(angle)
    o = D.objects.new('sun', ld)
    link(o)
    o.rotation_euler = Euler((math.radians(90 - el), 0, math.radians(az)), 'XYZ')
    return o


def sun_vec(az, el):
    """direction TO the sun for world()"""
    a, e = math.radians(az), math.radians(el)
    # sun light points along -Z rotated; direction to sun is opposite of light dir
    v = Euler((math.radians(90 - el), 0, a), 'XYZ').to_matrix() @ Vector((0, 0, 1))
    return tuple(v)


def fill(az, el, strength=1.2, color='#cfd8ff'):
    """Shadowless soft fill sun."""
    o = sun(az, el, strength, color, 10.0)
    o.data.use_shadow = False
    return o


def exposure(v):
    bpy.context.scene.view_settings.exposure = v


def wpos(o):
    bpy.context.view_layer.update()
    o = D.objects[o] if isinstance(o, str) else o
    return o.matrix_world.translation.copy()


def bbox(objs):
    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)))
            mx = Vector((max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)))
    return mn, mx


def point(name, loc, color='#ffffff', energy=500, radius=0.5):
    ld = D.lights.new(name, 'POINT')
    ld.energy = energy
    ld.color = lin(color)[:3]
    ld.shadow_soft_size = radius
    o = D.objects.new(name, ld)
    link(o)
    o.location = loc
    return o


def spot(name, loc, target, color='#ffffff', energy=2000, size=40, blend=0.5, radius=0.3):
    ld = D.lights.new(name, 'SPOT')
    ld.energy = energy
    ld.color = lin(color)[:3]
    ld.spot_size = math.radians(size)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    o = D.objects.new(name, ld)
    link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


# ------------------------------------------------------------------ materials
_M = {}


def set_ramp(cr, stops):
    """stops: [(pos, hex), ...] -> exact colour ramp."""
    els = cr.elements
    while len(els) > len(stops):
        els.remove(els[-1])
    while len(els) < len(stops):
        els.new(0.5)
    for e, (p, c) in zip(sorted(els, key=lambda e: e.position), stops):
        pass
    # assign by index after forcing positions apart
    for i, (p, c) in enumerate(stops):
        els[i].position = p
    for e, (p, c) in zip(sorted(els, key=lambda e: e.position), sorted(stops, key=lambda t: t[0])):
        e.color = lin(c) if isinstance(c, str) else c


def _nt(name):
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new, nt.links.new


def pbr(name, color, rough=0.6, metal=0.0, spec=0.4, emit=None, emit_s=0.0, alpha=None):
    key_ = ('pbr', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = lin(color) if isinstance(color, str) else color
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = emit_s
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    L(b.outputs[0], out.inputs[0])
    _M[key_] = m
    return m


def emission(name, color, strength=5.0):
    key_ = ('em', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    e = N('ShaderNodeEmission')
    e.inputs['Color'].default_value = lin(color)
    e.inputs['Strength'].default_value = strength
    L(e.outputs[0], out.inputs[0])
    _M[key_] = m
    return m


def skin_mat(name, back='#3f3a2c', mid='#6e6146', belly='#a3967a', z0=0.9, z1=2.9, scale=1.0, mottle='#2f2a20',
             pattern=None, rough=0.62, bump=0.5):
    """Reptile skin: world-height gradient (dark back, light belly), mottling, pebbly scale bump + wrinkles.
    pattern: optional (color, mix_value) bright display colouring driven by the node 'pattern_mix' (animatable)."""
    key_ = ('skin', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.35
    b.inputs['Subsurface Weight'].default_value = 0.04
    b.inputs['Subsurface Radius'].default_value = (0.3, 0.15, 0.08)
    geo = N('ShaderNodeNewGeometry')
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    L(geo.outputs['Position'], sep.inputs[0])
    mr = N('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = z0
    mr.inputs['From Max'].default_value = z1
    L(sep.outputs['Z'], mr.inputs['Value'])
    ramp = N('ShaderNodeValToRGB')
    set_ramp(ramp.color_ramp, [(0.0, belly), (0.45, mid), (0.9, back)])
    L(mr.outputs[0], ramp.inputs['Fac'])
    # mottling
    nz = N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.6 / scale
    nz.inputs['Detail'].default_value = 6
    nz.inputs['Roughness'].default_value = 0.6
    L(tc.outputs['Object'], nz.inputs['Vector'])
    mrn = N('ShaderNodeMapRange')
    mrn.inputs['From Min'].default_value = 0.45
    mrn.inputs['From Max'].default_value = 0.7
    mrn.inputs['To Max'].default_value = 0.55
    L(nz.outputs['Fac'], mrn.inputs['Value'])
    mx = N('ShaderNodeMixRGB')
    L(mrn.outputs[0], mx.inputs[0])
    L(ramp.outputs['Color'], mx.inputs[1])
    mx.inputs[2].default_value = lin(mottle)
    col = mx.outputs[0]
    # scales: voronoi crevices darken
    vor = N('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 9.0 / scale
    L(tc.outputs['Object'], vor.inputs['Vector'])
    crev = N('ShaderNodeMapRange')
    crev.inputs['From Min'].default_value = 0.0
    crev.inputs['From Max'].default_value = 0.12
    L(vor.outputs['Distance'], crev.inputs['Value'])
    dk = N('ShaderNodeMixRGB')
    dk.blend_type = 'MULTIPLY'
    inv = N('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    L(crev.outputs[0], inv.inputs[1])
    inv2 = N('ShaderNodeMath')
    inv2.operation = 'MULTIPLY'
    inv2.inputs[1].default_value = 0.45
    L(inv.outputs[0], inv2.inputs[0])
    L(inv2.outputs[0], dk.inputs[0])
    L(col, dk.inputs[1])
    dk.inputs[2].default_value = (0.35, 0.33, 0.3, 1)
    col = dk.outputs[0]
    if pattern:
        pc, pv = pattern
        # bold stripes / eyespots (object space), mixed in by animatable value node
        pv_node = N('ShaderNodeValue')
        pv_node.name = 'pattern_mix'
        pv_node.outputs[0].default_value = pv
        wv = N('ShaderNodeTexWave')
        wv.wave_type = 'RINGS'
        wv.inputs['Scale'].default_value = 1.3 / scale
        wv.inputs['Distortion'].default_value = 3.0
        wv.inputs['Detail'].default_value = 2
        L(tc.outputs['Object'], wv.inputs['Vector'])
        pr = N('ShaderNodeValToRGB')
        pr.color_ramp.elements[0].position = 0.45
        pr.color_ramp.elements[0].color = lin(pc[0])
        pr.color_ramp.elements[1].position = 0.6
        pr.color_ramp.elements[1].color = lin(pc[1])
        L(wv.outputs['Fac'], pr.inputs['Fac'])
        pm = N('ShaderNodeMixRGB')
        L(pv_node.outputs[0], pm.inputs[0])
        L(col, pm.inputs[1])
        L(pr.outputs['Color'], pm.inputs[2])
        col = pm.outputs[0]
    L(col, b.inputs['Base Color'])
    # bump: scales + wrinkles + fine
    bm1 = N('ShaderNodeBump')
    bm1.inputs['Strength'].default_value = 0.45 * bump
    bm1.inputs['Distance'].default_value = 0.02 * scale
    L(crev.outputs[0], bm1.inputs['Height'])
    nz2 = N('ShaderNodeTexNoise')
    nz2.inputs['Scale'].default_value = 3.5 / scale
    nz2.inputs['Detail'].default_value = 8
    nz2.inputs['Roughness'].default_value = 0.7
    L(tc.outputs['Object'], nz2.inputs['Vector'])
    bm2 = N('ShaderNodeBump')
    bm2.inputs['Strength'].default_value = 0.35 * bump
    bm2.inputs['Distance'].default_value = 0.05 * scale
    L(nz2.outputs['Fac'], bm2.inputs['Height'])
    L(bm1.outputs['Normal'], bm2.inputs['Normal'])
    L(bm2.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0])
    _M[key_] = m
    return m


def horn_mat(name='horn', base='#cbbd9c', tip='#3b3326', axis='X', rough=0.45):
    """Keratin: light base -> dark tip along object's Generated axis, fine streak bump."""
    key_ = ('horn', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.5
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Generated'], sep.inputs[0])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin(base)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[1].color = lin(tip)
    L(sep.outputs[axis], ramp.inputs['Fac'])
    wv = N('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 18
    wv.inputs['Distortion'].default_value = 6
    wv.inputs['Detail'].default_value = 4
    L(tc.outputs['Object'], wv.inputs['Vector'])
    mx = N('ShaderNodeMixRGB')
    mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 0.25
    L(ramp.outputs['Color'], mx.inputs[1])
    L(wv.outputs['Color'], mx.inputs[2])
    L(mx.outputs[0], b.inputs['Base Color'])
    bm = N('ShaderNodeBump')
    bm.inputs['Strength'].default_value = 0.25
    L(wv.outputs['Fac'], bm.inputs['Height'])
    L(bm.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0])
    _M[key_] = m
    return m


def bone_mat(name='bone', color='#c9b89a', dark='#6b5a42', rough=0.75):
    """Fossil bone: mottled tan/brown with pitting."""
    key_ = ('bone', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    tc = N('ShaderNodeTexCoord')
    nz = N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3
    nz.inputs['Detail'].default_value = 8
    L(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = lin(dark)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = lin(color)
    L(nz.outputs['Fac'], ramp.inputs['Fac'])
    L(ramp.outputs['Color'], b.inputs['Base Color'])
    vor = N('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 40
    L(tc.outputs['Object'], vor.inputs['Vector'])
    bm = N('ShaderNodeBump')
    bm.inputs['Strength'].default_value = 0.35
    L(vor.outputs['Distance'], bm.inputs['Height'])
    L(bm.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0])
    _M[key_] = m
    return m


def ground_mat(name='ground', dirt='#6b5a42', grass='#4f5a2e', dry='#8a7a55', scale=1.0, wet=False):
    key_ = ('ground', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.35 if wet else 0.9
    tc = N('ShaderNodeTexCoord')
    nz = N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.08 / scale
    nz.inputs['Detail'].default_value = 8
    nz.inputs['Roughness'].default_value = 0.65
    L(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    set_ramp(ramp.color_ramp, [(0.42, dirt), (0.52, dry), (0.6, grass)])
    L(nz.outputs['Fac'], ramp.inputs['Fac'])
    nz2 = N('ShaderNodeTexNoise')
    nz2.inputs['Scale'].default_value = 2.5 / scale
    nz2.inputs['Detail'].default_value = 10
    L(tc.outputs['Object'], nz2.inputs['Vector'])
    mx = N('ShaderNodeMixRGB')
    mx.blend_type = 'OVERLAY'
    mx.inputs[0].default_value = 0.5
    L(ramp.outputs['Color'], mx.inputs[1])
    L(nz2.outputs['Color'], mx.inputs[2])
    L(mx.outputs[0], b.inputs['Base Color'])
    vor = N('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 6 / scale
    L(tc.outputs['Object'], vor.inputs['Vector'])
    bm = N('ShaderNodeBump')
    bm.inputs['Strength'].default_value = 0.5
    bm.inputs['Distance'].default_value = 0.1
    L(vor.outputs['Distance'], bm.inputs['Height'])
    bm2 = N('ShaderNodeBump')
    bm2.inputs['Strength'].default_value = 0.4
    L(nz2.outputs['Fac'], bm2.inputs['Height'])
    L(bm.outputs['Normal'], bm2.inputs['Normal'])
    L(bm2.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0])
    _M[key_] = m
    return m


def leaf_mat(name, color, color2=None, rough=0.55, trans=0.25):
    key_ = ('leaf', name)
    if key_ in _M:
        return _M[key_]
    m, nt, N, L = _nt(name)
    out = N('ShaderNodeOutputMaterial')
    b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.4
    tc = N('ShaderNodeTexCoord')
    nz = N('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.2
    L(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin(color)
    ramp.color_ramp.elements[1].color = lin(color2 or color)
    L(nz.outputs['Fac'], ramp.inputs['Fac'])
    L(ramp.outputs['Color'], b.inputs['Base Color'])
    nzb = N('ShaderNodeTexNoise')
    nzb.inputs['Scale'].default_value = 14
    nzb.inputs['Detail'].default_value = 4
    L(tc.outputs['Object'], nzb.inputs['Vector'])
    bmp = N('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = 0.6
    L(nzb.outputs['Fac'], bmp.inputs['Height'])
    L(bmp.outputs['Normal'], b.inputs['Normal'])
    try:
        b.inputs['Transmission Weight'].default_value = 0.0
        b.inputs['Subsurface Weight'].default_value = trans
        b.inputs['Subsurface Radius'].default_value = (0.1, 0.3, 0.05)
    except Exception:
        pass
    L(b.outputs[0], out.inputs[0])
    m.use_backface_culling = False
    _M[key_] = m
    return m


# ------------------------------------------------------------------ objects
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = D.objects.new(name, None)
    o.empty_display_size = 0.2
    o.location = loc
    o.rotation_euler = rot
    link(o, parent)
    return o


def mesh_obj(name, bm, mat=None, parent=None, loc=(0, 0, 0), smooth=True, rot=(0, 0, 0)):
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = D.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    link(o, parent)
    return o


def inst(src, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None):
    """Linked duplicate (shares mesh)."""
    o = D.objects.new(name, src.data)
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    link(o, parent)
    return o


def sphere(name, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, seg=24, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    return mesh_obj(name, bm, mat, parent, loc, True, rot)


def cone(name, r1, r2, h, loc=(0, 0, 0), mat=None, parent=None, seg=16, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    return mesh_obj(name, bm, mat, parent, loc, smooth, rot)


def box(name, size, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return mesh_obj(name, bm, mat, parent, loc, False, rot)


def skin(name, pts, radii, mat, parent=None, edges=None, loc=(0, 0, 0), sub=2, apply=True):
    """Organic tube through points; radius r or (rx, ry). Applied to a real mesh (so displacement-free and fast)."""
    me = D.meshes.new(name)
    if edges is None:
        edges = [(i, i + 1) for i in range(len(pts) - 1)]
    me.from_pydata([tuple(p) for p in pts], edges, [])
    o = D.objects.new(name, me)
    o.location = loc
    link(o, parent)
    sk = o.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, r in enumerate(radii):
        r = (r, r) if not isinstance(r, (tuple, list)) else r
        o.data.skin_vertices[0].data[i].radius = r
    o.data.skin_vertices[0].data[0].use_root = True
    ss = o.modifiers.new('sub', 'SUBSURF')
    ss.levels = sub
    ss.render_levels = sub
    me.materials.append(mat)
    if apply:
        dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg)
        nm = bpy.data.meshes.new_from_object(ev)
        o.modifiers.clear()
        o.data = nm
        for p in nm.polygons:
            p.use_smooth = True
    return o


def tube(name, path, radii, mat, parent=None, seg=12, loc=(0, 0, 0), rot=(0, 0, 0), cap=True, side=None):
    """Tapered tube along explicit points (horns, ribs, fronds). path in local coords; Generated X ~ along path."""
    bm = bmesh.new()
    rings = []
    pts = [Vector(p) for p in path]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector(side) if side else Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))      # side: one fixed axis, so the rings never twist
        n1 = t.cross(up).normalized()
        n2 = t.cross(n1).normalized()
        r = radii[i]
        r = (r, r) if not isinstance(r, (tuple, list)) else r
        ring = [bm.verts.new(p + n1 * math.cos(a) * r[0] + n2 * math.sin(a) * r[1])
                for a in [k / seg * math.tau for k in range(seg)]]
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if cap:
        bm.faces.new(list(reversed(rings[0])))
        tip = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.001)
        for k in range(seg):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % seg], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, mat, parent, loc, True, rot)


def catmull(pts, n_per=6):
    """Catmull-Rom resample through pts (list of tuples) -> list of Vectors, and parameter t per point."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n_per):
            t = k / n_per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return out


def _interp_r(radii, n_per):
    R_ = [(r, r) if not isinstance(r, (tuple, list)) else r for r in radii]
    out = []
    for i in range(len(R_) - 1):
        for k in range(n_per):
            t = k / n_per
            t = t * t * (3 - 2 * t)
            out.append((R_[i][0] * (1 - t) + R_[i + 1][0] * t, R_[i][1] * (1 - t) + R_[i + 1][1] * t))
    out.append(R_[-1])
    return out


def limb(name, pts, radii, mat, parent=None, seg=20, n_per=6, loc=(0, 0, 0), caps=(True, True), up=(0, 0, 1)):
    """Smooth organic tube: Catmull-Rom path, radii (side, up) per control point, rounded end caps. Exact size."""
    path = catmull(pts, n_per)
    rads = _interp_r(radii, n_per)
    upv = Vector(up)
    # rounded caps: extend with shrinking rings
    def cap_rings(p, t, r, sign):
        rings = []
        for k in (1, 2, 3, 4):
            a = k / 4 * (math.pi / 2)
            rings.append((p + t * sign * math.sin(a) * min(r) * 0.9, (r[0] * math.cos(a) + 1e-3, r[1] * math.cos(a) + 1e-3)))
        return rings
    tans = []
    for i in range(len(path)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        tans.append(t.normalized() if t.length > 1e-6 else Vector((1, 0, 0)))
    seq = [(p, r, t) for p, r, t in zip(path, rads, tans)]
    if caps[0]:
        seq = [(p, r, tans[0]) for p, r in reversed(cap_rings(path[0], tans[0], rads[0], -1))] + seq
    if caps[1]:
        seq = seq + [(p, r, tans[-1]) for p, r in cap_rings(path[-1], tans[-1], rads[-1], 1)]
    bm = bmesh.new()
    rings = []
    for p, r, t in seq:
        u = upv if abs(t.dot(upv)) < 0.95 else Vector((1, 0, 0))
        side = t.cross(u).normalized()
        up2 = side.cross(t).normalized()
        ring = [bm.verts.new(p + side * math.cos(a) * r[0] + up2 * math.sin(a) * r[1]) for a in [k / seg * math.tau for k in range(seg)]]
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, mat, parent, loc, True)


def curve_pts(p0, p1, bend=(0, 0, 0), n=10):
    """Quadratic curve from p0 to p1 bulging by bend at the middle."""
    p0, p1, b = Vector(p0), Vector(p1), Vector(bend)
    c = (p0 + p1) / 2 + b
    return [((1 - t) ** 2) * p0 + 2 * (1 - t) * t * c + t * t * p1 for t in [i / (n - 1) for i in range(n)]]


def displace_mesh(o, amt=0.1, scale=1.0, seed=0):
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    for v in o.data.vertices:
        n = noise.noise(v.co * scale + off)
        v.co += v.normal * n * amt


# ------------------------------------------------------------------ animation
def key(o, path, f, val=None, ip='BEZIER', idx=-1):
    if val is not None:
        if idx >= 0:
            getattr(o, path)[idx] = val
        else:
            cur = getattr(o, path)
            if hasattr(cur, '__len__') and isinstance(val, (int, float)):
                setattr(o, path, [val] * len(cur))
            else:
                setattr(o, path, val)
    o.keyframe_insert(path, frame=f, index=idx)
    ad = o.animation_data if not isinstance(o, bpy.types.NodeSocket) else None
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - f) < 1e-3:
                        kp.interpolation = ip
    return o


def keyv(sock, f, val, ip='BEZIER'):
    """Keyframe a node socket default_value (materials)."""
    sock.default_value = val
    sock.keyframe_insert('default_value', frame=f)


def vis(o, on, off=None):
    for x in [o] + list(o.children_recursive):
        x.hide_render = True
        x.keyframe_insert('hide_render', frame=0)
        x.hide_render = False
        x.keyframe_insert('hide_render', frame=on)
        if off is not None:
            x.hide_render = True
            x.keyframe_insert('hide_render', frame=off)
        if x.animation_data and x.animation_data.action:
            for fc in x.animation_data.action.fcurves:
                if fc.data_path == 'hide_render':
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'CONSTANT'


def wobble(o, path, idx, amp, period, phase=0.0):
    """Add a sine-ish noise modifier on an existing or new fcurve (wind sway)."""
    if not o.animation_data or not o.animation_data.action or not o.animation_data.action.fcurves.find(path, index=idx):
        o.keyframe_insert(path, frame=0, index=idx)
    fc = o.animation_data.action.fcurves.find(path, index=idx)
    m = fc.modifiers.new('NOISE')
    m.scale = period
    m.strength = amp
    m.phase = phase
    return fc


class Cam:
    def __init__(self, lens=35, fstop=None, focus=None):
        self.rig = empty('cam_rig')
        self.tgt = empty('cam_tgt')
        cd = D.cameras.new('cam')
        cd.lens = lens
        cd.clip_start = 0.1
        cd.clip_end = 3000
        cd.sensor_width = 36
        self.cam = D.objects.new('cam', cd)
        link(self.cam, self.rig)
        c = self.rig.constraints.new('TRACK_TO')
        c.target = self.tgt
        c.track_axis = 'TRACK_NEGATIVE_Z'
        c.up_axis = 'UP_Y'
        bpy.context.scene.camera = self.cam
        if fstop:
            cd.dof.use_dof = True
            cd.dof.aperture_fstop = fstop
            if focus is not None:
                if isinstance(focus, bpy.types.Object):
                    cd.dof.focus_object = focus
                else:
                    cd.dof.focus_distance = focus
            else:
                cd.dof.focus_object = self.tgt

    def at(self, f, pos, look, lens=None, ip='BEZIER', roll=None):
        key(self.rig, 'location', f, pos, ip)
        key(self.tgt, 'location', f, look, ip)
        if lens is not None:
            key(self.cam.data, 'lens', f, lens, ip)
        if roll is not None:
            key(self.cam, 'rotation_euler', f, (0, 0, math.radians(roll)), ip)
        return self

    def shake(self, f, amp=0.1, n=10):
        key(self.cam, 'location', f - 1, (0, 0, 0))
        for i in range(n):
            a = amp * (1 - i / n) * (1 if i % 2 == 0 else -1)
            key(self.cam, 'location', f + i, (a * 0.6, a, a * 0.3), 'LINEAR')
        key(self.cam, 'location', f + n, (0, 0, 0))

    def handheld(self, f0, f1, amp=0.03, period=40):
        key(self.cam, 'location', f0, (0, 0, 0))
        for i in range(3):
            fc = self.cam.animation_data.action.fcurves.find('location', index=i)
            m = fc.modifiers.new('NOISE')
            m.scale = period
            m.strength = amp
            m.phase = i * 10
