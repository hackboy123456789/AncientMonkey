"""Shot functions S_<id>(C) for 'Why It Sucked to Be a Therizinosaurus' (6 Shorts).
STYLE.md rule 2: every shot is covered by camera segments of <= ~2.5 s; each segment moves (dolly/zoom/orbit)
and segments are joined by hard cuts. `cover()` enforces that."""
import bpy, math, random
from mathutils import Vector
from rcore import *
from rcast import *
from qcast import human
from tcast import *
from tri_shots import env_day, env_golden, env_storm, museum_room, place_on

SEG = 60   # max frames per camera segment (2.5 s @ 24 fps)


def V(*a):
    return Vector(a)


def plains(seed=3, clear=30, golden=False, **kw):
    if golden:
        return env_golden(seed=seed, clear=[(0, 0, clear)], **kw)
    return env_day(seed=seed, clear=[(0, 0, clear)], **kw)


def pop_in(o, f, s=1.0, dur=6):
    s3 = s if isinstance(s, tuple) else (s,) * 3
    key(o, 'scale', f - 1, (0.001,) * 3)
    key(o, 'scale', f + dur, tuple(v * 1.12 for v in s3))
    key(o, 'scale', f + dur + 4, s3)


def pop_out(o, f, s=1.0, dur=6):
    s3 = s if isinstance(s, tuple) else (s,) * 3
    key(o, 'scale', f - 1, s3)
    key(o, 'scale', f + dur, (0.001,) * 3)


def frame_of(C, word, occ=1, frac=0.5):
    return C.wt(word, occ, int(C.N * frac))


def hz_of(ter, x=0, y=0):
    return ground_z(ter, x, y)


def cover(cam, N, setups, cuts=None):
    """setups: [(p0, l0, lens0, p1, l1, lens1), ...]. Each runs over one segment, moving p0->p1.
    Segments are split at `cuts` (frames) or evenly; any segment longer than SEG is split again
    (the next setup continues the move from where the camera is, so there is always motion)."""
    n = len(setups)
    if cuts is None:
        k = max(n, math.ceil(N / SEG))
        cuts = [round(N * i / k) for i in range(1, k)]
    bounds = [0] + sorted(c for c in cuts if 0 < c < N) + [N]
    for i in range(len(bounds) - 1):
        f0, f1 = bounds[i], bounds[i + 1]
        p0, l0, z0, p1, l1, z1 = setups[i % n]
        if i >= n:   # re-used setup: mirror the move so it never repeats identically
            p0, p1, l0, l1, z0, z1 = p1, p0, l1, l0, z1, z0
        cam.at(f0, p0, l0, z0, 'LINEAR' if f1 - f0 > 2 else 'CONSTANT')
        cam.at(max(f0 + 1, f1 - 1), p1, l1, z1, 'LINEAR')
    return bounds


def theri_walk(a, ter, f0, f1, p0, heading, period=34, speed=0.9, **kw):
    d = speed * a.S / 0.8 * (f1 - f0) / period
    h = math.radians(heading)
    p1 = (p0[0] + d * math.cos(h), p0[1] + d * math.sin(h))
    a.place(f0, place_on(ter, *p0), heading, 'LINEAR')
    a.place(f1, place_on(ter, *p1), heading, 'LINEAR')
    a.walk(f0, f1, period, **kw)
    return p1


def rex_walk(r, ter, f0, f1, p0, p1, heading, period=30, amp=22):
    r.place(f0, place_on(ter, *p0), heading, 'LINEAR')
    r.place(f1, place_on(ter, *p1), heading, 'LINEAR')
    r.walk(f0, f1, period, amp)


def hologram(root, color='#5ad0ff', strength=2.5):
    m = pbr('holo', color, rough=0.3, alpha=0.28, emit=color, emit_s=strength)
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(m)
    return m


def tree_with_branch(ter, x, y, h=9.0, bz=5.2, heading=180, length=3.2):
    """A tall cycad-ish trunk with a leafy branch reaching toward -x (where the theri stands)."""
    z = ground_z(ter, x, y)
    bark = pbr('trunk', '#5a4028', rough=0.85)
    root = empty('btree', (x, y, z), rot=(0, 0, R(heading)))
    cone('btree_t', 0.45, 0.3, h, (0, 0, h / 2), bark, root, 12)
    lm = leaf_mat('canopy', '#3f6a2a', '#5a8a3a')
    for k in range(6):
        a = k / 6 * math.tau
        sphere(f'btree_c{k}', (1.4 * math.cos(a), 1.4 * math.sin(a), h + 0.3), (2.0, 2.0, 1.1), lm, root, 12)
    br = branch('br', (0, 0, bz), root, rot=(0, R(10), 0), length=length)
    return root, br


def red_storm_grade(N, flashes=()):
    return env_storm(seed=7, clear=[(0, 0, 30)], flashes=flashes, N=N)


# ================================================================== PART 1: giant claws, ate salad
def S_p1_hook(C):
    """Frame 1: huge claw fills the frame -> whip to the theri munching a leaf (the hook text sits on top)."""
    N = C.N
    ter = plains(seed=3, clear=30, az=35, el=26, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 0)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    a.head_rot(0, 10, 0); a.munch(0, N, 8, 14)
    hz = hz_of(ter)
    lf = sphere('leaf', (0.5, 0, -0.12), (0.22, 0.1, 0.03), leaf_mat('lf', '#4f8a3a'), a.jaw, 8)
    cl = a.hand_world(0, -1)
    h = a.head_world(0)
    cam = Cam(30, 4)
    fs = frame_of(C, 'salad', 1, 0.6)
    cover(cam, N, [((cl.x + 1.6, cl.y - 2.2, cl.z + 0.2), (cl.x + 0.2, cl.y, cl.z - 0.4), 30,
                    (cl.x + 1.3, cl.y - 1.7, cl.z + 0.3), (cl.x + 0.2, cl.y, cl.z - 0.5), 34),
                   ((h.x + 2.6, h.y - 3.4, h.z - 0.2), (h.x + 0.2, h.y, h.z - 0.1), 32,
                    (h.x + 2.0, h.y - 2.6, h.z - 0.1), (h.x + 0.2, h.y, h.z - 0.1), 38)], cuts=[fs - 6])


def S_p1_title(C):
    N = C.N
    ter = plains(seed=5, clear=34, golden=True, az=40, el=12, trees=45, ferns=80, fern_r=(14, 80))
    a = Theri('a', place_on(ter, 0, 0), -20)
    theri_walk(a, ter, 0, N, (-1.0, 0.4), -20)
    a.arms_rest(0)
    hz = hz_of(ter)
    cam = Cam(26, 5)
    cover(cam, N, [((9.0, -9.0, hz + 1.2), (0, 0, hz + 2.8), 26, (7.5, -7.6, hz + 1.0), (0.4, 0, hz + 3.0), 28),
                   ((1.5, -6.5, hz + 0.6), (1.2, 0, hz + 3.6), 22, (2.2, -5.8, hz + 0.5), (1.4, 0, hz + 3.8), 20)])


