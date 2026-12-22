"""Our own narrator (mix 'A' of free Kokoro voices) acting every sentence -> voice/voice.wav + timeline.json.
usage: perform.py say <k> <n>   (sentences k mod n, cached in voice/seg)   |   perform.py join"""
import sys, os, json, types, glob, subprocess, numpy as np, soundfile as sf
SR, FPS, LEAD = 24000, 24, .5
# shot: (sentence, speed, semitones, swing, pause after)
S = {          # speed follows the mood: calm ~1.0, danger .7-.8, action 1.15-1.2, heavy .76, reveal .78-.85
 'd1_pond': [("This duck just wants a pond.", .96, .4, 1.45, .14), ("But he's ninety five million years early!", 1.14, 1.2, 1.55, .16)],
 'd2_river': [("He finds a river.", .92, 0, 1.4, .3), ("The river has teeth.", .77, -2.2, 1.2, .3), ("Soon, he'll be longer than a T. rex!", 1.05, 1.4, 1.55, .14), ("Right now, he's a snack.", .94, -1.2, 1.35, .18)],
 'd3_snout': [("And his own lunch is a fish who thinks he's lunch!", 1.103, 1.4, 1.55, 0.076), ("His flat bill can't hold that.", 1.1, -.2, 1.45, .12), ("So it becomes a long crocodile snout, with teeth like traffic cones!", 1.16, 1.2, 1.55, .16), ("Now he's mostly face.", .9, -1, 1.4, .24)],
 'd4_bones': [("But he floats like a marshmallow.", 1.097, 1.2, 1.5, 0.079), ("Lunch just swims under him.", 1.06, .2, 1.45, .14), ("So his bones grow thick and heavy.", .88, -1, 1.35, .16), ("Now he sinks like a piano.", 0.783, -2.2, 1.25, 0.274)],
 'd5_tail': [("But a piano can't steer.", 1.132, .2, 1.45, 0.109), ("So he grows a tail like a giant rudder!", 1.171, 1.4, 1.55, 0.163), ("Now he's a boat!", 1.16, 2.2, 1.55, .18)],
 'd6_sail': [("And a boat needs a sail.", 1.04, .4, 1.45, .12), ("So up it goes, taller than your mom!", .90, 1.4, 1.55, 0.297), ("What was it for?", 1.0, .8, 1.5, .18), ("To cool down. Or to look hot.", 1.10, -.8, 1.4, 0.225)],
 'd7_quack': [("Then the teeth come back.", .74, -2.2, 1.2, .26), ("So he grows.", .9, -.4, 1.4, .1), ("And grows.", 1.02, .8, 1.5, .08), ("And grows!", 1.14, 2.2, 1.6, .1), ("Into a [Spinosaurus](/spˌInəsˈɔɹəs/)!", 1.02, 1.8, 1.55, .12), ("Longer than a T. rex!", 1.12, 1.2, 1.5, .16), ("He opens his giant jaws to roar.", .84, -.6, 1.4, .5), ("Quack.", .9, .6, 1.3, .42), ("The teeth leave anyway.", 1.02, -.6, 1.4, .26)],
 'd8_argue': [("So, can our giant duck still swim?", 1.04, .6, 1.5, .12), ("Scientists are still fighting about it.", 1.12, .2, 1.45, .14), ("Go ahead.", 1.0, .2, 1.4, .1), ("Ask him.", .88, -1.2, 1.3, .3)],
 'd9_sahara': [("And his big, beautiful river?", .92, .6, 1.5, .26), ("Today, it's the Sahara Desert.", .82, -.8, 1.35, .36), ("No pond.", .78, -2, 1.2, .12)],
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
