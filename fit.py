"""Re-say changed sentences and pick speed so each one is as long as the old take. fit.py sid_k ..."""
import sys, re, subprocess, os, soundfile as sf
def dur(p): return len(sf.read(p)[0]) / 24000
for q in sys.argv[1:]:
    sid, k = q.rsplit('_', 1); old = dur(f'voice/old/seg_v1/{q}.wav')
    for it in range(4):
        subprocess.run([sys.executable, 'perform.py', 'say', '0', '1'], env=dict(os.environ, ONLY=sid), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); d = dur(f'voice/seg/{q}.wav'); s = open('perform.py').read(); i = s.index("'" + sid + "'"); rows = list(re.finditer(r'\("[^"]*", ([\d.]+),', s[i:])); m = rows[int(k)]; sp = float(m[1]); new = round(max(.72, min(1.32, sp * d / old)), 3)
        print(q, 'try', it, 'speed', sp, 'len', round(d, 3), 'old', round(old, 3), flush=True)
        if abs(d - old) < .04 or new == sp: break
        s = s[:i + m.start(1)] + str(new) + s[i + m.end(1):]; open('perform.py', 'w').write(s)
