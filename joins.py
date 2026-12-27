"""joins.py: step size between pictures around every part border (a jump there = the machines do not match)"""
import numpy as np, os; from PIL import Image
im = lambda g: np.asarray(Image.open(f'full/v_{g:04d}.png').convert('L').resize((270, 480)), float)
B = [int(l.split(',')[1]) for l in open('parts.txt').read().split()][1:] + [293, 1308] + [844 + 130 * k // 8 for k in range(5)] + [911 + 63 * k // 8 for k in range(9)]
for b in sorted(B):
    if not all(os.path.exists(f'full/v_{g:04d}.png') for g in range(b - 3, b + 3)): print(b, 'not there yet'); continue
    p = [im(g) for g in range(b - 3, b + 3)]; d = [abs(p[i + 1] - p[i]).mean() for i in range(5)]; n = max(d[0], d[1], d[3], d[4])
    print(b, [round(x, 1) for x in d], 'JUMP?' if d[2] > 1.3 * max(d[1], d[3]) + .5 else 'ok')
