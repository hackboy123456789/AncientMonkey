"""All camera shots of the turtle Short. Frames inside a clip are counted from the start of its SCENE, so they match the spoken words."""
import bpy, math, random, os
from rcore import *
import goat, turtle, river, jungle2, look2, anim
from look2 import C3, mix, ss, vmat, raw, paint
from jungle2 import M
from anim import *
from tact import T, X, face
river.MOOD['noon'].update(grass='#b98f22', grass2='#ecc648', hill='#7f9a7a', fog=(12, 70, .50)); river.MOOD['morning'].update(grass='#a98f2e', grass2='#e8c65a')
river.MOOD['night'] = dict(sky=[(-.10, '#2a4a86'), (.03, '#6f9ad6'), (.14, '#3f62ae'), (.40, '#24387c'), (.9, '#141c4c')], key=(130, 42, 3.6, '#cfe0ff'), fill=(2.6, '#8fb0ff'), water=None, sand=('#8a90b4', '#565c84'), fog=(8, 50, .72), expo=.50, cloud=('#9fb8ec', .6), grass='#3f6a78', grass2='#6f9aa0', hill='#3a5290')
def stage(mood='noon', hole=None, **k):
    river.HOLE[:] = hole or []; k = dict(dict(land=True, clear=1.6, plants=.7), **k)
    if os.environ.get('QUICK'): k.update(trees=False, hills=False)
    return river.make(mood, **k)
def upd(): bpy.context.view_layer.update()
def W(o, p=(0, 0, 0)): upd(); return o.matrix_world @ Vector(p)
def lock(r, piv, target, at=(0, 0, 0)):
    """Move root r so that the local point `at` of pivot piv sits on target."""
    r.location = r.location + (Vector(target) - W(piv, at))
def off(h, x, y, z): return (h[0] + x, h[1] + y, h[2] + z)
MO = (.225, 0, -.070)                                                                                     # between the T. rex's front teeth, in head space
def eyel(at, e=9, col=(1, .8, .5), size=.5, rot=(55, 0, 20)):
    al = bpy.data.lights.new('eyel', 'AREA'); al.energy = e; al.size = size; al.color = col; o = bpy.data.objects.new('eyel', al); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = [R(a) for a in rot]; return al


def smoke(col):
    """Soft dust: thick in the middle, fades to nothing at the edge, lit like everything else."""
    nm = 'smoke' + col + '_nofog'; m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, iv, pw, ml, df, tr, mx, ou = [N('ShaderNode' + k) for k in ('LayerWeight', 'Math', 'Math', 'Math', 'BsdfDiffuse', 'BsdfTransparent', 'MixShader', 'OutputMaterial')]
    lw.inputs[0].default_value = .5; iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; pw.operation = 'POWER'; pw.inputs[1].default_value = 1.5; ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .95; df.inputs[0].default_value = lin(col)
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

def bony(d, f, t0=None, dt=1.0, head=True):
    """Bone plates on the small turtle: all there (t0 None) or popping out one after another from frame t0."""
    k = (lambda i, g: 1.55) if t0 is None else (lambda i, g: pumps(f, Z, (t0 + g * dt, 1.55)))
    d.P.set(k)
    if head: d.hd['P'].set((lambda i, g: 1.4) if t0 is None else (lambda i, g: pumps(f, Z, (t0 + 4 + g * dt * 1.6, 1.4)))); [setattr(o, 'scale', (.8 if t0 is None else pumps(f, Z, (t0 + 12, .8)),) * 3) for o in d.hd['horns']]
def bubble(name='bub'):
    """Snore bubble at the nose."""
    b = sphere('mv_' + name, (0, 0, -9), (1, 1, 1), pbr('snot', '#d8f4ff', rough=.03, spec=1, alpha=.38), None, 32); b.visible_shadow = False
    def go(f, at, r=.03, per=22, on=True): k = .55 + .45 * math.sin(f / per * math.tau); b.location = (at[0], at[1] - r * .6, at[2] - r * .3 * k); b.scale = (r * k if on else Z,) * 3
    return go
