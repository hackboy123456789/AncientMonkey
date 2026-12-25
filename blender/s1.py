from clips_head import *
import clips_head as H_


# ---------------------------------------------------------------- 1 the cave
def cave(ro=1.15, mood='noon'):
    """Inside of a giant mouth that reads as a cave. Opening at y=+1.25 looks at the bright land; the lens stands at y<0. Returns the empty that breathes."""
    H = stage(mood, clear=2.2, flowers=.4, hole=(1.6, -4, 1.45)); e = empty('mv_cave'); F_L = bpy.data.objects['fillsun'].data; F_L.color = (1, .62, .50) if mood == 'noon' else F_L.color; F_L.energy *= .7; RD, DR, PK = C3('#5e1426'), C3('#1d050c'), C3('#94374b'); wm = vmat('cavev', rough=.36, spec=.5, fine=.35, fscale=9, trans=.05); V_, F_, C_ = [], [], []; na, ny = 90, 120
    for j in range(ny + 1):
        y = 1.30 - 4.2 * j / ny; r = ro * (1 + .10 * math.sin((y + 2) * 1.2)) * (1 - .55 * ss(-1.8, -2.9, y))
        for i in range(na + 1):
            a = math.pi * (i / na * 1.16 - .08); rib = .5 + .5 * math.cos(y * 17 + 1.6 * abs(math.cos(a))); n = noise.noise(Vector((math.cos(a) * 2, y * 1.6, math.sin(a) * 2))); q = r * (1 - .045 * rib * ss(.15, .5, math.sin(a)) + .06 * n); V_.append((math.cos(a) * q * .92, y, math.sin(a) * q * .98)); C_.append(mix(mix(RD, DR, .55 * (1 - rib) + .25 * n + .2 * ss(.8, -1.5, y)), PK, .22 * rib))
    F_ = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(ny) for i in range(na)]; T_ = bpy.data.objects['terrain'].data
    for v_ in T_.vertices:
        if abs(v_.co.x) < 1.7 and v_.co.y < 1.5: v_.co.z -= .5 * ss(1.5, 1.2, v_.co.y)
    raw('mv_cavew', V_, F_, C_, wm, e)
    V_, F_, C_ = [], [], []; nx, ny = 80, 110                                                             # tongue floor
    for j in range(ny + 1):
        y = 1.18 - 3.9 * j / ny
        for i in range(nx + 1): u = i / nx * 2 - 1; w = .92 * (1 - .5 * ss(.75, 1.2, y) ** 2); n = noise.noise(Vector((u * 5, y * 5, 2))); bump = .010 * max(0, noise.noise(Vector((u * 26, y * 26, 5)))); V_.append((u * w, y, .035 * (1 - u * u) - .035 * math.exp(-(u / .10) ** 2) - .10 * abs(u) ** 5 + .014 * n + bump - .10 * ss(1.0, 1.2, y))); C_.append(mix(C3('#a83048'), C3('#651528'), .5 + .6 * n) * (.72 + .35 * (1 - abs(u)) + 6 * bump))
    raw('mv_tong', V_, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], C_, vmat('tongv', rough=.30, spec=.55, fine=.4, fscale=30, trans=.08), e)
    IV = vmat('ctooth', rough=.30, spec=.5, fine=.35, fscale=22); rng = random.Random(5); tc = lambda s, L: lambda p: mix(C3('#c9a267'), C3('#fff4d8'), ss(.0, .40, (p.z if s > 0 else -p.z) / L)) * (1 + .10 * noise.noise(p * 14))
    for k in range(9):                                                                                    # "rocks" hanging down and standing up in the opening
        a = R(18 + 18 * k); L_ = (.30, .42, .50, .40, .30, .44, .52, .40, .30)[k]; p = Vector((math.cos(a) * ro * .84, 1.20, math.sin(a) * ro * .90)); o = empty(f'mv_tu{k}', p, e, rot=(R(10), 0, 0)); d = Vector((-math.cos(a) * .35, -.05, -1)).normalized(); paint(limb(o.name + '_m', [tuple(d * -.16), tuple(d * L_ * .3), tuple(d * L_ * .7), tuple(d * L_)], [(.115, .10), (.098, .088), (.055, .050), (.004, .004)], IV, o, seg=26, n_per=8, up=(0, 1, 0)), tc(-1, L_))
    for k, x in enumerate((-.88, -.62, .62, .88, -.36, .36)): L_ = (.44, .34, .36, .46, .15, .16)[k]; o = empty(f'mv_tl{k}', (x, 1.16 - .10 * abs(x), -.06), e, rot=(0, R(-6 * x), 0)); paint(limb(o.name + '_m', [(0, 0, -.1), (0, 0, L_ * .3), (0, -.01, L_ * .7), (0, -.03, L_)], [(.105, .095), (.092, .080), (.050, .045), (.004, .004)], IV, o, seg=26, n_per=8, up=(0, 1, 0)), tc(1, L_))
    point('cvl', (.45, -1.0, .80), '#ffcf9a', 13, .5); point('cvr', (-.75, .15, .75), '#ff8a80', 4, .4); point('cvb', (.1, 1.0, .95), '#fff2d8', 16, .3); return e
