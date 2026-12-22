"""Test pictures: blender -b -P look.py -- <shot> [res] [samples]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, random
from rcore import *
import duck, river, jungle2
from look2 import C3, mix, ss, vmat, raw
a_ = sys.argv[sys.argv.index('--') + 1:]; shot = a_[0]; res = float(a_[1]); smp = int(a_[2])
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
RT = '--rt' in a_
if RT: sc.eevee.use_raytracing = True; sc.eevee.ray_tracing_options.resolution_scale = '2'
def cam(pos, look, lens=30, f=None, focus=None, roll=0):
    c = Cam(lens, f, focus); c.rig.location, c.tgt.location = pos, look; c.cam.rotation_euler = (0, 0, R(roll)); return c
glass = pbr('bubble', '#e8ffff', rough=.05, spec=.9, alpha=.35)

def s1():      # he only wants a pond; gets a puddle
    H = river.make('noon', pond=.42, clear=1.6, plants=1.1); d = duck.Duck(loc=(0, .02, -.055), heading=-62, jaw=20); d.pose((0, 6, 0), (0, -14, 14)); d.lid(.12); d.look(-14, -14)
    for sd, (pv, ft) in d.legs.items(): pv.rotation_euler = (0, R(-10 * sd), 0)
    duck.ring('ring', d.body, (.0, 0, -.045), .150, .040, (0, 4, 0)); river.ripples(0, .02, -.012, [(.24, .012), (.33, .010), (.40, .006)], a=.9)
    drops = [(Vector((math.cos(t) * r, math.sin(t) * r + .02, h)), s) for t, r, h, s in [(random.Random(i).uniform(0, 6.28), .24 + .12 * random.Random(i + 50).random(), .02 + .20 * random.Random(i + 99).random(), .004 + .008 * random.Random(i + 7).random()) for i in range(44)]]; river.balls('drop', drops, pbr('dropm', '#dff6ff', rough=.05, spec=.9))
    cam((.02, -1.28, .42), (.02, .1, .235), 30, 4, d.head)
def s2():      # the river has teeth
    river.make('mist', half=4.2, plants=1.0); c = duck.Croc(loc=(0, 1.55, .20), heading=-90, gape=33, lower=5, scale=1.5, teeth=1.5, wide=1.45)
    d = duck.Duck(loc=(.0, .16, .185), heading=-80, jaw=10, scale=1.15); d.pose((0, -8, 0), (0, 6, 7)); d.lid(-.4); d.look(0, 0, 8)
    river.ripples(0, .9, 0, [(1.05, .04), (1.5, .03), (2.0, .03)], '#d9fff6', .5, .95); cam((.09, -1.30, .50), (0, .5, .585), 24, 5.6, d.head, -3)
def s3():      # now he's mostly face
    river.make('morning', half=4.6, plants=1.2, bar=.10); d = duck.Duck(loc=(-.13, .0, .098), heading=-40, snout=1.3, jaw=11); d.pose((0, 4, -6), (0, 8, -8)); d.lid(.30); d.look(-30, 12, 30); cam((.10, -1.18, .42), (.05, 0, .325), 33, 3.5, d.head)
def s4():      # now he sinks like a fridge
    river.make('deep', half=5, bank_h=1.2); d = duck.Duck(loc=(0, 0, -.43), heading=-66, snout=.9, jaw=2); d.pose((0, 0, 0), (0, 8, 0)); d.lid(.52); d.look(0, 0)
    f = duck.Fish(loc=(.22, 1.15, .52), heading=202, scale=.80); f.fins[1].rotation_euler = (R(60), R(-20), 0)
    river.rays((0, 1.5, 2.6), 13, 3.6, 2.0, .16, '#c9fff4', .34); rb = random.Random(4)
    river.balls('bub', [(Vector((rb.gauss(0, .08), rb.gauss(0, .07), .0 + 1.5 * rb.random() ** 1.2)), .005 + .017 * rb.random() ** 2) for _ in range(40)], glass, 16)
    river.ripples(0, 0, -.425, [(.26, .05), (.40, .05)], '#bfe0d0', .35, .9); cam((.10, -1.36, -.14), (.02, .2, .09), 27, 4, d.head)
def s5():      # and a boat needs a sail
    river.make('sunset', half=5.0, plants=.9); d = duck.Duck(loc=(.02, 0, -.115), heading=-24, snout=.85, tail=1, sail=1.7, jaw=5); d.pose((0, -8, -8), (0, 4, -26)); d.lid(1.0, .36); d.look(-20, 0); d.tail.rotation_euler = (0, R(-10), R(-16))
    hat = empty('hat', (-.012, 0, .044), d.head, rot=(0, R(-8), 0)); hat.scale = (1.25,) * 3; W_ = pbr('hatw', '#fbfaf5', rough=.6); N_ = pbr('hatn', '#16264a', rough=.4); G_ = pbr('hatg', '#e8b530', rough=.25, metal=.8)
    cone('hat_b', .036, .037, .018, (0, 0, .004), N_, hat, 32); sphere('hat_t', (0, 0, .034), (.050, .050, .017), W_, hat, 32); cone('hat_b2', .0375, .0375, .003, (0, 0, .019), G_, hat, 32); sphere('hat_v', (.030, 0, .006), (.024, .030, .004), N_, hat, 24, (0, R(14), 0)); sphere('hat_a', (.038, 0, .024), (.004, .008, .008), G_, hat, 14)
    river.ripples(.02, 0, 0, [(.23, .010), (.33, .010), (.46, .010)], '#ffd9c0', .7, .8); cam((.28, -1.42, .30), (-.02, .1, .235), 31, 4, d.head); fill(-20, 22, 1.3, '#ffe0cc')
    sphere('sundisk', (6.6, 60, 9.0), (4.6,) * 3, emission('sundisk_nofog', '#ffc070', 4), None, 40); g = random.Random(6)
    V_, F_, C_ = [], [], []                                                                      # sparkle path under the sun
    for _ in range(260): y = 1.2 + 26 * g.random() ** 1.6; x = .11 * y + g.gauss(0, .035 * y + .05); w = g.uniform(.02, .10) * (1 + .10 * y); h = .0035 * (1 + y); i = len(V_); V_ += [(x - w, y, .006), (x, y - h, .006), (x + w, y, .006), (x, y + h, .006)]; F_.append((i, i + 1, i + 2, i + 3)); C_ += [(.8,) * 3] * 4
    river.noshadow(raw('fx_glint', V_, F_, C_, river.glow('glint', '#ffd9a0', 2.2), None))
def s6():      # Quack.
    river.make('storm', half=6.0, plants=1.0, ws=.42); g = duck.Spino(loc=(-.25, 1.15, -.10), heading=-52, jaw=38, scale=1.18); g.pose((0, -4, -4), (0, -8, -10)); g.lid(-.1); g.look(-22, 14); g.tail.rotation_euler = (0, R(-14), R(24))
    c = duck.Croc(loc=(.30, -1.05, .035), heading=-128, gape=5, lower=2, scale=.50, teeth=1.2); river.ripples(-.25, 1.1, 0, [(.42, .03), (.70, .03), (1.05, .03)], '#d6ecff', .6, .8); river.ripples(.25, -1.1, 0, [(.40, .015), (.54, .012)], '#d6ecff', .5, .9)
    rb = random.Random(3); rain = river.glow('rain', '#cfe6ff', 1.0); V_, F_, C_ = [], [], []
    for _ in range(420): x, y, z, l = rb.uniform(-2.4, 2.4), rb.uniform(-1.6, 5), rb.uniform(0, 4), rb.uniform(.10, .24); i = len(V_); V_ += [(x, y, z), (x + .003, y, z), (x + .003 + l * .16, y, z + l), (x + l * .16, y, z + l)]; F_.append((i, i + 1, i + 2, i + 3)); C_ += [(.34,) * 3] * 4
    river.noshadow(raw('fx_rain', V_, F_, C_, rain, None)); p = Vector((-7.5, 40, 27)); pts = [p]
    for i in range(16): pts.append(pts[-1] + Vector((rb.uniform(-1.6, 1.7), 0, -1.65)))
    tube('bolt', [tuple(v) for v in pts], [.16 * (1 - i / 22) for i in range(17)], emission('bolt_nofog', '#dcecff', 22), None, 8); tube('bolt2', [tuple(v) for v in [pts[6]] + [pts[6] + Vector((1.2 * k + rb.uniform(-.5, .5), 0, -1.4 * k)) for k in range(1, 7)]], [.08 * (1 - i / 8) for i in range(7)], emission('bolt_nofog', '#dcecff', 22), None, 8)
    cam((.30, -3.0, .50), (-.02, .9, .88), 26, 8, g.head)
def s7():      # today it's the Sahara
    river.make('desert'); d = duck.Duck(loc=(0, 0, 0), heading=-40, snout=.85, tail=1, sail=1.4, jaw=6); d.pose((0, 10, 0), (0, 16, 8)); d.lid(.62); d.look(-15, 12); duck.ring('ring', d.body, (.0, 0, -.012), .152, .034, (0, 5, 0)); cam((.25, -1.55, .42), (-.04, 0, .29), 31, 4, d.head)
{'s1': s1, 's2': s2, 's3': s3, 's4': s4, 's5': s5, 's6': s6, 's7': s7}[shot]()
jungle2.fogify(); sc.render.filepath = os.path.join(HERE, f'../look/{shot}.png'); bpy.ops.render.render(write_still=True)