def fridge(name='mv_fr', H=.86):
    """Old round-cornered fridge, 1.7 m in his world. Returns root, door pivot, inside lamp."""
    e = empty(name); WH = pbr('frw', '#e9f3f0', rough=.22, spec=.6); CH = pbr('chrome', '#d9dde2', rough=.2, metal=.9); IN = pbr('frin', '#f4fbff', rough=.4, emit='#dff2ff', emit_s=.5); w, d = .40, .36
    for nm, sz, at in (('b', (w, .03, H), (0, d / 2, H / 2)), ('l', (.03, d, H), (-w / 2, 0, H / 2)), ('r', (.03, d, H), (w / 2, 0, H / 2)), ('t', (w, d, .05), (0, 0, H - .025)), ('f', (w, d, .08), (0, 0, .04))): goat.bev(box(f'{name}_{nm}', sz, at, WH, e), .014)
    box(name + '_in', (w - .04, .01, H - .13), (0, d / 2 - .025, H / 2 + .01), IN, e)
    for k, z in enumerate((.27, .45, .63)): box(f'{name}_s{k}', (w - .05, d - .06, .012), (0, .01, z), CH, e)
    sphere(name + '_mel', (-.08, -.02, .345), (.075, .07, .07), pbr('melon', '#3f8f3a', rough=.35), e, 24); cone(name + '_milk', .032, .026, .13, (.10, -.03, .345), pbr('milk', '#ffffff', rough=.3), e, 20); [sphere(f'{name}_ap{k}', (-.10 + .075 * k, -.04, .495), (.036,) * 3, pbr('apple', '#d8342a', rough=.25), e, 18) for k in range(4)]; box(name + '_bx', (.16, .12, .09), (.05, -.03, .685), pbr('pizb', '#f2c14e', rough=.5), e)
    dr = empty(name + '_dr', (w / 2 + .012, -d / 2 - .002, 0), e); goat.bev(box(name + '_dm', (w + .024, .045, H - .075), (-w / 2 - .012, -.022, H / 2 + .035), WH, dr), .018); goat.bev(box(name + '_hd', (.022, .03, .26), (-w + .035, -.062, H * .60), CH, dr), .008); box(name + '_ln', (w + .026, .047, .008), (-w / 2 - .012, -.022, H * .72), pbr('frl', '#9fb4b0', rough=.4), dr)
    for k, (x, z, c) in enumerate(((-.12, .72, '#e5432e'), (-.20, .76, '#f2b632'), (-.26, .68, '#2d6fd2'))): sphere(f'{name}_mg{k}', (x, -.048, z), (.016, .008, .016), pbr('mag' + c, c, rough=.4), dr, 14)
    L_ = bpy.data.lights.new(name + '_lamp', 'POINT'); L_.energy = 0; L_.color = (.85, .95, 1); L_.shadow_soft_size = .08; o = bpy.data.objects.new(name + '_lamp', L_); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = (0, -.08, .74); EXTRA.append((L_, 'energy')); return e, dr, L_


def biglog(par=None, L=1.3, r=.10):
    """Two halves of a trunk, bright wood at the break."""
    out = []; rng = random.Random(3)
    for sd in (1, -1):
        e = empty(f'log{sd}', (0, 0, 0), par); n, m = 24, 30; V_, F_, C_ = [], [], []
        for i in range(n + 1):
            for j in range(m):
                a = j / m * math.tau; t = i / n; jag = (.10 * abs(math.sin(a * 3.5 + sd)) + .05 * rng.random()) * (i == 0) * r * 8; q = r * (1 + .10 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 5))) + .06 * abs(math.sin(a * 8))); V_.append((math.cos(a) * q, sd * (t * L * .5 - jag * .25 + (.02 if i else 0)), math.sin(a) * q)); C_.append(C3('#f0cf96') if i < 2 else mix(C3('#a07a52'), C3('#6a4a30'), rng.random() * .6 + .2))
        F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [tuple(range(m)), tuple(range(n * m, n * m + m))]; raw(f'log_m{sd}', V_, F_, C_, vmat('logv', rough=.85, spec=.15, fine=.6, fscale=60), e); out.append(e)
    return out