def t1a():
    e = cave(); d = turtle.Turtle(); pl = turtle.pillow('mv_pil', 1.05); v = View(27, 6, d.head)
    def st(f):
        u = f / 50; y = tk(f, (0, .20), (50, -.40), ); yw = tk(f, (24, 0), (33, 1), (42, 1), (49, 0)); T(d, f, .02, y, .035, hd=-88 + 4 * math.sin(f * .16), walk=f / 6.2, amp=22, np_=tk(f, (0, 0), (33, -12), (49, 2)), hp=tk(f, (0, 2), (24, 4), (33, -14), (49, 4)), hr=6 * math.sin(f * .25), jaw=3 + 30 * yw, tongue=.25 * yw, lid=tk(f, (0, .30), (10, .55), (24, .62), (33, .98), (42, .98), (50, .5)) , brow=.3 + .5 * yw, ba=-16, gy=tk(f, (0, -14), (12, 12), (24, 0)), cap_=-8 * yw)
        m = d.body.matrix_world if upd() is None else None; p = m @ Vector((-.03, 0, .150)); pl.location = p; pl.rotation_euler = (R(4 * math.sin(f * .5)), R(-6), R(0)); e.scale = (1, 1, 1 + .012 * math.sin(f * .12))
        v(f, tk(f, (0, (.26, -.92, .24)), (14, (.10, -1.06, .30)), (50, (-.04, -1.42, .33)), ), tk(f, (0, (.02, .3, .32)), (50, (.02, .0, .28))), tk(f, (0, 36), (50, 37)))
    return st
def bed(d, f, x=.0, y=.05, **k): T(d, f, x, y, .035, **dict(dict(hd=-38, drop=.42, np_=26, hp=2, p=2, legs=(0, 0, 0, 0)), **k))
def t1b():
    e = cave(); d = turtle.Turtle(); pl = turtle.pillow('mv_pil', 1.15); v = View(34, 5, d.head); bed(d, 0, idle=0); q = W(d.head, (.02, 0, -.075)); pf = Puff('pp', 12, (q.x, q.y, .05), 60, .035, .20, '#fff4ea', up=.10, life=12)
    def st(f):
        j = hit(f, 60, 1, 12, 1.2); g = tk(f, (50, 0), (60, 1, 'in')); T(d, f, 0, .05, .035 + .09 * math.sin(math.pi * tk(f, (50, 0), (60, 1, 'l'))), hd=-38, drop=.42 * g, np_=tk(f, (50, -10), (60, 26, 'in')), hp=tk(f, (50, -8), (60, 6, 'in'), (76, 0)), hr=tk(f, (62, 0), (74, 10)), sq=.10 * j, jaw=tk(f, (50, 14), (62, 3), (74, 8), (84, 3)), lid=tk(f, (50, .1), (62, .55), (72, .98), (88, .9)), brow=tk(f, (50, .8), (74, .2)), tuck=.10 * g, legs=tk(f, (50, (-20, -20, 20, 20)), (60, (0, 0, 0, 0))), cap_=10 * j, tail=20 * math.sin(f * .8) * tk(f, (62, 0), (68, 1), (86, .4))); pl.location = (q.x, q.y, .015); pl.rotation_euler = (0, R(-3 * j), R(-38 + 90)); pl.scale = (1.15 * (1 + .10 * j), 1.15 * (1 + .10 * j), 1.15 * (1 - .20 * g + .12 * j)); pf(f); e.scale = (1, 1, 1 + .02 * math.sin(f * .12))
        v(f, tk(f, (50, (.52, -1.12, .36)), (62, (.44, -.98, .32)), (88, (.36, -.80, .27))), tk(f, (50, (.06, .0, .25)), (88, (.13, -.05, .19))), 36, shake=.006 * abs(j))
    return st
