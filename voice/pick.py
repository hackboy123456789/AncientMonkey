# picks for every sentence the take whose middle pitch is nearest the target (first line), base take K0 wins when it is close -> voice/segK
import os, shutil, glob, sys, numpy as np
sys.path.insert(0, 'voice'); from lines import m
from concurrent.futures import ProcessPoolExecutor
D = [f'voice/segK{i}' for i in range(5)]; T = float(sys.argv[1]); N = [os.path.basename(f)[:-4] for f in sorted(glob.glob(D[0] + '/*.wav'))]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: R = np.array(list(ex.map(m, [f'{d}/{n}.wav' for n in N for d in D]))).reshape(len(N), 5)
    shutil.rmtree('voice/segK', ignore_errors=True); os.makedirs('voice/segK'); out = []
    for n, r in zip(N, R):
        c = np.abs(12 * np.log2(r / T)); k = 0 if c[0] < .6 else int(np.argmin(c + .1 * (np.arange(5) > 0))); out.append((n, k, round(float(r[k]))))
        for x in ('wav', 'json'): shutil.copy(f'{D[k]}/{n}.{x}', f'voice/segK/{n}.{x}')
    print(' '.join(f'{n}:{k}:{p}' for n, k, p in out)); v = np.array([o[2] for o in out]); print('spread %.2f st, worst from target %.1f st' % (np.std(12 * np.log2(v / np.median(v))), np.abs(12 * np.log2(v / T)).max()))
