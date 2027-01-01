"""Look of the night version (Dec 31): soft shade under and between bodies, warm sun with cooler shade, a light edge on the heroes, blurred far trees, real bark, fresher colours.
apply() is called once after the set is built and before fogify()."""
import bpy, math, os
from rcore import lin
from mathutils import Vector
import anim
N_ = lambda nt, k: nt.nodes.new('ShaderNode' + k)
def ao(d=.6, ts=.1):
    """Light bounces a little and corners get dark."""
    e = bpy.context.scene.eevee; e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'; o = e.ray_tracing_options; o.resolution_scale = '2'; o.trace_max_roughness = 0.0; o.use_denoise = True
    e.fast_gi_method = 'GLOBAL_ILLUMINATION'; e.fast_gi_resolution = '2'; e.fast_gi_ray_count = 2; e.fast_gi_step_count = 6; e.fast_gi_distance = d; e.fast_gi_thickness_near = .12; e.fast_gi_bias = .05
def lights(k=1.24, f=1.05, col='#ffe6b6', fc='#dfe8ff'):
    K, F = bpy.data.objects['keysun'].data, bpy.data.objects['fillsun'].data; K.energy *= k; K.color = lin(col)[:3]; K.angle = math.radians(2.0); F.energy *= f; F.color = lin(fc)[:3]
def rim(names=(('furv4', .30), ('pskin', .9), ('crocskin', .55), ('ear4', .5)), col='#ffe7a8', d=(-.35, .75, .55)):
    """Warm light edge from behind: only where the surface turns away from the lens and looks up or back."""
    for nm, amt in names:
        m = bpy.data.materials.get(nm)
        if not m or m.node_tree.nodes.get('rim'): continue
        nt = m.node_tree; L = nt.links.new; ou = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = ou.inputs[0].links[0].from_socket
        lw, pw, ge, dt, mr, mu, em, ad = [N_(nt, k) for k in ('LayerWeight', 'Math', 'NewGeometry', 'VectorMath', 'MapRange', 'Math', 'Emission', 'AddShader')]; ad.name = 'rim'
        lw.inputs[0].default_value = .35; pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L(lw.outputs['Facing'], pw.inputs[0]); dt.operation = 'DOT_PRODUCT'; n = math.sqrt(sum(q * q for q in d)); dt.inputs[1].default_value = [q / n for q in d]
        L(ge.outputs['Normal'], dt.inputs[0]); mr.inputs['From Min'].default_value = .05; mr.inputs['From Max'].default_value = .8; L(dt.outputs['Value'], mr.inputs['Value']); mu.operation = 'MULTIPLY'; L(pw.outputs[0], mu.inputs[0]); L(mr.outputs[0], mu.inputs[1])
        m2 = N_(nt, 'Math'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = amt; L(mu.outputs[0], m2.inputs[0]); em.inputs['Color'].default_value = lin(col); L(m2.outputs[0], em.inputs['Strength']); L(src, ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], ou.inputs[0])