def S_p1_claws(C):
    """1 m claw next to a human for scale; three-claw hand; 'longest claws ever' push-in."""
    N = C.N
    ter = plains(seed=11, clear=30, az=50, el=30, trees=35, ferns=60, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 0)
    a.stand(0); a.breathe(0, N)
    a.arms_rest(0)
    fh = frame_of(C, 'hand', 1, 0.1)
    fm = frame_of(C, 'meter', 1, 0.35)
    fl = frame_of(C, 'longest', 1, 0.7)
    a.arm(fh, -1, -40, -30, -10, 12)
    a.arm(fl, -1, -95, -35, -20, 28)
    hp = human('h', place_on(ter, 2.6, -2.4), 110)
    cl = a.hand_world(fh, -1)
    rl = ruler('ruler', (cl.x + 0.5, cl.y - 0.55, cl.z - 1.0), 1.0, rot=(0, R(-90), 0))
    pop_in(rl, fm, 1.0, 6)
    hz = hz_of(ter)
    cl2 = a.hand_world(fl, -1)
    cam = Cam(32, 4)
    cover(cam, N, [((cl.x + 3.2, cl.y - 4.5, hz + 1.4), (cl.x, cl.y, hz + 1.0), 30, (cl.x + 2.7, cl.y - 3.8, hz + 1.3), (cl.x, cl.y, hz + 1.0), 32),
                   ((cl.x + 1.2, cl.y - 2.0, cl.z), (cl.x + 0.3, cl.y, cl.z - 0.5), 34, (cl.x + 1.0, cl.y - 1.6, cl.z - 0.1), (cl.x + 0.3, cl.y, cl.z - 0.5), 38),
                   ((1.0, -10.5, hz + 1.5), (1.0, 0, hz + 2.4), 30, (1.6, -9.5, hz + 1.2), (1.4, 0, hz + 2.6), 28),
                   ((cl2.x + 3.5, cl2.y - 3.5, cl2.z + 0.3), (cl2.x, cl2.y, cl2.z), 28, (cl2.x + 2.4, cl2.y - 2.4, cl2.z + 0.2), (cl2.x, cl2.y, cl2.z), 34)],
          cuts=[fm - 4, fl - 30, fl])


def S_p1_scary(C):
    """Dark storm: low angle, arms up, lightning on 'half'."""
    N = C.N
    fk = frame_of(C, 'killer', 1, 0.4)
    fh = frame_of(C, 'half', 1, 0.85)
    ter = red_storm_grade(N, flashes=(fk, fh))
    a = Theri('a', place_on(ter, 0, 0), -10)
    a.stand(0); a.arms_rest(0)
    a.arms_up(fk)
    a.head_rot(fk, -12, 0); a.jawk(fk, 0); a.jawk(fk + 6, 22); a.jawk(fh, 18)
    hz = hz_of(ter)
    point('rim', (-4, 3, 7), '#ff4a3a', 3000, 1.0)
    cam = Cam(22, 4)
    cover(cam, N, [((6.0, -6.5, hz + 0.4), (1.0, 0, hz + 3.5), 22, (5.0, -5.4, hz + 0.3), (1.2, 0, hz + 3.6), 20),
                   ((3.2, -3.0, hz + 0.3), (1.6, -0.4, hz + 2.5), 18, (2.8, -2.6, hz + 0.3), (1.6, -0.4, hz + 2.8), 16),
                   ((8.5, -2.0, hz + 1.0), (1.0, 0, hz + 3.0), 26, (7.5, -1.4, hz + 0.8), (1.0, 0, hz + 3.2), 22)],
          cuts=[fk + 4, fh - 6])
    cam.shake(fh, 0.08, 10)


def S_p1_leaves(C):
    """'Nope' hard cut to sunshine: reaches up, pulls a branch, munches; goat-with-knives push-in."""
    N = C.N
    ter = plains(seed=14, clear=30, az=45, el=34, trees=40, ferns=80, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 0)
    tr, br = tree_with_branch(ter, 6.2, -0.3, 8.5, 4.8, 180, 4.2)
    a.stand(0); a.breathe(0, N)
    fp = frame_of(C, 'pull', 1, 0.2)
    fe = frame_of(C, 'eat', 1, 0.5)
    fg = frame_of(C, 'goat', 1, 0.8)
    a.arms_rest(0); a.reach(fp, -1)
    a.pull(fp + 22, -1)
    key(br, 'rotation_euler', fp + 10, (0, R(10), 0)); key(br, 'rotation_euler', fp + 24, (0, R(28), 0))
    a.head_rot(fp, -8, 0); a.head_rot(fe, 14, 0)
    a.munch(fe, N, 8, 16)
    hz = hz_of(ter)
    h = a.head_world(fe)
    cam = Cam(28, 5)
    cover(cam, N, [((3.5, -9.5, hz + 2.0), (2.6, 0, hz + 3.8), 26, (4.0, -8.6, hz + 2.2), (2.8, 0, hz + 3.9), 28),
                   ((h.x + 2.2, h.y - 2.8, h.z), (h.x + 0.3, h.y, h.z), 34, (h.x + 1.8, h.y - 2.2, h.z), (h.x + 0.3, h.y, h.z), 40),
                   ((-2.0, -9.0, hz + 1.2), (1.0, 0, hz + 2.6), 24, (-1.0, -7.6, hz + 1.0), (1.4, 0, hz + 2.8), 26)],
          cuts=[fe - 4, fg - 4])


