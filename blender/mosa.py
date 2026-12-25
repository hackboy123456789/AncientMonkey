"""The villain: a mosasaur, one sculpted skin on a spine of bones. Faces +x, length about 7.4 units at scale 1 (use scale to taste). Origin = middle of the chest."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap
from sculpt import *
MC = dict(back='#0d4a5c', back2='#062530', side='#1f8f98', belly='#f1e6c2', spot='#7fe0cf', gum='#b8364f', mouth='#7a1a30', tongue='#ee7f8e', tooth='#f6edd2', iris=('#ffc21f', '#c9480e'))
SPX = [(1.15, .06), (.55, .03), (-.15, 0), (-.85, 0), (-1.55, .02), (-2.25, .03), (-2.95, .0), (-3.65, -.06), (-4.35, -.16)]   # spine joints x, z behind the head
class Mosa:
    def __init__(s, name='ms', teeth=True):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', (0, 0, 0), s.root); C = MC; upd()
        SK = scales('mosaskin', big=16, small=40, rough=.30, spec=.45, bump=.30, coat=.16, trans=.04, dark=.80); P = []
        P.append(limb('q', [(2.62, 0, .13), (2.35, 0, .155), (1.95, 0, .18), (1.55, 0, .17), (1.15, 0, .09), (.55, 0, .02), (-.15, 0, -.02), (-.85, 0, -.02), (-1.55, 0, .0), (-2.25, 0, .02), (-2.95, 0, .0), (-3.65, 0, -.06), (-4.35, 0, -.16), (-4.95, 0, -.34), (-5.15, 0, -.44)], [(.10, .08), (.17, .115), (.245, .165), (.33, .21), (.36, .33), (.46, .46), (.53, .54), (.50, .52), (.41, .45), (.30, .35), (.22, .28), (.155, .22), (.10, .16), (.05, .08), (.01, .02)], None, None, seg=44, n_per=6))
        for sd in (1, -1):
            P.append(limb('q', [(1.98, .17 * sd, .25), (1.72, .22 * sd, .30), (1.45, .24 * sd, .26)], [(.05, .05), (.10, .085), (.05, .05)], None, None, seg=18)); P.append(sphere('q', (1.38, .26 * sd, -.02), (.26, .13, .20), None, None, 24))
        fl = limb('q', [(-3.55, 0, .02), (-3.95, 0, .30), (-4.30, 0, .52), (-4.72, 0, .66)], [(.32, .030), (.27, .028), (.19, .022), (.03, .010)], None, None, seg=30, up=(0, 1, 0)); P.append(fl); P.append(limb('q', [(-3.75, 0, -.12), (-4.25, 0, -.34), (-4.8, 0, -.60), (-5.25, 0, -.86)], [(.20, .035), (.19, .032), (.13, .024), (.02, .010)], None, None, seg=26, up=(0, 1, 0)))
        for q in P: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_skin', P, .034, 10, SK, s.root)
        lip = lambda x: .10 + float(np.interp(x, (1.2, 1.6, 2.05, 2.45, 2.65), (-.075, -.060, -.032, -.004, .040)))
        for v in o.data.vertices:
            if v.co.x > 1.22: v.co.z = max(v.co.z, lip(v.co.x) if v.co.x > 1.34 else v.co.z + (max(v.co.z, lip(1.34)) - v.co.z) * ss(1.22, 1.34, v.co.x))
        def rel(p):
            if p.x > 1.2 and p.z < lip(p.x) + .012: return 0
            w = 0
            if p.x > 1.0: w += .020 * math.sin(p.x * 26) * ss(1.7, 2.1, p.x) * ss(.10, .2, abs(p.y)) * ss(.28, .1, p.z)
            w -= .05 * math.exp(-((p.x - 1.80) / .13) ** 2 - ((p.z - .27) / .09) ** 2) * ss(.12, .2, abs(p.y)); w -= .022 * math.exp(-((p.x - 1.06) / .05) ** 2) * ss(.25, -.3, p.z) + .018 * math.exp(-((p.x - .84) / .05) ** 2) * ss(.2, -.35, p.z); w += .030 * math.exp(-(p.y / .07) ** 2) * ss(-.2, .2, p.z) * ss(1.0, .5, p.x) * (.6 + .4 * math.cos(p.x * 24)); return w + .010 * noise.noise(p * 2.2)
        sink(o, rel)
        hw = lambda x: float(np.interp(x, (1.05, 1.35, 1.75, 2.15, 2.5, 2.65), (.25, .265, .205, .145, .085, .03)))
        def col(p):
            if p.x > 1.28 and p.z < lip(p.x) + .006 and abs(p.y) < hw(p.x) * 1.04: return C3(C['mouth']) * (1.2 + .25 * math.sin(p.x * 40))
            r = max(.05, float(np.interp(p.x, (-5, -3.6, -2.2, -.1, 1.15, 1.9, 2.6), (.1, .22, .35, .54, .34, .17, .09)))); zc = float(np.interp(p.x, (-5.1, -4.3, -3.6, -.8, 1.1, 1.9, 2.6), (-.44, -.16, -.06, 0, .08, .18, .13))); u = (p.z - zc) / r; n = noise.fractal(p * 1.5, 1, 2, 3); n2 = noise.noise(p * 5.5)
            c = mix(C3(C['side']), C3(C['back']), ss(.0, .65, u + .28 * n)); c = mix(c, C3(C['back2']), ss(.55, 1.0, u + .2 * n) * .8); st = ss(.55, .85, math.sin(p.x * 5.2 + 1.8 * n + abs(u) * 1.2)) * ss(-.35, .1, u); c = mix(c, C3(C['back2']), st * .72); c = mix(c, C3(C['spot']), ss(.10, .42, noise.noise(p * 2.3 + Vector((4, 0, 0)))) * ss(-.3, .0, u) * ss(.8, .3, u) * .45)
            c = mix(c, C3(C['belly']) * (1 + .10 * n), ss(-.14, -.42, u + .14 * n)); return mix(c, c * .45, .8 * math.exp(-((p.x - 1.80) / .15) ** 2 - ((p.z - .27) / .12) ** 2) * ss(.1, .2, abs(p.y)))
        paint(o, col); s.sp = []; par = s.body; z0 = 0; x0 = 0
        for i, (x, z) in enumerate(SPX): e = empty(f'{name}_s{i}', (x - x0, 0, z - z0), par); s.sp.append(e) if i else s.sp.append(e); par = s.body if i == 0 else e; x0, z0 = (0, 0) if i == 0 else (x, z)
        s.head = empty(name + '_head', (1.15, 0, .10), s.body); upd(); rg = s.rig = Rig(name, s.root); rg.add(s.head, (1.45, 0, .15), (2.6, 0, .13), .22, None, 1.4); xs = SPX + [(-5.1, -.4)]
        for i in range(1, len(SPX)): rg.add(s.sp[i], (xs[i][0], 0, xs[i][1]), (xs[i + 1][0], 0, xs[i + 1][1]), float(np.interp(xs[i][0], (-4.4, -.5), (.18, .5))))
        rg.build(); rg.bind(o, 5); s._jaw(C, SK, teeth); s._pad(C, SK); s.eyes = []
        for sd in (1, -1): e = eye(f'{name}_eye{sd}', s.head, .098, sd, C['iris'], '#0b3c4a', '#04161c', turn=52, pup=17, slit=.55, iang=48); e['root'].location = (.655, .186 * sd, .165); s.eyes.append(e)
        for sd in (1, -1): sphere(f'{name}_nos{sd}', (1.33, .058 * sd, .085), (.030, .010, .012), pbr('nostril', '#0a1216', rough=.4), s.head, 14, rot=(0, R(10), R(-14 * sd)))
        s.hd = dict(eyes=s.eyes, jaw=s.jaw, tongue=s.tongue)
    def _teeth(s, par, up, x0, x1, n, w, z, L):
        TM = vmat('tooth4', rough=.22, spec=.55, trans=.10); T_ = C3(MC['tooth']); GM = pbr('gum4', MC['gum'], rough=.28, spec=.6)
        for sd in (1, -1):
            gl = []
            for i in range(n):
                t = i / (n - 1); x = x0 + (x1 - x0) * t; y = w(x) * sd; l = L * (.72 + .5 * math.sin(math.pi * min(1, t * 1.05 + .08))) * (1 + .12 * math.sin(i * 2.3)); r = l * .185; zz = z(x); q = limb(f'{s.name}_t{up}{sd}{i}', [(x, y, zz + .012 * up), (x - l * .03, y + .010 * sd, zz - l * .42 * up), (x - l * .16, y + .004 * sd, zz - l * .8 * up), (x - l * .30, y - .008 * sd, zz - l * up)], [(r, r * .85), (r * .9, r * .78), (r * .5, r * .45), (.002, .002)], TM, par, seg=14, n_per=5); paint(q, lambda p, zz=zz, l=l: T_ * (.72 + .34 * ss(0, .6, abs(p.z - zz) / l))); gl.append((x, y * .985, zz + .016 * up))
            tube(f'{s.name}_g{up}{sd}', gl, [.034 if k % 1 == 0 else .03 for k in range(len(gl))], GM, par, 12)
    def _jaw(s, C, SK, teeth):
        h = s.head; j = s.jaw = empty(s.name + '_jaw', (.10, 0, -.13), h); w = lambda x: float(np.interp(x, (-.1, .2, .6, 1.0, 1.35, 1.5), (.25, .265, .205, .145, .085, .03)))
        P = [limb('q', [(-.12, 0, -.02), (.25, 0, -.055), (.65, 0, -.05), (1.02, 0, -.030), (1.32, 0, -.012), (1.46, 0, .0)], [(.21, .10), (.235, .095), (.18, .075), (.130, .062), (.090, .050), (.045, .03)], None, None, seg=36, n_per=8), sphere('q', (-.05, 0, -.10), (.30, .20, .15), None, None, 24)]
        for q in P: q.data.materials.clear()
        upd(); o = melt(s.name + '_jawm', P, .022, 6, SK, j); top = lambda x: float(np.interp(x, (-.2, .3, 1.0, 1.44), (.045, .012, .010, .010)))
        for v in o.data.vertices: v.co.z = min(v.co.z, top(v.co.x)) if v.co.x > -.05 else v.co.z
        IN = C3(C['mouth']); BL, SD = C3(C['belly']), C3(C['side']); paint(o, lambda p: IN if p.z > top(p.x) - .006 and abs(p.y) < w(p.x) * .86 and p.x > -.1 else mix(SD, BL, ss(.01, -.05, p.z + .02 * noise.noise(p * 6)))); roof = 0 and sphere(s.name + '_roof', (.72, 0, -.022), (.72, .185, .030), pbr('mouthin', C['mouth'], rough=.35, spec=.5), h, 32, rot=(0, R(1.5), 0))
        s.tongue = empty(s.name + '_tgp', (.10, 0, .02), j); limb(s.name + '_tg', [(0, 0, 0), (.35, 0, .022), (.72, 0, .012), (.92, 0, .0)], [(.13, .034), (.12, .036), (.075, .028), (.015, .010)], pbr('tongue4b', C['tongue'], rough=.28, spec=.6), s.tongue, seg=26); s.throat = sphere(s.name + '_thr', (.02, 0, -.06), (.20, .22, .14), pbr('throat', '#2c0610', rough=.6), h, 24)
        if teeth: s._teeth(h, 1, .28, 1.36, 13, lambda x: w(x) * .93, lambda x: float(np.interp(x, (.2, .9, 1.4), (-.066, -.036, -.006))), .185); s._teeth(j, -1, .22, 1.28, 12, lambda x: w(x) * .80, lambda x: top(x) - .004, .150)
    def _pad(s, C, SK):
        s.pads = []
        for k, (x, y, z, L, par) in enumerate(((.62, .36, -.26, 1.05, 1), (-1.75, .28, -.22, .72, 4))):
            for sd in (1, -1):
                e = empty(f'{s.name}_pad{k}{sd}', (x - SPX[par][0], y * sd, z - SPX[par][1]), s.sp[par]); V_, F_, C_ = [], [], []; n, m = 24, 28
                for i in range(n + 1):
                    t = i / n; w = L * (.13 + .085 * math.sin(math.pi * min(1, t * 1.15))) * (1 if t < .75 else math.sqrt(max(0, 1 - ((t - .75) / .25) ** 2)) + .01); cx = -.42 * L * t ** 1.5; th = L * .055 * (1 - .75 * t)
                    for j in range(m):
                        a = j / m * math.tau; rd = .10 * th * math.cos(math.cos(a) * 14) * ss(.2, .5, t); V_.append((cx + math.cos(a) * w, sd * L * t, math.sin(a) * (th + rd) * (1 + .4 * math.cos(a)) - .10 * L * t * t)); c = mix(C3(C['side']), C3(C['back']), ss(-.2, .8, math.sin(a) + .4 * noise.noise(Vector((t * 5, a, k))))); C_.append(mix(c, C3(C['back2']), .6 * ss(.6, 1, t)) if math.sin(a) > -.3 else mix(C3(C['belly']), C3(C['side']), t))
                F_ = [((i) * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j)[::-sd] for i in range(n) for j in range(m)]; raw(f'{s.name}_pm{k}{sd}', V_, F_, C_, SK, e); s.pads.append((e, sd))

def swim(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, s=1.0, wag=10, sp=.22, bend=0, lift=0, hy=0, hp=0, hr=0, jaw=4, lid=.25, low=None, gy=0, gp=0, cr=0, ew=1.0, ba=16, tongue=0, pad=0, seed=1, rot=None, idle=1.0):
    """wag tail swing in degrees, bend steady sideways curl, lift steady up/down curl (+ = tail down), pad paddles raised."""
    from anim import nz; from pact import pface
    d.root.location = (x, y, z); d.root.rotation_euler = (R(r), R(p), R(hd)) if rot is None else tuple(R(v) for v in rot); d.root.scale = (s,) * 3; n = len(d.sp)
    for i in range(1, n): k = i / (n - 1); d.sp[i].rotation_euler = (0, R(-lift / (n - 1)), R(bend / (n - 1) + wag * (.15 + .85 * k) * math.sin(f * sp - i * .62)))
    d.head.rotation_euler = (R(hr + idle * 1.5 * nz(f, .04, seed)), R(hp + idle * 1.5 * nz(f, .05, seed + 2)), R(hy - wag * .25 * math.sin(f * sp + .5) + idle * 2 * nz(f, .045, seed + 4)))
    for i, (e, sd) in enumerate(d.pads): e.rotation_euler = (R(sd * (-14 + pad + 9 * math.sin(f * sp * .8 + i))), R(6 * math.sin(f * sp * .8 + i + 1)), 0)
    pface(d.hd, f, jaw=jaw, lid=lid, low=low, gy=gy, gp=gp, cr=cr, ew=ew, ba=ba, tongue=tongue, seed=seed)
