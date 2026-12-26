import world2 as w2
from hact import *
import allo
def L(): sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
def v1(): L(); H, b = w2.valley('noon'); d = hamster.Hamster(); Hm(d, 5, w2.G.x, w2.G.y, 0, hd=-80, s=1); cam((w2.G.x, w2.G.y - 4.5, 1.2), (w2.G.x + .6, w2.G.y, 1.7), 26)
def v2(): L(); H, b = w2.valley('noon'); d = hamster.Brachio(); B(d, 5, w2.G.x, w2.G.y, 0, hd=w2.HEAD0, np_=-10); cam((w2.G.x + .2, w2.G.y - 9.5, 1.0), (w2.G.x + .2, w2.G.y, 3.4), 27)
def v3(): L(); H, b = w2.valley('noon'); d = hamster.Brachio(); B(d, 5, w2.G.x, w2.G.y, 0, hd=w2.HEAD0, np_=-10); cam((w2.G.x + 1.0, w2.G.y - 6.0, 7.0), (w2.G.x + 1.2, w2.G.y, 6.1), 27)
def x1(): wide(); stage(); b1 = w2.Baby('ba'); b1(0, (-1.2, 0, 0), (0, 0, -50)); w2.oneleaf().location = (-.5, -.6, .3); t = w2.tooth(); t.location = (-.2, -.6, .1); h = w2.house('h1'); h.location = (.3, 1.6, 0); h = w2.house('h2', '#8fc7e8', '#e8a23a'); h.location = (.3, 1.6, 1.55); e = w2.elephant('el'); e.rotation_euler = (0, 0, R(-50)); e.location = (1.3, .3, 0); s = w2.sundisc(r=.4); s.location = (-2, 3, 2.6); cam((0, -4.4, 1.4), (0, 0, .95), 34)
