"""Shot functions S_<id>(C) for the Therizinosaurus comedy redo (Ankylosaurus look + accessories).
Every line is its own shot. Camera: beats (frame, framing) -> hard cuts; any beat longer than SEG frames is split
into alternating wide/punch-in moves so there is a cut or move every <= 2.5 s (STYLE rule 2)."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcore import skin_mat
from rcast import TRex, rock, conifer, ground_z
from tcast import Theri, tarbosaurus, turtle, ruler, dinner_table, plate_dish, branch, fossil_slab
from tri_shots import env_day, env_golden, place_on
import acc

SEG = 60
S_THERI, S_DAD, S_MOM, S_KID, S_TARBO, S_FLUFFY = 0.55, 0.48, 0.42, 0.28, 0.47, 0.3


def V(*a):
    return Vector(a)


# ------------------------------------------------------------------ cast builders
def mk_theri(ter, x, y, hd, disguise=False, shell=False, chef=False, fluff=0.0):
    t = Theri('theri', place_on(ter, x, y), hd, S_THERI, fluff=fluff)
    t.stand(0); t.arms_rest(0)
    t.acc = {}
    if shell:
        t.acc['shell'] = acc.turtle_shell(t)
    if disguise:
        t.acc['disg'] = acc.disguise(t)
    if chef:
        t.acc['chef'] = acc.chef_hat(t)
    return t


def reskin(r, name, back, mid, belly, mottle):
    S = r.S
    m = skin_mat(name + '_rskin', back, mid, belly, z0=2.2 * S, z1=4.4 * S, scale=S, mottle=mottle)
    for o in [r.root] + list(r.root.children_recursive):
        if o.type == 'MESH' and o.data.materials and 'skin' in o.data.materials[0].name:
            o.data.materials[0] = m
    return r


def mk_dad(ter, x, y, hd):
    d = TRex('dad', place_on(ter, x, y), hd, S_DAD)
    reskin(d, 'dad', '#2a3036', '#4f5a62', '#a3a89a', '#1c2024')
    acc.tie(d); d.stand(0)
    return d


def mk_mom(ter, x, y, hd):
    m = TRex('mom', place_on(ter, x, y), hd, S_MOM)
    reskin(m, 'mom', '#3a4a2c', '#6a7a48', '#c2bf98', '#28321e')
    acc.lipstick(m); acc.lashes(m); acc.pearls(m); acc.curlers(m)
    m.stand(0)
    return m


def mk_kid(ter, x, y, hd):
    k = TRex('kid', place_on(ter, x, y), hd, S_KID)
    reskin(k, 'kid', '#5a4a30', '#8a7650', '#cfc2a0', '#3a2e1c')
    acc.cap(k); k.stand(0)
    return k


def mk_tarbo(ter, x, y, hd, shades=True):
    tb = tarbosaurus('tarbo', place_on(ter, x, y), hd, S_TARBO)
    tb.shades_objs = []
    if shades:
        before = set(tb.head.children)
        acc.shades(tb)
        tb.shades_objs = [o for o in tb.head.children if o not in before]
    tb.stand(0)
    return tb


def mk_fluffy(ter, x, y, hd, fluff=0.9):
    f = Theri('fluffy', place_on(ter, x, y), hd, S_FLUFFY, fluff=fluff, tone=1)
    f.stand(0); f.arms_rest(0)
    return f


def lizard(name, loc, heading=0, s=1.0):
    root = empty(name, loc, rot=(0, 0, R(heading)))
    root.scale = (s, s, s)
    sk = pbr(name + '_sk', '#5c7a34', rough=0.55, spec=0.4)
    limb(name + '_b', [(-0.25, 0, 0.12), (0.0, 0, 0.14), (0.25, 0, 0.13)], [(0.09, 0.07), (0.11, 0.08), (0.08, 0.06)], sk, root)
    limb(name + '_t', [(-0.25, 0, 0.12), (-0.55, 0.05, 0.08), (-0.85, 0.0, 0.05)], [0.06, 0.035, 0.01], sk, root)
    hd = empty(name + '_hd', (0.32, 0, 0.14), root)
    sphere(name + '_h', (0.05, 0, 0.0), (0.1, 0.07, 0.055), sk, hd, 14)
    for sd in (1, -1):
        sphere(f'{name}_e{sd}', (0.07, 0.05 * sd, 0.03), (0.018,) * 3, pbr('eye_wet', '#0b0806', rough=0.05), hd, 8)
        for fx in (0.18, -0.18):
            limb(f'{name}_l{sd}{fx}', [(fx, 0.06 * sd, 0.1), (fx + 0.03, 0.14 * sd, 0.05), (fx + 0.06, 0.16 * sd, 0.0)], [0.025, 0.02, 0.015], sk, root)
    return root, hd


def pond(name, loc, r=5.0):
    w = pbr(name + '_w', '#2f5a5c', rough=0.04, spec=1.0)
    o = sphere(name, loc, (r, r * 0.75, 0.05), w, None, 48)
    sphere(name + '_bank', (loc[0], loc[1], loc[2] - 0.04), (r * 1.08, r * 0.82, 0.06), pbr(name + '_mud', '#4a3c2a', rough=0.9), None, 48)
    return o


def sapling(name, loc, h=2.4):
    root = empty(name, loc)
    bark = pbr(name + '_bk', '#5a4028', rough=0.8)
    cone(name + '_tr', 0.06, 0.03, h, (0, 0, 0), bark, root, 8)
    lm = leaf_mat(name + '_lf', '#4f7a2e', '#7aa040')
    for k in range(5):
        sphere(f'{name}_lf{k}', (0.15 * math.cos(k * 1.3), 0.15 * math.sin(k * 1.3), h - 0.1 + 0.12 * k), (0.28, 0.22, 0.16), lm, root, 10)
    return root


def show(o, f_on=None, f_off=None):
    """Hide/show an object tree with constant keys."""
    objs = [o] + list(o.children_recursive)
    for x in objs:
        seq = []
        if f_on is not None:
            seq += [(0, True), (f_on, False)]
        else:
            seq += [(0, False)]
        if f_off is not None:
            seq += [(f_off, True)]
        for ff, h in seq:
            x.hide_render = h
            x.keyframe_insert('hide_render', frame=ff)
        if x.animation_data and x.animation_data.action:
            for fc in x.animation_data.action.fcurves:
                if fc.data_path == 'hide_render':
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'CONSTANT'


def wpos(o, f=None):
    if f is not None:
        bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    return o.matrix_world.translation.copy()


def heading_vec(ch, f=None):
    if f is not None:
        bpy.context.scene.frame_set(f)
    m = ch.root.matrix_world
    v = m.to_3x3() @ Vector((1, 0, 0))
    v.z = 0
    return v.normalized()


def talk(ch, s, e, rate=5, amt=14):
    """Jaw flaps from frame s to e."""
    f, k = s, 0
    while f < e - 2:
        ch.jawk(f, 0 if k % 2 == 0 else amt * (0.7 + 0.3 * ((k // 2) % 2)))
        f += rate
        k += 1
    ch.jawk(max(e, s + 1), 0)


def talk_line(C, ch, li=0, amt=14):
    ln = C.lines[li]
    talk(ch, ln['s'], ln['e'], amt=amt)


# ------------------------------------------------------------------ framings  -> (pos, look, lens)
def face(ch, f=0, d=None, side=1, lens=40, dz=0.2, look_dz=-0.05):
    H = wpos(ch.head, f)
    F = heading_vec(ch, f)
    L = Vector((-F.y, F.x, 0))
    S = ch.root.scale.x
    d = d if d is not None else (6.5 if hasattr(ch, 'claw_tips') else 9.0) * S
    pos = H + F * d * 0.8 + L * side * d * 0.6 + Vector((0, 0, dz * d))
    return (tuple(pos), tuple(H + Vector((0, 0, look_dz))), lens)


def body(ch, f=0, d=None, side=1, lens=32, h=0.45, dz=0.0):
    P = wpos(ch.root, f)
    F = heading_vec(ch, f)
    L = Vector((-F.y, F.x, 0))
    S = ch.root.scale.x
    d = d if d is not None else 16.0 * S
    c = P + F * 1.2 * S + Vector((0, 0, 5.0 * S * h))
    pos = c + F * d * 0.55 + L * side * d * 0.85 + Vector((0, 0, dz))
    return (tuple(pos), tuple(c), lens)


def two(a, b, f=0, d=None, side=1, lens=30, dz=1.0):
    A, B = wpos(a.head, f), wpos(b.head, f)
    m = (A + B) / 2
    ab = (B - A)
    ab.z = 0
    n = Vector((-ab.y, ab.x, 0)).normalized() * side
    d = d if d is not None else max(ab.length * 1.3, 6.0)
    return (tuple(m + n * d + Vector((0, 0, dz))), tuple(m - Vector((0, 0, 0.6))), lens)


def at(pos, look, lens=32):
    return (tuple(pos), tuple(look), lens)


def mv(fr, push=0.12, drift=(0, 0, 0), dlens=0.0):
    """Framing -> moving setup: dolly toward look by push fraction (+ optional drift and zoom)."""
    p, l, z = Vector(fr[0]), Vector(fr[1]), fr[2]
    p1 = p + (l - p) * push + Vector(drift)
    return (tuple(p), tuple(l), z, tuple(p1), tuple(l), z + dlens)


def run(C, beats):
    """beats: [(frame, framing_or_setup), ...]. Hard cut at each beat; beats > SEG are split with punch-ins."""
    cam = Cam(35, 6)
    N = C.N
    bs = sorted([(max(0, min(int(f), N - 1)), s) for f, s in beats], key=lambda x: x[0])
    clean = []
    for f, s in bs:
        if clean and f - clean[-1][0] < 8:
            clean[-1] = (clean[-1][0], s)
        else:
            clean.append((f, s))
    if clean[0][0] != 0:
        clean[0] = (0, clean[0][1])
    bounds = [f for f, _ in clean] + [N]
    for i, (f0, s) in enumerate(clean):
        f1 = bounds[i + 1]
        st = s if len(s) == 6 else mv(s)
        k = max(1, math.ceil((f1 - f0) / SEG))
        for j in range(k):
            a = f0 + (f1 - f0) * j // k
            b = f0 + (f1 - f0) * (j + 1) // k
            p0, l0, z0, p1, l1, z1 = st
            if j % 2 == 1:   # punch-in alternate: tighter lens, slight reverse move
                p0, p1 = p1, p0
                z0, z1 = z0 * 1.35, z1 * 1.45
            cam.at(a, p0, l0, z0, 'LINEAR' if b - a > 2 else 'CONSTANT')
            cam.at(max(a + 1, b - 1), p1, l1, z1, 'LINEAR')
    return cam


def W(C, word, occ=1, frac=0.5):
    return C.wt(word, occ, int(C.N * frac))


# ------------------------------------------------------------------ sets
def set_home(C, theri_kw=None, kid=True, extras=True):
    ter = env_day(az=45, el=34, seed=3, clear=[(0, 0, 26)], trees=40, ferns=90, fern_r=(14, 60))
    z = ground_z(ter, 0, 0)
    tab = dinner_table('table', (0, 0, z), 0, 1.25)
    dad = mk_dad(ter, -7.2, 0.0, 0)
    mom = mk_mom(ter, -1.6, -5.0, 90)
    kd = mk_kid(ter, 1.6, -3.2, 90) if kid else None
    th = mk_theri(ter, 1.2, 3.0, -90, **(theri_kw or {}))
    for i, (x, y, fd) in enumerate([(-2.6, 0, 'steak'), (-0.8, -0.6, 'steak'), (1.4, -0.6, 'steak'), (1.2, 0.6, 'salad')]):
        plate_dish(f'plate{i}', (x, y, z + 1.36), None, fd)
    return dict(ter=ter, z=z, dad=dad, mom=mom, kid=kd, theri=th, table=tab)


def set_forest(C):
    ter = env_day(az=60, el=30, seed=8, clear=[(0, 0, 24)], trees=55, ferns=130, fern_r=(10, 50))
    z = ground_z(ter, 0, 0)
    rk = rock('liz_rock', (4.0, 0.4, z), 0.9, 2)
    liz, lh = lizard('lizard', (4.0, 0.4, z + 0.75), 180, 1.0)
    dad = mk_dad(ter, -9.5, 3.5, -15)
    th = mk_theri(ter, -1.2, -0.8, 5)
    return dict(ter=ter, z=z, dad=dad, theri=th, liz=liz, lizhead=lh, rock=rk)


def set_pond(C, shell=True):
    ter = env_day(az=40, el=28, seed=12, clear=[(0, 0, 30)], trees=45, ferns=110, fern_r=(14, 60))
    z = ground_z(ter, 0, 0)
    pd = pond('pond', (5.5, 0.5, z + 0.03), 5.0)
    tur = []
    for i, (x, y, h) in enumerate([(1.6, 2.2, -150), (2.4, -1.2, 160), (0.9, 0.2, 180)]):
        r_, nk, _ = turtle(f'turtle{i}', place_on(ter, x, y), h, 0.32, scythe=False)
        tur.append((r_, nk))
    th = mk_theri(ter, -2.5, 0.4, 0, disguise=True, shell=shell)
    tb = mk_tarbo(ter, 13.5, 3.0, 195)
    return dict(ter=ter, z=z, theri=th, turtles=tur, tarbo=tb, pond=pd)


def set_plains(C, seed=21):
    ter = env_day(az=35, el=30, seed=seed, clear=[(0, 0, 40)], trees=40, ferns=90, fern_r=(16, 60))
    z = ground_z(ter, 0, 0)
    return dict(ter=ter, z=z)


# =================================================================== PART 1
def S_p1_hook(C):
    """Meet Theri... family of T. rexes: Theri alone, then reveal the T. rex family around the table."""
    N = C.N
    w = set_home(C)
    th, dad, mom, kd = w['theri'], w['dad'], w['mom'], w['kid']
    th.breathe(0, N)
    th.look(0, 0, 0); th.look(int(N * 0.6), 0, -25)
    f_fam = W(C, 'family', 1, 0.6)
    run(C, [(0, mv(face(th, 0, side=-1, lens=34), 0.15)),
            (W(C, 'therizinosaurus', 1, 0.3) - 4, mv(body(th, 0, side=-1), 0.1)),
            (f_fam - 6, mv(at((10.5, -14.0, w['z'] + 5.0), (-2.0, -0.5, w['z'] + 2.0), 26), 0.08))])


def S_p1_mom(C):
    N = C.N
    w = set_home(C)
    mom, th = w['mom'], w['theri']
    talk_line(C, mom)
    mom.head_rot(0, 0, 0); mom.head_rot(int(N * 0.5), -8, 12, 6)
    th.arm(int(N * 0.3), 1, -40, -30, -10, 10)
    run(C, [(0, mv(face(mom, 0, side=1, lens=38), 0.14)),
            (W(C, 'killer', 1, 0.65) - 6, mv(face(th, int(N * 0.7), side=-1, d=3.5, lens=34), 0.1))])


def S_p1_claws(C):
    N = C.N
    w = set_home(C)
    th, mom, kd, dad = w['theri'], w['mom'], w['kid'], w['dad']
    fa = W(C, 'huge', 1, 0.15)
    fm = W(C, 'meter', 1, 0.35)
    fl = W(C, 'longest', 1, 0.6)
    th.arm(fa, -1, -70, -30, -15, 20)
    hw = th.hand_world(fa + 8, -1)
    rl = ruler('tape', (hw.x + 0.3, hw.y - 0.6, hw.z - 0.4), 1.0, rot=(0, R(-60), R(-90)))
    show(rl, fm - 2)
    mom.head_rot(fl, -10, 0, 14)     # swoon
    mom.body_rot(fl + 8, 0, -6, 0)
    run(C, [(0, mv(at(hw + V(1.6, -2.4, 0.3), hw + V(0, 0, -0.4), 40), 0.18)),
            (fm - 4, mv(at(hw + V(2.2, -2.8, 0.0), hw + V(0, 0, -0.5), 36), 0.1)),
            (fl - 4, mv(face(mom, fl, side=1, lens=36), 0.1)),
            (fl + 30, mv(at((5.0, -9.5, w['z'] + 2.4), (-1.5, -2.5, w['z'] + 1.6), 30), 0.12))])


def S_p1_dinner(C):
    N = C.N
    w = set_home(C)
    dad, mom, kd, th = w['dad'], w['mom'], w['kid'], w['theri']
    for r_, a in ((dad, 26), (mom, 22), (kd, 18)):
        for f in range(4, N, 14):
            r_.jawk(f, a); r_.jawk(f + 7, 0)
            r_.head_rot(f, -12, 0, 4); r_.head_rot(f + 7, -2, 0, -4)
    run(C, [(0, mv(at((0.5, -12.5, w['z'] + 5.5), (-1.0, 0.0, w['z'] + 1.6), 28), 0.1)),
            (int(N * 0.45), mv(face(dad, int(N * 0.5), side=-1, lens=36), 0.12)),
            (W(C, 'theri', 1, 0.8) - 4, mv(face(th, N - 1, side=1, lens=40), 0.08))])


def S_p1_salad(C):
    N = C.N
    w = set_home(C)
    th = w['theri']
    th.look(0, 0, 0); th.look(int(N * 0.4), 8, 0)
    th.munch(int(N * 0.5), N, 8, 12)
    z = w['z']
    run(C, [(0, mv(at((1.2, -1.2, z + 2.2), (1.2, 0.6, z + 1.45), 34), 0.2))])


def S_p1_hold(C):
    N = C.N
    w = set_home(C)
    th = w['theri']
    talk(th, 0, N - 6, amt=10)
    run(C, [(0, mv(face(th, 0, side=1, lens=42), 0.1))])


def S_p1_kid(C):
    N = C.N
    w = set_home(C)
    kd, th = w['kid'], w['theri']
    talk_line(C, kd, amt=24)
    kd.head_rot(0, -10, 25, 0)
    th.munch(0, N, 9, 12)
    run(C, [(0, mv(face(kd, 0, side=-1, lens=34, d=3.4), 0.15)),
            (int(N * 0.55), mv(face(th, int(N * 0.6), side=1, lens=40), 0.08))])


def S_p1_mom2(C):
    N = C.N
    w = set_home(C)
    mom = w['mom']
    talk_line(C, mom, amt=10)
    mom.head_rot(0, 0, -15, -8); mom.head_rot(N - 1, 0, -20, -10)
    run(C, [(0, mv(face(mom, 0, side=-1, lens=40), 0.12))])


def S_p1_cliff(C):
    N = C.N
    w = set_home(C)
    dad, th = w['dad'], w['theri']
    fp = W(C, 'put', 1, 0.2)
    dad.head_rot(0, -10, 0); dad.head_rot(fp + 10, 6, 0)
    dad.body_rot(fp + 10, -4, 0, 0)
    run(C, [(0, mv(face(dad, 0, side=1, lens=34), 0.18)),
            (W(C, 'scariest', 1, 0.6) - 4, mv(face(th, N - 1, side=-1, lens=44, d=3.6), 0.15)),
            (W(C, 'hear', 1, 0.9) - 2, mv(face(dad, N - 1, side=1, lens=52, d=3.8), 0.1))])


def S_p1_dad(C):
    N = C.N
    w = set_home(C)
    dad, th = w['dad'], w['theri']
    talk_line(C, dad, amt=18)
    dad.head_rot(0, 8, 0); dad.head_rot(N - 1, 12, 0)
    run(C, [(0, mv(at(wpos(dad.head, 0) + V(2.6, -0.4, -1.6), wpos(dad.head, 0) + V(0, 0, 0.2), 30), 0.2)),
            (int(N * 0.65), mv(face(th, N - 1, side=-1, lens=48, d=3.0), 0.05))])


# =================================================================== PART 2
def S_p2_hook(C):
    N = C.N
    w = set_forest(C)
    th, dad = w['theri'], w['dad']
    dad.head_rot(int(N * 0.6), -10, -20, 0)
    acc.cap  # (no-op; Dad keeps his tie)
    run(C, [(0, mv(body(th, 0, side=1, lens=30), 0.12)),
            (W(C, 'first', 1, 0.45) - 4, mv(at((-3.5, -13.0, w['z'] + 3.2), (-4.5, 1.0, w['z'] + 2.2), 26), 0.1)),
            (W(C, 'proud', 1, 0.85) - 6, mv(face(dad, N - 1, side=-1, lens=38), 0.12))])


def S_p2_dad(C):
    N = C.N
    w = set_forest(C)
    dad, th = w['dad'], w['theri']
    talk_line(C, dad, amt=14)
    fs = W(C, 'strike', 1, 0.85)
    dad.head_rot(fs - 2, 0, 0); dad.head_rot(fs + 4, -14, 0)
    run(C, [(0, mv(face(dad, 0, side=1, lens=36), 0.12)),
            (W(C, 'raise', 1, 0.5) - 4, mv(face(th, int(N * 0.6), side=-1, lens=40), 0.1)),
            (fs - 3, mv(face(dad, fs, side=1, lens=48, d=3.5), 0.15))])


def S_p2_sneak(C):
    N = C.N
    w = set_forest(C)
    th = w['theri']
    tw = Vector(place_on(w['ter'], 2.0, 0.1))
    th.place(0, place_on(w['ter'], -1.2, -0.8), 5)
    th.place(int(N * 0.6), tuple(tw), 5)
    th.walk(0, int(N * 0.6), 40, 12, 0.04, 4)
    th.body_rot(int(N * 0.55), 0, 14, 0)
    fr = W(C, 'raised', 1, 0.65)
    th.arm(fr - 4, 1, 0, 0, 0, 0); th.arm(fr + 6, 1, -110, -20, -20, 12)
    lz = wpos(w['liz'])
    run(C, [(0, mv(at((0.5, -7.5, w['z'] + 0.6), (1.0, 0.0, w['z'] + 1.4), 28), 0.1)),
            (W(C, 'lizard', 1, 0.45) - 4, mv(at(lz + V(1.2, -1.4, 0.2), lz + V(0, 0, 0.05), 50), 0.15)),
            (fr - 4, mv(at(tw + V(6.0, -5.5, 2.5), tw + V(0.8, 0, 3.2), 30), 0.1))])


def S_p2_pet(C):
    N = C.N
    w = set_forest(C)
    th = w['theri']
    th.place(0, place_on(w['ter'], 2.0, 0.1), 5)
    th.body_rot(0, 0, 14, 0)
    for f in range(0, N, 8):
        th.arm(f, 1, -70, -40, 20, 6)
        th.arm(f + 4, 1, -76, -36, 30, 6)
    lh = w['lizhead']
    for f in range(0, N, 10):
        key(lh, 'rotation_euler', f, (0, R(-20), 0)); key(lh, 'rotation_euler', f + 5, (0, R(-30), R(8)))
    lz = wpos(w['liz'])
    run(C, [(0, mv(at(lz + V(1.6, -2.0, 0.6), lz + V(-0.2, 0, 0.3), 40), 0.15))])


def S_p2_lizard(C):
    N = C.N
    w = set_forest(C)
    th = w['theri']
    th.place(0, place_on(w['ter'], 2.0, 0.1), 5)
    fn = W(C, 'next', 1, 0.4)
    ff = W(C, 'friends', 1, 0.8)
    lz = wpos(w['liz'])
    friends = []
    for i in range(5):
        r_, _ = lizard(f'friend{i}', (lz.x + 0.5 + 0.4 * i, lz.y - 1.5 + 0.7 * (i % 3), w['z'] + 0.02), 120, 0.9)
        show(r_, ff - 4)
        friends.append(r_)
    run(C, [(0, mv(at(lz + V(1.4, -1.6, 0.3), lz + V(0, 0, 0.1), 44), 0.1)),
            (fn - 4, mv(at(lz + V(2.5, -5.5, 1.2), lz + V(0.8, -0.6, 0.3), 30), 0.12)),
            (ff - 4, mv(at(lz + V(3.5, -5.0, 0.8), lz + V(1.2, -1.0, 0.2), 34), 0.15))])


def S_p2_dad2(C):
    N = C.N
    w = set_forest(C)
    dad = w['dad']
    dad.place(0, place_on(w['ter'], -3.5, 2.5), -20)
    talk_line(C, dad, amt=12)
    dad.head_rot(0, 0, 10, 0); dad.head_rot(int(N * 0.5), 6, -10, 6)
    run(C, [(0, mv(face(dad, 0, side=-1, lens=38), 0.12)),
            (W(C, 'spa', 1, 0.8) - 6, mv(face(dad, N - 1, side=1, lens=50, d=3.6), 0.08))])


def S_p2_fact(C):
    """Beats: claw hooks a branch and pulls it down | SALAD TONGS pop (compose) | lizard in spa towel."""
    N = C.N
    w = set_forest(C)
    th = w['theri']
    th.place(0, place_on(w['ter'], 0.0, -0.5), 20)
    hp = th.head_world(0)
    br = branch('branch', (hp.x + 0.6, hp.y + 0.3, hp.z + 0.9), rot=(0, 0, R(110)), length=3.2)
    fm = W(C, 'mostly', 1, 0.3)
    fb = W(C, 'basically', 1, 0.65)
    th.reach(fm - 6, 1)
    th.pull(fm + 18, 1)
    key(br, 'rotation_euler', fm + 4, (0, 0, R(110)))
    key(br, 'rotation_euler', fm + 18, (0, R(28), R(110)))
    th.munch(fm + 20, fb, 8, 12)
    lz = wpos(w['liz'])
    towel = sphere('towel', (lz.x + 0.0, lz.y, lz.z + 0.15), (0.3, 0.16, 0.12), pbr('towel', '#f4f2ee', rough=0.95))
    for sd in (1, -1):
        sphere(f'cucumber{sd}', (lz.x + 0.42, lz.y + 0.05 * sd, lz.z + 0.19), (0.03, 0.03, 0.01), pbr('cuke', '#7fbf4a', rough=0.5))
    run(C, [(0, mv(at(hp + V(4.0, -5.0, -0.5), hp + V(0.6, 0.3, 0.6), 30), 0.12)),
            (fm + 6, mv(face(th, fm + 20, side=-1, lens=36), 0.1)),
            (fb - 4, mv(face(th, fb, side=1, lens=44, d=3.4), 0.12)),
            (int(N * 0.86), mv(at(lz + V(1.2, -1.4, 0.4), lz + V(0.1, 0, 0.15), 50), 0.12))])


def S_p2_cliff(C):
    N = C.N
    w = set_forest(C)
    dad, th = w['dad'], w['theri']
    dad.place(0, place_on(w['ter'], -4.5, 2.5), -20)
    dad.head_rot(0, 0, 0); dad.head_rot(int(N * 0.25), 10, -30, 0)
    fi = W(C, 'idea', 1, 0.6)
    th.look(0, 0, 0); th.look(fi, -12, 20); th.look(fi + 12, -8, 30)
    run(C, [(0, mv(two(dad, th, 0, side=-1, lens=28), 0.1)),
            (fi - 6, mv(face(th, fi, side=1, lens=40), 0.18)),
            (W(C, 'terrible', 1, 0.85) - 4, mv(face(th, N - 1, side=-1, lens=56, d=3.0), 0.12))])


# =================================================================== PART 3
def S_p3_hook(C):
    N = C.N
    w = set_forest(C)
    th = w['theri']
    th.place(0, place_on(w['ter'], -1.0, -1.0), -90)
    th.place(N - 1, place_on(w['ter'], -1.0, -6.0), -90)
    th.walk(0, N, 34, 16, 0.07, 6)
    run(C, [(0, mv(at((6.0, -6.5, w['z'] + 2.5), (-1.0, -3.0, w['z'] + 2.4), 28), 0.1)),
            (W(C, 'turtle', 1, 0.75) - 6, mv(face(th, N - 1, side=1, lens=40), 0.1))])


def S_p3_fact(C):
    """Beats: sepia 'scientist' card (compose) | imagined giant scythe-turtle | Theri nodding."""
    N = C.N
    w = set_pond(C, shell=False)
    th = w['theri']
    show(th.acc['disg'], N + 10)       # not yet disguised
    tr, nk, _ = turtle('dream_turtle', place_on(w['ter'], 60.0, 60.0), 200, 1.2, scythe=True)
    tz = ground_z(w['ter'], 60.0, 60.0)
    ft = W(C, 'thought', 1, 0.5)
    fg = W(C, 'giant', 1, 0.75)
    for f in range(fg, N, 10):
        th.look(f, -10, 0); th.look(f + 5, 6, 0)
    run(C, [(0, mv(face(th, 0, side=1, lens=36), 0.1)),
            (ft - 4, mv(at((66.0, 52.0, tz + 2.2), (60.0, 60.0, tz + 1.0), 30), 0.15)),
            (fg + 8, mv(face(th, fg + 12, side=-1, lens=40), 0.1))])


def S_p3_shell(C):
    N = C.N
    w = set_pond(C, shell=True)
    th = w['theri']
    fs = W(C, 'shell', 1, 0.2)
    fm = W(C, 'mustache', 1, 0.5)
    show(th.acc['shell'], fs)
    show(th.acc['disg'], fm)
    fp = W(C, 'perfect', 1, 0.8)
    th.arm(fp, 1, -40, -60, -20, 30)    # 'ta-da'
    th.arm(fp, -1, -40, -60, -20, 30)
    run(C, [(0, mv(body(th, 0, side=1, lens=30), 0.1)),
            (fm - 4, mv(face(th, fm, side=1, lens=44), 0.12)),
            (fp - 4, mv(body(th, fp, side=-1, lens=32), 0.1))])


def S_p3_pond(C):
    N = C.N
    w = set_pond(C)
    th = w['theri']
    ups = [W(C, 'up', k, 0.3 + 0.2 * k) for k in (1, 2, 3)]
    for (r_, nk), f in zip(w['turtles'], ups):
        key(nk, 'rotation_euler', f - 3, (0, 0, 0))
        key(nk, 'rotation_euler', f + 3, (0, R(-35), 0))
    tp = wpos(w['turtles'][0][0])
    run(C, [(0, mv(at(tp + V(1.6, -3.0, 0.4), tp + V(-0.5, 0, 0.5), 30), 0.1)),
            (ups[1] - 4, mv(at(tp + V(0.5, -2.2, 0.2), tp + V(-2.0, -1.0, 2.0), 26), 0.1)),
            (ups[2] - 4, mv(at(tp + V(1.0, -1.5, 0.1), wpos(th.head, 0), 24), 0.08))])


def S_p3_problem(C):
    N = C.N
    w = set_pond(C)
    th = w['theri']
    tp = wpos(w['turtles'][2][0])
    run(C, [(0, mv(at((-2.0, -11.0, w['z'] + 1.2), (-0.5, 0.0, w['z'] + 1.6), 26), 0.1)),
            (W(C, 'three', 1, 0.7) - 6, mv(at((-0.8, -6.0, w['z'] + 0.3), (-2.0, 0.4, w['z'] + 3.0), 22), 0.08))])


def S_p3_turtle(C):
    N = C.N
    w = set_pond(C)
    th = w['theri']
    th.look(0, 25, 0)
    talk_line(C, th, amt=10)
    th.arm(int(N * 0.2), 1, -30, -40, 0, 10)
    tp = wpos(w['turtles'][2][0])
    run(C, [(0, mv(face(th, 0, side=1, lens=40, dz=0.0), 0.1)),
            (W(C, 'slow', 1, 0.75) - 6, mv(at(tp + V(2.6, -3.2, 0.9), tp + V(0.4, 0, 0.5), 36), 0.06))])


def S_p3_cliff(C):
    N = C.N
    w = set_pond(C)
    tb = w['tarbo']
    fo = W(C, 'off', 1, 0.75)
    for o in tb.shades_objs:
        key(o, 'location', fo - 2, tuple(o.location))
        key(o, 'location', fo + 10, (o.location.x + 0.2, o.location.y, o.location.z - 0.5))
    tb.head_rot(fo + 6, -6, 0, 0)
    run(C, [(0, mv(at((5.0, -7.0, w['z'] + 2.0), (13.0, 3.0, w['z'] + 2.2), 30), 0.12)),
            (fo - 10, mv(face(tb, fo, side=1, lens=40), 0.18))])


def S_p3_tarbo(C):
    N = C.N
    w = set_pond(C)
    tb, th = w['tarbo'], w['theri']
    for o in tb.shades_objs:
        show(o, None, 0)
    talk_line(C, tb, amt=12)
    tb.head_rot(0, -6, 0)
    run(C, [(0, mv(face(tb, 0, side=-1, lens=44, d=3.8), 0.12)),
            (W(C, 'mustache', 1, 0.8) - 6, mv(face(th, N - 1, side=1, lens=50, d=2.8), 0.05))])


# =================================================================== PART 4
def p4_world(C, theri_x=0.0, tarbo_x=-14.0, shell=True):
    w = set_plains(C)
    ter = w['ter']
    w['theri'] = mk_theri(ter, theri_x, 0.0, 0, disguise=True, shell=shell)
    w['tarbo'] = mk_tarbo(ter, tarbo_x, 1.5, 0)
    w['sap'] = sapling('sapling', place_on(ter, 14.0, 0.5))
    return w


def S_p4_hook(C):
    N = C.N
    w = p4_world(C)
    tb, th = w['tarbo'], w['theri']
    tb.place(0, place_on(w['ter'], -16, 1.5), 0); tb.place(N - 1, place_on(w['ter'], -12, 1.5), 0)
    tb.walk(0, N, 40, 14, 0.06)
    fh = W(C, 'hungry', 1, 0.45)
    tb.jawk(fh, 0); tb.jawk(fh + 5, 14); tb.jawk(fh + 14, 0)
    run(C, [(0, mv(face(tb, 0, side=1, lens=36), 0.12)),
            (W(C, 'neighbour', 1, 0.25) - 4, mv(body(tb, 20, side=-1, lens=30), 0.1)),
            (W(C, 'fluffy', 1, 0.6) - 6, mv(body(th, 0, side=1, lens=32), 0.12)),
            (W(C, 'costume', 1, 0.85) - 6, mv(face(th, N - 1, side=-1, lens=44), 0.1))])


def S_p4_run(C):
    N = C.N
    w = p4_world(C)
    th = w['theri']
    th.place(0, place_on(w['ter'], 0, 0), 0); th.place(N - 1, place_on(w['ter'], 1.6, 0), 0)
    th.walk(0, N, 22, 22, 0.1, 9)
    ft = W(C, 'tried', 1, 0.7)
    run(C, [(0, mv(body(th, 0, side=1, lens=30), 0.08)),
            (ft - 4, mv(at(wpos(th.root, ft) + V(9.0, -1.5, 1.0), wpos(th.root, ft) + V(0, 0, 2.0), 40), 0.0, drift=(0.0, 0, 0)))])


def S_p4_fact(C):
    """Beats: belly swings | pear graphic (compose) | tiny legs paddling."""
    N = C.N
    w = p4_world(C, theri_x=1.6)
    th = w['theri']
    th.place(0, place_on(w['ter'], 1.6, 0), 0); th.place(N - 1, place_on(w['ter'], 3.6, 0), 0)
    th.walk(0, N, 22, 22, 0.1, 10)
    fp = W(C, 'pear', 1, 0.5)
    fl = W(C, 'legs', 1, 0.85)
    P = wpos(th.root, 0)
    run(C, [(0, mv(at(P + V(1.5, -6.5, 1.6), P + V(0.6, 0, 1.6), 30), 0.0, drift=(1.4, 0, 0))),
            (fp - 4, mv(at(P + V(2.5, -9.0, 1.8), P + V(1.5, 0, 1.8), 28), 0.0, drift=(1.0, 0, 0))),
            (fl - 6, mv(at(P + V(3.5, -3.5, 0.25), P + V(2.8, 0, 0.6), 24), 0.0, drift=(0.8, 0, 0)))])


def S_p4_waddle(C):
    N = C.N
    w = p4_world(C, theri_x=3.6)
    th = w['theri']
    th.place(0, place_on(w['ter'], 3.6, 0), 0); th.place(N - 1, place_on(w['ter'], 5.2, 0), 0)
    th.walk(0, N, 20, 22, 0.12, 12)
    P = wpos(th.root, 0)
    ws = [W(C, 'waddle', k, 0.2 + 0.3 * k) for k in (1, 2, 3)]
    run(C, [(0, mv(at(P + V(-5.0, -0.5, 1.5), P + V(0, 0, 1.8), 30), 0.0, drift=(1.0, 0, 0))),
            (ws[1] - 3, mv(at(P + V(2.5, -6.5, 1.2), P + V(1.0, 0, 1.6), 30), 0.0, drift=(0.8, 0, 0))),
            (ws[2] - 3, mv(at(P + V(6.0, -0.5, 1.0), P + V(1.0, 0, 1.6), 34), 0.0, drift=(0.5, 0, 0)))])


def S_p4_belly(C):
    """Belly bounce pops the shell off; it rolls away. Belly 'arrives first'."""
    N = C.N
    w = p4_world(C, theri_x=5.2)
    th = w['theri']
    th.place(0, place_on(w['ter'], 5.2, 0), 0); th.place(N - 1, place_on(w['ter'], 7.0, 0), 0)
    th.walk(0, N, 20, 22, 0.12, 12)
    fpop = W(C, 'first', 1, 0.3)
    show(th.acc['shell'], None, fpop)
    bpy.context.scene.frame_set(fpop)
    sp = th.acc['shell'].matrix_world.translation.copy()
    free = acc.turtle_shell(type('T', (), {'name': 'free', 'body': empty('freeshell_p', (0, 0, 0))})())
    free.parent = None
    free.scale = (S_THERI,) * 3
    key(free, 'location', fpop, tuple(sp))
    key(free, 'location', fpop + 8, tuple(sp + V(-0.8, -0.6, 1.2)))
    key(free, 'location', fpop + 18, (sp.x - 2.0, sp.y - 1.6, w['z'] + 0.5))
    key(free, 'location', N - 1, (sp.x - 7.0, sp.y - 4.0, w['z'] + 0.5))
    key(free, 'rotation_euler', fpop, (0, 0, 0))
    key(free, 'rotation_euler', N - 1, (R(400), 0, 0))
    show(free, fpop)
    P = wpos(th.root, 0)
    run(C, [(0, mv(at(P + V(8.0, -2.0, 1.3), P + V(0, 0, 1.6), 36), 0.0, drift=(0.8, 0, 0))),
            (fpop - 3, mv(at(P + V(-2.0, -9.0, 2.5), P + V(0.5, 0, 1.6), 30), 0.0, drift=(0.6, 0, 0))),
            (W(C, 'rest', 1, 0.7) - 4, mv(at(P + V(7.5, -4.5, 1.4), P + V(1.5, 0, 1.6), 30), 0.0))])


def S_p4_tarbo(C):
    N = C.N
    w = p4_world(C, theri_x=7.0, tarbo_x=-1.0, shell=False)
    tb = w['tarbo']
    tb.place(0, place_on(w['ter'], -1.0, 1.5), 0); tb.place(N - 1, place_on(w['ter'], 0.2, 1.5), 0)
    tb.walk(0, N, 48, 10, 0.04)
    talk_line(C, tb, amt=10)
    run(C, [(0, mv(face(tb, 0, side=1, lens=38), 0.08)),
            (W(C, 'honestly', 1, 0.45) - 4, mv(face(tb, int(N * 0.6), side=-1, lens=46, d=3.6), 0.06))])


def S_p4_hide(C):
    N = C.N
    w = p4_world(C, theri_x=12.6, tarbo_x=2.0, shell=False)
    th = w['theri']
    th.place(0, place_on(w['ter'], 12.0, 0.2), 0); th.place(int(N * 0.4), place_on(w['ter'], 13.2, 0.4), 0)
    th.walk(0, int(N * 0.4), 20, 18, 0.1, 10)
    fs = W(C, 'small', 1, 0.75)
    sp = wpos(w['sap'])
    run(C, [(0, mv(at(sp + V(4.0, -9.0, 2.0), sp + V(-0.6, 0, 1.8), 28), 0.08)),
            (fs - 4, mv(at(sp + V(1.5, -5.5, 2.5), sp + V(0, 0, 2.2), 34), 0.12))])


def S_p4_see(C):
    N = C.N
    w = p4_world(C, theri_x=13.2, tarbo_x=6.5, shell=False)
    tb = w['tarbo']
    talk_line(C, tb, amt=10)
    tb.head_rot(0, 0, 8)
    run(C, [(0, mv(face(tb, 0, side=-1, lens=44, d=3.8), 0.1))])


def S_p4_no(C):
    N = C.N
    w = p4_world(C, theri_x=13.2, tarbo_x=6.5, shell=False)
    th = w['theri']
    th.place(0, place_on(w['ter'], 13.2, 0.4), 180)
    talk_line(C, th, amt=10)
    sp = wpos(w['sap'])
    run(C, [(0, mv(at(sp + V(-3.5, -3.0, 2.0), sp + V(0.2, 0.2, 2.6), 34), 0.1))])


def S_p4_cliff(C):
    N = C.N
    w = p4_world(C, theri_x=13.2, tarbo_x=6.5, shell=False)
    w['theri'].place(0, place_on(w['ter'], 13.2, 0.4), 180)
    bush = sphere('voice_bush', place_on(w['ter'], 16.5, -4.0, 0.6), (1.4, 1.2, 1.0), leaf_mat('bushm', '#3f6a2a', '#5f8a3a'), None, 18)
    for f in range(int(N * 0.5), N, 6):
        key(bush, 'scale', f, (1.4, 1.2, 1.0)); key(bush, 'scale', f + 3, (1.47, 1.26, 1.06))
    bp = wpos(bush)
    run(C, [(0, mv(two(w['tarbo'], w['theri'], 0, side=-1, lens=26), 0.08)),
            (W(C, 'bushes', 1, 0.5) - 4, mv(at(bp + V(-3.0, -4.0, 0.6), bp, 36), 0.15))])


def S_p4_cousin(C):
    N = C.N
    w = p4_world(C, theri_x=13.2, tarbo_x=6.5, shell=False)
    ter = w['ter']
    fl = mk_fluffy(ter, 16.5, -4.0, 120)
    fl.place(0, place_on(ter, 16.5, -4.0, -1.0), 120)
    fl.place(8, place_on(ter, 16.5, -4.0, 0.4), 120)
    fl.place(14, place_on(ter, 16.0, -3.2), 120)
    talk_line(C, fl, amt=14)
    run(C, [(0, mv(face(fl, 14, side=1, lens=36, d=3.2), 0.12))])


# =================================================================== PART 5
def p5_world(C, poofed=False):
    w = set_plains(C, seed=21)
    ter = w['ter']
    w['theri'] = mk_theri(ter, 13.2, 0.4, 200, disguise=True, fluff=(1.0 if poofed else 0.0))
    w['fluffy'] = mk_fluffy(ter, 14.8, -2.2, 160, fluff=(1.0 if poofed else 0.9))
    w['tarbo'] = mk_tarbo(ter, 6.0, 0.6, 0)
    w['sap'] = sapling('sapling', place_on(ter, 14.0, 0.5))
    return w


def S_p5_hook(C):
    N = C.N
    w = p5_world(C)
    fl = w['fluffy']
    fl.body_rot(int(N * 0.4), 0, -8, 0); fl.body_rot(int(N * 0.7), 0, 8, 0)
    run(C, [(0, mv(face(fl, 0, side=1, lens=36, d=3.0), 0.15)),
            (W(C, 'fluffiest', 1, 0.6) - 4, mv(face(fl, 0, side=1, lens=30, d=4.5), 0.12))])


def S_p5_fact(C):
    """Beats: fossil card (compose) | Fluffy poses, fluff wobbling | Theri checks its own arm fuzz."""
    N = C.N
    w = p5_world(C)
    fl, th = w['fluffy'], w['theri']
    fs = fossil_slab('slab', (60.0, 60.0, w['z'] + 0.5), rot=(R(70), 0, 0))
    ff = W(C, 'feathers', 1, 0.4)
    fp = W(C, 'probably', 1, 0.7)
    for f in range(ff, fp, 8):
        fl.body_rot(f, 0, 6, 0); fl.body_rot(f + 4, 0, -6, 0)
    th.arm(fp, 1, -50, -60, -10, 20)
    th.look(fp + 4, 30, -20)
    run(C, [(0, mv(at((61.5, 57.0, w['z'] + 2.4), (60.0, 60.0, w['z'] + 0.6), 34), 0.15)),
            (ff - 4, mv(body(fl, ff, side=1, lens=32), 0.12)),
            (fp - 4, mv(face(th, fp + 6, side=1, lens=38), 0.1))])


def S_p5_plan(C):
    N = C.N
    w = p5_world(C)
    fl, th = w['fluffy'], w['theri']
    talk(fl, 0, int(N * 0.8), amt=10)
    fb = W(C, 'big', 1, 0.5)
    fl.place(fb, place_on(w['ter'], 14.8, -2.2), 160)
    run(C, [(0, mv(two(fl, th, 0, side=-1, lens=30), 0.08)),
            (fb - 4, mv(face(fl, fb, side=1, lens=40, d=3.0), 0.12)),
            (W(C, 'scary', 1, 0.85) - 4, mv(face(th, N - 1, side=-1, lens=40), 0.1))])


def S_p5_poof(C):
    N = C.N
    w = p5_world(C)
    fl, th = w['fluffy'], w['theri']
    f = 6
    th.poof(f, 1.0, 6, 0.0)
    fl.poof(f, 1.0, 6, 0.9)
    run(C, [(0, mv(two(fl, th, 0, side=-1, lens=28, d=9.0), 0.0))])


def S_p5_air(C):
    N = C.N
    w = p5_world(C, poofed=True)
    tb = w['tarbo']
    ter = w['ter']
    puffs = []
    rng = random.Random(5)
    for i in range(40):
        o = sphere(f'puff{i}', (13.5 + rng.uniform(-3, 3), rng.uniform(-3, 2), w['z'] + rng.uniform(1, 5)), (0.06,) * 3,
                   pbr('puffm', '#d8c6a8', rough=1.0), None, 8)
        for f in range(0, N, 12):
            key(o, 'location', f, (o.location.x - 0.25 * f / 12 + rng.uniform(-0.1, 0.1), o.location.y + rng.uniform(-0.1, 0.1), o.location.z + 0.05 * math.sin(f + i)))
    fn = W(C, 'nose', 1, 0.8)
    tb.head_rot(fn, -5, 0, 0); tb.head_rot(fn + 6, 8, 0, 0)
    run(C, [(0, mv(two(w['fluffy'], w['theri'], 0, side=-1, lens=28, d=8.0), 0.08)),
            (W(C, 'air', 1, 0.45) - 4, mv(at((11.0, -4.0, w['z'] + 2.5), (13.5, 0, w['z'] + 3.5), 24), 0.1)),
            (fn - 4, mv(face(tb, fn, side=1, lens=44, d=3.5), 0.1))])


def S_p5_result(C):
    N = C.N
    w = p5_world(C, poofed=True)
    fl, th = w['fluffy'], w['theri']
    fp = W(C, 'pillows', 1, 0.75)
    run(C, [(0, mv(two(fl, th, 0, side=1, lens=30, d=8.5), 0.08)),
            (fp - 6, mv(at((15.0, -9.0, w['z'] + 1.5), (14.0, -0.8, w['z'] + 1.6), 30), 0.1))])


def S_p5_rawr(C):
    N = C.N
    w = p5_world(C, poofed=True)
    fl = w['fluffy']
    talk_line(C, fl, amt=18)
    fl.arm(4, 1, -90, -30, -20, 20); fl.arm(4, -1, -90, -30, -20, 20)
    run(C, [(0, mv(face(fl, 4, side=1, lens=40, d=2.6), 0.15))])


def S_p5_tarbo(C):
    N = C.N
    w = p5_world(C, poofed=True)
    tb = w['tarbo']
    talk_line(C, tb, amt=14)
    for f in range(int(N * 0.6), N, 8):
        tb.head_rot(f, -10, 0, 4); tb.head_rot(f + 4, -4, 0, -4)
    run(C, [(0, mv(face(tb, 0, side=1, lens=40), 0.12)),
            (W(C, 'life', 1, 0.8) - 4, mv(body(tb, N - 1, side=-1, lens=30), 0.1))])


def S_p5_cliff(C):
    N = C.N
    w = p5_world(C, poofed=True)
    tb, fl, th = w['tarbo'], w['fluffy'], w['theri']
    fo = W(C, 'opened', 1, 0.2)
    ff = W(C, 'fainted', 1, 0.5)
    tb.jawk(fo, 0); tb.jawk(fo + 8, 36)
    tb.place(fo, place_on(w['ter'], 6.0, 0.6), 0); tb.place(ff, place_on(w['ter'], 8.0, 0.4), 0)
    key(fl.root, 'rotation_euler', ff, (0, 0, R(160)))
    key(fl.root, 'rotation_euler', ff + 10, (R(90), 0, R(160)))
    fe = W(C, 'expected', 1, 0.9)
    th.look(fe - 10, 0, 0); th.look(fe, -15, 0)
    run(C, [(0, mv(face(tb, fo + 8, side=1, lens=34), 0.15)),
            (ff - 4, mv(body(fl, ff, side=-1, lens=34), 0.05)),
            (W(C, 'theri', 1, 0.7) - 4, mv(face(th, fe, side=1, lens=46, d=3.2), 0.18))])


# =================================================================== PART 6
def p6_world(C):
    w = set_plains(C, seed=21)
    ter = w['ter']
    w['theri'] = mk_theri(ter, 13.2, 0.4, 200, disguise=True, fluff=0.0)
    w['tarbo'] = mk_tarbo(ter, 8.0, 0.4, 0)
    w['fluffy'] = mk_fluffy(ter, 14.8, -2.2, 160)
    key(w['fluffy'].root, 'rotation_euler', 0, (R(90), 0, R(160)))
    w['sap'] = sapling('sapling', place_on(ter, 14.0, 0.5))
    return w


def S_p6_hook(C):
    N = C.N
    w = p6_world(C)
    th = w['theri']
    f1 = 6
    th.arm(f1, 1, 0, 0, 0, 0); th.arm(f1 + 10, 1, -95, -35, -20, 28)
    th.arm(f1 + 6, -1, 0, 0, 0, 0); th.arm(f1 + 16, -1, -95, -35, -20, 28)
    fs = W(C, 'six', 1, 0.75)
    run(C, [(0, mv(at(wpos(th.root, 0) + V(-4.0, -3.0, 0.3), wpos(th.head, 0) + V(0, 0, -0.5), 24), 0.12)),
            (fs - 4, mv(face(th, fs, side=-1, lens=36, d=4.0), 0.12))])


def S_p6_fact(C):
    """Beats: six claws catch the sun | Tarbo's shades slide down | Tarbo backs away, tiny arms up."""
    N = C.N
    w = p6_world(C)
    th, tb = w['theri'], w['tarbo']
    th.arms_up(0)
    fn = W(C, 'hunting', 1, 0.45)
    fb = W(C, 'bullies', 1, 0.75)
    for o in tb.shades_objs:
        key(o, 'location', fn - 2, tuple(o.location))
        key(o, 'location', fn + 8, (o.location.x + 0.35, o.location.y, o.location.z - 0.18))
    tb.place(fb - 4, place_on(w['ter'], 8.0, 0.4), 0); tb.place(N - 1, place_on(w['ter'], 5.5, 0.4), 0)
    tb.walk(fb - 4, N, 50, -10, 0.03)
    hw = th.hand_world(4, 1)
    run(C, [(0, mv(at(hw + V(3.2, -4.0, 0.6), hw + V(0, 0, -0.4), 40), 0.1)),
            (fn - 4, mv(face(tb, fn + 4, side=1, lens=46, d=3.6), 0.08)),
            (fb - 4, mv(two(tb, th, fb, side=-1, lens=28), 0.08))])


