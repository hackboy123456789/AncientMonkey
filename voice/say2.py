# say2.py <out folder> <seed> [chunk ...]: our own designed voice G (made from words only) reads whole passages in one breath, not single sentences: the melody runs on from line to line.
import sys, os, time, glob, json, torch, soundfile as sf
sys.path.insert(0, 'voice'); torch.set_num_threads(4)
from design import T
C = json.load(open('voice/chunks.json'))
if __name__ == '__main__':
    from qwen_tts import Qwen3TTSModel
    out, seed, only = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; os.makedirs(out, exist_ok=True)
    m = Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*/')[0], device_map='cpu', dtype=torch.bfloat16)
    p = m.create_voice_clone_prompt(ref_audio='voice/Q/G1_mix.wav', ref_text=T)
    K = [k for k in C if (not only or k in only) and not os.path.exists(f'{out}/{k}_{seed}.wav')]
    for i in range(0, len(K), 3):
        B = K[i:i + 3]; t = time.time(); torch.manual_seed(seed + i); w, sr = m.generate_voice_clone(text=[C[k].replace('Miacis', 'my-AY-sis') for k in B], language=['English'] * len(B), voice_clone_prompt=p * len(B) if len(p) == 1 else p, max_new_tokens=260, temperature=1.0, top_p=1.0)
        for k, x in zip(B, w): sf.write(f'{out}/{k}_{seed}.wav', x, sr); print(k, seed, round(len(x) / sr, 2), 'took', round(time.time() - t), flush=True)
