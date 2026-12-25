# say_q.py <ref wav> <out folder> <seed> [shot ...]: our own designed voice G (voice/Q/G1*.wav, made from words only) reads every sentence of the script, one batch per shot.
# The only reference audio is our own synthetic clip. Raw takes: <out>/<shot>_<k>.wav
import sys, os, time, glob, re, ast, torch, soundfile as sf
sys.path.insert(0, 'voice'); torch.set_num_threads(4)
from design import T
from qwen_tts import Qwen3TTSModel
S = eval(re.search(r"^S = (\{.*?^\})", open('perform.py').read(), re.S | re.M)[1])
FIX = {'mosasaur': 'mosa-sore', 'Quetzalcoatlus': 'Ketsal-koh-atlus'} if os.environ.get('RESPELL') else {}
if __name__ == '__main__':
    ref, out, seed, only = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]; os.makedirs(out, exist_ok=True)
    m = Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*/')[0], device_map='cpu', dtype=torch.bfloat16)
    p = m.create_voice_clone_prompt(ref_audio=ref, ref_text=T)
    for s, rows in S.items():
        if only and s not in only or all(os.path.exists(f'{out}/{s}_{k}.wav') for k in range(len(rows))): continue
        t = time.time(); torch.manual_seed(seed); tx = [r[0] for r in rows]
        for a, b in FIX.items(): tx = [x.replace(a, b) for x in tx]
        w, sr = m.generate_voice_clone(text=tx, language=['English'] * len(tx), voice_clone_prompt=p * len(tx) if len(p) == 1 else p, max_new_tokens=100)
        for k, x in enumerate(w): sf.write(f'{out}/{s}_{k}.wav', x, sr)
        print(s, [round(len(x) / sr, 2) for x in w], 'took', round(time.time() - t), flush=True)
