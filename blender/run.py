"""blender -b --factory-startup -P run.py -- <shot_id> [--still f1,f2] [--res 0.5] [--samples 8] [--save]"""
import sys, os, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bpy
import core
from core import FPS

argv = sys.argv[sys.argv.index('--') + 1:]
shot_id = argv[0]
opts = dict(zip(argv[1::2], argv[2::2])) if len(argv) > 1 else {}
res = float(opts.get('--res', 1.0))
samples = int(opts.get('--samples', 8))

TL = json.load(open(os.path.join(ROOT, 'timeline.json')))
shot = next(s for s in TL['shots'] if s['id'] == shot_id)
F0 = round(shot['start'] * FPS)
F1 = round(shot['end'] * FPS)
N = F1 - F0


class Ctx:
    pass


C = Ctx()
C.id = shot_id
C.N = N
C.F0 = F0
# line timings relative to shot start (frames)
C.lines = []
for ln in shot['lines']:
    C.lines.append(dict(text=ln['text'], s=round(ln['start'] * FPS) - F0, e=round(ln['speech_end'] * FPS) - F0,
                        end=round(ln['end'] * FPS) - F0))


def word_f(li, word, occurrence=1):
    """Approximate frame at which `word` is spoken in line li (character-proportional)."""
    ln = C.lines[li]
    t = ln['text'].lower()
    idx = -1
    for _ in range(occurrence):
        idx = t.find(word.lower(), idx + 1)
    if idx < 0:
        return ln['s']
    return int(ln['s'] + (ln['e'] - ln['s']) * idx / max(len(t), 1))


C.word = word_f
core.reset(res, samples)
sc = bpy.context.scene
sc.frame_start = 0
sc.frame_end = N - 1

import shots
importlib.reload(shots)
getattr(shots, 'S_' + shot_id)(C)

if '--save' in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blend', shot_id + '.blend'))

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
    start = int(opts.get('--from', 0))
    sc.frame_start = start
    sc.render.filepath = os.path.join(outdir, '')
    sc.render.use_overwrite = '--overwrite' in argv
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
print('DONE', shot_id, N)
