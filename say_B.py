"""say_B.py <mode icl|xv> <seed> [k ...] : our narrator own_A, spoken by a bigger, more human voice model (Qwen3-TTS, Apache 2.0). The only sample it hears is our own narrator (voice4/seg). -> voiceB/<mode><seed>/<k>.wav"""
import sys, os, glob, json, time, numpy as np, soundfile as sf, torch
mode, seed, only = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3:]]; torch.set_num_threads(int(os.environ.get('TH', 4)))
from qwen_tts import Qwen3TTSModel
s = open('perform3.py').read(); exec(s[s.index('S = {'):s.index('A = [(sid')]); L = [r[0] for r in S['open']]
R = [3, 6, 14, 20, 27]; SR = 24000; T = ' '.join(L[k] for k in R); a = []
for k in R: y, _ = sf.read(f'voice4/seg/{k}.wav'); a += [y, np.zeros(int(.12 * SR))]
sf.write('voiceB/ref.wav', np.concatenate(a) / max(abs(np.concatenate(a))) * .8, SR); out = f'voiceB/{mode}{seed}'; os.makedirs(out, exist_ok=True)
m = Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*/')[0], device_map='cpu', dtype=torch.bfloat16)
p = m.create_voice_clone_prompt(ref_audio='voiceB/ref.wav', ref_text=T, x_vector_only_mode=mode == 'xv'); K = [k for k in (only or range(len(L))) if not os.path.exists(f'{out}/{k}.wav')]
for i in range(0, len(K), 6):
    g = K[i:i + 6]; t = time.time(); torch.manual_seed(seed * 100 + i); tx = [L[k].replace('Miacis', 'my-AY-sis').replace('great-great-grandpa', 'great great grandpa') for k in g]
    w, sr = m.generate_voice_clone(text=tx, language=['English'] * len(g), voice_clone_prompt=p * len(g) if len(p) == 1 else p, max_new_tokens=110)
    for k, x in zip(g, w): sf.write(f'{out}/{k}.wav', x, sr)
    print(mode, seed, g, [round(len(x) / sr, 2) for x in w], 'took', round(time.time() - t), flush=True)
