"""Cut every real sound into its single events and describe them: start, length, loudness over noise, brightness, pitch-ness."""
import sys, glob, os, json, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
def f(p):
    x,sr=sf.read(p); x=x if x.ndim==1 else x.mean(1); h=int(.01*sr); n=len(x)//h; e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6); fl=np.percentile(e,15); th=max(fl+9,e.max()-26); on=e>th; ev=[]; i=0
    while i<n:
        if on[i]:
            j=i
            while j<n and on[j:j+12].any(): j+=1
            s=x[i*h:min(len(x),j*h)]; S=np.abs(np.fft.rfft(s*np.hanning(len(s))))**2; fr=np.fft.rfftfreq(len(s),1/sr); k=int(np.argmax(np.abs(s)))
            ev.append((round(i*.01,2),round((j-i)*.01,2),round(float(e[i:j].max()),0),round(float((S*fr).sum()/S.sum())),round(k/sr,2))); i=j
        i+=1
    return os.path.basename(p)[:-5],round(fl),sorted(ev,key=lambda v:-v[2])[:9]
if __name__=='__main__':
    for r in ProcessPoolExecutor(3).map(f,sorted(glob.glob('real/*.flac'))): print(r[0],'noise',r[1],'|',' '.join(f'{a}+{b}s {int(c)}dB {d}Hz pk{k}' + ' ;' for a,b,c,d,k in sorted(r[2])))
