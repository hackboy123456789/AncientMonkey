"""Our own narrator (mix 'A' of free Kokoro voices) acting every sentence -> voice/voice.wav + timeline.json.
usage: perform.py say <k> <n>   (sentences k mod n, cached in voice/seg)   |   perform.py join"""
import sys, os, json, types, glob, subprocess, numpy as np, soundfile as sf
SR, FPS, LEAD = 24000, 24, .5
# shot: (sentence, speed, semitones, swing, pause after)
S = {          # speed follows the mood: calm ~1.0, danger .7-.8, action 1.15-1.2, heavy .76, reveal .78-.85
 'g1_tail': [("This goat eats everything.", 1.02, .8, 1.5, .14), ("Even this tail.", .94, .8, 1.45, .28), ("It belongs to a T. rex.", .80, -2.0, 1.25, .20)],
 'g2_beard': [("T. rex has the strongest bite of any land animal ever!", 1.12, .6, 1.55, .18), ("The goat, has a beard.", .90, -1.0, 1.35, .24), ("But in forty seconds, T. rex will run away from him!", 1.14, 1.4, 1.55, .16)],
 'g3_horns': [("First, he grows horns!", 1.08, 1.2, 1.55, .10), ("A meter long!", 1.06, 1.8, 1.55, .14), ("But now his head weighs more than the rest of him.", 1.10, -.2, 1.45, .16), ("Now he's a garden fork.", .90, -1.4, 1.35, .22)],
 'g4_table': [("So his body grows.", .94, -.4, 1.4, .10), ("And grows!", 1.04, 1.2, 1.55, .12), ("Until he's as heavy as five cars!", 1.08, 1.4, 1.55, .14), ("Now he's a table.", .88, -1.2, 1.35, .26)],
 'g5_teeth': [("But goat teeth can't feed a table.", 1.10, .2, 1.45, .10), ("So he grows eight hundred of them, stacked like scissors, and a beak to match!", 1.18, 1.4, 1.55, .16), ("Now he's a lawn mower with eyes.", 1.0, .2, 1.45, .22)],
 'g6_frill': [("But T. rex goes for the neck.", .94, -1.2, 1.35, .14), ("So a wall of solid bone grows behind his head!", 1.12, 1.2, 1.55, .14), ("Now he's a satellite dish.", 1.0, .2, 1.45, .18), ("And he can't see behind him.", .86, -1.6, 1.3, .24)],
 'g7_crunch': [("Guess who's behind him.", .76, -2.2, 1.25, .28), ("Crunch!", 1.0, .8, 1.5, .20), ("One horn, gone.", .98, -.4, 1.4, .18), ("This really happened.", 1.10, .4, 1.45, .10), ("We found the skull.", 1.08, .4, 1.45, .10), ("And the bite had healed.", 1.04, .6, 1.45, .20), ("So he turns around.", .88, -1.0, 1.35, .12), ("Slowly.", .78, -2.0, 1.25, .30), ("Hello, Triceratops!", 1.0, 1.6, 1.55, .20)],
 'g8_rock': [("T. rex remembers he left the oven on.", 1.12, .4, 1.5, .16), ("Our giant takes a deep breath, for a giant roar.", 1.02, .6, 1.5, .40), ("Meh.", .92, .8, 1.3, .40), ("Then a rock the size of a city falls from the sky.", 1.04, -.6, 1.4, .16), ("Luckily,", .92, .8, 1.45, .10)],
}
A = [(sid, k, *r) for sid, rs in S.items() for k, r in enumerate(rs)]
if 'ONLY' in os.environ: A = [q for q in A if q[0] in os.environ['ONLY'].split(',')]
SEG = lambda sid, k: f'voice/seg/{sid}_{k}'
if sys.argv[1] == 'say':
    m = types.ModuleType("pkg_resources"); m.get_distribution = lambda n: types.SimpleNamespace(version="0"); sys.modules.setdefault("pkg_resources", m)   # pyworld only asks for its version
    import torch, pyworld as pw
    from kokoro import KPipeline
    torch.set_num_threads(1); P = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M'); V = torch.load('voicetest/own_A.pt', weights_only=True); os.makedirs('voice/seg', exist_ok=True)
    for sid, k, t, sp, sh, sw, p in A[int(sys.argv[2])::int(sys.argv[3])]:
        au, ws, off, ph = [], [], 0., ''
        for r in P(t, voice=V, speed=sp):
            ph += r.phonemes; a = np.asarray(r.audio)
            for q in r.tokens or []:
                if q.start_ts is not None and any(c.isalnum() for c in q.text): ws.append([q.text, off + q.start_ts, off + (q.end_ts or q.start_ts + .2)])
            au.append(a); off += len(a) / SR
        a = np.concatenate(au).astype(float); i = np.where(np.abs(a) > .01)[0]; s0 = max(0, i[0] - 240); a = np.ascontiguousarray(a[s0:i[-1] + 700]); L = len(a) / SR
        f, tm = pw.harvest(a, SR, f0_floor=65, f0_ceil=420); e = pw.cheaptrick(a, f, tm, SR); ap = pw.d4c(a, f, tm, SR); q = f > 0; mu = np.exp(np.log(f[q]).mean()); g = f.copy()
        g[q] = np.clip(mu * (f[q] / mu) ** (1 + (sw - 1) * .85) * 2 ** ((sh * .8 + .8) / 12), 70, 420)
        x = np.arange(e.shape[1]); e = np.ascontiguousarray(np.stack([np.exp(np.interp(x / 1.03, x, np.log(z))) for z in e])); y = pw.synthesize(g, e, ap, SR)[:len(a)]
        y *= .12 / np.sqrt((y[np.abs(y) > .02] ** 2).mean()); sf.write(SEG(sid, k) + '.wav', y, SR, subtype='FLOAT')
        json.dump(dict(text=t, words=[[w, min(L, max(0, b - s0 / SR)), min(L, max(0, c - s0 / SR))] for w, b, c in ws], ph=ph), open(SEG(sid, k) + '.json', 'w'))