def S_p6_tarbo(C):
    N = C.N
    w = p6_world(C)
    th, tb = w['theri'], w['tarbo']
    th.arms_up(0)
    tb.place(0, place_on(w['ter'], 5.5, 0.4), 0); tb.place(N - 1, place_on(w['ter'], 2.5, 0.6), 20)
    tb.walk(0, N, 50, -10, 0.03)
    talk_line(C, tb, amt=12)
    run(C, [(0, mv(face(tb, 0, side=1, lens=40), 0.08)),
            (W(C, 'scythed', 1, 0.55) - 4, mv(face(tb, int(N * 0.6), side=-1, lens=46, d=3.6), 0.08)),
            (W(C, 'leaving', 1, 0.85) - 4, mv(two(tb, th, N - 1, side=-1, lens=26), 0.08))])


def p6_family_world(C, tarbo=True):
    w = p6_world(C)
    ter = w['ter']
    w['dad'] = mk_dad(ter, 0.0, 6.0, -30)
    w['mom'] = mk_mom(ter, -2.0, 9.0, -35)
    w['kid'] = mk_kid(ter, 2.5, 7.5, -40)
    if tarbo:
        w['tarbo'].place(0, place_on(ter, 2.5, 0.6), 60)
    return w


def S_p6_family(C):
    N = C.N
    w = p6_family_world(C)
    dad, mom, kd = w['dad'], w['mom'], w['kid']
    for r_ in (dad, mom, kd):
        p0 = wpos(r_.root, 0)
        r_.place(0, tuple(p0 + V(-2.0, 4.0, 0)))
        r_.place(int(N * 0.55), tuple(p0))
        r_.walk(0, int(N * 0.55), 30, 20, 0.1)
    fm = W(C, 'mom', 1, 0.6)
    mom.head_rot(fm, -10, 0, 0)
    run(C, [(0, mv(at((8.0, -4.0, w['z'] + 3.0), (0.5, 6.5, w['z'] + 2.0), 28), 0.08)),
            (fm - 4, mv(face(mom, fm + 6, side=1, lens=40), 0.12))])


