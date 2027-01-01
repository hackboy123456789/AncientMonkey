"""kindlab.py -- <dir> : the dog and the bear alone on an empty stage"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from rcore import *; import beast, jungle2, look5, anim, sculpt; from beast import *
from look2 import C3, vmat
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); sc = reset(1, 8); sc.render.resolution_x, sc.render.resolution_y = 760, 680
jungle2.sky2(); s = sun(62, 47, 5.4, '#ffe9b0', 3.0); s.name = 'keysun'; fill(242, 30, 1.5, '#cfe8f2').name = 'fillsun'; jungle2.look_nodes(); sc.view_settings.exposure = -.12
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(pbr('gr', '#6d8f45', rough=.9))
g, b = beast.kin('dog', 'dg'), beast.kin('bear', 'br'); look5.rim(); look5.ao(); look5.lights(); look5.colour()
cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
def shot(n, p, l, lens): c.location = p; c.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
for a, x, L, tl in ((g, -.72, .95, 1.0), (b, .72, .80, .30)): Fx(a, 10, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(-40), 4, 'Z'), hs=1.48, jaw=30, tongue=.6, ba=4, brow=.5, L=L, tl=tl, tt=.85, claw=.15, smile=.5, ears=1.0 if a is g else .8)
upd(); shot('1both', (0, -3.6, 1.0), (0, 0, .45), 40); shot('2dog', (-.5, -1.9, .85), (-.66, 0, .48), 40); shot('3bear', (.9, -1.9, .85), (.78, 0, .48), 40); shot('4side', (-3.0, -2.2, .8), (-.2, 0, .45), 44); print('KIND done')
