"""stills.py <video>: every still stretch (12 fps, flow under 5) with the word that is spoken"""
import sys, json; from motioncheck import flow, video; import numpy as np
r = flow(video(sys.argv[1])); d = json.load(open('timeline.json')); W = [(w[1]*24, l['shot'], w[0]) for l in d['lines'] for w in l['words']]
i = 0
while i < len(r):
    if r[i] < 5:
        j = i
        while j < len(r) and r[j] < 6: j += 1
        a, b = 2*i, 2*j; w = [x for x in W if x[0] <= a+4][-1]; print(a, b, w[1], w[2], 'min', round(float(r[i:j].min()), 1)); i = j
    i += 1
print(round(100*float((r<5).mean()),1))