else:
    from lines import LINES
    out, t, lines, shots = [np.zeros(int(LEAD * SR))], LEAD, [], []
    for i, row in enumerate(LINES):
        sid = row[0]; ws, t0 = [], t
        for k, r in enumerate(S[sid]):
            y, _ = sf.read(SEG(sid, k) + '.wav'); ws += [[w, round(t + b, 3), round(t + c, 3)] for w, b, c in json.load(open(SEG(sid, k) + '.json'))['words']]
            n = np.zeros(int(r[4] * SR)); out += [y, n]; t += len(y) / SR; se = t; t += len(n) / SR
        l = dict(i=i, shot=sid, voice='own_A', text=row[1], start=round(t0, 3), speech_end=round(se, 3), end=round(t, 3), words=ws); lines.append(l)
        shots.append(dict(id=sid, start=0. if i == 0 else round(round((t0 - .05) * FPS) / FPS, 4), lines=[l]))
    dur = round(round(t * FPS) / FPS, 4)
    for a, b in zip(shots, shots[1:] + [dict(start=dur)]): a['end'] = b['start']
    y = np.concatenate(out); y = np.pad(y, (0, max(0, int(dur * SR) - len(y))))[:int(dur * SR)]; sf.write('voice/raw.wav', y / np.abs(y).max() * .85, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/raw.wav', '-af', 'highpass=f=75,treble=g=6:f=2500,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', 'voice/voice.wav'], check=True)
    json.dump(dict(duration=dur, sr=SR, lines=lines, shots=shots), open('timeline.json', 'w'), indent=1)
    print('duration', dur, [(s['id'], round((s['end'] - s['start']) * 24)) for s in shots])
    print('words', sum(len(l['text'].split()) for l in lines))