def t1c():
    e = cave(); d = turtle.Turtle(); pl = turtle.pillow('mv_pil', 1.15); v = View(38, 4, d.head); bed(d, 0, idle=0); q = W(d.head, (.02, 0, -.075)); n = W(d.head, (.10, 0, .03)); dr = pbr('drool', '#eafcff', rough=.04, spec=1, alpha=.72); D_ = sphere('mv_drop', (0, 0, -9), (.022, .022, .030), dr, None, 24); st_ = tube('mv_str', [(0, 0, 0), (0, 0, .5)], [.004, .010], dr, None, 10); sp = Splash('dw', 26, dr, tuple(n), 95, .020, .016, .008, .0016, floor=.03, life=16)
    def st(f):
        j = hit(f, 95, 1, 9, 1.4); bed(d, f, sq=.04 * j, hr=tk(f, (88, 10), (94, 10), (97, -6, 'b')), jaw=tk(f, (94, 3), (97, 12, 'b'), (108, 5)), lid=(tk(f, (94, .98), (97, .15, 'b'), (111, .20)), tk(f, (94, .98), (99, .6), (111, .35))), gp=tk(f, (97, 0), (101, -24)), brow=(tk(f, (94, .2), (97, 1, 'b')), -.2), tuck=.10, idle=.5, cap_=8 * j); pl.location = (q.x, q.y, .015); pl.rotation_euler = (0, 0, R(52)); pl.scale = (1.15, 1.15, .92)
        z = tk(f, (88, n.z + .42), (95, n.z, 'in')); D_.location = (n.x, n.y, z if f < 95 else -9); D_.scale = (.8, .8, 1.25); st_.location = (n.x, n.y, z + .02 if f < 95 else n.z + .06 + .05 * (f - 95)); st_.scale = (1, 1, 1) if f < 104 else (Z,) * 3; sp(f); e.scale = (1, 1, 1 + .03 * math.sin((f - 88) * .2))
        v(f, tk(f, (88, off(n, .20, -.80, .08)), (111, off(n, .12, -.62, .05))), off(n, -.05, 0, .02), 38, shake=.004 * abs(j))
    return st
def t1d():
    stage('noon', clear=2.6, flowers=.4); r = goat.Rex(); d = turtle.Turtle(); pl = turtle.pillow('mv_pil', .95); v = View(25, 11, d.head); S = 6.2
    def st(f):
        br = tk(f, (111, 0), (120, 1), (132, .1)); X(r, f, 0, 1.2, 0, s=S, hd=-84, jaw=40 + 6 * br, p=26, np_=26, hp=-94, lid=tk(f, (113, .98), (117, .98), (121, .15, 'b')), look=0, lp=26, cr=16, idle=0); lock(r.root, r.jaw, (.0, .55, .16), (.17, 0, -.02)); a = W(r.tong, (.145, 0, .012)); T(d, f, a.x, a.y, a.z, hd=-72, s=1.25, drop=.30, np_=tk(f, (113, 14), (117, -10, 'b')), hp=tk(f, (113, 0), (117, -10, 'b'), (124, -8)), hy=tk(f, (117, 0), (121, 30, 'b'), (127, -30, 'b')), lid=tk(f, (111, .3), (115, -.6, 'b')), ew=tk(f, (112, 1), (116, 1.25, 'b')), brow=1, ba=-18, jaw=tk(f, (112, 3), (117, 22, 'b')), gy=tk(f, (117, 0), (121, 16), (127, -16)), cap_=-26 * br, tuck=.05); pl.scale = (1.2,) * 3; pl.location = (a.x + .02, a.y - .16, a.z); pl.rotation_euler = (0, 0, R(18))
        v(f, tk(f, (111, (.10, -1.35, .62)), (123, (.10, -2.3, .85), 'out'), (134, (.08, -2.9, .95))), tk(f, (111, (.02, .4, .62)), (123, (.0, .4, 1.0), 'out'), (134, (.0, .4, 1.06))), 25, shake=.004)
    return st


