"""The hamster Short in three long takes. All frames are counted from the start of the video. Key moments hang on the spoken words (F)."""
import bpy, math, random, os, json
import numpy as np
from mathutils import Vector, Matrix, noise
from rcore import *
from look2 import C3, mix, ss, vmat, raw, paint
import anim, river, world2 as w2, hamster, allo, sculpt
from anim import *
from hact import *
from allo import A
from world2 import G, T0, HEAD0
from clips_head import Puff, Stars, hid, stone, smoke, upd, W
TL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../timeline.json'))); LIGHT = [None]; NF = round(TL['duration'] * 24)
def F(shot, word, k=0, end=False):
    ws = [w for l in TL['lines'] if l['shot'] == shot for w in l['words'] if w[0].lower().strip(".,!?'") == word.lower()]; return round(ws[k][2 if end else 1] * 24)
S0 = {l['shot']: round(l['start'] * 24) for l in TL['lines']}
px = lambda y: .55 * math.sin(y * .45 + 1) + .1                          # middle of the path
BR = .36                                                                  # radius of the small ball
V = lambda *a: Vector(a)
lp3 = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
def inball(d, f, c, r, ang, hd, **k):
    """Hamster turned with the ball by ang degrees around the ball middle."""
    M_ = Matrix.Rotation(R(hd), 3, 'Z') @ Matrix.Rotation(R(ang), 3, 'Y'); q = Vector(c) + M_ @ Vector((0, 0, -r + .025)); Hm(d, f, q.x, q.y, q.z, roll3=(0, ang, hd), **k)
def dust(name, n, at, f0, r=.12, sp=.5, col='#dccfae', up=.25, life=18, seed=1): return Puff(name, n, at, f0, r, sp, col, up, life, seed)
def capobj(name='hat'):
    """The piece of the ball that stays: pink cap with a yellow middle."""
    e = empty('mv_' + name); o = sphere('mv_' + name + '_m', (0, 0, 0), (.135, .135, .040), vmat('ballrim', rough=.18, spec=.6, trans=.15), e, 40); a, b = C3('#ff3f6c'), C3('#ffd23a'); paint(o, lambda p: b if math.hypot(p.x, p.y) < .062 and p.z > 0 else a); return e
def on(e, piv, p, s=1.0, rot=(0, 0, 0)):
    """Glue e to a point of a pivot (keeps its own size)."""
    m = piv.matrix_world.normalized(); e.location = piv.matrix_world @ Vector(p); e.rotation_euler = (m.to_3x3() @ Matrix.Rotation(R(rot[2]), 3, 'Z') @ Matrix.Rotation(R(rot[1]), 3, 'Y') @ Matrix.Rotation(R(rot[0]), 3, 'X')).to_euler(); e.scale = (s,) * 3
def moveto(d, piv, p, target, xy=False): upd(); v = Vector(target) - piv.matrix_world @ Vector(p); v.z = 0 if xy else v.z; d.root.location = d.root.location + v
CROWN = T0 + V(-.15, 0, 4.75)
def upcam(f, EA): u = f - EA; return tuple(G + V(-.35 + .006 * u, -4.6, 1.75 + .010 * u)), tuple(CROWN + V(0, 0, .012 * u)), 78      # both takes meet here: only leaves in the picture
EA = F('h3_legs', 'there', 0, True) + 3

