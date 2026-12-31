"""croclab.py -- <dir> : the crocodile on an empty stage: standing, side, face, feet, and lying with his rock"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from rcore import *; import beast, jungle2, look5, anim, sculpt; from beast import *
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); sc = reset(1, 8); sc.render.resolution_x, sc.render.resolution_y = 760, 620
jungle2.sky2(); s = sun(62, 47, 5.4, '#ffe9b0', 3.0); s.name = 'keysun'; fill(242, 30, 1.5, '#cfe8f2').name = 'fillsun'; jungle2.look_nodes(); sc.view_settings.exposure = -.12
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(pbr('gr', '#6d8f45', rough=.9)); import story3
k = Croc('cr'); RK = [story3.Rock('mv_rk0', k.body, (-.04, 0, .15), (.56, .42, .24), 999, (0, 0, 0), 1), story3.Rock('mv_rk2', k.body, (-.10, .66, -.20), (.26, .20, .17), 999, (0, 0, 0), 3)]
look5.rim(); look5.ao(); look5.stone(); look5.lights(); look5.colour()
upd(); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
def shot(n, p, l, lens): c.location = p; c.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
M = Matrix.Rotation(math.radians(180), 4, 'Z')
for r in RK: r.e.location = (0, 0, -9)
Cr(k, 10, M, s=1.25, jaw=22, lid=.1, brow=.4); upd(); shot('1stand', (-3.6, -3.4, 1.5), (-.2, 0, .95), 38); shot('2side', (-.1, -5.2, 1.2), (-.1, 0, .95), 38); shot('3legs', (-1.6, -2.6, .75), (-.35, 0, .55), 40)
Cr(k, 10, M, s=1.25, up=-.66, hp=10, np_=8, jaw=8, lid=1); upd(); [r(0, lambda x, y: 0) for r in RK]; upd(); shot('4lie', (-3.0, -2.6, 1.3), (-.3, 0, .45), 38); shot('5face', (-2.9, -1.3, .9), (-1.45, 0, .55), 42)
Cr(k, 10, M, s=1.25, up=-.66, hp=-6, np_=4, jaw=20, lid=.2, brow=.7, ba=10); upd(); shot('6open', (-2.9, -1.3, .9), (-1.45, 0, .55), 42); print('CROC done')