# ---------------------------------------------------------------- 2 three tries
def t2a():
    stage('noon', clear=2.4); r = goat.Rex(); d = turtle.Turtle(); v = View(27, 8, None); sp = Splash('sw', 40, pbr('drool', '#eafcff', rough=.04, spec=1, alpha=.72), (0, 0, 0), 16, .055, .07, .016, .005, floor=0, life=22); pf = Puff('pl', 16, (.22, -.62, 0), 29, .06, .35, '#e8d6a4', up=.12); ss_ = Stars('sx', 7, 14, .10, .55)
    def st(f):
        j = hit(f, 14, 1, 13, 1.4); X(r, f, -.35, 1.3, 0, s=2.4, hd=-68, np_=tk(f, (0, 22), (9, 14), (14, 30, 'in'), (22, 20)), hp=tk(f, (0, 10), (9, 2), (14, 20, 'in'), (22, 8)), jaw=tk(f, (0, 34), (9, 42), (14, 2, 'in'), (17, 12), (22, 3)), lid=tk(f, (10, .2), (14, .95), (20, -.3, 'b')), cr=tk(f, (17, 0), (21, 16), (32, 16)), ew=tk(f, (18, 1), (22, 1.2, 'b')), hr=8 * j, al=20, ar=20, p=12, look=0); m = W(r.head, (.36, 0, -.05))
        if f < 16: st.m = m.copy(); T(d, f, *W(r.head, (.20, 0, -.085)), hd=-68, s=1.0, tuck=1, drop=.9, idle=0, legs=(0, 0, 0, 0), cap_=30)
        else:
            t = min(1, (f - 16) / 13); p = st.m.lerp(Vector((.22, -.62, .27)), t); p.z += .55 * math.sin(math.pi * t); b = max(0, f - 29); p.z += .07 * abs(math.sin(b * .55)) * math.exp(-b / 5) if b else 0; T(d, f, p.x, p.y, p.z, tuck=1, roll3=(180 * tk(t, (0, 0), (1, 1)) + 360 * (1 - t), 0, -60 + 34 * (f - 16)), legs=(20, 20, -20, -20), idle=0, lid=1, cap_=30, drop=.75)
        sp(f, st.m); pf(f); ss_(f, off(m, 0, -.1, 0)); v(f, tk(f, (0, (.35, -3.0, .62)), (14, (.34, -2.7, .66)), (30, (.34, -2.75, .50)), (36, (.30, -2.6, .46))), tk(f, (0, (.02, 0, .95)), (15, (.08, 0, .95)), (28, (.18, 0, .52)), (36, (.18, 0, .45))), 26, shake=.05 * abs(j) + .02 * abs(hit(f, 29, 1, 8, 1.4)))
    st.m = Vector((0, 0, 0)); return st