def S_p1_loop(C):
    """Zoom into the claw, ending on the same framing as p1_hook frame 1 (seamless loop)."""
    N = C.N
    ter = plains(seed=3, clear=30, az=35, el=26, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 0)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    a.head_rot(0, 10, 0)
    cl = a.hand_world(0, -1)
    hz = hz_of(ter)
    cam = Cam(30, 4)
    cover(cam, N, [((6.0, -10.0, hz + 2.5), (1.0, 0, hz + 2.6), 26, (4.2, -6.8, hz + 1.6), (cl.x, cl.y, cl.z - 0.2), 28),
                   ((cl.x + 2.6, cl.y - 3.6, cl.z + 0.4), (cl.x + 0.2, cl.y, cl.z - 0.4), 28, (cl.x + 1.6, cl.y - 2.2, cl.z + 0.2), (cl.x + 0.2, cl.y, cl.z - 0.4), 30)],
          cuts=[N // 2])


# ================================================================== PART 2: thought it was a turtle
def _dig_site(seed=21):
    ter = plains(seed=seed, clear=30, az=60, el=40, trees=8, ferns=10, fern_r=(20, 80))
    for o in bpy.data.objects:
        if o.name.startswith('ground') and o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(ground_mat('sand', '#c8a878', '#b89a68', '#d8bc8a'))
    return ter


def S_p2_hook(C):
    N = C.N
    museum_room()
    t, neck, claws = turtle('t', (0, 0, 0), -20, 1.0)
    key(neck, 'rotation_euler', 0, (0, R(-5), R(-10)))
    key(neck, 'rotation_euler', N, (0, R(-12), R(15)))
    point('key', (3, -6, 6), '#fff2d8', 2500, 1.0)
    point('fill', (-5, -3, 3), '#a8c0ff', 800, 1.0)
    cam = Cam(28, 4)
    cover(cam, N, [((6.5, -6.5, 2.2), (0.6, 0, 1.0), 26, (5.4, -5.2, 2.0), (0.8, 0, 1.0), 30)])


def S_p2_find(C):
    N = C.N
    ter = _dig_site()
    hz = hz_of(ter)
    tent = dig_tent('tent', place_on(ter, -4, 3), 20)
    c1 = big_claw('c1', place_on(ter, 0.0, 0.0, -0.05), 0.75, rot=(R(80), 0, R(30)))
    c2 = big_claw('c2', place_on(ter, 0.7, 0.4, -0.05), 0.55, rot=(R(85), 0, R(-50)))
    c3 = big_claw('c3', place_on(ter, -0.5, 0.6, -0.05), 0.5, rot=(R(80), 0, R(140)))
    for k, (x, y) in enumerate(((1.8, -1.0), (2.2, -0.7))):
        human(f'dig{k}', place_on(ter, x, y), 150 + 30 * k, shirt='#8a7a5a', hat=True)
    fc = frame_of(C, 'claws', 2, 0.55)
    fs = frame_of(C, 'skull', 1, 0.8)
    q = box('noskull', (0.01, 0.01, 0.01), (0, 0, hz + 0.1), pbr('n', '#000000'))
    cam = Cam(28, 4)
    cover(cam, N, [((-6.0, -9.0, hz + 3.0), (-1.0, 1.0, hz + 1.0), 24, (-5.0, -7.6, hz + 2.6), (-0.6, 0.8, hz + 0.9), 26),
                   ((2.6, -2.8, hz + 1.4), (0.1, 0.3, hz + 0.2), 30, (2.0, -2.2, hz + 1.2), (0.1, 0.3, hz + 0.2), 34),
                   ((0.2, 0.3, hz + 3.2), (0.1, 0.31, hz), 40, (0.2, 0.3, hz + 2.6), (0.1, 0.31, hz), 46)],
          cuts=[fc - 30, fs - 20])


def S_p2_turtle(C):
    """Cartoon giant turtle with scythe claws under water cutting seaweed."""
    N = C.N
    world('#0e3a5a', '#2a7aa0', 0.8, None, ground='#0a2030')
    sun(-30, 60, 2.5, '#bfe8ff', 4.0)
    grade('#1e5a7a', 4, 60, 0.85, lift=(0.95, 1.0, 1.06), gain=(0.9, 1.0, 1.1))
    floor = box('seabed', (80, 80, 0.2), (0, 0, -0.1), ground_mat('seabed', '#6a7a5a', '#4a6a4a', '#8a8a6a'))
    t, neck, claws = turtle('t', (0, 0, 0.1), 0, 1.0)
    rng = random.Random(3)
    weeds = []
    lm = leaf_mat('kelp', '#3a7a3a', '#5aa04a')
    for k in range(14):
        x, y = rng.uniform(2.5, 7), rng.uniform(-3, 3)
        w = tube(f'weed{k}', [(0, 0, 0), (0.2, 0, 1.2), (-0.1, 0, 2.4), (0.15, 0, 3.4)], [0.08, 0.07, 0.06, 0.02], lm, None, seg=6, loc=(x, y, 0))
        wobble(w, 'rotation_euler', 0, 0.12, 40, k * 3)
        weeds.append(w)
    fs = frame_of(C, 'seaweed', 1, 0.6)
    fu = frame_of(C, 'under', 1, 0.85)
    for k, w in enumerate(weeds[:5]):
        key(w, 'scale', fs + 2 * k - 1, (1, 1, 1)); key(w, 'scale', fs + 2 * k + 3, (1, 1, 0.35))
    for c in claws:
        key(c, 'rotation_euler', fs - 6, c.rotation_euler[:]); key(c, 'rotation_euler', fs + 4, (c.rotation_euler.x, c.rotation_euler.y - R(40), 0))
        key(c, 'rotation_euler', fs + 12, c.rotation_euler[:])
    bub = pbr('bubble', '#e8f6ff', rough=0.05, spec=1.0, alpha=0.5)
    for k in range(24):
        b = sphere(f'bub{k}', (rng.uniform(-2, 5), rng.uniform(-2, 2), rng.uniform(0.5, 2)), (0.06,) * 3, bub, None, 8)
        key(b, 'location', fu, b.location[:], 'LINEAR')
        key(b, 'location', N, (b.location.x, b.location.y, b.location.z + 3.5), 'LINEAR')
    cam = Cam(26, 4)
    cover(cam, N, [((-2.0, -9.0, 2.0), (1.0, 0, 1.2), 26, (-0.6, -8.0, 1.8), (1.4, 0, 1.2), 28),
                   ((5.8, -4.4, 1.4), (2.8, 0, 1.0), 28, (5.0, -3.6, 1.3), (2.8, 0, 1.0), 32),
                   ((2.6, -3.0, 1.0), (1.8, 0.4, 0.8), 30, (2.3, -2.4, 0.9), (1.8, 0.4, 0.8), 34),
                   ((9.0, -7.0, 3.5), (1.0, 0, 1.2), 24, (8.0, -6.0, 3.0), (1.0, 0, 1.2), 26)],
          cuts=[fs - 40, fs - 6, fu - 4])


def S_p2_name(C):
    """SCYTHE LIZARD: a scythe swoosh past a claw."""
    N = C.N
    museum_room()
    c = big_claw('c', (0, 0, 0.9), 1.0, rot=(0, 0, R(90)))
    box('plinth', (0.9, 0.9, 0.9), (0, 0, 0.45), pbr('plinth', '#2a2622', rough=0.7))
    fsc = frame_of(C, 'scythe', 1, 0.6)
    sc_ = scythe('scythe', (-3, 1.0, 0), rot=(0, 0, R(-20)), s=1.0)
    key(sc_, 'location', fsc - 10, (-3.5, 1.0, 0)); key(sc_, 'location', fsc + 4, (-0.6, 0.9, 0))
    pop_in(sc_, fsc - 10, 1.0, 4)
    spot('sp', (1.5, -2.5, 4.5), (0, 0, 1.2), '#fff2d8', 3000, 35, 0.5)
    point('fill', (-3, -3, 2), '#a8c0ff', 500, 1.0)
    cam = Cam(32, 3)
    cover(cam, N, [((2.4, -2.6, 1.6), (0.1, 0, 1.3), 34, (2.0, -2.1, 1.5), (0.1, 0, 1.3), 40),
                   ((-1.4, -3.6, 1.9), (-0.4, 0.3, 1.4), 26, (-1.0, -3.0, 1.8), (-0.3, 0.3, 1.4), 30)],
          cuts=[fsc - 12])


def S_p2_truth(C):
    """Turtle 'unfolds' into the dinosaur (swap with pop), then a confused head tilt."""
    N = C.N
    ter = plains(seed=23, clear=30, az=50, el=30, trees=35, ferns=60, fern_r=(14, 70))
    hz = hz_of(ter)
    t, neck, claws = turtle('t', place_on(ter, 0.5, 0), -10, 1.0)
    a = Theri('a', place_on(ter, 0, 0), -10)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    fd = frame_of(C, 'dinosaur', 1, 0.45)
    ft = frame_of(C, 'turtle', 2, 0.85)
    pop_out(t, fd - 2, 1.0, 5)
    pop_in(a.root, fd, 0.8, 7)
    a.look(fd + 20, 0, 0, 0); a.look(fd + 34, 0, 0, 22)
    t2, n2, c2 = turtle('t2', place_on(ter, 2.6, -1.4), 30, 0.35)
    pop_in(t2, ft - 2, 0.35, 5)
    a.head_rot(ft, 22, -25)
    h = a.head_world(fd + 30)
    cam = Cam(28, 4)
    cover(cam, N, [((7.0, -9.0, hz + 2.4), (0.5, 0, hz + 1.2), 26, (6.0, -7.8, hz + 2.2), (0.5, 0, hz + 1.4), 28),
                   ((9.0, -11.0, hz + 2.2), (1.0, 0, hz + 2.8), 24, (7.8, -9.6, hz + 2.0), (1.0, 0, hz + 3.0), 26),
                   ((h.x + 2.4, h.y - 3.0, h.z), (h.x, h.y, h.z), 32, (h.x + 1.9, h.y - 2.4, h.z), (h.x, h.y, h.z), 38),
                   ((5.0, -5.5, hz + 1.2), (2.0, -0.6, hz + 2.4), 24, (4.4, -4.8, hz + 1.0), (2.0, -0.8, hz + 2.2), 26)],
          cuts=[fd - 4, fd + 26, ft - 6])


def S_p2_loop(C):
    """Push in on a sad old 'turtle' drawing on a museum board (back to the p2_hook turtle)."""
    N = C.N
    museum_room()
    t, neck, claws = turtle('t', (0, 0, 0), -20, 1.0)
    key(neck, 'rotation_euler', 0, (0, R(10), R(-10)))
    key(neck, 'rotation_euler', N, (0, R(14), R(-10)))
    point('key', (3, -6, 6), '#fff2d8', 2500, 1.0)
    cam = Cam(28, 4)
    cover(cam, N, [((9.0, -9.0, 3.0), (0.6, 0, 1.0), 24, (7.6, -7.6, 2.6), (0.6, 0, 1.0), 26),
                   ((6.5, -6.5, 2.2), (0.6, 0, 1.0), 26, (6.5, -6.5, 2.2), (0.6, 0, 1.0), 26)], cuts=[N // 2])


# ================================================================== PART 3: born into a meat-eating family
def _lineup(ter):
    r = TRex('rex', place_on(ter, -9, 1.5), 0, 0.55)
    v = TRex('raptor', place_on(ter, -3.6, 0.8), 0, 0.16)
    for o in [v.root] + list(v.root.children_recursive):
        if o.type == 'MESH' and o.data.materials and 'skin' in o.data.materials[0].name:
            o.data.materials[0] = skin_mat('rap_skin', '#6a4a2a', '#a07a4a', '#d8c8a0', z0=0.4, z1=0.8, scale=0.3, mottle='#3a2a18')
    a = Theri('a', place_on(ter, 2.0, 0), 0)
    return r, v, a


def S_p3_hook(C):
    N = C.N
    ter = plains(seed=31, clear=34, az=40, el=28, trees=35, ferns=60, fern_r=(18, 80))
    r, v, a = _lineup(ter)
    r.stand(0); a.stand(0); a.arms_rest(0); a.breathe(0, N)
    r.roar(10, 30, 30)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cover(cam, N, [((-3.0, -16.0, hz + 2.0), (-3.0, 0, hz + 2.4), 24, (-1.0, -15.0, hz + 2.0), (-1.0, 0, hz + 2.4), 26)])


def S_p3_family(C):
    N = C.N
    ter = plains(seed=31, clear=34, az=40, el=28, trees=35, ferns=60, fern_r=(18, 80))
    r, v, a = _lineup(ter)
    r.stand(0); v.stand(0); a.stand(0); a.arms_rest(0); a.breathe(0, N)
    ft = frame_of(C, 'tyrannosaurus', 1, 0.3)
    fv = frame_of(C, 'velociraptor', 1, 0.45)
    fm = frame_of(C, 'meat', 1, 0.85)
    r.roar(ft, 26, 30)
    v.jawk(fv, 0); v.jawk(fv + 5, 35); v.jawk(fv + 14, 0)
    hz = hz_of(ter)
    st = plate_dish('steak', place_on(ter, -6.5, -2.0, 0.0), None, 'steak')
    st.scale = (2.5, 2.5, 2.5)
    pop_in(st, fm - 2, 2.5, 6)
    cam = Cam(26, 5)
    cover(cam, N, [((4.0, -11.0, hz + 3.0), (2.6, 0, hz + 3.4), 26, (2.5, -10.5, hz + 2.8), (1.6, 0, hz + 3.2), 26),
                   ((-4.0, -9.0, hz + 2.5), (-8.6, 1.5, hz + 3.0), 26, (-5.0, -8.0, hz + 2.4), (-8.6, 1.5, hz + 3.0), 30),
                   ((-1.6, -3.0, hz + 0.6), (-3.4, 0.8, hz + 0.6), 26, (-2.0, -2.6, hz + 0.6), (-3.4, 0.8, hz + 0.6), 30),
                   ((-3.5, -7.5, hz + 2.0), (-6.5, -1.0, hz + 0.6), 26, (-4.0, -6.0, hz + 1.6), (-6.5, -1.5, hz + 0.5), 30)],
          cuts=[ft - 6, fv - 6, fm - 8])


def S_p3_switch(C):
    """Beak + leaf-shaped teeth close-up, then a fern 'menu' board."""
    N = C.N
    ter = plains(seed=33, clear=30, az=45, el=32, trees=40, ferns=90, fern_r=(10, 70))
    a = Theri('a', place_on(ter, 0, 0), 0)
    a.stand(0); a.arms_rest(0); a.breathe(0, N)
    fl = frame_of(C, 'leaf', 1, 0.3)
    fb = frame_of(C, 'beak', 1, 0.5)
    fp = frame_of(C, 'plants', 1, 0.85)
    a.head_rot(0, 20, 0)
    a.jawk(fl - 2, 0); a.jawk(fl + 4, 20); a.jawk(fb + 10, 4)
    tm = pbr('leaftooth', '#efe6cc', rough=0.4)
    for k in range(5):
        cone(f'tooth{k}', 0.025, 0.0, 0.05, (0.18 + 0.05 * k, -0.06, -0.07), tm, a.head, 6, rot=(R(180), 0, 0))
    a.munch(fp, N, 8, 16)
    lf = sphere('leaf', (0.5, 0, -0.12), (0.25, 0.12, 0.03), leaf_mat('lf', '#4f8a3a'), a.jaw, 8)
    pop_in(lf, fp - 2, (0.25, 0.12, 0.03), 4)
    hz = hz_of(ter)
    h = a.head_world(fl)
    cam = Cam(30, 3)
    cover(cam, N, [((6.0, -10.0, hz + 3.0), (2.0, 0, hz + 3.0), 24, (5.0, -8.5, hz + 3.2), (2.2, 0, hz + 3.4), 26),
                   ((h.x + 1.6, h.y - 1.4, h.z - 0.1), (h.x + 0.2, h.y, h.z - 0.1), 40, (h.x + 1.3, h.y - 1.1, h.z - 0.1), (h.x + 0.2, h.y, h.z - 0.1), 46),
                   ((h.x + 2.2, h.y + 1.8, h.z + 0.2), (h.x + 0.3, h.y, h.z - 0.1), 36, (h.x + 1.8, h.y + 1.4, h.z + 0.1), (h.x + 0.3, h.y, h.z - 0.1), 40),
                   ((h.x + 3.2, h.y - 3.4, h.z - 0.4), (h.x, h.y, h.z - 0.2), 30, (h.x + 2.6, h.y - 2.8, h.z - 0.3), (h.x, h.y, h.z - 0.2), 34)],
          cuts=[fl - 8, fb - 4, fp - 6])


def _dinner(ter):
    hz = hz_of(ter)
    tb = dinner_table('table', place_on(ter, 0, 0), 0, 1.2)
    r = TRex('rex', place_on(ter, -2.2, 1.9), -90, 0.42)
    v = TRex('raptor', place_on(ter, -2.6, -1.5), 70, 0.2)
    a = Theri('a', place_on(ter, 3.4, 1.2), 200, 0.5)
    tz = hz + 1.0 * 1.2 + 0.1
    s1 = plate_dish('pr', (-1.9, 0.5, tz), None, 'steak')
    s2 = plate_dish('pv', (-1.9, -0.5, tz), None, 'steak')
    s3 = plate_dish('pt', (1.9, 0.3, tz), None, 'ferns')
    for o in (s1, s2, s3):
        o.scale = (1.4, 1.4, 1.4)
    point('lamp', (0, 0, hz + 6), '#ffd8a0', 1500, 1.0)
    return r, v, a, s3, tz


def S_p3_dinner(C):
    N = C.N
    ter = plains(seed=35, clear=30, golden=True, az=35, el=10, trees=30, ferns=50, fern_r=(14, 70))
    r, v, a, bowl, tz = _dinner(ter)
    r.stand(0); v.stand(0); a.stand(0); a.arms_rest(0)
    fs = frame_of(C, 'steak', 1, 0.35)
    ff = frame_of(C, 'ferns', 1, 0.85)
    r.head_rot(fs - 6, 0); r.head_rot(fs + 2, 18)
    for f in range(fs + 2, ff, 10):
        r.jawk(f, 20); r.jawk(f + 5, 0)
    a.head_rot(ff - 6, 0); a.head_rot(ff + 4, 20, 0)
    hz = hz_of(ter)
    cam = Cam(26, 4)
    cover(cam, N, [((0.0, -8.0, hz + 2.8), (0, 0.5, hz + 2.0), 26, (0.6, -7.2, hz + 2.6), (0, 0.5, hz + 2.0), 28),
                   ((-0.6, -3.0, tz + 0.8), (-2.4, 0.6, tz), 32, (-1.0, -2.4, tz + 0.7), (-2.4, 0.6, tz), 36),
                   ((5.0, -2.0, tz + 0.6), (2.4, 0.4, tz + 0.1), 30, (4.4, -1.4, tz + 0.5), (2.4, 0.4, tz + 0.1), 34)],
          cuts=[fs - 6, ff - 8])


def S_p3_salt(C):
    N = C.N
    ter = plains(seed=35, clear=30, golden=True, az=35, el=10, trees=30, ferns=50, fern_r=(14, 70))
    r, v, a, bowl, tz = _dinner(ter)
    r.stand(0); v.stand(0); a.stand(0); a.arms_rest(0)
    salt = cone('salt', 0.08, 0.06, 0.25, (-1.2, 0.0, tz + 0.12), pbr('saltm', '#f2f2f2', rough=0.3), None, 12)
    fsa = frame_of(C, 'salt', 1, 0.3)
    fd = frame_of(C, 'dressing', 1, 0.85)
    key(salt, 'location', fsa, salt.location[:]); key(salt, 'location', fsa + 12, (-2.1, 0.5, tz + 0.12))
    jar = cone('dress', 0.1, 0.1, 0.3, (1.6, 0.2, tz + 0.15), pbr('dressm', '#7ab04a', rough=0.3, spec=0.6), None, 12)
    pop_in(jar, fd - 2, 1.0, 6)
    r.head_rot(fsa, -10, 25)
    a.head_rot(fd - 10, 0); a.head_rot(fd, 15, -10)
    hz = hz_of(ter)
    cam = Cam(28, 4)
    cover(cam, N, [((-6.0, -4.5, tz + 2.0), (-2.6, 1.6, tz + 1.0), 26, (-5.2, -3.8, tz + 1.8), (-2.6, 1.6, tz + 1.0), 30),
                   ((5.4, -2.6, tz + 1.4), (2.6, 1.2, tz + 0.6), 30, (4.6, -2.0, tz + 1.2), (2.4, 1.0, tz + 0.4), 34)],
          cuts=[fd - 20])


def S_p3_loop(C):
    """T. rex slams a door; door bounces (loops into 'Born into a family of meat eaters')."""
    N = C.N
    ter = plains(seed=31, clear=34, az=40, el=28, trees=35, ferns=60, fern_r=(18, 80))
    hz = hz_of(ter)
    d, hinge = door('door', place_on(ter, 0, 0), 0, 1.0)
    a = Theri('a', place_on(ter, 3.4, 0), 180, 0.5)
    a.stand(0); a.arms_rest(0)
    fb = frame_of(C, 'back', 1, 0.6)
    key(hinge, 'rotation_euler', 0, (0, 0, R(-70)))
    key(hinge, 'rotation_euler', fb - 6, (0, 0, R(-70)))
    key(hinge, 'rotation_euler', fb, (0, 0, R(0)), 'LINEAR')
    key(hinge, 'rotation_euler', fb + 4, (0, 0, R(-6)))
    key(hinge, 'rotation_euler', fb + 8, (0, 0, R(0)))
    cam = Cam(26, 4)
    cover(cam, N, [((7.0, -4.0, hz + 2.4), (0.5, 0, hz + 2.0), 24, (6.0, -3.2, hz + 2.2), (0.5, 0, hz + 2.0), 28)])
    cam.shake(fb, 0.06, 8)


# ================================================================== PART 4: built like a pear
def S_p4_hook(C):
    N = C.N
    ter = plains(seed=41, clear=30, az=45, el=30, trees=40, ferns=60, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 90)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    hz = hz_of(ter)
    pr = pear('pear', place_on(ter, 3.0, -3.0), 1.4)
    cam = Cam(26, 4)
    cover(cam, N, [((1.0, -13.0, hz + 2.5), (0.6, 0, hz + 2.6), 26, (0.6, -11.5, hz + 2.3), (0.6, 0, hz + 2.6), 28)])


def S_p4_body(C):
    """Name on screen; x-ray belly glow orbit."""
    N = C.N
    ter = plains(seed=43, clear=30, az=50, el=30, trees=35, ferns=60, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 0)
    a.stand(0); a.breathe(0, N, 50, 0.04); a.arms_rest(0)
    fe = frame_of(C, 'leaves', 1, 0.2)
    fg = frame_of(C, 'gut', 1, 0.45)
    fh = frame_of(C, 'hips', 1, 0.7)
    a.head_rot(fe, 14, 0); a.munch(fe, fg, 8, 16)
    gut = sphere('gut', (0.5, 0, 2.3), (1.0, 0.8, 0.8), emission('gutglow', '#ff9a4a', 4.0), a.body, 16)
    pop_in(gut, fg, (1.0, 0.8, 0.8), 6)
    hz = hz_of(ter)
    cam = Cam(26, 5)
    cover(cam, N, [((5.0, -9.0, hz + 3.0), (2.0, 0, hz + 3.4), 26, (4.0, -8.0, hz + 3.0), (2.0, 0, hz + 3.6), 28),
                   ((0.4, -8.0, hz + 1.8), (0.4, 0, hz + 1.8), 28, (2.5, -7.5, hz + 1.8), (0.4, 0, hz + 1.8), 28),
                   ((-6.0, -5.5, hz + 2.2), (0, 0, hz + 2.0), 26, (-6.5, -3.0, hz + 2.2), (0, 0, hz + 2.0), 26),
                   ((-1.0, -6.0, hz + 0.6), (0, 0, hz + 2.2), 22, (0.5, -6.4, hz + 0.6), (0, 0, hz + 2.2), 22)],
          cuts=[fe + 30, fg - 6, fh - 6])


def S_p4_slow(C):
    """Pear-silhouette overlay; then legs crawling; 'very slow' slow-mo push."""
    N = C.N
    ter = plains(seed=45, clear=30, az=40, el=24, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, -1, 0), 0)
    a.arms_rest(0)
    theri_walk(a, ter, 0, N, (-1.0, 0.0), 0, period=56, speed=0.5)
    fp = frame_of(C, 'belly', 1, 0.4)
    pr = pear('pearsil', (0.4, -1.3, 0.6), 3.6, a.root)
    for o in [pr] + list(pr.children_recursive):
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(pbr('silm', '#b8c83a', rough=0.4, alpha=0.35, emit='#b8c83a', emit_s=1.5))
    pop_in(pr, fp, 3.6, 6)
    pop_out(pr, fp + 44, 3.6, 6)
    fv = frame_of(C, 'very', 1, 0.8)
    hz = hz_of(ter)
    cam = Cam(26, 4)
    cover(cam, N, [((0.0, -12.0, hz + 2.6), (0.0, 0, hz + 2.6), 24, (0.8, -11.0, hz + 2.4), (0.4, 0, hz + 2.6), 26),
                   ((1.0, -3.6, hz + 0.4), (0.4, -0.4, hz + 0.6), 26, (1.6, -3.4, hz + 0.4), (0.8, -0.4, hz + 0.6), 26),
                   ((5.0, -5.0, hz + 1.0), (0.6, 0, hz + 2.6), 22, (4.4, -4.2, hz + 0.9), (0.8, 0, hz + 2.8), 24)],
          cuts=[fp + 46, fv - 6])


def S_p4_flee(C):
    """Waddle chase; a snail overtakes it."""
    N = C.N
    ter = plains(seed=47, clear=34, az=40, el=26, trees=40, ferns=60, fern_r=(16, 80))
    a = Theri('a', place_on(ter, -2, 0), 0)
    a.arms_rest(0)
    theri_walk(a, ter, 0, N, (-2.0, 0.0), 0, period=30, speed=0.8, waddle=12)
    r = TRex('tb', place_on(ter, -14, 1), 0, 0.5)
    rex_walk(r, ter, 0, N, (-16, 1), (-9, 1), 0, 28, 22)
    sn = snail('snail', place_on(ter, -0.5, -2.2), 0, 2.0)
    fw = frame_of(C, 'waddle', 1, 0.6)
    key(sn, 'location', fw - 20, place_on(ter, 0.0, -2.2)); key(sn, 'location', N, place_on(ter, 5.5, -2.2))
    hz = hz_of(ter)
    cam = Cam(26, 4)
    cover(cam, N, [((-4.0, -12.0, hz + 2.6), (-6.0, 0, hz + 2.4), 24, (-2.0, -12.0, hz + 2.6), (-4.0, 0, hz + 2.4), 24),
                   ((3.0, -5.0, hz + 1.6), (0.0, 0, hz + 2.4), 24, (4.0, -5.0, hz + 1.6), (1.0, 0, hz + 2.4), 24),
                   ((4.0, -4.0, hz + 0.3), (2.0, -2.2, hz + 0.2), 28, (6.0, -4.2, hz + 0.3), (4.0, -2.2, hz + 0.2), 28)],
          cuts=[fw - 40, fw - 6])


def S_p4_loop(C):
    """Swords on 'claws'; then a pure side silhouette that matches the p4_hook framing."""
    N = C.N
    ter = plains(seed=41, clear=30, az=45, el=30, trees=40, ferns=60, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), 90)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    fc = frame_of(C, 'claws', 1, 0.5)
    fsd = frame_of(C, 'side', 1, 0.75)
    a.arms_up(fc)
    a.arms_rest(fsd)
    pr = pear('pear', place_on(ter, 3.0, -3.0), 1.4)
    hz = hz_of(ter)
    cam = Cam(26, 4)
    cover(cam, N, [((-5.0, -6.5, hz + 1.5), (0.0, 0.6, hz + 3.0), 24, (-4.2, -5.6, hz + 1.4), (0.0, 0.6, hz + 3.2), 26),
                   ((1.6, -11.0, hz + 2.4), (0.6, 0, hz + 2.6), 26, (1.0, -13.0, hz + 2.5), (0.6, 0, hz + 2.6), 26)],
          cuts=[fsd - 6])


# ================================================================== PART 5: covered in fluff
def S_p5_hook(C):
    N = C.N
    ter = plains(seed=51, clear=30, az=45, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), -15, fluff=1.0)
    a.stand(0); a.breathe(0, N); a.arms_up(0)
    a.head_rot(0, -10, 0)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cover(cam, N, [((6.0, -8.5, hz + 1.2), (0.8, 0, hz + 3.2), 24, (5.0, -7.2, hz + 1.1), (0.8, 0, hz + 3.4), 26)])


def S_p5_cousin(C):
    """Fossil slab with feather filaments, then a fuzzy Beipiaosaurus."""
    N = C.N
    museum_room()
    sl = fossil_slab('slab', (0, 0, 1.0), rot=(R(60), 0, 0))
    box('stand', (2.8, 0.4, 1.0), (0, 0.3, 0.5), pbr('stand', '#2a2622', rough=0.7))
    spot('sp', (1.5, -3.0, 4.0), (0, 0, 1.0), '#fff2d8', 3500, 40, 0.5)
    ff = frame_of(C, 'feathers', 1, 0.45)
    fz = frame_of(C, 'fuzzy', 1, 0.75)
    b = Theri('bp', (6, 3, 0), -100, 0.25, fluff=1.0)
    b.stand(0); b.arms_rest(0)
    point('fill', (4, -2, 3), '#ffe8c8', 600, 1.0)
    cam = Cam(30, 3)
    cover(cam, N, [((0.0, -4.0, 2.6), (0, 0, 1.0), 30, (0.4, -3.4, 2.4), (0, 0, 1.0), 34),
                   ((0.9, -1.6, 1.6), (0.6, 0.0, 1.05), 40, (0.7, -1.3, 1.5), (0.5, 0.0, 1.05), 46),
                   ((4.6, -0.5, 1.0), (6.0, 3.0, 0.9), 34, (4.9, 0.0, 1.0), (6.0, 3.0, 0.9), 38)],
          cuts=[ff - 6, fz - 6])


def S_p5_duck(C):
    N = C.N
    museum_room()
    b = Theri('bp', (0, 0, 0), -110, 0.3, fluff=1.0)
    b.stand(0); b.arms_rest(0)
    fa = frame_of(C, 'attitude', 1, 0.75)
    b.head_rot(fa - 4, 0); b.head_rot(fa + 2, -15, 10); b.jawk(fa, 0); b.jawk(fa + 4, 25); b.jawk(fa + 12, 0)
    b.arm(fa, 1, -60, -30, -10, 20); b.arm(fa, -1, -60, -30, -10, 20)
    spot('sp', (1.5, -3.0, 4.0), (0, 0, 1.0), '#fff2d8', 3000, 40, 0.5)
    point('fill', (-3, -3, 2), '#ffe0c0', 500, 1.0)
    cam = Cam(30, 3)
    cover(cam, N, [((1.4, -3.6, 1.1), (0.1, 0, 0.9), 30, (1.0, -3.0, 1.0), (0.1, 0, 0.9), 34),
                   ((-1.0, -2.2, 1.6), (0.3, 0, 1.2), 34, (-0.8, -1.8, 1.5), (0.3, 0, 1.2), 40)], cuts=[fa - 6])


def S_p5_fuzz(C):
    """The theri 'poofs' into a fluffball."""
    N = C.N
    ter = plains(seed=53, clear=30, az=45, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), -15, fluff=0.0)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    fl = frame_of(C, 'lot', 1, 0.4)
    fp = frame_of(C, 'fluffy', 1, 0.8)
    a.set_fluff(0, 0.0, 'CONSTANT')
    a.poof(fl, 0.5, 5, 0.0)
    a.poof(fp, 1.0, 6, 0.5)
    hz = hz_of(ter)
    cam = Cam(26, 4)
    cover(cam, N, [((6.0, -9.0, hz + 2.4), (0.8, 0, hz + 2.8), 26, (5.0, -8.0, hz + 2.2), (0.8, 0, hz + 2.9), 28),
                   ((3.4, -4.6, hz + 3.4), (1.4, 0, hz + 3.0), 26, (2.8, -4.0, hz + 3.2), (1.4, 0, hz + 3.0), 30),
                   ((-1.5, -12.0, hz + 2.0), (0.6, 0, hz + 2.6), 24, (0.5, -11.0, hz + 1.8), (0.6, 0, hz + 2.6), 22)],
          cuts=[fl - 6, fp - 6])