def bark(nm='bark6', along=(1, 1, .20), co='Object', sc=8.5):
    """Long plates with dark cracks, moss on the shady side; the shape stays the same, so paws still sit right."""
    m = bpy.data.materials.get(nm)
    if not m or m.node_tree.nodes.get('plates'): return
    nt = m.node_tree; L = nt.links.new; b = nt.nodes['Principled BSDF']; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); [nt.links.remove(l) for l in list(b.inputs['Normal'].links)]
    tc, mp, nz, wv, vo, r1, sm, r2, mx, mo, bp, h, r3 = [N_(nt, k) for k in ('TexCoord', 'Mapping', 'TexNoise', 'Mix', 'TexVoronoi', 'MapRange', 'TexNoise', 'MapRange', 'Mix', 'Mix', 'Bump', 'Math', 'MapRange')]; vo.name = 'plates'
    mp.inputs['Scale'].default_value = along; L(tc.outputs[co], mp.inputs[0]); nz.inputs['Scale'].default_value = 5; nz.inputs['Detail'].default_value = 3; L(mp.outputs[0], nz.inputs['Vector']); wv.data_type = 'VECTOR'; wv.inputs[0].default_value = .10; L(mp.outputs[0], wv.inputs[4]); L(nz.outputs['Color'], wv.inputs[5])
    vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = sc; L(wv.outputs[1], vo.inputs['Vector']); r1.interpolation_type = 'SMOOTHSTEP'; r1.inputs['From Min'].default_value = .0; r1.inputs['From Max'].default_value = .16; L(vo.outputs['Distance'], r1.inputs['Value'])
    sm.inputs['Scale'].default_value = 42; sm.inputs['Detail'].default_value = 5; sm.inputs['Roughness'].default_value = .65; L(mp.outputs[0], sm.inputs['Vector'])
    mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(at.outputs['Color'], mx.inputs[6]); r2.inputs['To Min'].default_value = .30; r2.inputs['To Max'].default_value = 1.06; L(r1.outputs[0], r2.inputs['Value'])
    r3.inputs['From Min'].default_value = .3; r3.inputs['From Max'].default_value = .7; r3.inputs['To Min'].default_value = .78; r3.inputs['To Max'].default_value = 1.18; L(sm.outputs['Fac'], r3.inputs['Value']); h.operation = 'MULTIPLY'; L(r2.outputs[0], h.inputs[0]); L(r3.outputs[0], h.inputs[1]); L(h.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    ad = N_(nt, 'Math'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .22; L(sm.outputs['Fac'], ad.inputs[0]); L(r1.outputs[0], ad.inputs[2]); L(ad.outputs[0], bp.inputs['Height']); bp.inputs['Strength'].default_value = .85; bp.inputs['Distance'].default_value = .022; L(bp.outputs[0], b.inputs['Normal'])
def branch(): bark('bark6b', (6.2 * .22, 1.3 * 1.6, 1.0 * 1.6), 'Generated', 11)
def ground(nm='ground_v'):
    """Crumbs of earth and little stones instead of a soft brown stain."""
    m = bpy.data.materials.get(nm)
    if not m or m.node_tree.nodes.get('crumb'): return
    nt = m.node_tree; L = nt.links.new; b = nt.nodes['Principled BSDF']; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); [nt.links.remove(l) for l in list(b.inputs['Normal'].links)]
    tc, vo, nz, r, r2, mu, mx, bp = [N_(nt, k) for k in ('TexCoord', 'TexVoronoi', 'TexNoise', 'MapRange', 'MapRange', 'Math', 'Mix', 'Bump')]; vo.name = 'crumb'; vo.inputs['Scale'].default_value = 13; nz.inputs['Scale'].default_value = 5; nz.inputs['Detail'].default_value = 6
    L(tc.outputs['Object'], vo.inputs['Vector']); L(tc.outputs['Object'], nz.inputs['Vector']); r.inputs['From Min'].default_value = .1; r.inputs['From Max'].default_value = .75; r.inputs['To Min'].default_value = 1.12; r.inputs['To Max'].default_value = .72; L(vo.outputs['Distance'], r.inputs['Value'])
    r2.inputs['From Min'].default_value = .3; r2.inputs['From Max'].default_value = .7; r2.inputs['To Min'].default_value = .82; r2.inputs['To Max'].default_value = 1.14; L(nz.outputs['Fac'], r2.inputs['Value']); mu.operation = 'MULTIPLY'; L(r.outputs[0], mu.inputs[0]); L(r2.outputs[0], mu.inputs[1])
    mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(at.outputs['Color'], mx.inputs[6]); L(mu.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color']); L(mu.outputs[0], bp.inputs['Height']); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .03; L(bp.outputs[0], b.inputs['Normal'])
def blur(stop=1.6):
    c = bpy.data.objects['cam'].data; c.dof.use_dof = True; c.dof.aperture_fstop = stop; bpy.context.scene.eevee.bokeh_max_size = 60; return c
def focus(d):
    q = bpy.data.objects['cam'].data.dof; q.focus_distance = max(.3, d); q.aperture_fstop = 1.6 * max(1, (2.0 / max(.3, d)) ** 1.6)          # very close pictures stay sharp from nose to tail
def colour(sat=1.12, expo=0.0, look='AgX - Medium High Contrast'):
    sc = bpy.context.scene; hs = next(n for n in sc.node_tree.nodes if n.type == 'HUE_SAT'); hs.inputs['Saturation'].default_value = sat; sc.view_settings.look = look; sc.view_settings.exposure += expo
def haze(a=5.0, b=34.0, amt=.66):
    """Far trees fade into soft warm air, so the heroes stand out. Before fogify()."""
    bpy.context.scene['fog'] = (a, b, amt)
def stone():
    """Boulders with small dents and grain."""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.name.startswith(('rock', 'stone', 'boulder', 'moss', 'shell')) or m.node_tree.nodes.get('grain'): continue
        nt = m.node_tree; L = nt.links.new; b = nt.nodes.get('Principled BSDF')
        if not b: continue
        tc, n1, bp = [N_(nt, k) for k in ('TexCoord', 'TexNoise', 'Bump')]; n1.name = 'grain'; n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = .62; L(tc.outputs['Object'], n1.inputs['Vector']); [nt.links.remove(l) for l in list(b.inputs['Normal'].links)]
        L(n1.outputs['Fac'], bp.inputs['Height']); bp.inputs['Strength'].default_value = .75; bp.inputs['Distance'].default_value = .05; L(bp.outputs[0], b.inputs['Normal']); print('STONE', m.name)
def auto():
    """Sharp on the hero's eyes when they are in the picture, else on the spot the camera looks at."""
    P, L = Vector(anim.CAMNOW[0]), Vector(anim.CAMNOW[1]); d = (L - P).length; ax = (L - P).normalized(); best = d
    for n in ('fx_h', 'mi_h', 'dg_h', 'br_h'):
        o = bpy.data.objects.get(n)
        if not o: continue
        q = o.matrix_world.translation - P
        if q.length < 12 and q.normalized().dot(ax) > .86: best = q.dot(ax)
    focus(best)

def mood():
    """Sunny air: warm light mist low, clear blue high. Before the set is built."""
    import river; river.MOOD['forest'].update(sky=[(-.10, '#cfd98e'), (.03, '#fff4c6'), (.18, '#e2f2c6'), (.45, '#8fd2e8'), (.85, '#3c9be0')])
def before(): rim(); bark(); branch(); ground(); haze(); stone()
def after():
    ao(); lights(); blur(); colour()
