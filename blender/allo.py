"""The hunter: an Allosaurus that behaves like a big dog. One sculpted skin, faces +x, feet on z=0, hip 1.25 high, about 4.4 long at scale 1."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint, cap
from sculpt import *
AC = dict(back='#6a2a86', back2='#300f4c', side='#a24fb6', belly='#ffd9b0', horn='#ff8a1f', horn2='#c43d12', mouth='#7a1a30', claw='#2a2030', iris=('#ffd21f', '#e0700e'))
TL = [(-.62, 1.27), (-1.10, 1.26), (-1.65, 1.28), (-2.25, 1.36)]
class Allo:
    HP = Vector((0, 0, 1.25)); NK = Vector((.78, 0, 1.48)); HD = Vector((1.16, 0, 2.02))
    def __init__(s, name='al', tag=True):
        s.name = name; s.root = empty(name); s.body = empty(name + '_body', tuple(s.HP), s.root); C = AC; H = s.HD; SK = scales('alloskin', big=22, small=60, rough=.42, spec=.40, bump=.30, coat=.10, trans=.04, dark=.82)
        P = [limb('q', [(.92, 0, 1.46), (.52, 0, 1.38), (.05, 0, 1.29), (-.40, 0, 1.27), (-.95, 0, 1.26), (-1.60, 0, 1.28), (-2.25, 0, 1.36), (-2.80, 0, 1.46), (-3.02, 0, 1.51)], [(.21, .26), (.32, .40), (.33, .39), (.26, .31), (.175, .21), (.115, .13), (.066, .072), (.026, .026), (.006, .006)], None, None, seg=40, n_per=7)]
        P.append(limb('q', [(.62, 0, 1.42), (.92, 0, 1.58), (1.08, 0, 1.82), tuple(H + Vector((-.02, 0, .0)))], [(.27, .30), (.200, .235), (.165, .185), (.165, .17)], None, None, seg=32, n_per=8, up=(1, 0, 0)))
        P.append(limb('q', [tuple(H + Vector(v)) for v in ((-.16, 0, .02), (.04, 0, .06), (.26, 0, .045), (.50, 0, .020), (.70, 0, .000), (.79, 0, -.015))], [(.13, .13), (.205, .165), (.165, .130), (.140, .110), (.105, .085), (.03, .03)], None, None, seg=40, n_per=7)); P.append(sphere('q', tuple(H + Vector((.66, 0, .040))), (.10, .085, .060), None, None, 24))
        for sd in (1, -1):
            P += [sphere('q', tuple(H + Vector((.06, .135 * sd, -.01))), (.13, .085, .12), None, None, 24), limb('q', [(.04, .13 * sd, 1.34), (.10, .23 * sd, 1.12), (.24, .26 * sd, .80), (.10, .25 * sd, .60), (-.12, .25 * sd, .40), (-.06, .25 * sd, .22), (.00, .25 * sd, .10)], [(.27, .20), (.235, .175), (.135, .115), (.110, .095), (.068, .066), (.062, .066), (.080, .085)], None, None, seg=26, n_per=7, up=(1, 0, 0))]
            P.append(limb('q', [(.70, .19 * sd, 1.36), (.80, .29 * sd, 1.22), (.86, .32 * sd, 1.08), (1.00, .30 * sd, 1.02), (1.09, .28 * sd, 1.00)], [(.12, .11), (.088, .082), (.062, .060), (.052, .050), (.046, .044)], None, None, seg=20))
        for q in P: q.data.materials.clear()
        upd(); o = s.skin = melt(name + '_skin', P, .022, 9, SK, s.root); lip = lambda x: H.z + float(np.interp(x - H.x, (.05, .3, .6, .8), (-.052, -.048, -.036, -.020)))
        for v in o.data.vertices:
            x = v.co.x - H.x
            if x > .10 and v.co.z > 1.78: v.co.z = max(v.co.z, v.co.z + (lip(v.co.x) - v.co.z) * ss(.10, .20, x)) if v.co.z < lip(v.co.x) else v.co.z
        sink(o, lambda p: (0 if p.x > H.x + .08 and p.z < lip(p.x) + .012 and p.z > 1.8 else .012 * noise.noise(p * 3.2) + (.016 * math.sin(p.x * 46) * ss(.36, .5, p.x - H.x) * ss(.05, .1, abs(p.y)) if p.z > 1.9 else 0) + .020 * math.exp(-(p.y / .045) ** 2) * (.5 + .5 * math.cos(p.x * 34)) * (p.x < .8) * (p.z > 1.25)))
        axx, axz, axr = (-3.0, -2.2, -1.6, -.95, -.4, .05, .52, .92), (1.51, 1.36, 1.28, 1.26, 1.27, 1.29, 1.38, 1.46), (.03, .07, .13, .21, .31, .39, .40, .30); nd = (s.HD - s.NK).normalized()
        def col(p):
            n = noise.fractal(p * 2.4, 1, 2, 3); n2 = noise.noise(p * 7); h = p - H
            if h.x > .09 and p.z < lip(p.x) + .008 and p.z > 1.8 and abs(p.y) < .15: return C3(C['mouth']) * (1.15 + .2 * math.sin(p.x * 60))
            if p.z > 1.80 and h.x > -.12: u = (h.z - .02) / .13; s_ = ss(.55, .85, math.sin(h.x * 21 + 2 * n)) * ss(.0, .5, u)
            else:
                q = p - s.NK; al = q.dot(nd); un = -(q - nd * al).x / .17; ub = (p.z - float(np.interp(p.x, axx, axz))) / float(np.interp(p.x, axx, axr)); k = ss(-.10, .16, al); u = ub + (un - ub) * k; s_ = ss(.52, .85, math.sin((p.x * 11 + abs(p.y) * 3) * (1 - k) + p.z * 16 * k + 2.2 * n)) * ss(-.25, .25, u)
            if p.x < .52 and p.z < 1.30: k = ss(.150, .215, abs(p.y)) * ss(1.30, 1.16, p.z) if p.z > .92 else 1.0; u = u + (.40 - u) * k; s_ = s_ * (1 - k) + k * ss(.55, .85, math.sin(p.z * 20 + 2 * n)) * .8 * ss(1.2, 1.0, p.z)
            if p.x > .60 and p.z < 1.42: k = ss(.225, .270, abs(p.y)) * ss(1.42, 1.30, p.z); u = u + (.40 - u) * k; s_ *= 1 - k
            c = mix(C3(C['side']), C3(C['back']), ss(.1, .75, u + .25 * n)); c = mix(c, C3(C['back2']), s_ * .85); c = mix(c, C3(C['belly']) * (1 + .08 * n), ss(-.12, -.42, u + .12 * n)); return c * (1 + .10 * n2)
        paint(o, col); s.neck = empty(name + '_neck', tuple(s.NK - s.HP), s.body); s.head = empty(name + '_head', tuple(H - s.NK), s.neck); s.tail = []; par, pr = s.body, s.HP
        for i, (x, z) in enumerate(TL): e = empty(f'{name}_t{i}', (x - pr.x, 0, z - pr.z), par); s.tail.append(e); par, pr = e, Vector((x, 0, z))
        s.legs, s.arms = {}, {}; upd(); rg = s.rig = Rig(name, s.root); rg.add(s.body, (.70, 0, 1.42), (-.38, 0, 1.27), .42)
        for i, (x, z) in enumerate(TL): nx = TL[i + 1] if i < 3 else (-3.0, 1.51); rg.add(s.tail[i], (x, 0, z), (nx[0], 0, nx[1]), (.25, .17, .11, .06)[i])
        rg.add(s.neck, (.86, 0, 1.54), (1.07, 0, 1.80), .22, lambda p: 1.0 * (p[0] > .7)).add(s.head, tuple(H + Vector((-.02, 0, .03))), tuple(H + Vector((.7, 0, .01))), .22, lambda p: 1.0 * (p[2] > 1.7), 1.2)
        for sd in (1, -1):
            a = empty(f'{name}_hip{sd}', (.08, .22 * sd, -.06), s.body); k = empty(f'{name}_kn{sd}', (.16, .04 * sd, -.40), a); an = empty(f'{name}_an{sd}', (-.36, -.01 * sd, -.39), k); ft = empty(f'{name}_ft{sd}', (.12, 0, -.32), an); s.legs[sd] = (a, k, an, ft); s._foot(f'{name}_f{sd}', ft); sg = lambda p, sd=sd: 1.0 * (p[1] * sd > .04)
            upd(); w = [q.matrix_world.translation.copy() for q in (a, k, an, ft)]; rg.add(a, tuple(w[0]), tuple(w[1] + (w[0] - w[1]) * .15), .19, sg).add(k, tuple(w[1] + (w[2] - w[1]) * .1), tuple(w[2] + (w[1] - w[2]) * .1), .10, sg).add(an, tuple(w[2]), tuple(w[3]), .075, sg)
            sh = empty(f'{name}_sh{sd}', (.76, .25 * sd, .02), s.body); el = empty(f'{name}_el{sd}', (.10, .06 * sd, -.18), sh); hn = empty(f'{name}_hn{sd}', (.24, -.04 * sd, -.085), el); s.arms[sd] = (sh, el, hn); s._hand(f'{name}_h{sd}', hn, sd); upd(); w = [q.matrix_world.translation.copy() for q in (sh, el, hn)]; ag = lambda p, sd=sd: 1.0 * (p[1] * sd > .23) * (p[0] > .6); rg.add(sh, tuple(w[0]), tuple(w[1]), .085, ag).add(el, tuple(w[1]), tuple(w[2]), .055, ag)
        rg.build(); rg.bind(o, 5); s._headparts(C, SK)
        s.tag = None
    def _foot(s, nm, par):
        SK = scales('allofoot', big=60, small=140, rough=.45, bump=.3, coat=.1, dark=.8); ps = [sphere('t', (.01, 0, -.02), (.09, .085, .085), None, None, 18)]; tp = []
        for a in (-26, 0, 26): d = Vector((math.cos(R(a)), math.sin(R(a)), 0)); L = .27 if a else .31; ps.append(limb('t', [(-.02, 0, -.04), tuple(d * L * .55 + Vector((0, 0, -.045))), tuple(d * L + Vector((0, 0, -.062)))], [(.055, .048), (.050, .044), (.036, .034)], None, None, seg=14)); tp.append((d * L + Vector((0, 0, -.055)), d))
        for p in ps: p.data.materials.clear()
        upd(); o = melt(nm, ps, .013, 5, SK, par); paint(o, lambda p: C3(AC['back']) * (.75 + .25 * noise.noise(p * 14)))
        for i, (q, d) in enumerate(tp): limb(f'{nm}c{i}', [tuple(q - d * .01), tuple(q + d * .06 + Vector((0, 0, .008))), tuple(q + d * .125 - Vector((0, 0, .028)))], [(.027, .026), (.021, .020), (.003, .003)], pbr('claw6', AC['claw'], rough=.25, spec=.6), par, seg=12)
    def _hand(s, nm, par, sd):
        SK = scales('allofoot'); ps = [sphere('t', (.01, 0, 0), (.055, .045, .045), None, None, 16)]; tp = []
        for a in (-1, 0, 1): d = Vector((.75, .30 * a, -.55)).normalized(); L = .13; ps.append(limb('t', [(0, .018 * a, 0), tuple(d * L * .6 + Vector((.012, 0, .012))), tuple(d * L)], [(.024, .024), (.021, .020), (.016, .015)], None, None, seg=12)); tp.append((d * L, d))
        for p in ps: p.data.materials.clear()
        upd(); o = melt(nm, ps, .008, 5, SK, par); paint(o, lambda p: C3(AC['side']) * (.9 + .2 * noise.noise(p * 20)))
        for i, (q, d) in enumerate(tp): limb(f'{nm}c{i}', [tuple(q), tuple(q + d * .045 + Vector((.01, 0, 0))), tuple(q + d * .085 + Vector((-.008, 0, -.012)))], [(.0145, .014), (.011, .010), (.002, .002)], pbr('claw6', AC['claw'], rough=.25, spec=.6), par, seg=10)
    def _headparts(s, C, SK):
        h = s.head; nm = s.name; s.hd = hd = dict(eyes=[], brows=[]); w = lambda x: float(np.interp(x, (.05, .26, .50, .70, .79), (.185, .160, .135, .100, .03))); HM = vmat('hornv', rough=.4, spec=.45, fine=.5, fscale=60)
        for sd in (1, -1):
            e = eye(f'{nm}_eye{sd}', h, .066, sd, C['iris'], '#6b3a98', '#1c0a30', turn=46, pup=20, slit=.35, iang=46); e['root'].location = (.150, .128 * sd, .135); hd['eyes'].append(e)
            b = empty(f'{nm}_brow{sd}', (.165, .125 * sd, .215), h); q = limb(b.name + '_m', [(-.10, .03 * sd, -.025), (-.03, .026 * sd, .035), (.035, .0, .020), (.095, -.035 * sd, -.035)], [(.012, .010), (.034, .046), (.030, .030), (.010, .008)], HM, b, seg=20, n_per=8); paint(q, lambda p: mix(C3(C['horn2']), C3(C['horn']), ss(-.03, .06, p.z + .02 * noise.noise(p * 40)))); hd['brows'].append(b)
            for k in range(6): t = k / 5; q = sphere(f'{nm}_rd{sd}{k}', (.29 + .33 * t, (.078 - .018 * t) * sd, .150 - .050 * t), (.036, .015, .022 - .006 * t), HM, h, 16); paint(q, lambda p: C3(C['horn2']) * (1 + .3 * noise.noise(p * 50)))
            sphere(f'{nm}_nos{sd}', (.715, .062 * sd, .052), (.022, .010, .013), pbr('nostril', '#140a18', rough=.45), h, 16, rot=(0, R(18), R(-24 * sd)))
        j = s.jaw = hd['jaw'] = empty(nm + '_jaw', (.04, 0, -.07), h); jw = lambda x: float(np.interp(x, (-.05, .2, .45, .63, .72), (.175, .150, .122, .085, .03))); P = [limb('q', [(-.10, 0, .0), (.10, 0, -.030), (.34, 0, -.035), (.56, 0, -.026), (.69, 0, -.010)], [(.13, .055), (.162, .058), (.128, .050), (.098, .044), (.035, .025)], None, None, seg=34, n_per=8), sphere('q', (-.02, 0, -.045), (.15, .13, .075), None, None, 22)]
        for q in P: q.data.materials.clear()
        upd(); o = melt(nm + '_jawm', P, .014, 6, SK, j); top = lambda x: float(np.interp(x, (-.1, .2, .68), (.030, .008, .004)))
        for v in o.data.vertices: v.co.z = min(v.co.z, top(v.co.x)) if v.co.x > -.02 else v.co.z
        paint(o, lambda p: C3(C['mouth']) if p.z > top(p.x) - .005 and abs(p.y) < jw(p.x) * .88 and p.x > -.05 else mix(C3(C['side']), C3(C['belly']), ss(.005, -.030, p.z + .012 * noise.noise(p * 12))))
        s.tongue = hd['tongue'] = empty(nm + '_tgp', (.06, 0, .012), j); limb(nm + '_tg', [(0, 0, 0), (.20, 0, .018), (.42, 0, .014), (.54, 0, .004)], [(.085, .022), (.082, .024), (.060, .020), (.012, .008)], pbr('tongue4b', '#f28a98', rough=.28, spec=.6), s.tongue, seg=24); sphere(nm + '_thr', (.03, 0, -.045), (.13, .145, .075), pbr('throat', '#2c0610', rough=.6), h, 24)
        s._teeth(h, 1, .16, .73, 11, lambda x: w(x) * .92, lambda x: float(np.interp(x, (.05, .3, .6, .8), (-.046, -.042, -.030, -.014))), .078); s._teeth(j, -1, .14, .66, 10, lambda x: jw(x) * .82, lambda x: top(x) - .003, .062)
    def _teeth(s, par, up, x0, x1, n, w, z, L):
        TM = vmat('tooth4', rough=.22, spec=.55, trans=.10); T_ = C3('#f6edd2'); GM = pbr('gum4', '#b8364f', rough=.28, spec=.6)
        for sd in (1, -1):
            gl = []
            for i in range(n):
                t = i / (n - 1); x = x0 + (x1 - x0) * t; y = w(x) * sd; l = L * (.72 + .5 * math.sin(math.pi * min(1, t * 1.05 + .08))) * (1 + .14 * math.sin(i * 2.3)); r = l * .20; zz = z(x); q = limb(f'{s.name}_t{up}{sd}{i}', [(x, y, zz + .010 * up), (x - l * .03, y + .004 * sd, zz - l * .42 * up), (x - l * .14, y, zz - l * .8 * up), (x - l * .26, y - .004 * sd, zz - l * up)], [(r, r * .85), (r * .9, r * .78), (r * .5, r * .45), (.0015, .0015)], TM, par, seg=12, n_per=5); paint(q, lambda p, zz=zz, l=l: T_ * (.72 + .34 * ss(0, .6, abs(p.z - zz) / l))); gl.append((x, y * .985, zz + .004 * up))
            tube(f'{s.name}_g{up}{sd}', gl, [.0135] * len(gl), GM, par, 10)

from anim import nz
from pact import pface
def A(d, f, x=0, y=0, z=0, hd=0, p=0, r=0, dz=0, sq=0, np_=0, ny=0, hp=0, hy=0, hr=0, walk=None, amp=26, legs=None, crouch=0, tail=0, tz=0, wag=0, wsp=.9, arms=(0, 0), hs=1.12, s=1.0, idle=1.0, seed=1, roll3=None, **fc):
    """walk = step count, amp stride; crouch 0..1 bends the legs; legs = (L, R) swing; wag degrees of tail wag, tail yaw, tz tail up; arms = (forward, open)."""
    i = idle; d.root.location = (x, y, z); d.root.rotation_euler = (0, 0, R(hd)) if roll3 is None else tuple(R(v) for v in roll3); d.root.scale = (s,) * 3; lg = legs or (0, 0); lift = [0, 0]; bob = i * .010 * math.sin(f * .16)
    if walk is not None: a = walk * math.pi; lg = (amp * math.cos(a), amp * math.cos(a + math.pi)); lift = [max(0, math.sin(a)), max(0, math.sin(a + math.pi))]; bob += .035 * abs(math.sin(a)) * amp / 26; r += 2.5 * math.sin(a); ny += 2 * math.cos(a); np_ += 3 * math.sin(a * 2)
    dn = .42 * crouch; d.body.location = (0, 0, d.HP.z + dz + bob - dn); d.body.rotation_euler = (R(r), R(p), 0); d.body.scale = (1 + .3 * sq, 1 + .3 * sq, 1 - .5 * sq)
    d.neck.rotation_euler = (0, R(np_ + i * 1.2 * nz(f, .05, seed)), R(ny + i * 1.5 * nz(f, .045, seed + 1))); d.head.scale = (hs,) * 3; d.head.rotation_euler = (R(hr + i * 1.5 * nz(f, .04, seed + 2)), R(hp + i * 1.5 * nz(f, .05, seed + 3)), R(hy + i * 2 * nz(f, .045, seed + 4)))
    for k, e in enumerate(d.tail): e.rotation_euler = (0, R(tz / 4 * (1 if k else 1.4) + i * 1.2 * nz(f, .05, seed + 30 + k)), R(tail / 4 + wag * (.35 + .22 * k) * math.sin(f * wsp - k * .75)))
    drop = dn - dz - bob
    for k, sd in enumerate((1, -1)):                                                                       # two-bone leg: thigh and shin find the foot, foot stays level
        a, kn, an, ft = d.legs[sd]; L1, L2 = .43, .53; o_ = Vector((.24, 0, -1.19 + 0.0)); an0 = Vector((-.20, -.79)); g = Vector((an0.x + 1.0 * math.sin(R(lg[k])), an0.y + drop + 1.0 * (1 - math.cos(R(lg[k]))) * .6 + .20 * lift[k] * abs(amp) / 26)); q = R(p); g = Vector((g.x * math.cos(q) - g.y * math.sin(q) * 1.0, g.x * math.sin(q) + g.y * math.cos(q)))
        D_ = max(.12, min(L1 + L2 - .004, g.length)); c1 = math.acos(max(-1, min(1, (L1 * L1 + D_ * D_ - L2 * L2) / (2 * L1 * D_)))); th = math.atan2(g.y, g.x) + c1; kx, kz = L1 * math.cos(th), L1 * math.sin(th); th0, sh0 = math.atan2(-.40, .16), math.atan2(-.39, -.36); s2 = math.atan2(g.y - kz, g.x - kx); ra = -(th - th0); rk = -(s2 - sh0) - ra; sw = R(lg[k] * .35 + 38 * lift[k] * min(1, abs(amp) / 26))
        a.rotation_euler = (R(-r), ra, 0); kn.rotation_euler = (0, rk, 0); an.rotation_euler = (0, -(ra + rk) - q + sw, 0); ft.rotation_euler = (0, -sw + R(26 * lift[k]), 0)
        sh, el, hn = d.arms[sd]; sh.rotation_euler = (R(arms[1] * sd), R(-arms[0] + i * 3 * nz(f, .1, seed + 12 + k)), 0); el.rotation_euler = (0, R(-arms[0] * .4), 0); hn.rotation_euler = (0, R(i * 5 * nz(f, .13, seed + 15 + k)), 0)
    pface(d.hd, f, seed=seed, bz=(.165, .215), **{**dict(jaw=3), **fc})