def S_p5_scary(C):
    """4-cut montage claws / belly / head / fluff, then a human shrug wide."""
    N = C.N
    ter = plains(seed=55, clear=30, az=45, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), -15, fluff=1.0)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    hp = human('h', place_on(ter, 4.0, -3.4), 140)
    fc = frame_of(C, 'claws', 1, 0.1)
    fb = frame_of(C, 'belly', 1, 0.2)
    fh = frame_of(C, 'head', 1, 0.3)
    ff = frame_of(C, 'fluff', 1, 0.45)
    fn = frame_of(C, 'nobody', 1, 0.6)
    fhug = frame_of(C, 'hug', 1, 0.9)
    hz = hz_of(ter)
    cl = a.hand_world(0, -1)
    h = a.head_world(0)
    cam = Cam(30, 3)
    cover(cam, N, [((cl.x + 1.6, cl.y - 1.8, cl.z), (cl.x + 0.2, cl.y, cl.z - 0.4), 34, (cl.x + 1.3, cl.y - 1.5, cl.z), (cl.x + 0.2, cl.y, cl.z - 0.4), 38),
                   ((1.5, -3.4, hz + 1.8), (0.4, 0, hz + 1.8), 30, (1.2, -3.0, hz + 1.8), (0.4, 0, hz + 1.8), 34),
                   ((h.x + 1.6, h.y - 1.6, h.z), (h.x, h.y, h.z), 36, (h.x + 1.3, h.y - 1.3, h.z), (h.x, h.y, h.z), 42),
                   ((-1.0, -3.0, hz + 3.0), (0.0, 0, hz + 2.8), 30, (-0.6, -2.6, hz + 2.9), (0.0, 0, hz + 2.8), 34),
                   ((8.0, -8.0, hz + 1.6), (2.0, -1.5, hz + 2.0), 24, (7.0, -7.0, hz + 1.4), (2.6, -2.0, hz + 1.6), 26),
                   ((5.6, -5.0, hz + 1.6), (4.0, -3.4, hz + 1.2), 30, (5.2, -4.6, hz + 1.5), (4.0, -3.4, hz + 1.2), 34)],
          cuts=[fb - 4, fh - 4, ff - 4, fn - 4, fhug - 10])