def S_p6_cousinrex(C):
    N = C.N
    w = p6_family_world(C)
    tb, dad = w['tarbo'], w['dad']
    talk_line(C, tb, amt=10)
    tb.head_rot(0, 0, 10, 0)
    run(C, [(0, mv(face(tb, 0, side=1, lens=40), 0.1)),
            (int(N * 0.6), mv(two(tb, dad, int(N * 0.6), side=1, lens=28), 0.06))])


def S_p6_lawn(C):
    N = C.N
    w = p6_family_world(C)
    tb, dad = w['tarbo'], w['dad']
    talk_line(C, dad, amt=20)
    dad.head_rot(0, 6, 0); dad.head_rot(8, -6, 0)
    tb.place(int(N * 0.5), place_on(w['ter'], 2.5, 0.6), 60); tb.place(N - 1, place_on(w['ter'], -1.0, -2.0), 230)
    run(C, [(0, mv(face(dad, 0, side=-1, lens=40, d=4.2), 0.12)),
            (int(N * 0.6), mv(two(tb, dad, int(N * 0.6), side=-1, lens=26, d=12.0), 0.06))])


def S_p6_mom(C):
    N = C.N
    w = p6_family_world(C, tarbo=False)
    mom = w['mom']
    talk_line(C, mom, amt=16)
    mom.head_rot(0, -6, 0, 8); mom.head_rot(N - 1, -12, 0, -6)
    run(C, [(0, mv(face(mom, 0, side=1, lens=40, d=3.8), 0.15))])


