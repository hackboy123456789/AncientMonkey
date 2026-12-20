"""blender -b --factory-startup -P blender/run.py -- <shot_id> [--still f1,f2] [--res 0.6667] [--samples 8]"""
import sys, os, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bpy
import rcore
from rcore import FPS

argv = sys.argv[sys.argv.index('--') + 1:]
shot_id = argv[0]
opts = dict(zip(argv[1::2], argv[2::2])) if len(argv) > 1 else {}
res = float(opts.get('--res', 0.6667))
samples = int(opts.get('--samples', 8))
TL = json.load(open(os.path.join(ROOT, 'timeline.json')))
shot = next(s for s in TL['shots'] if s['id'] == shot_id)
F0 = round(shot['start'] * FPS)
F1 = round(shot['end'] * FPS)
N = F1 - F0


class Ctx:
    pass


C = Ctx()
C.id, C.N, C.F0 = shot_id, N, F0
C.lines = [dict(text=l['text'], s=round(l['start'] * FPS) - F0, e=round(l['speech_end'] * FPS) - F0,
                end=round(l['end'] * FPS) - F0) for l in shot['lines']]


def word_f(li, word, occurrence=1):
    ln = C.lines[li]
    t = ln['text'].lower()
    idx = -1
    for _ in range(occurrence):
        idx = t.find(word.lower(), idx + 1)
    if idx < 0:
        return ln['s']
    return int(ln['s'] + (ln['e'] - ln['s']) * idx / max(len(t), 1))


C.word = word_f
_W = [(w[0].lower().strip('.,!?'), round(w[1] * FPS) - F0) for l in shot['lines'] for w in l.get('words', [])]


def wt(word, occ=1, default=0):
    n = 0
    for w, f in _W:
        if w.startswith(word.lower()):
            n += 1
            if n == occ:
                return f
    return default


C.wt = wt
rcore.reset(res, samples)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)   # vertical Short
sc.frame_start = 0
sc.frame_end = N - 1
import pshots as rshots
getattr(rshots, 'S_' + shot_id)(C)


def clear_sightline():
    """Hide scattered vegetation that sits between the camera and its target (or right on the camera)."""
    from mathutils import Vector
    rig = bpy.data.objects.get('cam_rig')
    tgt = bpy.data.objects.get('cam_tgt')
    if rig is None or tgt is None:
        return
    samples = []
    for f in sorted(set(list(range(0, max(N, 1), 6)) + [max(N - 1, 0)])):
        sc.frame_set(f)
        samples.append((rig.matrix_world.translation.copy(), tgt.matrix_world.translation.copy()))
    rad = {'tree': 4.5, 'palm': 2.5, 'cyc': 1.5, 'fern': 0.9, 'rock': 1.8}
    hidden = 0
    for o in bpy.data.objects:
        if o.parent is not None:
            continue
        k = next((k for k in rad if o.name.startswith(k) and o.name[len(k):len(k) + 1].isdigit()), None)
        if k is None:
            continue
        p = o.matrix_world.translation
        for c, t in samples:
            d = (t - c)
            d.z = 0
            L = d.length
            if L < 1e-3:
                continue
            u = d / L
            q = Vector((p.x - c.x, p.y - c.y, 0))
            along = q.dot(u)
            perp = (q - u * along).length
            if (-rad[k] < along < L * 0.8 and perp < rad[k] + 0.6 + 0.05 * max(along, 0)) or q.length < rad[k] + 1.0:
                for x in [o] + list(o.children_recursive):
                    x.hide_render = True
                hidden += 1
                break
    # anything top-level the camera sits inside (or within 0.6 m of) gets hidden too
    cast = ('pr', 'lurker', 'proto', 'fry', 'theri', 'dad', 'mom', 'kid', 'tarbo', 'fluffy', 'table', 'plate', 'cam', 'sun', 'terrain', 'ground', 'pond', 'turtle', 'lizard', 'friend', 'liz_rock', 'sapling', 'dream', 'slab', 'free', 'tape', 'branch', 'falling', 'towel', 'cucumber', 'puff', 'voice_bush')
    cams = [c for c, t in samples]
    for o in bpy.data.objects:
        if o.parent is not None or o.type not in ('MESH', 'EMPTY') or o.name.startswith(cast):
            continue
        objs = [o] + [x for x in o.children_recursive if x.type == 'MESH']
        for x in objs:
            if x.type != 'MESH':
                continue
            bb = [x.matrix_world @ Vector(c) for c in x.bound_box]
            lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))) - Vector((0.6, 0.6, 0.6))
            hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb))) + Vector((0.6, 0.6, 0.6))
            if any(lo.x < c.x < hi.x and lo.y < c.y < hi.y and lo.z < c.z < hi.z for c in cams):
                for y in [o] + list(o.children_recursive):
                    y.hide_render = True
                hidden += 1
                break
    print('sightline: hid', hidden)


if '--keep-trees' not in sys.argv:
    clear_sightline()

if '--still' in opts:
    outdir = os.path.join(ROOT, 'stills')
    os.makedirs(outdir, exist_ok=True)
    for f in opts['--still'].split(','):
        f = int(f) if not f.endswith('%') else int(N * float(f[:-1]) / 100)
        f = min(max(f, 0), N - 1)
        sc.frame_set(f)
        sc.render.filepath = os.path.join(outdir, f'{shot_id}_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
else:
    outdir = os.path.join(ROOT, 'frames', shot_id)
    os.makedirs(outdir, exist_ok=True)
    sc.render.filepath = os.path.join(outdir, '')
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    # --chunk K: render only the next K missing frames, then quit (Blender leaks memory across
    # long animation renders); the caller loops until DONE is printed.
    have = lambda f: os.path.exists(os.path.join(outdir, f'{f:04d}.png')) and os.path.getsize(os.path.join(outdir, f'{f:04d}.png')) > 0
    miss = [f for f in range(N) if not have(f)]
    if miss and '--chunk' in opts:
        sc.frame_start = miss[0]
        sc.frame_end = min(miss[0] + int(opts['--chunk']) - 1, N - 1)
    if miss:
        bpy.ops.render.render(animation=True)
    if any(not have(f) for f in range(N)):
        print('CHUNK', shot_id, sc.frame_start, sc.frame_end)
        sys.exit(0)
print('DONE', shot_id)