def t2b():
    stage('noon', clear=2.0); d = turtle.Turtle(); v = View(32, 6, d.shell); pf = Puff('pt', 12, (0, 0, 0), 55, .045, .28, '#e8d6a4', up=.10)
    def st(f):
        a = 1250 * (1 - math.exp(-(f - 36) / 9)); w = tk(f, (36, 3), (50, 9)); g = tk(f, (50, 0), (55, 1, 'in')); j = hit(f, 55, 1, 11, 1.3); kn = max(hit(f, 61, 1, 5, .9), 0) + max(hit(f, 66, 1, 5, .9), 0)
        if f < 55: T(d, f, 0, 0, .268 + .16 * math.sin(math.pi * g), roll3=(180 + 180 * g + w * math.sin(f * .9) * (1 - g), w * math.cos(f * .9) * (1 - g), -50 + a - 1250 * (1 - math.exp(-19 / 9)) - 0), tuck=tk(f, (40, .9), (50, .3)), legs=[24 * math.sin(f * 1.1 + k) for k in range(4)], idle=0, lid=tk(f, (36, 1), (48, .1)), cr=20, jaw=10, drop=.2 * g); d.root.location.z -= .268 * g
        else: T(d, f, 0, 0, 0, hd=-50, sq=.12 * j, drop=.10, hy=tk(f, (55, 8 * 1), (62, 30), (72, 26)), ny=tk(f, (58, 0), (62, 22)), hr=6 * j, lid=tk(f, (55, .1), (60, .5), (72, .4)), cr=tk(f, (55, 22), (61, 0)), brow=tk(f, (60, 0), (66, .8)), jaw=tk(f, (60, 3), (66, 8)), legs=(tk(f, (57, 0), (60, -50)) + 26 * kn, 0, 0, 0), knees=(tk(f, (57, 0), (60, 60)), 0, 0, 0), gy=tk(f, (58, 0), (62, 14)))
        pf(f, (0, 0, 0)); v(f, tk(f, (36, (.20, -1.50, .50)), (72, (.16, -1.16, .36))), tk(f, (36, (.02, 0, .20)), (55, (.04, 0, .21)), (72, (.09, 0, .23))), 33, shake=.010 * abs(j) + .004 * kn)
    return st
