"""join_B.py [name] : picks the best take of every line (voiceB/table.json), puts them in a row with the pauses of the reading list -> voiceB/<name>/voice.wav + tl.json
Best = all words right, length close to the plan, middle pitch near our narrator (no deeper / lighter jumps), lively melody."""
import sys, os, json, re, subprocess, numpy as np, soundfile as sf, librosa
s = open('perform3.py').read(); exec(s[s.index('S = {'):s.index('A = [(sid')]); LN = S['open']; T = json.load(open('voiceB/table.json')); SR, FPS, LEAD, TAIL = 24000, 24, .10, int(.16 * 24000); name = sys.argv[1] if len(sys.argv) > 1 else 'mixB'; out = f'voiceB/{name}'; os.makedirs(out, exist_ok=True)
MED = float(os.environ.get('MED', 126)); FORCE = json.loads(os.environ.get('PICK', '{}')); N = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
TG = {}
def score(r, k):
    if not r['ok']: return 99
    plan = TG[k]; e = abs(np.log(r['len'] / plan)) * 3
    if not r['med'] and r['len'] > .55: e += 1.5
    if r['med']: e += abs(np.log2(r['med'] / MED)) * 12 / 3; e -= min(1.2, np.log2(max(1.01, r['p90'] / r['p10']))) * .9
    return e
def align(words, text, ln):
    """Times for every word of the script; glued or split words are matched by their letters."""
    q = text.split(); L = []; [L.extend((c, a + (b - a) * i / max(1, len(N(w))), a + (b - a) * (i + 1) / max(1, len(N(w)))) for i, c in enumerate(N(w))) for w, a, b in words]; j = 0; R = []
    for w in q: n = len(N(w)); R.append([w, L[min(j, len(L) - 1)][1], L[min(j + n - 1, len(L) - 1)][2]]); j += n
    for i in range(1, len(R)): R[i][1] = max(R[i][1], R[i - 1][1] + .04)
    return [[w, max(0, a), min(ln, max(a + .05, b))] for w, a, b in R]
OT = json.load(open('story3_tl.json')); OW = OT['words']; wi = 0                               # the old film clock: every line starts and ends where the old voice does, so one film fits both voices
t = LEAD; Y = np.zeros(int(80 * SR)); W = []; rep = []
for k, (text, sp, sh, sw, pause, gn) in enumerate(LN):
    nw = len(text.split()); t0, t1 = OW[wi][1], OW[wi + nw - 1][2]; assert [N(x[0]) for x in OW[wi:wi + nw]] == [N(x) for x in text.split()], text; wi += nw; TG[k] = t1 - t0; t = t0
    C = {q: r for q, r in T.items() if q.endswith(f'/{k}') and q.split('/')[0].startswith('icl')}; q = FORCE.get(str(k)) or min(C, key=lambda q: score(C[q], k)); r = T[q]; y, sr = sf.read(f'voiceB/{q}.wav')
    i = np.where(np.abs(y) > .012)[0]; a = max(0, i[0] - 240); b = min(len(y), i[-1] + 500); want = TG[k]; rate = float(np.clip(r['len'] / want, .90, 1.16)); z = y[a:b]
    if abs(rate - 1) > .02:                                                               # a little faster or slower, pitch stays: ffmpeg atempo, no rebuild of the voice
        sf.write(out + '/t.wav', z, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '/t.wav', '-af', f'atempo={rate:.3f}', out + '/u.wav'], check=True); z, _ = sf.read(out + '/u.wav')
    else: rate = 1.0
    L = len(z) / SR; z = np.pad(z, (0, TAIL)); z[:120] *= np.linspace(0, 1, 120); e = max(1, int(.03 * SR)); z[int(L * SR) - e:int(L * SR)] *= np.linspace(1, 0, e)
    z *= 10 ** (gn * .8 / 20) * .12 / np.sqrt((z[np.abs(z) > .02] ** 2).mean()); w = align([[x, (p - a / SR) / rate, (u - a / SR) / rate] for x, p, u in r['words']], text, L); W += [[x, round(t + p, 3), round(t + u, 3)] for x, p, u in w]
    j = int(t * SR); Y[j:j + len(z)] += z; rep.append(f"{k}:{q.split('/')[0]} {L:.2f}/{r['old']:.2f} x{rate:.2f} {r['med']:.0f}Hz {r['p90'] / max(1, r['p10']):.2f}"); t += L + pause
d = OT['duration']; y = Y[:int(d * SR)]; sf.write(out + '/raw.wav', y / np.abs(y).max() * .85, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '/raw.wav', '-af', 'highpass=f=75,equalizer=f=220:t=q:w=1:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=12:release=160,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', out + '/voice.wav'], check=True); json.dump(dict(duration=d, words=W), open(out + '/tl.json', 'w'), indent=1); print('\n'.join(rep)); print(name, d, 's', len(W), 'words', round(len(W) / d * 60), 'wpm')
