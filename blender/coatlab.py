"""coatlab.py -- <out.png dir> : both animals on an empty stage, quick look at fur, coat and light"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from rcore import *; import beast, jungle2, look5, anim, sculpt; from beast import *
from look2 import C3, vmat
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); sc = reset(1, 8); sc.render.resolution_x, sc.render.resolution_y = 640, 720
jungle2.sky2(); s = sun(62, 47, 5.4, '#ffe9b0', 3.0); s.name = 'keysun'; fill(242, 30, 1.5, '#cfe8f2').name = 'fillsun'; jungle2.look_nodes(); sc.view_settings.exposure = -.12
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(pbr('gr', '#6d8f45', rough=.9))
d = Fox('fx'); keep = dict(beast.FC); src = open('story3c.py').read(); i = src.index('beast.FC.update(kind='); eval(src[i:src.index(')', src.index("lid='", i)) + 1]); m = Fox('mi'); beast.FC.clear(); beast.FC.update(keep)
look5.rim(); look5.ao(); look5.lights(); look5.colour()
for a, x in ((d, -.62), (m, .62)): Fx(a, 10, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(-62 if a is d else -100), 4, 'Z'), hs=1.35, jaw=14, ba=10, brow=.6, L=1.1 if a is d else .62, tl=1 if a is d else 1.5, claw=.3)
bpy.context.view_layer.update(); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
def shot(n, p, l, lens): c.location = p; c.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
shot('1both', (0, -3.4, 1.0), (0, 0, .42), 42); shot('2fox', (-.9, -1.9, .95), (-.62, 0, .52), 42); shot('3mia', (.5, -2.0, .8), (.72, 0, .36), 40); shot('4back', (1.8, 1.7, 1.1), (0, 0, .4), 34); print('COAT done')