def roadsign(words, loc, s=1.0, hd=0):
    """Yellow diamond road sign on a pole."""
    e = empty('mv_rs', loc, rot=(0, R(3), R(hd))); e.scale = (s,) * 3; Y, K = pbr('rsy', '#ffc21a', rough=.35, emit='#ffc21a', emit_s=.12), pbr('rsk', '#1d1712', rough=.5); cone('mv_rsp', .012, .012, .62, (0, .012, .30), pbr('chrome', '#d9dde2', rough=.2, metal=.9), e, 14)
    goat.bev(box('mv_rsb', (.30, .012, .30), (0, 0, .62), K, e, rot=(0, R(45), 0)), .03); goat.bev(box('mv_rsf', (.272, .014, .272), (0, -.001, .62), Y, e, rot=(0, R(45), 0)), .026); goat.txt('mv_rst', words, .088, K, e, (0, -.010, .615)); return e
def daisy(name, par=None, s=.02):
    e = empty(name, (0, 0, 0), par); m = pbr('daw', '#ffffff', rough=.5); [sphere(f'{name}_p{k}', (math.cos(k / 8 * math.tau) * s, math.sin(k / 8 * math.tau) * s, 0), (s * .55, s * .26, s * .08), m, e, 12, rot=(0, 0, k / 8 * math.tau)) for k in range(8)]; sphere(name + '_c', (0, 0, s * .1), (s * .42, s * .42, s * .2), pbr('day', '#f2b632', rough=.5), e, 14); return e
def nametag():
    """HELLO my name is ... sticker, .62 wide, facing -y."""
    e = empty('mv_tag'); RD, WH, K = pbr('tagr', '#d8302a', rough=.4), pbr('tagw', '#ffffff', rough=.45), pbr('ink', '#2a1a12', rough=.7); goat.bev(box('mv_tagb', (.66, .012, .44), (0, 0, 0), RD, e), .03); goat.bev(box('mv_tagi', (.61, .013, .235), (0, -.002, -.065), WH, e), .02)
    goat.txt('mv_tg1', 'HELLO', .115, WH, e, (0, -.009, .150)); goat.txt('mv_tg2', 'my name is', .045, WH, e, (0, -.009, .078)); goat.txt('mv_tg3', 'GREAT BELLY', .088, K, e, (0, -.011, -.070)); return e
def flowerpot(par, s=.030):
    """The neighbor's hat."""
    e = empty('mv_pot', (-.020, 0, .066), par, rot=(R(5), R(-14), 0)); e.scale = (s,) * 3; TC = vmat('potv', rough=.75, spec=.2, fine=.4, fscale=60); paint(cone('mv_pt1', .72, 1.02, 1.3, (0, 0, .62), TC, e, 36), lambda p: C3('#c96a3c')); paint(cone('mv_pt2', 1.16, 1.18, .36, (0, 0, 1.30), TC, e, 36), lambda p: C3('#d97c4a')); sphere('mv_pt3', (0, 0, 1.44), (1.0, 1.0, .10), pbr('potsoil', '#3a2618', rough=1), e, 24)
    st_ = tube('mv_pt4', [(0, 0, 1.4), (.1, 0, 2.2), (-.05, 0, 3.0)], [.09, .08, .07], pbr('stem', '#4f9a3a', rough=.5), e, 10); f = daisy('mv_ptd', e, .55); f.location = (-.05, 0, 3.05); f.rotation_euler = (R(-20), R(38), 0); return e
def tail_world(d, k=0): return W(d.club, (-.12, 0, 0))
def aimtail(d, a, b=None):
    """Bends the tail: a = one number spread over the soft part, handle stays stiff."""
    return [a * k for k in (.22, .27, .27, .24, 0)] if b is None else [a * .22, a * .27, a * .27, a * .24, b]

def stone(name, r=.2, col=('#a08a6c', '#6a5a48'), seed=4):
    o = sphere(name, (0, 0, 0), (r, r * .85, r * .8), vmat('rockv', rough=.8, spec=.2, fine=.4, fscale=22), None, 40)
    for v in o.data.vertices: v.co *= 1 + .22 * noise.noise(v.co * 1.4 / r * .8 + Vector((seed, 0, 0))) + .06 * noise.noise(v.co * 5 / r)
    paint(o, lambda p: mix(C3(col[0]), C3(col[1]), ss(-.3, .5, noise.noise(p * 3 / r)))); return o
