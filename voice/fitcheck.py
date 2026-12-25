# fitcheck.py <folder>...: speech length (silence cut) against the room each sentence has in the locked picture timing (old sentence + its pause)
import sys, re, os, numpy as np, soundfile as sf
S = eval(re.search(r"^S = (\{.*?^\})", open('perform.py').read(), re.S | re.M)[1])
def trim(f):
    a, sr = sf.read(f); h = 120; e = np.sqrt(np.convolve(a ** 2, np.ones(240) / 240, 'same'))[::h]; i = np.where(e > max(.004, .03 * e.max()))[0]
    return a[max(0, i[0] * h - 480): i[-1] * h + 1200], sr
if __name__ == '__main__':
    for s, rows in S.items():
        for k, r in enumerate(rows):
            L = sf.info(f'voice/seg/{s}_{k}.wav').duration; v = [len(trim(f'{d}/{s}_{k}.wav')[0]) / 24000 if os.path.exists(f'{d}/{s}_{k}.wav') else 0 for d in sys.argv[1:]]
            if any(v): print(f'{s}_{k} old {L:.2f} room {L + r[4]:.2f} |', ' '.join(f'{x:.2f} x{x / (L + r[4] - .06):.2f}' for x in v), r[0])
