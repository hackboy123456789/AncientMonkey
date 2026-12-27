import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time
from rcore import *
import forest, beast, jungle2
from beast import *
a = sys.argv[sys.argv.index('--') + 1:]; out, res, smp = a[0], float(a[1]), int(a[2]); t0 = time.time(); beast.FAST[0] = True
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = round(1080 * res / 2) * 2, round(1920 * res / 2) * 2; H, (br, sk), _ = forest.build(); c = Cam(30, 6); B = forest.Branch; print('BUILD', time.time() - t0)
d = Fox(); k = Croc(); bug = forest.beetle(); bug(0, (1.6, -1.2, H(1.6, -1.2)), -60); sk.value = .8; p, f_, u = B.at(2.9, .8); Fx(d, 0, place(p, f_, u), jaw=10, ew=1.1, hp=10); Cr(k, 0, place((5.4, 0, H(5.4, 0)), (-1, 0, 0)), p=-38, up=.30, hp=-10, jaw=40, feet={('f', 1): (.80, 1.25, 0, 40), ('f', -1): (.86, 1.1, 0, 40)}); jungle2.fogify()
def shot(n, p, l, ln=30): c.rig.location, c.tgt.location = p, l; c.cam.data.lens = ln; sc.render.filepath = os.path.abspath(f'{out}_{n}.png'); bpy.ops.render.render(write_still=True)
shot(1, (2.6, -7.2, 2.4), (2.6, 0, 2.1)); p, n = forest.trunk(-10, 1.2); Fx(d, 0, place(p, (0, 0, 1), n), claw=1, jaw=8); Cr(k, 0, place((3.4, -.2, H(3, 0)), (-1, 0, 0)), jaw=25); shot(2, (1.4, -4.6, 1.3), (1.2, 0, 1.2))
Fx(d, 3, place((2.1, 20, H(2.1, 20)), (0, -1, 0)), run=.55, jaw=30, tongue=.4, ear=35, ew=1.12, ba=-15, brow=1); Cr(k, 3, place((2.45, 23.3, H(2.4, 23)), (0, -1, 0)), run=.3, jaw=36, ba=12); shot(3, (2.0, 17.6, .85), (2.15, 20, .95), 28); print('ALL', time.time() - t0)
