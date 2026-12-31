"""Our own narrator, natural version. Same voice mix ('A') and same reading list as perform3.py, but the pitch is shaped INSIDE the voice model,
before it makes sound. No take-apart-and-rebuild step afterwards (that step, WORLD, gave the robot buzz).
usage: perform4.py say <k> <n>   (sentences k mod n -> voice4/seg)   |   perform4.py join [out folder]      env SWING (default .45), VDIR (folder), SPD (speed, .86 = slower), AIR (pauses)"""
import sys, os, json, types, subprocess, numpy as np, soundfile as sf
SR, FPS, LEAD, D = 24000, 24, .10, os.environ.get('VDIR', 'voice4'); TAIL = int(.16 * SR); FORM = 1.03                 # FORM: voice size, as in the old voice
src = open('perform3.py').read(); exec(src[src.index("S = {"):src.index("A = [(sid")])          # one reading list for both
A = list(enumerate(S['open'])); SEG = lambda k: f'{D}/seg/{k}'
VOW = set('AIOQWYaeiouæɑɒɔəɛɜɪʊʌᵊᵻ'); WEAK = set('əᵊᵻɪ')
if sys.argv[1] == 'say':
    m = types.ModuleType("pkg_resources"); m.get_distribution = lambda n: types.SimpleNamespace(version="0"); sys.modules.setdefault("pkg_resources", m)
    import torch; from kokoro import KPipeline; from kokoro.model import KModel
    import librosa
    torch.set_num_threads(1); C = dict(mul=1., sw=1.); inv = {}
    @torch.no_grad()
    def fw(self, ids, ref_s, speed=1):
        n = ids.shape[-1]; L = torch.full((1,), n, dtype=torch.long); mask = torch.gt(torch.arange(n)[None] + 1, L[:, None]); bd = self.bert(ids, attention_mask=(~mask).int()); s = ref_s[:, 128:]
        d = self.predictor.text_encoder(self.bert_encoder(bd).transpose(-1, -2), s, L, mask); x, _ = self.predictor.lstm(d); du = torch.sigmoid(self.predictor.duration_proj(x)).sum(axis=-1).squeeze(0)
        ph = [inv.get(int(i), '') for i in ids[0]]; w = torch.ones(n); st = False                # people stretch the strong vowels and swallow the weak ones
        for i, c in enumerate(ph):
            if c == 'ˈ': st = True
            elif c in VOW: w[i] = 1.16 if st else .90 if c in WEAK else 1.; st = False
        w[1:-1] *= du[1:-1].sum() / (du[1:-1] * w[1:-1]).sum(); du = du * w / speed; e = 0.; pd = []
        for v in du.tolist(): q = max(1, round(v + e)); e = min(1., max(-1., e + v - q)); pd.append(q)   # carry the rounding on, so fast speech keeps an even beat
        pd = torch.tensor(pd); idx = torch.repeat_interleave(torch.arange(n), pd); al = torch.zeros((n, len(idx))); al[idx, torch.arange(len(idx))] = 1; al = al[None]
        F, N = self.predictor.F0Ntrain(d.transpose(-1, -2) @ al, s); v = F > 40; mu = torch.exp(torch.log(F[v]).mean()); C['raw'] = float(mu); G = F.clone(); G[v] = (mu * (F[v] / mu) ** C['sw'] * C['mul']).clamp(75, 330)
        return self.decoder(self.text_encoder(ids, L, mask) @ al, G, N, ref_s[:, :128]).squeeze(), pd
    KModel.forward_with_tokens = fw; P = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M'); inv.update({v: k for k, v in P.model.vocab.items()}); V = torch.load('voicetest/own_A.pt', weights_only=True); os.makedirs(f'{D}/seg', exist_ok=True)
    for k, (t, sp, sh, sw, p, gn) in A[int(sys.argv[2])::int(sys.argv[3])]:
        C['sw'] = 1 + (sw - 1) * float(os.environ.get('SWING', .45)); C['mul'] = 2 ** ((sh * .8 + .8) / 12) / FORM; au, ws, off = [], [], 0.
        for r in P(t.replace('Miacis', '[Miacis](/mˈIəsɪs/)'), voice=V, speed=sp * float(os.environ.get('SPD', 1)) / FORM):
            a = np.asarray(r.audio)
            for q in r.tokens or []:
                if q.start_ts is not None and any(c.isalnum() for c in q.text): ws.append([q.text, off + q.start_ts, off + (q.end_ts or q.start_ts + .2)])
            au.append(a); off += len(a) / SR
        a = librosa.resample(np.concatenate(au).astype(float), orig_sr=int(SR * FORM), target_sr=SR, res_type='soxr_hq' if __import__('importlib.util').util.find_spec('soxr') else 'polyphase'); ws = [[w, b / FORM, c / FORM] for w, b, c in ws]
        i = np.where(np.abs(a) > .01)[0]; s0 = max(0, i[0] - 240); e0 = min(len(a), i[-1] + 500); y = np.pad(a[s0:e0 + TAIL], (0, max(0, e0 + TAIL - len(a)))); y[-TAIL:] *= np.cos(np.linspace(0, np.pi / 2, TAIL)) ** 2; y[:120] *= np.linspace(0, 1, 120); L = (e0 - s0) / SR
        y *= 10 ** (gn / 20) * .12 / np.sqrt((y[np.abs(y) > .02] ** 2).mean()); sf.write(SEG(k) + '.wav', y, SR, subtype='FLOAT'); print(k, round(C['raw'], 1), round(C['raw'] * C['mul'] * FORM, 1), round(L, 2))
        json.dump(dict(text=t, len=L, words=[[w, min(L, max(0, b - s0 / SR)), min(L, max(0, c - s0 / SR))] for w, b, c in ws]), open(SEG(k) + '.json', 'w'))
else:
    t = LEAD; out = np.zeros(int(80 * SR)); W = []
    for k, r in A:
        y, _ = sf.read(SEG(k) + '.wav'); j = json.load(open(SEG(k) + '.json')); w = j['words']; q = r[0].split(); assert len(q) == len(w), (q, w)
        W += [[a, round(t + b[1], 3), round(t + b[2], 3)] for a, b in zip(q, w)]; i = int(t * SR); out[i:i + len(y)] += y; t += j['len'] + r[4] * float(os.environ.get('AIR', 1))     # the end of a word may ring into the next pause
    d = round(t * FPS) / FPS; y = out[:int(d * SR)]; sf.write(f'{D}/raw.wav', y / np.abs(y).max() * .85, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/raw.wav', '-af', 'highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,treble=g=5:f=2700,acompressor=threshold=-20dB:ratio=2:attack=12:release=160,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', f'{D}/voice.wav'], check=True); json.dump(dict(duration=d, words=W), open(f'{D}/tl.json', 'w'), indent=1); print(d, len(W))
