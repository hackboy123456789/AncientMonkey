"""Our own narrator (mix 'A' of free Kokoro voices) acting every sentence -> voice/voice.wav + timeline.json.
usage: perform.py say <k> <n>   (sentences k mod n, cached in voice/seg)   |   perform.py join"""
import sys, os, json, types, glob, subprocess, numpy as np, soundfile as sf
SR, FPS, LEAD = 24000, 24, .5
# shot: (sentence, speed, semitones, swing, pause after)
S = {          # speed follows the mood: calm ~1.0, danger .7-.8, action 1.15-1.2, heavy .76, reveal .78-.85
 'p1_ice': [("This penguin is dressed for first class.", 1.02, .8, 1.5, .18), ("One problem.", .96, -.4, 1.4, .14), ("He can't fly.", .94, -1.0, 1.4, .40), ("And somebody is eating the ice.", .86, -1.8, 1.3, .30)],
 'p2_mosa': [("That's a mosasaur.", .90, -1.6, 1.35, .14), ("As long as a bus.", .98, -.4, 1.4, .24), ("So he has to become the biggest thing that ever flew.", 1.10, 1.0, 1.55, .16), ("Before he runs out of ice.", .96, -1.0, 1.4, .30)],
 'p3_bones': [("First, his bones.", 1.06, .4, 1.5, .10), ("Penguin bones are solid.", 1.06, -.2, 1.4, .10), ("Great for sinking.", .94, -1.0, 1.45, .36), ("So he grows hollow bones.", 1.10, 1.2, 1.55, .20), ("Now he's a balloon in a tuxedo.", .98, .4, 1.5, .38)],
 'p4_ring': [("But floating isn't flying.", 1.02, -.6, 1.45, .14), ("So, real wings!", 1.08, 1.0, 1.55, .10), ("The whole wing hangs from one finger.", 1.08, .2, 1.45, .16), ("His ring finger!", 1.04, 1.8, 1.55, .30), ("Now nobody can afford to marry him.", .96, -.4, 1.45, .38)],
 'p5_grow': [("But a snack with wings, is still a snack.", 1.08, -.4, 1.45, .14), ("So he grows.", 1.0, .6, 1.5, .16), ("And grows.", .94, 1.2, 1.5, .20), ("Tall as a giraffe.", 1.02, 1.4, 1.55, .14), ("Lighter than a vending machine!", 1.10, .8, 1.55, .20), ("Now he's a street lamp with a beak.", .96, -.4, 1.4, .34)],
 'p6_vault': [("One bite of ice left.", .90, -1.6, 1.3, .16), ("No runway.", .88, -1.8, 1.3, .24), ("So he gets down on his hands,", .92, -.8, 1.35, .60), ("and pole-vaults into the sky!", 1.18, 2.0, 1.6, .26), ("Many scientists think that's how.", 1.04, -.2, 1.45, .20)],
 'p7_hello': [("The mosasaur gets the suitcase.", 1.02, -.6, 1.45, .30), ("Hello, Quetzalcoatlus!", .92, 1.6, 1.55, .50), ("Ten meters of wing.", .98, .4, 1.45, .14), ("And not even a dinosaur.", 1.06, -.2, 1.5, .24)],
 'p8_land': [("First class, at last.", .92, .2, 1.4, .60), ("There's just one thing nobody taught him.", 1.0, -.4, 1.45, .22), ("Landing.", .84, -1.8, 1.3, 1.90), ("Next passenger, please.", 1.0, .8, 1.5, .10)],
}
A = [(sid, k, *r) for sid, rs in S.items() for k, r in enumerate(rs)]
if 'ONLY' in os.environ: A = [q for q in A if q[0] in os.environ['ONLY'].split(',')]
SD = os.environ.get('SEGDIR', 'voice/seg'); VP = os.environ.get('VOICE', 'voicetest/own_A.pt'); LIVE = float(os.environ.get('LIVE', 1)); UP = float(os.environ.get('UP', 0)); LOW = float(os.environ.get('LOW', 1)); RAW = os.environ.get('RAWDIR'); TAPE = os.environ.get('TAPE')   # TAPE = semitones: no vocoder, the take is only played lower/higher like tape (natural sound)
BASE = os.environ.get('FIT')   # FIT = folder whose sentence lengths must be kept
SEG = lambda sid, k: f'{SD}/{sid}_{k}'
if sys.argv[1] == 'say':
    m = types.ModuleType("pkg_resources"); m.get_distribution = lambda n: types.SimpleNamespace(version="0"); sys.modules.setdefault("pkg_resources", m)   # pyworld only asks for its version
    import torch, pyworld as pw
    from kokoro import KPipeline
    torch.set_num_threads(1); P = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M'); V = torch.load(VP, weights_only=True); os.makedirs(SD, exist_ok=True)
    J = [q + (0,) for q in A[int(sys.argv[2])::int(sys.argv[3])]]
    while J:
        sid, k, t, sp, sh, sw, p, tries = J.pop(0)
        au, ws, off, ph = [], [], 0., ''; rf = RAW and f'{RAW}/{sid}_{k}'; hit = rf and os.path.exists(rf + '.json')
        if hit: a = sf.read(rf + '.wav')[0]; ws, s0, ph = json.load(open(rf + '.json')); L = len(a) / SR; a = np.ascontiguousarray(a)
        if not hit:
            t_ = t
            for a_, b_ in (('Quetzalcoatlus', 'kˈɛtsəlkOˈætləs'), ('mosasaur', 'mˈOzəsˌɔɹ'), ('pole-vaults', 'pˈOl vˌɔlts')): t_ = t_.replace(a_, f'[{a_}](/{b_}/)')
            for r in P(t_, voice=V, speed=sp):
                ph += r.phonemes; a = np.asarray(r.audio)
                for q in r.tokens or []:
                    if q.start_ts is not None and any(c.isalnum() for c in q.text): ws.append([q.text, off + q.start_ts, off + (q.end_ts or q.start_ts + .2)])
                au.append(a); off += len(a) / SR
            a = np.concatenate(au).astype(float); i = np.where(np.abs(a) > .01)[0]; s0 = max(0, i[0] - 240); a = np.ascontiguousarray(a[s0:i[-1] + 700]); L = len(a) / SR
            if BASE and tries < 3:      # same length as the approved take, so shots and captions stay in time
                want = sf.info(f'{BASE}/{sid}_{k}.wav').duration * (2 ** ((float(TAPE) + sh * float(os.environ.get('MOOD', .3))) / 12) if TAPE else 1)
                if abs(L / want - 1) > .012: J.insert(0, (sid, k, t, sp * L / want, sh, sw, p, tries + 1)); continue
            if RAW: os.makedirs(RAW, exist_ok=True); sf.write(rf + '.wav', a, SR, subtype='FLOAT'); json.dump([[list(map(lambda v: v if isinstance(v, str) else float(v), w)) for w in ws], int(s0), ph], open(rf + '.json', 'w'))
        if TAPE:
            import scipy.signal as ss
            r = 2 ** ((float(TAPE) + sh * float(os.environ.get('MOOD', .3))) / 12); y = ss.resample_poly(np.pad(a, 200), 10000, round(10000 * r))[int(200 / r):][:int(len(a) / r)]; ws = [[w, (b - s0 / SR) / r + s0 / SR, (c - s0 / SR) / r + s0 / SR] for w, b, c in ws]; L = len(y) / SR
            n = 120; y[:n] *= np.linspace(0, 1, n); y[-n * 4:] *= np.linspace(1, 0, n * 4)
        else:
            f, tm = pw.harvest(a, SR, f0_floor=65, f0_ceil=420); e = pw.cheaptrick(a, f, tm, SR); ap = pw.d4c(a, f, tm, SR); q = f > 0; mu = np.exp(np.log(f[q]).mean()); g = f.copy()
            rr = f[q] / mu; g[q] = np.clip(mu * rr ** ((1 + (sw - 1) * .85) * LIVE * np.where(rr < 1, LOW, 1)) * 2 ** ((sh * .8 + .8 + UP) / 12), 75, 420)
            x = np.arange(e.shape[1]); e = np.ascontiguousarray(np.stack([np.exp(np.interp(x / float(os.environ.get('FORM', 1.03)), x, np.log(z))) for z in e])); y = pw.synthesize(g, e, ap, SR)[:len(a)]
        y *= .12 / np.sqrt((y[np.abs(y) > .02] ** 2).mean()); sf.write(SEG(sid, k) + '.wav', y, SR, subtype='FLOAT')
        json.dump(dict(text=t, words=[[w, min(L, max(0, b - s0 / SR)), min(L, max(0, c - s0 / SR))] for w, b, c in ws], ph=ph), open(SEG(sid, k) + '.json', 'w'))
