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
import cshots as rshots
getattr(rshots, 'S_' + shot_id)(C)
if 'fog' in sc:
    import jungle2
    jungle2.fogify()


def autoframe():
    """Pan the frame (lens shift) so the hero's head never slides out, then save screen positions of labelled parts."""
    import numpy as np
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view as w2c
    from act import fcurves, gauss
    O = bpy.data.objects
    if 'pr_skull' not in O or sc.camera is None or 'macro' not in sc:
        return
    cam = sc.camera
    at = lambda n, v=(0, 0, 0): O[n].matrix_world @ Vector(v)
    KN = next((n for n in O.keys() if n.endswith('_kn2')), None)
    P, T_, BX = [], {k: [] for k in ('teeth', 'tail', 'knob', 'claw')}, []
    for f in range(N):
        sc.frame_set(f)
        bk = 'pr_snout' if O['pr_snout'].matrix_world.to_scale().x > O['pr_beakr'].matrix_world.to_scale().x else 'pr_beakr'
        S = O['pr_size'].matrix_world.to_scale().x
        c = at('pr_head'); tip = at(bk, (0.11, 0, -0.004) if bk == 'pr_snout' else (0.056, 0, -0.004))
        q = [w2c(sc, cam, v) for v in (c, tip, c + Vector((0, 0, 0.06 * S)))]
        rad = abs(q[2].y - q[0].y) * 1920 / 1080 * 1.15
        P.append((min(q[0].x - rad, q[1].x), max(q[0].x + rad, q[1].x), q[2].y))
        for k, v in (('teeth', at('pr_snout', (0.075, 0, -0.006))), ('tail', at('pr_tail_s1', (-0.03, 0, 0.0))), ('knob', at(KN) if KN else at('pr_arm1', (0.059, 0.0258, -0.0495))), ('claw', at('pr_leg1_ft_sickle', (0.018, 0, 0.018)))):
            w = w2c(sc, cam, v); T_[k].append([w.x, 1 - w.y])
    P = np.array(P); m = np.array(list(sc['macro']))
    lo, hi = 0.08 - P[:, 0], 0.92 - P[:, 1]                      # allowed move range of the picture, in frame widths
    dx = np.where(lo > hi, (lo + hi) / 2, np.clip(0, lo, hi)); dy = np.minimum(0, 0.92 - P[:, 2])
    dx, dy = [np.clip(v * (1 - m), -lim, lim) for v, lim in ((dx, 0.34), (dy, 0.25))]
    pad = lambda v: np.pad(v, 4, mode='edge')
    env = lambda v: gauss(np.array([w[np.argmax(np.abs(w))] for w in (pad(v)[i:i + 9] for i in range(N))]), 3.0)
    dx, dy = env(dx), env(dy)
    out0 = float(((P[:, 0] < 0.0) | (P[:, 1] > 1.0))[m < 0.5].mean() * 100)
    a, b = P[:, 0] + dx, P[:, 1] + dx
    out1 = float(((a < 0.0) | (b > 1.0))[m < 0.5].mean() * 100)
    fcurves(cam.data, 'shift_x', -dx * 1080 / 1920); fcurves(cam.data, 'shift_y', -dy)
    os.makedirs(os.path.join(ROOT, 'tracks'), exist_ok=True)
    json.dump({k: [[round(x + dx[i], 4), round(y - dy[i], 4)] for i, (x, y) in enumerate(v)] for k, v in T_.items()}, open(os.path.join(ROOT, 'tracks', shot_id + '.json'), 'w'))
    print(f'AUTOFRAME {shot_id}: head cut off {out0:.0f}% -> {out1:.0f}% of frames, max pan {np.abs(dx).max():.2f}, worst frames {[int(i) for i in np.where(((a < 0) | (b > 1)) & (m < 0.5))[0]][:12]}', flush=True)
    if '--tracks-only' in sys.argv:
        sys.exit(0)


if shot_id != 'c1_early':
    autoframe()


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
    rad = {'tree': 0.5, 'palm': 0.5, 'cyc': 1.0, 'fern': 0.6, 'rock': 0.4, 'shrub': 0.7}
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
    cast = ('pr', 'crater', 'chunk', 'dust', 'clod', 'dirt', 'lurker', 'proto', 'fry', 'bush', 'dune', 'bag', 'cup', 'grain', 'theri', 'dad', 'mom', 'kid', 'tarbo', 'fluffy', 'table', 'plate', 'cam', 'sun', 'terrain', 'ground', 'pond', 'turtle', 'lizard', 'friend', 'liz_rock', 'sapling', 'dream', 'slab', 'free', 'tape', 'branch', 'falling', 'towel', 'cucumber', 'puff', 'voice_bush')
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
if samples <= 2:                                  # quick look: no motion blur, twice as fast
    sc.render.use_motion_blur = False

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
    if '--out' in opts:
        outdir = opts['--out']; os.makedirs(outdir, exist_ok=True)
    sc.frame_step = int(opts.get('--step', 1))
    sc.render.filepath = os.path.join(outdir, '')
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    # --chunk K: render only the next K missing frames, then quit (Blender leaks memory across
    # long animation renders); the caller loops until DONE is printed.
    have = lambda f: os.path.exists(os.path.join(outdir, f'{f:04d}.png')) and os.path.getsize(os.path.join(outdir, f'{f:04d}.png')) > 0
    import time
    for f in range(N):                            # empty placeholder left by a crashed worker blocks the frame: drop it
        q = os.path.join(outdir, f'{f:04d}.png')
        if os.path.exists(q) and os.path.getsize(q) == 0 and time.time() - os.path.getmtime(q) > 180:
            os.remove(q)
    step = sc.frame_step
    want = range(0, N, step)
    if '--range' in opts:                         # only part of the shot, e.g. for a transition preview
        r0, r1 = map(int, opts['--range'].split(',')); want = [f for f in want if r0 <= f < r1]
    miss = [f for f in want if not have(f)]
    if miss and '--chunk' in opts:
        sc.frame_start = miss[0]
        sc.frame_end = min(miss[0] + (int(opts['--chunk']) - 1) * step, N - 1)
    if miss and '--range' in opts:
        sc.frame_start, sc.frame_end = miss[0], min(sc.frame_end, want[-1])
    if miss:
        bpy.ops.render.render(animation=True)
    if any(not have(f) for f in want):
        print('CHUNK', shot_id, sc.frame_start, sc.frame_end)
        sys.exit(0)
print('DONE', shot_id)