def S_p6_dad1(C):
    N = C.N
    w = p6_family_world(C, tarbo=False)
    dad, th = w['dad'], w['theri']
    talk_line(C, dad, amt=10)
    dad.head_rot(0, 0, 20, 0); dad.head_rot(int(N * 0.6), 4, 0, 0)
    run(C, [(0, mv(face(dad, 0, side=1, lens=40), 0.1)),
            (int(N * 0.65), mv(face(th, N - 1, side=-1, lens=40), 0.08))])


def S_p6_end(C):
    N = C.N
    w = set_home(C, theri_kw=dict(disguise=True, chef=True))
    dad, th = w['dad'], w['theri']
    fs = W(C, 'salad', 1, 0.3)
    fh = W(C, 'hated', 1, 0.55)
    fa = W(C, 'ate', 1, 0.85)
    dad.head_rot(fh, 0, 0, 0); dad.head_rot(fh + 8, 10, 0, 8)
    dad.jawk(fa, 0); dad.jawk(fa + 4, 18); dad.jawk(fa + 9, 0); dad.jawk(fa + 13, 18); dad.jawk(fa + 18, 0)
    run(C, [(0, mv(at((0.5, -12.0, w['z'] + 5.0), (-1.0, 0.0, w['z'] + 1.8), 28), 0.1)),
            (fs - 4, mv(face(th, fs, side=1, lens=40), 0.1)),
            (fh - 4, mv(face(dad, fh + 8, side=-1, lens=40), 0.12)),
            (fa - 4, mv(face(dad, fa + 8, side=1, lens=46, d=3.8), 0.1))])