def S_p5_loop(C):
    """Scientists argue at a 'fluff-o-meter'; needle swings; ends on the fluffy hero (= p5_hook)."""
    N = C.N
    ter = plains(seed=51, clear=30, az=45, el=30, trees=40, ferns=70, fern_r=(14, 70))
    a = Theri('a', place_on(ter, 0, 0), -15, fluff=1.0)
    a.stand(0); a.breathe(0, N); a.arms_up(0)
    a.head_rot(0, -10, 0)
    m, nd = meter('meter', place_on(ter, -5.5, -4.5), 60)
    m.scale = (0.7, 0.7, 0.7)
    human('s1', place_on(ter, -6.3, -5.3), 40, shirt='#e8e8e8')
    human('s2', place_on(ter, -4.7, -5.3), 100, shirt='#e8e8e8')
    fg = frame_of(C, 'guess', 1, 0.8)
    for i, f in enumerate(range(0, fg, 10)):
        key(nd, 'rotation_euler', f, (R(-50 if i % 2 else 50), 0, 0))
    key(nd, 'rotation_euler', fg, (R(-60), 0, 0))
    hz = hz_of(ter)
    cam = Cam(26, 4)
    cover(cam, N, [((-8.5, -10.0, hz + 2.2), (-5.5, -4.5, hz + 1.4), 30, (-8.0, -9.2, hz + 2.0), (-5.5, -4.5, hz + 1.4), 34),
                   ((6.0, -8.5, hz + 1.2), (0.8, 0, hz + 3.2), 24, (6.0, -8.5, hz + 1.2), (0.8, 0, hz + 3.2), 24)],
          cuts=[fg - 4])


