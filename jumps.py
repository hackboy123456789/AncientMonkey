"""python3 jumps.py : finds single-frame jumps in full/ (change to the next frame much bigger than the changes around it); clip borders are listed with *"""
import re, os, json, numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
CL = eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])', open('blender/clips.py').read(), re.S)[1]); F = [(c, s, f, f == a) for c, s, a, b in CL for f in range(a, b)]
def rd(x):
    p = f'full/{x[1]}_{x[2]:04d}.png'
    return np.asarray(Image.open(p).convert('RGB').resize((72, 128), Image.BOX), 'f4') if os.path.exists(p) else None
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as e: I = list(e.map(rd, F, chunksize=16))
    D = np.array([np.abs(a - b).mean() if a is not None and b is not None else np.nan for a, b in zip(I, I[1:])])
    for k in range(3, len(D) - 3):
        n = np.nanmedian(np.r_[D[k - 3:k], D[k + 1:k + 4]])
        if D[k] > 3 * n + 3 and not F[k + 1][3]: print(F[k + 1][0], F[k + 1][2], 'jump', round(float(D[k]), 1), 'around', round(float(n), 1))
    print('missing', sum(i is None for i in I))