def S_p6_dad(C):
    """'Pass the... fern dressing' -> the fake mustache falls off Theri into the salad."""
    N = C.N
    w = set_home(C, theri_kw=dict(disguise=True, chef=True))
    dad, th = w['dad'], w['theri']
    talk_line(C, dad, amt=12)
    fd = W(C, 'dressing', 1, 0.7)
    disg = th.acc['disg']
    show(disg, None, fd)
    bpy.context.scene.frame_set(fd)
    hp = th.head.matrix_world.translation.copy()
    st = sphere('falling_stache', tuple(hp + V(0.2, -0.3, -0.1)), (0.05 * 1.0, 0.11, 0.03), pbr('stache2', '#2e1d10', rough=0.9), None, 10)
    key(st, 'location', fd, tuple(hp + V(0.2, -0.3, -0.1)))
    key(st, 'location', fd + 12, (1.2, 0.6, w['z'] + 1.5))
    show(st, fd)
    run(C, [(0, mv(face(dad, 0, side=-1, lens=40), 0.1)),
            (fd - 6, mv(face(th, fd, side=1, lens=44, d=3.2), 0.05)),
            (fd + 10, mv(at((1.2, -0.8, w['z'] + 2.3), (1.2, 0.6, w['z'] + 1.45), 36), 0.15))])


def S_p6_out(C):
    N = C.N
    w = set_home(C, theri_kw=dict(disguise=False, chef=True))
    th, dad, mom, kd = w['theri'], w['dad'], w['mom'], w['kid']
    th.munch(0, N, 9, 10)
    dad.munch = None
    run(C, [(0, mv(face(th, 0, side=1, lens=40), 0.1)),
            (W(C, 'little', 1, 0.75) - 8, mv(at((9.0, -15.0, w['z'] + 7.0), (-1.0, 0.0, w['z'] + 1.8), 24), 0.0, drift=(0.0, -3.0, 2.0)))])