# ================================================================== PART 6: next door to a T. rex lookalike
def S_p6_hook(C):
    N = C.N
    ter = plains(seed=61, clear=40, az=40, el=24, trees=35, ferns=60, fern_r=(18, 80))
    a = Theri('a', place_on(ter, 4.0, 0), 180)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    tb = tarbosaurus('tb', place_on(ter, -5.0, 0.5), 0, 0.62)
    tb.stand(0); tb.roar(8, 30, 34)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cover(cam, N, [((0.0, -15.0, hz + 2.4), (-0.4, 0, hz + 2.6), 24, (0.0, -13.0, hz + 2.2), (-0.4, 0, hz + 2.6), 26)])


def S_p6_where(C):
    """Map of Mongolia with a pin; then a wide plain with both animals; Tarbosaurus close-up."""
    N = C.N
    ter = plains(seed=63, clear=40, az=40, el=24, trees=30, ferns=50, fern_r=(18, 80))
    hz = hz_of(ter)
    mp, pin = map_board('map', (0, 0, hz + 30), 0)
    fm = frame_of(C, 'mongolia', 1, 0.3)
    ft = frame_of(C, 'tarbosaurus', 1, 0.55)
    fr = frame_of(C, 'relative', 1, 0.85)
    pop_in(pin, fm - 4, 1.0, 6)
    a = Theri('a', place_on(ter, 6.0, 1.0), 200)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    a.head_rot(0, 14, 0); a.munch(0, N, 9, 14)
    tb = tarbosaurus('tb', place_on(ter, -8.0, 6.0), -30, 0.62)
    rex_walk(tb, ter, 0, N, (-10.0, 8.0), (-6.0, 4.5), -40, 30, 20)
    tb.roar(fr - 4, 26, 32)
    cam = Cam(28, 4)
    cover(cam, N, [((0.0, -0.3, hz + 38.0), (0, 0, hz + 30), 30, (0.4, 0.2, hz + 35.0), (0.4, 0.2, hz + 30), 36),
                   ((12.0, -16.0, hz + 5.0), (0, 2, hz + 2.0), 24, (10.0, -14.0, hz + 4.0), (0, 2, hz + 2.0), 26),
                   ((2.6, -4.6, hz + 2.4), (5.0, 0.8, hz + 3.6), 28, (2.0, -3.8, hz + 2.4), (5.0, 0.8, hz + 3.6), 30),
                   ((-1.0, -2.0, hz + 2.4), (-6.0, 4.5, hz + 3.0), 26, (-2.0, -1.0, hz + 2.4), (-6.0, 4.5, hz + 3.0), 30)],
          cuts=[fm + 24, ft - 6, fr - 20])


