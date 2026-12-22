# words per second and length of every sentence
import json,soundfile as sf,re
src=open('perform.py').read(); ns={}; a=src.index('S = {'); exec(src[a:src.index('A = [')],ns); T=0
for s,rs in ns['S'].items():
    for k,r in enumerate(rs):
        y,sr=sf.read(f'voice/seg/{s}_{k}.wav'); d=len(y)/sr; print(f'{s:10} {d:5.2f}s +{r[4]:.2f}  {len(r[0].split())/d:4.1f} w/s  {r[0]}')
