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
sc.frame_start = 0
sc.frame_end = N - 1
import qshots as rshots
getattr(rshots, 'S_' + shot_id)(C)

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
    bpy.ops.render.render(animation=True)
print('DONE', shot_id)