# ================================================================= take 1: hill, hunter, ball, growth, look up
def tA():
    H, balls = w2.valley('noon'); d = hamster.Hamster(); bl = hamster.Ball(); al = allo.Allo(); v = View(30, 5.0); hb = hid(bl.root); hat = capobj(); hh = hid(hat); rock = stone('mv_rock', .26); hal = hid(al.root)
    way, back, hun, candy, still, wrap = F('h1_ball', 'way'), F('h1_ball', 'back'), F('h1_ball', 'hungry'), F('h1_ball', 'candy'), F('h1_ball', 'still'), F('h1_ball', 'wrapper', 0, True)
    step, big, dog, cow, bye = F('h2_grow', 'step'), F('h2_grow', 'big'), F('h2_grow', 'dog'), F('h2_grow', 'cow'), F('h2_grow', 'bye'); but, food, good, lv = S0['h3_legs'], F('h3_legs', 'food'), F('h3_legs', 'good'), F('h3_legs', 'leaves')
    st0 = back + 8; kick = wrap + 3; land = kick + 22; pop = big + 9; B0 = V(px(-.5), -.5, 0); gz = lambda x, y: H(x, y)
    pf = dust('bp', 14, (B0.x, B0.y, 0), st0 - 4, .10, .45); kp = dust('kp', 10, (B0.x, B0.y, 0), kick, .10, .4); rp = dust('rp', 10, (G.x + .4, G.y, .05), land, .08, .35); st_ = Stars('pops', 9, pop, .11, .75, 10); sh = Splash('sh', 22, vmat('ballrim'), (G.x, G.y, .45), pop, .10, .055, .035, .0052, 0, 6, 34); paint(sh.o[0], lambda p: C3('#ff3f6c')); gp1 = dust('g1', 12, (G.x, G.y, .1), dog, .16, .8, seed=3); gp2 = dust('g2', 14, (G.x, G.y, .1), cow, .26, 1.7, seed=4); steps = [dust(f'sp{i}', 7, (px(1) + (-.35 if i % 2 else .35), 5.6 - i * .95, .05), 12 + i * 12, .16, .5, seed=5 + i) for i in range(5)]
    for i, o in enumerate(sh.o): o.data.materials.clear(); o.data.materials.append(pbr(f'shard{i % 3}', ('#ff3f6c', '#ffd23a', '#d8f2ff')[i % 3], rough=.15, spec=.6))
    def st(f):
        # ball and hamster
        y = tk(f, (0, 1.5), (way + 6, .1, 'l'), (st0, -.5, 'out')); x = px(y); dist = 1.5 - y; roll = dist / BR * 57.3; nib = tk(f, (still - 4, 0), (still + 2, 1), (wrap - 4, 1), (wrap, 0)); c = V(x, y, gz(x, y)); hd = -90 + math.degrees(math.atan(-.55 * .45 * math.cos(y * .45 + 1)))
        u = tk(f, (kick, 0), (land, 1, 'out'));
        if f >= kick: c = V(B0.x + (G.x - B0.x) * u, B0.y + (G.y - B0.y) * u, 0); c.z = gz(c.x, c.y) + .55 * math.sin(math.pi * min(1, u * 1.0)) * (1 - u) * 1.2; roll = 180 * (u * (G - B0).length / BR / math.pi)
        in_ = tk(f, (big - 2, 0), (big + 2, .35), (pop, 1, 'in')); r = BR * (1 + .10 * in_ + .02 * in_ * math.sin(f * 2.6)); hb(f < pop); hh(f >= pop); hal(True)
        bl(c, r, roll if f < kick else 0, hd if f < kick else 0, sq=.10 * nib * (.6 + .4 * math.sin(f * 1.3)) + .12 * hit(f, land, 1, 10)); 
        if f >= kick: M_ = Matrix.Rotation(R(roll * 2), 3, 'Y'); bl.spin.rotation_euler = M_.to_euler()
        run = tk(f, (0, 0), (way + 6, 1), (st0, 1.7)) ; fear = tk(f, (st0 - 6, 0), (st0 + 4, 1)); up_ = tk(f, (st0 - 2, 0), (st0 + 8, 1)); wob = R(1) * 0
        if f < kick:
            z = c.z + .028; Hm(d, f, c.x, c.y, z, hd=hd, p=(1 - up_) * 38, cp=(1 - up_) * 8, hp=(1 - up_) * -36 + up_ * (-6 + 4 * nib), run=dist * 6.2 if up_ < .3 else None, arms=(75 + 6 * math.sin(f * 1.1) * fear, 18) if up_ >= .3 else (20, 0), ck=1 + .45 * tk(f, (hun, 0), (hun + 10, 1)), jaw=tk(f, (0, 9), (way, 7), (st0, 2), (still, 20), (wrap, 4)), lid=tk(f, (0, .10), (st0, .0)), ew=1 + .10 * fear, ba=-14 * fear, brow=.3 + .7 * fear, gy=tk(f, (way + 4, 0), (back, 14), (st0, -14), (st0 + 8, 0)), hr=4 * math.sin(f * .3), smile=.5 * (1 - fear), sq=.10 * nib)
        elif f < land + 2: inball(d, f, c + V(0, 0, r), r, 360 * 2 * u, 0, p=0, arms=(80, 40), jaw=26, lid=0, ew=1.12, ba=-16, brow=1, idle=0)
        else:
            s = pumps(f, 1.0, (dog, 2.3), (cow, 4.4)); s = max(s, tk(f, (big, 1.0), (pop, 1.42, 'in'), (pop + 6, 1.7, 'b'))) if f < dog - 3 else s if f >= dog + 1 else max(s, 1.7); dz = tk(f, (land, 1), (step + 4, .6), (big - 4, 0)); bl_ = tk(f, (bye, 0), (bye + 8, 1), (but + 2, 1), (but + 10, 0)); rum = tk(f, (but, 0), (but + 5, 1), (food, 1), (food + 6, 0)); lookup = tk(f, (good - 8, 0), (lv, 1)); jo = tk(f, (cow, 0), (cow + 6, 1), (bye - 4, .4), (bye + 4, 0))
            Hm(d, f, G.x, G.y, gz(G.x, G.y) + (.028 if f < pop else 0), hd=tk(f, (land, -60), (step, -84), (good, -84), (lv, -58)), s=s, puff=1 + .14 * in_ * (f < pop + 4) + .05 * rum * math.sin(f * 1.4), sq=(.16 * in_ if f < pop else 0) + .05 * rum * math.sin(f * 1.4 + 1), hp=tk(f, (land, -4), (step, 0)) + 6 * bl_ + 26 * rum - 34 * lookup - 6 * jo, hr=16 * dz * math.sin(f * .55) + 10 * bl_, hy=10 * dz * math.sin(f * .5 + 1) + 34 * lookup, arms=(tk(f, (land, 60), (step, 20), (big, 60), (pop, 100), (pop + 10, 30), (cow - 2, 40), (cow + 5, 95), (bye, 25), (but + 4, 62), (food + 4, 30)), tk(f, (step, 5), (pop, 55), (pop + 10, 10), (cow + 5, 50), (bye, 8))), ck=1 + .55 * in_ * (f < pop + 5) + .12 * jo, jaw=3 + 14 * jo + 10 * lookup + 16 * in_ * (f >= pop) * (f < pop + 10), lid=tk(f, (land, (.45, .2)), (step, (.2, .35)), (big - 4, (.35, .35)), (pop, (.0, .0)), (bye, (.05, .05)), (but, (.2, .2))), cr=18 * dz + 14 * bl_, gp=-26 * bl_ + 14 * rum - 16 * lookup, ba=tk(f, (step + 6, 0), (big, 14), (pop, 4), (but, -8), (lv, -12)), brow=.3 + .6 * jo + .5 * lookup, ew=1 + .10 * jo, smile=.5 * jo)
        pf(f); kp(f); rp(f); st_(f, (G.x, G.y - .3, .5)); sh(f); gp1(f); gp2(f); [q(f) for q in steps]
        t = f - pop; upd(); top = d.hc.matrix_world @ Vector((.0, 0, .100))                                  # the cap flies up and lands on his head
        if f < pop: hat.location = (0, 0, -50)
        else:
            w = tk(f, (pop, 0), (bye - 2, 1, 'l')); a = 1 - w
            if w < 1: hat.location = Vector((G.x, G.y - .1, .7)).lerp(top, w) + V(.5 * math.sin(w * 3.14), 0, 1.5 * math.sin(w * math.pi)); hat.rotation_euler = (f * .5 * a, f * .7 * a, 0); hat.scale = (1.25,) * 3
            else: on(hat, d.hc, (.012, 0, .098), 1.25, (5 * hit(f, bye - 2, 1, 14) * 4 + 6, 14, 0)); hat.location.z += .10 * abs(hit(f, bye - 2, 1, 12))
        k_ = tk(f, (pop, 0), (pop + 16, 1, 'out')); rock.location = (G.x + .60 + 1.5 * k_, G.y + .1, .10); rock.rotation_euler = (0, 3 * k_, 0)
        # the hunter
        ay = tk(f, (0, 8.2), (st0 + 2, 1.95, 'l')); wk = (8.2 - ay) / 1.05; ar = f >= st0 + 2; low = tk(f, (st0 - 2, 0), (st0 + 9, .42), (hun - 8, .42), (hun + 10, 1)); lk = tk(f, (hun + 4, 0), (candy, 1), (candy + 8, 1), (still - 4, 0)); tl = tk(f, (wrap - 12, 0), (wrap - 3, 1), (kick - 1, .6), (kick + 2, 0)); sw = tk(f, (kick - 5, 0), (kick - 1, -1), (kick + 4, 1.2, 'out'), (kick + 16, 0))
        fo = tk(f, (kick + 6, 0), (step + 2, 1), ); scare = tk(f, (cow - 1, 0), (cow + 5, 1, 'out')); awe = tk(f, (pop, 0), (pop + 6, 1)); gone = tk(f, (kick + 6, (px(ay), ay, -90 + 0.0)), (step + 4, (.75, 1.55, -28.0))); hop = .5 * math.sin(math.pi * tk(f, (cow, 0), (cow + 9, 1, 'l')))
        A(al, f, gone[0] - .9 * scare, gone[1] + .5 * scare, hop, hd=gone[2], s=1.5, walk=wk if not ar else (tk(f, (kick + 6, 0), (step + 4, 3)) if kick + 6 < f < step + 4 else None), amp=24, crouch=.55 * low * (1 - fo) + .35 * (1 - scare) * awe + .2 * scare, p=20 * low * (1 - fo) + 8 * fo - 14 * scare, np_=30 * low * (1 - fo) + 16 * fo * (1 - awe) + 4 * awe - 22 * scare, hp=tk(f, (0, 8), (hun - 8, 12), (hun + 10, -10), (still, -6)) * (1 - fo) + (10 * (1 - awe) - 6 * scare) * fo, ny=24 * sw, hy=26 * sw, hr=24 * tl + 10 * lk * math.sin(f * .4), jaw=tk(f, (0, 8), (hun, 4), (still - 6, 6), (still - 1, 34), (still + 4, 20), (wrap - 5, 20), (wrap, 5), (cow - 1, 5), (cow + 5, 34), (bye + 8, 12)) + 14 * lk, tongue=.55 * lk, wag=tk(f, (hun, 10), (candy, 30), (kick, 24), (cow, 24), (cow + 3, 0)), wsp=.95, lid=tk(f, (0, .25), (hun, .1), (wrap - 8, .15), (pop, .0)), ba=tk(f, (0, 10), (hun, 0), (wrap - 8, -6), (pop, -14)), brow=.4 * low + .8 * awe, ew=1 + .12 * awe, gp=tk(f, (hun, 6), (kick, 4), (pop, 0)), arms=(20 * scare + 10 * low, 10 + 30 * scare))
        lw = tk(f, (hun - 6, 0), (hun + 10, 1), (kick, 1), (kick + 8, 0))
        if lw > 0: q = al.root.location.copy(); moveto(al, al.head, (.60, 0, -.03), V(B0.x + .07, B0.y + .36 - .10 * nib - .05 * lk, .47 - .10 * nib + .03 * math.sin(f * .5) * lk), xy=True); al.root.location = q.lerp(al.root.location, lw)
        # camera: one trip
        fl = c if f < pop else G
        if f < kick - 2:
            q = tk(f, (0, 0), (way - 4, .10), (st0 + 2, 1)); s1 = tk(f, (hun - 6, 0), (candy + 2, 1)); ys = tk(f, (0, 0), (kick, 1, 'l'))
            pos = V(x + .02, y - 1.06, .42) * (1 - q) + V(B0.x + .10, B0.y - 3.5, .42) * q; look = V(x, y, .37) * (1 - q) + V(B0.x + .05, B0.y + .7, 1.42) * q; pos = pos * (1 - s1) + V(B0.x + .62, B0.y - 2.30, .62) * s1; look = look * (1 - s1) + V(B0.x + .04, B0.y + .22, .60) * s1; ln = tk(f, (0, 30), (st0, 27), (candy, 31), (kick, 35))
            pos0 = pos
        g_ = tk(f, (kick - 3, 0), (land + 1, 1))
        if f >= kick - 2:
            a0, b0 = V(B0.x + .62, B0.y - 2.30, .62), V(B0.x + .04, B0.y + .22, .60); z1 = tk(f, (land, 0), (big, .16), (pop - 1, .30, 'l'), (dog - 2, .30), (dog + 9, .55), (cow - 1, .58), (cow + 11, 1)); near = tk(f, (bye - 6, 0), (bye + 14, 1), (food, 1), (good + 2, 0)); lift = tk(f, (good - 2, 0), (EA - 5, 1))
            a1 = V(G.x - .10, G.y - 2.3 - 4.5 * z1, .55 + .8 * z1); b1 = V(G.x, G.y, .34 + 1.05 * z1); a1 = a1 * (1 - near) + V(G.x + .25, G.y - 4.1, 2.0) * near; b1 = b1 * (1 - near) + V(G.x, G.y, 1.82) * near; tr = c + V(-.2, -2.2, .45); g2 = tk(f, (land - 8, 0), (land + 8, 1)); a1 = tr * (1 - g2) + a1 * g2; b1 = (c + V(0, 0, .3)) * (1 - g2) + b1 * g2; pos = a0 * (1 - g_) + a1 * g_; look = b0 * (1 - g_) + b1 * g_; ln = tk(f, (kick, 35), (land, 31), (cow, 28), (good, 28)); p2, l2, n2 = upcam(f, EA); pos = pos * (1 - lift) + Vector(p2) * lift; look = look * (1 - lift) + Vector(l2) * lift; ln = ln * (1 - lift) + n2 * lift
        v(f, pos, look, ln, shake=.012 * sum(max(0, 1 - (f - (12 + i * 12)) / 5) * (f >= 12 + i * 12) for i in range(5)) * tk(f, (0, .3), (st0, 1)) + .05 * hit(f, pop, 1, 7) + .05 * hit(f, cow, 1, 8) + .015 * hit(f, land, 1, 6), hand=.8)
    return st
