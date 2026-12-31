"""say_H.py <icl|xv> <seeds a,b> [temp] : our own narrator reads whole PARTS of the story in one go (not line by line), so the melody runs on from sentence to sentence like a person's. -> voiceH/<mode><seed>/<part>.wav"""
import sys, os, glob, time, numpy as np, soundfile as sf, torch
mode, seeds, temp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], float(sys.argv[3]) if len(sys.argv) > 3 else .9; torch.set_num_threads(int(os.environ.get('TH', 2)))
from qwen_tts import Qwen3TTSModel
s = open('perform3.py').read(); exec(s[s.index('S = {'):s.index('A = [(sid')]); L = [r[0] for r in S['open']]; SR = 24000
P = ["This fox just landed on a rock. The rock has teeth! Fifty million years ago, that's not a rock. That's a crocodile! So the only safe place is... up!",
 "But foxes climb like a sofa. So his claws turn into hooks! Now he sticks like a cat on a curtain. But he's as heavy as a bowling ball, and the branch is thin. It bends... right down to the teeth.",
 "So he shrinks! Fox. Cat. Kitten. But his long legs wobble, and he slips! Right over the mouth! So his legs get short, and his tail grows long, to keep him steady. Just in time.",
 "Now he can climb up anything! But all the food is down there. Next to the crocodile. So his back feet turn all the way around, like a squirrel's. He tiptoes down head first, right past the teeth, and steals the crocodile's lunch!",
 "Small body, long tail, backward feet. That's not a fox anymore. That's a my-AY-sis!",
 "And here's the weird part. Animals like him later became dogs, bears, and foxes. So this fox is probably his own great great grandpa. And grandpa just found a nice rock."]
R = [3, 6, 14, 20, 27]; T = ' '.join(L[k] for k in R); a = []; g = np.random.default_rng(1)
for k in R: y, _ = sf.read(f'voiceB/slow/seg/{k}.wav'); a += [y, np.zeros(int(.22 * SR))]
a = np.concatenate(a); a = a / np.abs(a).max() * .8; os.makedirs('voiceH', exist_ok=True); sf.write(f'voiceH/ref_{mode}.wav', a, SR)
m = Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*/')[0], device_map='cpu', dtype=torch.bfloat16)
p = m.create_voice_clone_prompt(ref_audio=f'voiceH/ref_{mode}.wav', ref_text=T, x_vector_only_mode=mode == 'xv')
for sd in seeds:
    out = f'voiceH/{mode}{sd}'; os.makedirs(out, exist_ok=True)
    for i in (range(0, 6, 3)):
        g = [k for k in range(i, i + 3) if not os.path.exists(f'{out}/{k}.wav')]
        if not g: continue
        t = time.time(); torch.manual_seed(sd * 100 + i); w, sr = m.generate_voice_clone(text=[P[k] for k in g], language=['English'] * len(g), voice_clone_prompt=p * len(g) if len(p) == 1 else p, max_new_tokens=330, temperature=temp)
        for k, x in zip(g, w): sf.write(f'{out}/{k}.wav', x, sr)
        print(mode, sd, g, [round(len(x) / sr, 2) for x in w], 'took', round(time.time() - t), flush=True)