else:
    from lines import LINES
    out, t, lines, shots = [np.zeros(int(LEAD * SR))], LEAD, [], []
    for i, row in enumerate(LINES):
        sid = row[0]; ws, t0 = [], t
        for k, r in enumerate(S[sid]):
            y, _ = sf.read(SEG(sid, k) + '.wav'); ws += [[w, round(t + b, 3), round(t + c, 3)] for w, b, c in json.load(open(SEG(sid, k) + '.json'))['words']]
            r4 = r[4] + (sf.info(f'{BASE}/{sid}_{k}.wav').duration - len(y) / SR if BASE else 0); n = np.zeros(int(max(.02, r4) * SR)); out += [y, n]; t += len(y) / SR; se = t; t += len(n) / SR
        l = dict(i=i, shot=sid, voice='own_A', text=row[1], start=round(t0, 3), speech_end=round(se, 3), end=round(t, 3), words=ws); lines.append(l)
        shots.append(dict(id=sid, start=0. if i == 0 else round(round((t0 - .05) * FPS) / FPS, 4), lines=[l]))
    dur = round(round(t * FPS) / FPS, 4)
    for a, b in zip(shots, shots[1:] + [dict(start=dur)]): a['end'] = b['start']
    y = np.concatenate(out); y = np.pad(y, (0, max(0, int(dur * SR) - len(y))))[:int(dur * SR)]; OV = os.environ.get('OUTV', 'voice'); os.makedirs(OV, exist_ok=True); sf.write(OV + '/raw.wav', y / np.abs(y).max() * .85, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OV + '/raw.wav', '-af', os.environ.get('EQ', 'highpass=f=75,treble=g=6:f=2500') + ',acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', OV + '/voice.wav'], check=True)
    json.dump(dict(duration=dur, sr=SR, lines=lines, shots=shots), open(os.environ.get('OUTT', 'timeline.json'), 'w'), indent=1)
    print('duration', dur, [(s['id'], round((s['end'] - s['start']) * 24)) for s in shots])
    print('words', sum(len(l['text'].split()) for l in lines))