def S_p6_defend(C):
    """Tarbosaurus approaches; claws come up."""
    N = C.N
    ter = plains(seed=65, clear=40, golden=True, az=40, el=10, trees=30, ferns=50, fern_r=(18, 80))
    a = Theri('a', place_on(ter, 3.0, 0), 180)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    tb = tarbosaurus('tb', place_on(ter, -7.0, 0.5), 0, 0.62)
    fh = frame_of(C, 'handy', 1, 0.3)
    fb = frame_of(C, 'back', 1, 0.85)
    rex_walk(tb, ter, 0, fh + 20, (-10.0, 0.5), (-5.2, 0.3), 0, 30, 22)
    tb.stand(fh + 22)
    a.arms_up(fh)
    a.head_rot(fh, -10, 0)
    tb.roar(fb - 6, 20, 30)
    key(tb.root, 'location', fb + 8, place_on(ter, -5.2, 0.3)); key(tb.root, 'location', fb + 22, place_on(ter, -6.4, 0.3))
    hz = hz_of(ter)
    cam = Cam(24, 4)
    cover(cam, N, [((-1.0, -12.0, hz + 2.4), (-1.5, 0, hz + 2.6), 24, (-0.5, -11.0, hz + 2.2), (-1.5, 0, hz + 2.6), 24),
                   ((0.2, -5.2, hz + 1.2), (1.8, 0, hz + 3.0), 24, (0.6, -4.6, hz + 1.1), (1.8, 0, hz + 3.2), 22),
                   ((-1.5, -4.0, hz + 2.6), (-5.0, 0.3, hz + 3.6), 26, (-2.0, -3.4, hz + 2.5), (-5.0, 0.3, hz + 3.6), 30)],
          cuts=[fh - 4, fb - 8])