def xmat():
    m = bpy.data.materials.get('xr_nofog')
    if m: return m
    m = bpy.data.materials.new('xr_nofog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; lw, em, tr, mx, ou, mr = [N('ShaderNode' + k) for k in ('LayerWeight', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'MapRange')]; lw.inputs[0].default_value = .35; em.inputs[0].default_value = lin('#2f8dff'); em.inputs[1].default_value = 1.5
    mr.inputs['To Min'].default_value = .10; mr.inputs['To Max'].default_value = .85; L(lw.outputs['Facing'], mr.inputs['Value']); L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; return m
def bonem(): m = vmat('xbone_nofog', rough=.4); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = lin('#dff4ff'); b.inputs['Emission Strength'].default_value = .5; return m
def glass(objs):
    for o in objs:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(xmat()); o.visible_shadow = False
def dim(k=.22):
    for n in ('keysun', 'fillsun'): bpy.data.objects[n].data.energy *= k
def t2c():
    stage('noon', clear=2.0); dim(.10); bpy.context.scene.view_settings.exposure -= .9; bpy.data.objects['keysun'].data.color = (.25, .45, 1); bpy.data.objects['fillsun'].data.color = (.25, .40, 1); d = turtle.Turtle(); keep = ('_eye', '_ncap', '_brow'); glass([o for o in d.root.children_recursive if not any(k in o.name for k in keep) and not o.name.startswith('mv_')]); BM = bonem(); b = d.body; ax = (.215, .180, .150)
    dome = lambda x, y, k=.93: ax[2] * k * max(0, 1 - (math.hypot(x / ax[0], y / ax[1]) / .92) ** 2.6) ** .62
    tube('xb_sp', [(x, 0, dome(x, 0) - .004) for x in [-.185 + .0148 * i for i in range(25)]], [.0085 + .0035 * (i % 2) for i in range(25)], BM, b, 12)
    for i in range(8):
        x = -.150 + .042 * i
        for sd in (1, -1): Y = ax[1] * .90 * math.sqrt(max(.02, 1 - (x / ax[0] / .95) ** 2)); tube(f'xb_r{i}{sd}', [(x * (1 + .10 * t), sd * Y * t, dome(x, Y * t, .92) if t < .98 else .004) for t in [k / 14 for k in range(15)]], [(.0125 * (1 - .35 * (k / 14)), .0045) for k in range(15)], BM, b, 10, side=(1, 0, 0))
    for i in range(6): t = i / 5; sphere(f'xb_n{i}', tuple(turtle.bez((-.02, 0, .0), (.03, 0, .01), (.06, 0, .04), (.082, 0, .085), t)), (.013, .010, .012), BM, d.neck, 16)
    sphere('xb_sk', (.004, 0, .006), (.060, .045, .042), BM, d.head, 28); limb('xb_mz', [(.03, 0, -.004), (.07, 0, -.010), (.098, 0, -.018)], [(.040, .028), (.030, .020), (.016, .010)], BM, d.head, seg=20); limb('xb_jw', [(-.01, 0, -.004), (.04, 0, -.010), (.088, 0, -.010)], [(.034, .007), (.028, .006), (.010, .005)], BM, d.hd['jaw'], seg=18)
    for q, (pv, kn, ft) in d.legs.items(): limb(f'xb_l{q}', [(0, 0, .02), (0, 0, -.025), (0, 0, -.05)], [.013, .007, .012], BM, pv, seg=12); limb(f'xb_k{q}', [(0, 0, 0), (0, 0, -.025), (0, 0, -.045)], [.011, .006, .011], BM, kn, seg=12)
    v = View(34, 6, d.head); scn = river.glow('scan', '#8fe0ff', 2.4); sl = river.noshadow(raw('mv_scan', [(-.02, -.6, -.4), (.0, -.6, -.4), (.02, -.6, -.4), (-.02, .6, -.4), (0, .6, -.4), (.02, .6, -.4), (-.02, -.6, .7), (0, -.6, .7), (.02, -.6, .7), (-.02, .6, .7), (0, .6, .7), (.02, .6, .7)], [(0, 1, 7, 6), (1, 2, 8, 7), (3, 4, 10, 9), (4, 5, 11, 10)], [(0,) * 3, (.8,) * 3, (0,) * 3] * 4, scn, None))
    def st(f):
        T(d, f, 0, 0, 0, hd=-52, hy=tk(f, (72, 26), (78, 40), (84, 40), (90, -4, 'b')), ny=tk(f, (72, 22), (78, 44), (86, 44), (91, 0, 'b')), hp=tk(f, (76, 0), (80, 14), (87, 14), (91, -6)), lid=tk(f, (72, .4), (79, .2), (84, -.6, 'b')), ew=tk(f, (82, 1), (86, 1.28, 'b')), jaw=tk(f, (80, 4), (86, 26, 'b')), brow=tk(f, (80, .4), (86, 1)), ba=-16, legs=(0, 0, 0, 0), stretch=tk(f, (84, 0), (88, .02, 'b'))); sl.location = (tk(f, (72, -.7), (80, .7), (90, -.7), (100, .7)), 0, .1); sl.rotation_euler = (0, 0, R(-30))
        v(f, tk(f, (72, (.10, -1.20, .44)), (100, (.05, -.92, .34))), tk(f, (72, (.05, 0, .20)), (100, (.08, 0, .22))), 33)
    return st
def t2d():
    stage('noon', clear=2.4); r = goat.Rex(); v = View(27, 7, r.head); X(r, 0, 0, .8, 0, s=1.5, hd=-84, idle=0); H = W(r.head); [setattr(o, 'scale', (1.55,) * 3) for o in r.arms]
    def st(f):
        a, b, c = tk(f, (100, 0), (104, 1, 'b')), tk(f, (110, 0), (114, 1, 'b')), tk(f, (121, 0), (127, 1, 'b')); w = 6 * math.sin(f * 1.1) * c; X(r, f, 0, .8, 0, s=1.5, hd=-84, r=10 * c + w * .4, p=-6 * c, al=88 * a + 8 * math.sin(f * .8) * (1 - c), ar=88 * b, hy=tk(f, (100, 0), (104, 26), (110, 26), (114, -26), (120, -26), (126, 0)), hp=tk(f, (100, 8), (104, 20), (119, 20), (126, 2)), hr=tk(f, (116, 0), (120, 16), (126, -4)), jaw=tk(f, (100, 8), (118, 4), (126, 24, 'b'), (140, 14)), lid=tk(f, (100, .3), (116, .5), (122, .1), (127, -.3, 'b')), look=tk(f, (104, 10), (112, -10), (126, 0)), cr=tk(f, (114, 0), (118, 14), (124, 0)), legs=(0, -62 * c), idle=.6)
        v(f, tk(f, (100, off(H, .22, -1.70, -.30)), (118, off(H, .14, -1.45, -.30)), (128, off(H, .20, -2.75, -.42), 'out'), (146, off(H, .16, -2.5, -.40))), tk(f, (100, off(H, .02, 0, -.26)), (118, off(H, .02, 0, -.26)), (128, off(H, -.02, 0, -.46), 'out')), 28, shake=.008 * abs(w) * .1)
    return st
def t2e():
    stage('noon', clear=2.2); r = goat.Rex(); d = turtle.Turtle(); v = View(28, 6, None); fo = empty('mv_foc', (-.1, -.35, .2)); v.c.cam.data.dof.focus_object = fo; br = [limb(f'mv_tw{k}', [(-.30 * s, 0, 0), (-.15 * s, 0, .006), (0, 0, 0)], [.022, .026, .024], vmat('logv', rough=.85, spec=.15, fine=.6, fscale=60), None, seg=14) for k, s in enumerate((1, -1))]; [paint(o, lambda p: C3('#8a6238')) for o in br]; ping = empty('mv_ping'); m = emission('star_nofog#ffffff', '#ffffff', 4); raw('mv_pingm', [(math.cos(a) * q, 0, math.sin(a) * q) for k in range(8) for a, q in [(k / 8 * math.tau, 1.0 if k % 2 == 0 else .13)]], [tuple(range(8))], [(1,) * 3] * 8, m, ping, smooth=False); sp = Splash('tc', 18, pbr('chip', '#e9c489', rough=.8), (.36, .30, .04), 172, .04, .035, .012, .006, floor=0, life=18)
    def st(f):
        j = hit(f, 172, 1, 11, 1.3); u = tk(f, (160, 0), (172, 1, 'in')); X(r, f, .60, .62, 0, s=2.6, hd=-84, legs=(tk(f, (158, 0), (164, -34), (172, 0, 'in')), 0), hp=30, np_=30, jaw=6, lid=.2, bob=.01 * j); T(d, f, -.24, -.42, 0, hd=-66, hy=tk(f, (146, 4), (152, 14), (160, 24), (172, 24), (176, 0, 'b')), hp=tk(f, (146, 0), (154, -10), (168, -4)), lid=tk(f, (146, .5), (156, .3), (164, .55), (171, .5), (173, -.6, 'b'), (182, -.2)), gy=tk(f, (146, 0), (154, 14), (170, 14), (176, 0)), ew=tk(f, (171, 1), (174, 1.2, 'b')), tuck=tk(f, (171, 0), (173, .5, 'b'), (182, .2)), brow=tk(f, (150, 0), (158, .8)), jaw=tk(f, (172, 2), (175, 12, 'b')), cap_=20 * j, legs=(0, 0, 0, 0))
        for k, (o, s) in enumerate(zip(br, (1, -1))): b = tk(f, (171, 0), (173, 1, 'out')); o.location = (.36, .30, .025 + .05 * b * (1 - tk(f, (173, 0), (180, 1)))); o.rotation_euler = (0, R(16 * s * b), R(8))
        s_ = W(r.legs[-1][0], (.03, -.016, -.32)); q = max(0, 1 - abs(f - 157) / 6); ping.location = (s_.x - .02, s_.y - .16, s_.z); ping.scale = (max(Z, .22 * q),) * 3; ping.rotation_euler = (0, R(f * 6), 0); sp(f)
        v(f, tk(f, (146, (.12, -2.20, .42)), (187, (.0, -1.80, .36))), tk(f, (146, (.10, .3, .46)), (187, (.02, .3, .34))), 32, shake=.035 * abs(j))
    return st
def t2f():
    stage('noon', clear=2.0); d = turtle.Turtle(); v = View(36, 5, d.head); T(d, 0, 0, 0, 0, hd=-66, idle=0); H = W(d.head)
    def st(f):
        T(d, f, 0, 0, 0, hd=-66, np_=tk(f, (187, 0), (194, -8)), hp=tk(f, (187, 2), (196, -8), (208, -4)), hy=tk(f, (187, -8), (196, 10)), hr=tk(f, (187, 0), (198, 10)), lid=tk(f, (187, -.2), (194, .5), (204, .55), (212, .5)), brow=(tk(f, (196, 0), (201, 1, 'b')), -.2), gy=tk(f, (190, 0), (197, -6)), jaw=tk(f, (187, 3), (198, 9), (212, 7)), legs=(0, 0, 0, 0), cap_=tk(f, (206, 0), (210, 16, 'b')))
        v(f, tk(f, (187, off(H, .14, -.98, .03)), (222, off(H, .06, -.74, .01))), off(H, .02, 0, .0), 36)
    return st
