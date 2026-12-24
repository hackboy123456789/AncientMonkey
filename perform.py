"""Our own narrator (mix 'A' of free Kokoro voices) acting every sentence -> voice/voice.wav + timeline.json.
usage: perform.py say <k> <n>   (sentences k mod n, cached in voice/seg)   |   perform.py join"""
import sys, os, json, types, glob, subprocess, numpy as np, soundfile as sf
SR, FPS, LEAD = 24000, 24, .5
# shot: (sentence, speed, semitones, swing, pause after)
S = {          # speed follows the mood: calm ~1.0, danger .7-.8, action 1.15-1.2, heavy .76, reveal .78-.85
 't1_cave': [("This turtle just wants a nap.", 1.0, .8, 1.5, .16), ("Nice cave!", 1.0, 1.2, 1.5, .18), ("Warm.", .96, .4, 1.4, .16), ("Wet.", .92, -.4, 1.35, .30), ("Breathing.", .80, -2.0, 1.25, .30)],
 't2_tries': [("T. rex can bite through bone.", 1.06, -.6, 1.45, .12), ("And a turtle's shell, is bone.", 1.0, .4, 1.45, .12), ("It's his own ribs!", 1.08, 1.4, 1.55, .20), ("But T. rex only gets three tries.", 1.06, .6, 1.5, .14), ("On the third one, something breaks.", .94, -1.0, 1.4, .18), ("And it's not the turtle.", .96, .8, 1.5, .24)],
 't3_plates': [("Try one.", .84, -1.4, 1.3, .60), ("So his skin grows bone, too!", 1.10, 1.2, 1.55, .10), ("Even his eyelids!", 1.06, 1.8, 1.55, .26), ("Now he's a garage that blinks.", .96, -.4, 1.4, .30)],
 't4_grow': [("But he still fits in a mouth.", 1.06, -.4, 1.45, .12), ("So he grows!", 1.0, .8, 1.5, .14), ("Heavy as an elephant!", 1.12, 1.6, 1.55, .12), ("And as tall, as a fridge.", .98, -.4, 1.4, .22), ("Now he's a speed bump.", .92, -1.2, 1.35, .40)],
 't5_belly': [("Try two.", .84, -1.4, 1.3, .20), ("T. rex goes for the soft belly.", 1.0, -.8, 1.4, .14), ("So he gets wide.", 1.04, .8, 1.5, .10), ("Really wide!", 1.04, 1.6, 1.55, .14), ("Scientists literally named him, Great Belly.", 1.10, .8, 1.5, .22), ("Now he's a pancake nobody can flip.", 1.0, -.2, 1.45, .34)],
 't6_hammer': [("But all that armor, and he can't hit back.", 1.08, -.2, 1.45, .12), ("So his tail bones lock into a handle!", 1.14, 1.0, 1.55, .10), ("And on the end, grows a hammer!", 1.08, 1.6, 1.55, .20), ("Now he's a hammer that needs a nap.", .96, -.2, 1.4, .36)],
 't7_shins': [("Try three.", .78, -2.0, 1.25, 1.00), ("T. rex just found out he has shins.", 1.04, .4, 1.5, .20), ("A swing like that could break bone.", 1.06, -.2, 1.4, .30), ("Hello, Ankylosaurus!", 1.0, 1.6, 1.55, .70)],
 't8_neighbor': [("Finally, peace and quiet.", .90, -.4, 1.4, .70), ("The neighbor.", .90, -1.4, 1.35, .24), ("They probably hit each other, too.", 1.10, .4, 1.5, .16), ("So he finds a nice, quiet cave,", 1.0, .2, 1.45, .10), ("because,", .94, .8, 1.45, .08)],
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
