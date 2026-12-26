# more_q.py <first take number> <seeds...>: extra takes of the sentences listed in NEED (pitch too far off) -> voice/Qr/Q<n>, other sentences absent
import sys, os, glob, time, torch, soundfile as sf
sys.path.insert(0, 'voice'); torch.set_num_threads(4)
from say_q import S, T, Qwen3TTSModel
NEED = os.environ['NEED'].split(); n = int(sys.argv[1])
m = Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*/')[0], device_map='cpu', dtype=torch.bfloat16); p = m.create_voice_clone_prompt(ref_audio='voice/Q/G1_fast.wav', ref_text=T)
for s in map(int, sys.argv[2:]):
    t = time.time(); torch.manual_seed(s); tx = [S[x.rsplit('_', 1)[0]][int(x.rsplit('_', 1)[1])][0] for x in NEED]; w, sr = m.generate_voice_clone(text=tx, language=['English'] * len(tx), voice_clone_prompt=p * len(tx), max_new_tokens=60); os.makedirs(f'voice/Qr/Q{n}', exist_ok=True)
    for x, a in zip(NEED, w): sf.write(f'voice/Qr/Q{n}/{x}.wav', a, sr)
    print('done', n, 'took', round(time.time() - t), flush=True); n += 1
