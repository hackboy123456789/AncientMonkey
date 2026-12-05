"""Core helpers for the Spinosaurus video: toon materials, ink outlines, keyframes, camera rig, world."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix, Quaternion

FPS = 24
D = bpy.data


# ---------------------------------------------------------------- colour
def lin(h):
    """hex -> linear RGBA"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, 1.0)


# ---------------------------------------------------------------- scene reset / render setup
def reset(res=1.0, samples=8):
    for o in list(D.objects):
        D.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = int(1920 * res)
    sc.render.resolution_y = int(1080 * res)
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_shadows = True
    sc.eevee.shadow_ray_count = 1
    sc.eevee.shadow_step_count = 4
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 30
    sc.frame_start = 0
    return sc


# ---------------------------------------------------------------- materials
_MATS = {}
SHADOW_TINT = (0.58, 0.58, 0.74, 1)
THRESH = 0.26


def toon(name, color, tex=None, shadow_tint=None, thresh=None, glow=1.0):
    """Two-tone cel material. color: hex or (hexA, hexB) with tex='stripesX' etc."""
    key = (name,)
    if key in _MATS:
        return _MATS[key]
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputMaterial')
    dif = N('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = N('ShaderNodeShaderToRGB')
    L(dif.outputs[0], s2r.inputs[0])
    ramp = N('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0, 0, 0, 1)
    cr.elements[1].position = thresh or THRESH
    cr.elements[1].color = (1, 1, 1, 1)
    L(s2r.outputs['Color'], ramp.inputs['Fac'])
    # base colour
    if tex is None:
        base = N('ShaderNodeRGB')
        base.outputs[0].default_value = lin(color)
        base_out = base.outputs[0]
    else:
        kind, scale = tex
        tc = N('ShaderNodeTexCoord')
        wave = N('ShaderNodeTexWave')
        wave.inputs['Scale'].default_value = scale
        wave.wave_type = 'BANDS'
        wave.bands_direction = {'X': 'X', 'Y': 'Y', 'Z': 'Z'}[kind[-1]]
        L(tc.outputs['Object'], wave.inputs['Vector'])
        r2 = N('ShaderNodeValToRGB')
        r2.color_ramp.interpolation = 'CONSTANT'
        r2.color_ramp.elements[0].color = lin(color[0])
        r2.color_ramp.elements[1].position = 0.55
        r2.color_ramp.elements[1].color = lin(color[1])
        L(wave.outputs['Fac'], r2.inputs['Fac'])
        base_out = r2.outputs['Color']
    mult = N('ShaderNodeMix')
    mult.data_type = 'RGBA'
    mult.blend_type = 'MULTIPLY'
    mult.inputs['Factor'].default_value = 1.0
    L(base_out, mult.inputs['A'])
    mult.inputs['B'].default_value = shadow_tint or SHADOW_TINT
    mix = N('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L(ramp.outputs['Color'], mix.inputs['Factor'])
    L(mult.outputs['Result'], mix.inputs['A'])
    L(base_out, mix.inputs['B'])
    em = N('ShaderNodeEmission')
    em.inputs['Strength'].default_value = glow
    L(mix.outputs['Result'], em.inputs['Color'])
    L(em.outputs[0], out.inputs[0])
    m.diffuse_color = lin(color if isinstance(color, str) else color[0])
    _MATS[key] = m
    return m


def flat(name, color, strength=1.0, alpha=None):
    """Unlit emission material (sky cards, eyes' black, flashes)."""
    if (name,) in _MATS:
        return _MATS[(name,)]
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(color)
    em.inputs['Strength'].default_value = strength
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = 'BLENDED'
    _MATS[(name,)] = m
    return m


def ink_mat():
    if ('INK',) in _MATS:
        return _MATS[('INK',)]
    m = flat('INK', '#0b0a0c')
    m.use_backface_culling = True
    _MATS[('INK',)] = m
    return m


# ---------------------------------------------------------------- objects
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = D.objects.new(name, None)
    o.location = loc
    o.rotation_euler = rot
    o.empty_display_size = 0.3
    return link(o, parent)


def _mesh_obj(name, bm, mat, parent=None, loc=(0, 0, 0), smooth=True):
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = D.objects.new(name, me)
    o.location = loc
    if mat is not None:
        me.materials.append(mat)
    return link(o, parent)


def outline(o, t=0.035):
    """Inverted-hull ink outline."""
    if not o.data.materials:
        return o
    o.data.materials.append(ink_mat())
    m = o.modifiers.new('ink', 'SOLIDIFY')
    m.thickness = t
    m.offset = 1.0
    m.use_flip_normals = True
    m.use_rim = False
    m.material_offset = len(o.data.materials) - 1
    return o


def sphere(name, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, ink=0.035, seg=24, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(seg // 2, 6), radius=1.0)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot).to_matrix())
    o = _mesh_obj(name, bm, mat, parent, loc)
    if ink:
        outline(o, ink)
    return o


def dome(name, r, mat, parent=None, loc=(0, 0, 0), ink=0.02):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
    o = _mesh_obj(name, bm, mat, parent, loc)
    if ink:
        outline(o, ink)
    return o


def cyl(name, r1, r2, h, loc=(0, 0, 0), mat=None, parent=None, ink=0.03, seg=16, rot=(0, 0, 0), smooth=True, base=True):
    """Cylinder/cone from z=0 to z=h (origin at the base)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    if base:
        bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot).to_matrix())
    o = _mesh_obj(name, bm, mat, parent, loc, smooth)
    if ink:
        outline(o, ink)
    return o


def box(name, size, loc=(0, 0, 0), mat=None, parent=None, ink=0.03, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = _mesh_obj(name, bm, mat, parent, loc, smooth=False)
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL')
        b.width = bevel
        b.segments = 2
    if ink:
        outline(o, ink)
    return o


def plane(name, sx, sy, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), cuts=0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=cuts + 1, y_segments=cuts + 1, size=0.5)
    bmesh.ops.scale(bm, vec=(sx, sy, 1), verts=bm.verts)
    o = _mesh_obj(name, bm, mat, parent, loc, smooth=False)
    o.rotation_euler = rot
    return o


def skin(name, pts, radii, mat, parent=None, edges=None, loc=(0, 0, 0), ink=0.04, sub=2):
    """Organic tube through points with per-point radius (r or (rx, ry))."""
    me = D.meshes.new(name)
    if edges is None:
        edges = [(i, i + 1) for i in range(len(pts) - 1)]
    me.from_pydata([tuple(p) for p in pts], edges, [])
    o = D.objects.new(name, me)
    o.location = loc
    link(o, parent)
    sk = o.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.5
    for i, r in enumerate(radii):
        r = (r, r) if not isinstance(r, (tuple, list)) else r
        o.data.skin_vertices[0].data[i].radius = r
    o.data.skin_vertices[0].data[0].use_root = True
    ss = o.modifiers.new('sub', 'SUBSURF')
    ss.levels = sub
    ss.render_levels = sub
    me.materials.append(mat)
    if ink:
        outline(o, ink)
    return o


def text_obj(name, body, size=1.0, extrude=0.15, mat=None, parent=None, loc=(0, 0, 0), ink=0.05):
    cu = D.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = 0.02
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    o = D.objects.new(name, cu)
    link(o)
    bpy.context.view_layer.objects.active = o
    for s in bpy.context.view_layer.objects:
        s.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.view_layer.objects.active
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.location = loc
    if parent:
        o.parent = parent
    if ink:
        outline(o, ink)
    return o


def tree(o):
    return [o] + list(o.children_recursive)


# ---------------------------------------------------------------- keyframes
def key(o, path, f, val=None, ip='BEZIER', idx=-1):
    """Insert a keyframe at frame f (optionally setting the value first) and set its interpolation."""
    if val is not None:
        if idx >= 0:
            getattr(o, path)[idx] = val
        else:
            cur = getattr(o, path)
            if hasattr(cur, '__len__') and not isinstance(val, (int, float)):
                setattr(o, path, val)
            elif hasattr(cur, '__len__'):
                setattr(o, path, [val] * len(cur))
            else:
                setattr(o, path, val)
    o.keyframe_insert(path, frame=f, index=idx)
    ad = o.animation_data if hasattr(o, 'animation_data') else None
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == path and (idx < 0 or fc.array_index == idx):
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - f) < 1e-3:
                        kp.interpolation = ip
    return o


def keys(o, path, seq, ip='BEZIER', idx=-1):
    for f, v in seq:
        key(o, path, f, v, ip, idx)


def vis(o, on, off=None, recursive=True):
    """Visible (render) only between frame on and off."""
    objs = tree(o) if recursive else [o]
    for x in objs:
        if on > 0:
            key(x, 'hide_render', 0, True, 'CONSTANT')
            key(x, 'hide_viewport', 0, True, 'CONSTANT')
        key(x, 'hide_render', on, False, 'CONSTANT')
        key(x, 'hide_viewport', on, False, 'CONSTANT')
        if off is not None:
            key(x, 'hide_render', off, True, 'CONSTANT')
            key(x, 'hide_viewport', off, True, 'CONSTANT')


def hide(o):
    for x in tree(o):
        x.hide_render = True
        x.hide_viewport = True


def pop(o, f, s=1.0, dur=6, from_s=0.0):
    """Scale-in with overshoot."""
    sv = o.scale.copy() if s is None else Vector((s, s, s))
    key(o, 'scale', f - 1, (from_s + 1e-4,) * 3)
    key(o, 'scale', f + dur * 0.6, tuple(x * 1.18 for x in sv))
    key(o, 'scale', f + dur, tuple(sv))


def bounce_scale(o, f, amt=0.25, dur=8):
    s = o.scale.copy()
    key(o, 'scale', f, tuple(s))
    key(o, 'scale', f + 2, (s.x * (1 + amt), s.y * (1 + amt), s.z * (1 - amt)))
    key(o, 'scale', f + 5, (s.x * (1 - amt * .4), s.y * (1 - amt * .4), s.z * (1 + amt * .4)))
    key(o, 'scale', f + dur, tuple(s))


# ---------------------------------------------------------------- camera
class Cam:
    def __init__(self, lens=35):
        self.rig = empty('cam_rig')
        self.tgt = empty('cam_tgt')
        cd = D.cameras.new('cam')
        cd.lens = lens
        cd.clip_start = 0.1
        cd.clip_end = 2000
        self.cam = D.objects.new('cam', cd)
        link(self.cam, self.rig)
        c = self.rig.constraints.new('TRACK_TO')
        c.target = self.tgt
        c.track_axis = 'TRACK_NEGATIVE_Z'
        c.up_axis = 'UP_Y'
        bpy.context.scene.camera = self.cam

    def at(self, f, pos, look, lens=None, ip='BEZIER', roll=None):
        key(self.rig, 'location', f, pos, ip)
        key(self.tgt, 'location', f, look, ip)
        if lens is not None:
            key(self.cam.data, 'lens', f, lens, ip)
        if roll is not None:
            key(self.cam, 'rotation_euler', f, (0, 0, math.radians(roll)), ip)
        return self

    def cut(self, f, pos, look, lens=None, roll=None):
        """Hard cut: hold previous until f-1, jump at f."""
        return self.at(f, pos, look, lens, 'BEZIER', roll)

    def shake(self, f, amp=0.15, n=8):
        key(self.cam, 'location', f - 1, (0, 0, 0))
        for i in range(n):
            a = amp * (1 - i / n) * (1 if i % 2 == 0 else -1)
            key(self.cam, 'location', f + i, (a * 0.7, a, 0), 'LINEAR')
        key(self.cam, 'location', f + n, (0, 0, 0))


def finish_cuts(cam, cut_frames):
    """Make camera keys step at the given frames (hard cuts)."""
    for o in (cam.rig, cam.tgt, cam.cam.data, cam.cam):
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                if any(abs(kp.co.x - (cf - 1)) < 1e-3 for cf in cut_frames):
                    kp.interpolation = 'CONSTANT'


# ---------------------------------------------------------------- world / light
def sky(top='#3e7fd2', horizon='#b8d0ec', ambient=0.16, ground=None):
    w = D.worlds.new('sky')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputWorld')
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Generated'], sep.inputs[0])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin(horizon)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = lin(top)
    L(sep.outputs['Z'], ramp.inputs['Fac'])
    bg_cam = N('ShaderNodeBackground')
    L(ramp.outputs['Color'], bg_cam.inputs['Color'])
    bg_amb = N('ShaderNodeBackground')
    bg_amb.inputs['Color'].default_value = (ambient, ambient, ambient * 1.1, 1)
    lp = N('ShaderNodeLightPath')
    mx = N('ShaderNodeMixShader')
    L(lp.outputs['Is Camera Ray'], mx.inputs[0])
    L(bg_amb.outputs[0], mx.inputs[1])
    L(bg_cam.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    return w


def sun(az=-35, el=45, strength=3.2, angle=2.0):
    ld = D.lights.new('sun', 'SUN')
    ld.energy = strength
    ld.angle = math.radians(angle)
    o = D.objects.new('sun', ld)
    link(o)
    o.rotation_euler = Euler((math.radians(90 - el), 0, math.radians(az)), 'XYZ')
    return o
