"""Our own narrator (fast, speed and loudness follow the mood) (mix 'A' of free Kokoro voices) acting every sentence -> voice3/voice.wav + timeline.json.
usage: perform.py say <k> <n>   (sentences k mod n, cached in voice3/seg)   |   perform.py join"""
import sys, os, json, types, glob, subprocess, numpy as np, soundfile as sf
SR, FPS, LEAD = 24000, 24, .10
# shot: (sentence, speed, semitones, swing, pause after)
S = {'open': [  # text, speed, pitch step (always the same: the voice never goes up or down), swing, pause after, loudness step in dB
    ('This fox just sat on a rock.', 1.14, .3, 1.6, 0.1, 0),
    ('The rock has teeth.', 1.0, .3, 1.9, 0.14, 0),
    ("Fifty million years ago, that's not a rock.", 1.26, .3, 1.5, 0.08, 0),
    ("That's a crocodile!", 1.16, .3, 2.0, 0.1, 2),
    ('So the only safe place is up!', 1.22, .3, 1.9, 0.14, 2),
    ('But foxes climb like a sofa.', 1.06, .3, 1.2, 0.2, -1),
    ('So his claws turn into hooks!', 1.18, .3, 1.8, 0.06, 1),
    ('Now he sticks like a cat on a curtain.', 1.26, .3, 1.6, 0.14, 0),
    ("But he's as heavy as a bowling ball, and the branch is thin.", 1.24, .3, 1.5, 0.08, 0),
    ('It bends, right down to the teeth.', 1.02, .3, 1.5, 0.14, -1.5),
    ('So he shrinks!', 1.26, .3, 1.9, 0.06, 1),
    ('Fox.', 1.16, .3, 1.5, 0.08, 0),
    ('Cat.', 1.16, .3, 1.6, 0.08, 0.5),
    ('Kitten.', 1.14, .3, 1.8, 0.14, 1),
    ('But his long legs wobble, and he slips!', 1.24, .3, 1.8, 0.05, 1),
    ('Right over the mouth!', 1.26, .3, 2.0, 0.1, 2),
    ('So his legs get short, and his tail grows long to keep him steady.', 1.24, .3, 1.7, 0.07, 1.5),
    ('Just in time.', 1.06, .3, 1.3, 0.18, -1),
    ('Now he can climb up anything!', 1.28, .3, 1.8, 0.07, 1),
    ('But all the food is down there.', 1.22, .3, 1.5, 0.06, 0),
    ('Next to the crocodile.', 1.0, .3, 1.3, 0.16, -1.5),
    ("So his back feet turn all the way around, and he tiptoes down head first, right past the teeth, and steals the crocodile's lunch!", 1.26, .3, 1.6, 0.1, 0),
    ('Squirrels still climb like that.', 1.22, .3, 1.4, 0.14, 0),
    ('Small body, long tail, backward feet.', 1.24, .3, 1.6, 0.08, 0),
    ("That's not a fox anymore.", 1.12, .3, 1.5, 0.1, 0),
    ("That's a Miacis!", 1.02, .3, 1.9, 0.22, 1.5),
    ("And here's the weird part.", 1.1, .3, 1.4, 0.1, -1),
    ('Animals like him later became dogs, bears, and foxes.', 1.22, .3, 1.5, 0.12, 0),
    ('So this fox is probably his own great-great-grandpa.', 1.14, .3, 1.6, 0.16, 0),
    ('And grandpa just found a nice rock.', 1.04, .3, 1.3, 0.0, -0.5),
]}
A = [(sid, k, *r) for sid, rs in S.items() for k, r in enumerate(rs)]
if 'ONLY' in os.environ: A = [q for q in A if q[0] in os.environ['ONLY'].split(',')]
SEG = lambda sid, k: f'voice3/seg/{sid}_{k}'
if sys.argv[1] == 'say':
    m = types.ModuleType("pkg_resources"); m.get_distribution = lambda n: types.SimpleNamespace(version="0"); sys.modules.setdefault("pkg_resources", m)   # pyworld only asks for its version
    import torch, pyworld as pw
    from kokoro import KPipeline
    torch.set_num_threads(1); P = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M'); V = torch.load('voicetest/own_A.pt', weights_only=True); os.makedirs('voice3/seg', exist_ok=True)
    for sid, k, t, sp, sh, sw, p, gn in A[int(sys.argv[2])::int(sys.argv[3])]:
        au, ws, off, ph = [], [], 0., ''
        for r in P(t.replace('Miacis', '[Miacis](/mˈIəsɪs/)'), voice=V, speed=sp):
            ph += r.phonemes; a = np.asarray(r.audio)
            for q in r.tokens or []:
                if q.start_ts is not None and any(c.isalnum() for c in q.text): ws.append([q.text, off + q.start_ts, off + (q.end_ts or q.start_ts + .2)])
            au.append(a); off += len(a) / SR
        a = np.concatenate(au).astype(float); i = np.where(np.abs(a) > .01)[0]; s0 = max(0, i[0] - 240); a = np.ascontiguousarray(a[s0:i[-1] + 700]); L = len(a) / SR
        f, tm = pw.harvest(a, SR, f0_floor=65, f0_ceil=420); e = pw.cheaptrick(a, f, tm, SR); ap = pw.d4c(a, f, tm, SR); q = f > 0; mu = np.exp(np.log(f[q]).mean()); g = f.copy()
        g[q] = np.clip(mu * (f[q] / mu) ** (1 + (sw - 1) * .85) * 2 ** ((sh * .8 + .8) / 12), 70, 420)
        x = np.arange(e.shape[1]); e = np.ascontiguousarray(np.stack([np.exp(np.interp(x / 1.03, x, np.log(z))) for z in e])); y = pw.synthesize(g, e, ap, SR)[:len(a)]
        y *= 10 ** (gn / 20) * .12 / np.sqrt((y[np.abs(y) > .02] ** 2).mean()); sf.write(SEG(sid, k) + '.wav', y, SR, subtype='FLOAT')
        json.dump(dict(text=t, words=[[w, min(L, max(0, b - s0 / SR)), min(L, max(0, c - s0 / SR))] for w, b, c in ws], ph=ph), open(SEG(sid, k) + '.json', 'w'))
else:
    t = LEAD; out = [np.zeros(int(LEAD * SR))]; W = []
    for k, r in enumerate(S['open']):
        y, _ = sf.read(SEG('open', k) + '.wav'); j = json.load(open(SEG('open', k) + '.json'))['words']; q = r[0].split(); print(q, [w[0] for w in j]); assert len(q) == len(j)
        W += [[a, round(t + b[1], 3), round(t + b[2], 3)] for a, b in zip(q, j)]; n = np.zeros(int(r[4] * SR)); out += [y, n]; t += len(y) / SR + len(n) / SR
    d = round(t * FPS) / FPS; y = np.concatenate(out); y = np.pad(y, (0, max(0, int(d * SR) - len(y))))[:int(d * SR)]; sf.write('voice3/raw.wav', y / np.abs(y).max() * .85, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice3/raw.wav', '-af', 'highpass=f=75,treble=g=6:f=2500,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', 'voice3/voice.wav'], check=True); json.dump(dict(duration=d, words=W), open('story3_tl.json', 'w'), indent=1); print(d, [(w[0], round(w[1] * 24)) for w in W])