def S_p6_standoff(C):
    """Face-off; '1 m' ruler pops by the claw on 'One meter'."""
    N = C.N
    ter = plains(seed=65, clear=40, golden=True, az=40, el=10, trees=30, ferns=50, fern_r=(18, 80))
    a = Theri('a', place_on(ter, 3.0, 0), 180, fluff=0.8)
    a.stand(0); a.breathe(0, N); a.arms_up(0)
    tb = tarbosaurus('tb', place_on(ter, -5.2, 0.3), 0, 0.62)
    tb.stand(0)
    fk = frame_of(C, 'knives', 1, 0.45)
    fo = frame_of(C, 'okay', 1, 0.7)
    fst = frame_of(C, 'still', 1, 0.9)
    tb.head_rot(fk, -8, 0); tb.head_rot(fk + 20, 4, 0)
    cl = a.claw_world(0, -1, 0)
    rl = ruler('ruler', (cl.x, cl.y - 0.4, cl.z), 1.0, rot=(0, R(-70), 0))
    pop_in(rl, fo, 1.0, 6)
    tb.roar(fst, 20, 26)
    hz = hz_of(ter)
    cam = Cam(24, 4)
    cover(cam, N, [((-1.0, -13.0, hz + 2.0), (-1.0, 0, hz + 2.8), 22, (-1.0, -11.5, hz + 1.8), (-1.0, 0, hz + 2.8), 24),
                   ((0.4, -4.6, hz + 0.6), (1.8, 0, hz + 3.0), 20, (0.8, -4.0, hz + 0.6), (1.8, 0, hz + 3.2), 18),
                   ((-2.0, -3.6, hz + 2.0), (-5.0, 0.3, hz + 3.4), 26, (-1.6, -3.2, hz + 2.0), (-5.0, 0.3, hz + 3.4), 30),
                   ((cl.x + 1.2, cl.y - 2.0, cl.z + 0.4), (cl.x, cl.y, cl.z + 0.3), 30, (cl.x + 1.0, cl.y - 1.6, cl.z + 0.4), (cl.x, cl.y, cl.z + 0.3), 34)],
          cuts=[fk - 40, fk + 4, fo - 6])


def S_p6_loop(C):
    """Wide: Tarbosaurus looming over the theri on 'lunch' (growl); ends near the p6_hook framing."""
    N = C.N
    ter = plains(seed=61, clear=40, az=40, el=24, trees=35, ferns=60, fern_r=(18, 80))
    a = Theri('a', place_on(ter, 4.0, 0), 180)
    a.stand(0); a.breathe(0, N); a.arms_rest(0)
    tb = tarbosaurus('tb', place_on(ter, -5.0, 0.5), 0, 0.62)
    tb.stand(0)
    fl = frame_of(C, 'lunch', 1, 0.6)
    tb.head_rot(fl - 6, 0); tb.head_rot(fl + 4, -12, 0); tb.jawk(fl, 0); tb.jawk(fl + 6, 26); tb.jawk(fl + 20, 0)
    hz = hz_of(ter)
    cam = Cam(24, 5)
    cover(cam, N, [((-8.0, -6.0, hz + 1.0), (-4.0, 0.5, hz + 4.0), 22, (-7.0, -5.0, hz + 0.9), (-4.0, 0.5, hz + 4.2), 20),
                   ((2.0, -17.0, hz + 2.6), (-0.4, 0, hz + 2.6), 24, (0.0, -15.0, hz + 2.4), (-0.4, 0, hz + 2.6), 24)],
          cuts=[fl + 20])
