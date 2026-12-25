"""All camera shots of the penguin Short. Frames inside a clip are counted from the start of its SCENE, so they match the spoken words."""
import bpy, math, random, os
import numpy as np
from rcore import *
import look2, jungle2, river, anim, penguin, pact, mosa, quetz, ice, props, sculpt
from look2 import C3, mix, ss, vmat, raw, paint
from anim import *
from pact import P, pface
from mosa import swim
from quetz import Q
def upd(): bpy.context.view_layer.update()
def W(o, p=(0, 0, 0)): upd(); return o.matrix_world @ Vector(p)
def lock(r, piv, target, at=(0, 0, 0)):
    """Move root r so that the local point `at` of pivot piv sits on target."""
    r.location = r.location + (Vector(target) - W(piv, at))
def off(h, x, y, z): return (h[0] + x, h[1] + y, h[2] + z)
def eyel(at, e=9, col=(1, .8, .5), size=.5, rot=(55, 0, 20)):
    al = bpy.data.lights.new('eyel', 'AREA'); al.energy = e; al.size = size; al.color = col; o = bpy.data.objects.new('eyel', al); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = [R(a) for a in rot]; return al


def smoke(col):
    """Soft dust: thick in the middle, fades to nothing at the edge, lit like everything else."""
    nm = 'smoke' + col + '_nofog'; m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, iv, pw, ml, df, tr, mx, ou = [N('ShaderNode' + k) for k in ('LayerWeight', 'Math', 'Math', 'Math', 'BsdfDiffuse', 'BsdfTransparent', 'MixShader', 'OutputMaterial')]
    lw.inputs[0].default_value = .5; iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; pw.operation = 'POWER'; pw.inputs[1].default_value = 1.5; ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .78; df.inputs[0].default_value = lin(col)
    L(lw.outputs['Facing'], iv.inputs[1]); L(iv.outputs[0], pw.inputs[0]); L(pw.outputs[0], ml.inputs[0]); L(ml.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; return m
class Puff:
    """Cartoon dust: soft clouds that pop out and shrink."""
    def __init__(s, name, n, at, f0, r=.10, spread=.35, col='#e9dcc0', up=.25, life=16, seed=1):
        g = random.Random(seed); m = smoke(col); n = int(n * 1.5); r *= 1.35; s.o = []; s.f0, s.life, s.at = f0, life, at
        for i in range(n): a = i / n * math.tau + g.uniform(-.3, .3); q = sphere(f'fx_{name}{i}', (0, 0, -9), (1, 1, 1), m, None, 16); q.visible_shadow = False; s.o.append((q, math.cos(a) * spread * g.uniform(.6, 1.2), math.sin(a) * spread * g.uniform(.6, 1.2), up * g.uniform(.2, 1), r * g.uniform(.6, 1.3)))
    def __call__(s, f, at=None):
        t = (f - s.f0) / s.life; a = at or s.at
        for q, x, y, z, r in s.o:
            if not 0 <= t < 1: q.scale = (1e-5,) * 3; q.location.z = -9; continue
            e = 1 - (1 - t) ** 3; q.location = (a[0] + x * e, a[1] + y * e, a[2] + z * e + r * .3); q.scale = (r * min(1, t * 5) * (1 - t) ** .7,) * 3
class Stars:
    """Yellow hit lines and stars that burst from a point, always facing the lens."""
    def __init__(s, name, n, f0, r=.10, spread=.5, life=9, col='#ffe36a', seed=2):
        g = random.Random(seed); m = emission('star_nofog' + col, col, 2.2); s.o = []; s.f0, s.life = f0, life
        for i in range(n):
            a = i / n * math.tau + g.uniform(-.2, .2); k = 5; pts = [(math.cos(b) * q, 0, math.sin(b) * q) for j in range(k * 2) for b, q in [(j / (k * 2) * math.tau + .3, 1.0 if j % 2 == 0 else .42)]]; q = raw(f'fx_{name}{i}', [(0, 0, 0)] + pts, [(0, 1 + j, 1 + (j + 1) % (2 * k)) for j in range(2 * k)], [(1, 1, 1)] * (2 * k + 1), m, None, smooth=False); q.visible_shadow = False; s.o.append((q, math.cos(a) * spread * g.uniform(.7, 1.2), math.sin(a) * spread * g.uniform(.7, 1.2), r * g.uniform(.5, 1.2), g.uniform(-9, 9)))
    def __call__(s, f, at):
        t = (f - s.f0) / s.life
        for q, x, z, r, w in s.o:
            if not 0 <= t < 1: q.scale = (1e-5,) * 3; q.location = (0, 0, -9); continue
            e = 1 - (1 - t) ** 2.5; q.location = (at[0] + x * e, at[1] - .02, at[2] + z * e); q.scale = (r * (1 - t) ** .6,) * 3; q.rotation_euler = (0, R(w * f), 0)
def flash(*T_):
    S_, F_ = bpy.data.objects['keysun'].data, bpy.data.objects['fillsun'].data; EXTRA.extend([(S_, 'energy'), (F_, 'energy')]); a, b = S_.energy, F_.energy
    def go(f): k = sum(max(0, 1 - (f - t) / 7) * (1 if (f - t) not in (2, 3) else .3) for t in T_ if t <= f < t + 7); S_.energy = a * (1 + 2.2 * k); F_.energy = b * (1 + 2.6 * k)
    return go


WL = ice.WL
def hid(o):
    """Real switch for a whole model: returns go(on)."""
    L = [q for q in [o, *o.children_recursive] if q.type in ('MESH', 'CURVE', 'FONT')]; EXTRA.extend((q, 'hide_render') for q in L)
    def go(on):
        for q in L: q.hide_render = not on
    return go
def swap(*T_):
    """Floes that replace each other: (object, first frame). Returns go(f, z, rx, ry)."""
    def go(f, z=0, rx=0, ry=0, at=(0, 0)):
        cur = [o for o, t in T_ if f >= t][-1]
        for o, t in T_: o.location = (at[0], at[1], z if o is cur else -60); o.rotation_euler = (R(rx), R(ry), 0)
    return go
class Wing(penguin.Penguin):
    """The penguin with real wings instead of flippers."""
    def __init__(s, name='pw', k=.16, keys=('spread', 'short', 'up', 'down', 'sfold', 'glide'), **a): super().__init__(name, flippers=False, **a); s.W = quetz.Wings(name + '_w', s.chest, (.0, 0, .050), k, keys); [setattr(o.location, 'y', sd * .32) for sd, o in s.W.o.items()]
def wingpt(w, sd, pose, i): p = pose()[0][i]; return W(w.o[sd], (p.x, p.y * sd, p.z))
def drops(name, n, at, f0, up=.06, out=.035, r=.014, life=26, seed=1, floor=WL): return Splash(name, n, pbr('drop', '#e8fbff', rough=.05, spec=1), at, f0, up, out, r, .0044, floor, seed, life)
def crumbs(name, n, at, f0, up=.05, out=.03, r=.022, life=26, seed=2): return Splash(name, n, pbr('icebit', '#f2faff', rough=.5, spec=.4), at, f0, up, out, r, .0044, WL, seed, life)
class Trail:
    """Bubbles that stream off a moving thing: at(f) gives the place."""
    def __init__(s, name, n, at, f0, f1, rise=.03, sp=.10, r=.022, seed=1): g = random.Random(seed); m = pbr('bubble', '#dffbff', rough=.02, spec=1, alpha=.30); s.o = [(sphere(f'fx_{name}{i}', (0, 0, -90), (1, 1, 1), m, None, 14), f0 + (f1 - f0) * i / n, g.uniform(-1, 1) * sp, g.uniform(-1, 1) * sp, g.uniform(.4, 1.2) * r) for i in range(n)]; s.at, s.up = at, rise; [setattr(o[0], 'visible_shadow', False) for o in s.o]
    def __call__(s, f, top=9):
        for o, t, x, y, r in s.o:
            if f < t: o.location.z = -90; continue
            p = Vector(s.at(t)); z = p.z + s.up * (f - t); o.location = (p.x + x + .03 * math.sin(f * .4 + t * 3), p.y + y, z if z < top else -90); o.scale = (r * min(1, (f - t) / 3 + .2),) * 3
def stone(name, r=.2, col=('#a08a6c', '#6a5a48'), seed=4):
    o = sphere(name, (0, 0, 0), (r, r * .85, r * .8), vmat('rockv', rough=.8, spec=.2, fine=.4, fscale=22), None, 40)
    for v in o.data.vertices: v.co *= 1 + .22 * noise.noise(v.co * 1.4 / r * .8 + Vector((seed, 0, 0))) + .06 * noise.noise(v.co * 5 / r)
    paint(o, lambda p: mix(C3(col[0]), C3(col[1]), ss(-.3, .5, noise.noise(p * 3 / r)))); return o


def aim(q, f, dist, side, up, ahead=.5, dx=0, dz=0, name='head'):
    """Camera that keeps his face in the picture: returns (pos, look) from the real place of the head."""
    h = W(q.head, (ahead, 0, .02)); l = h + Vector((dx, 0, dz)); return (l.x + side, l.y - dist, l.z + up), tuple(l)
