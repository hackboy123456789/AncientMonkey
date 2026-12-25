# same.py <segdir> ... : voice fingerprint of every scene against scene 1 (1.0 = same)
import sys, types, glob, numpy as np, soundfile as sf
m = types.ModuleType('pkg_resources'); m.get_distribution = lambda n: types.SimpleNamespace(version='0'); sys.modules.setdefault('pkg_resources', m)
import torch; torch.set_num_threads(2)
from resemblyzer import VoiceEncoder, preprocess_wav
E = VoiceEncoder('cpu', verbose=False)
for d in sys.argv[1:]:
    v = []
    for p in ('p1_', 'p2_', 'p3_', 'p4_', 'p5_', 'p6_', 'p7_', 'p8_'): v.append(E.embed_utterance(preprocess_wav(np.concatenate([sf.read(f)[0] for f in sorted(glob.glob(f'{d}/{p}*.wav'))]).astype('f4'), 24000)))
    c = [float(v[0] @ x) for x in v[1:]]; print(d, np.round(c, 3), 'mean %.3f worst %.3f' % (np.mean(c), min(c)))
