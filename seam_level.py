"""seam_level.py <wav> : loudness of the first and the last 0.4 s (the loop seam). Limit 2 dB."""
import sys
import soundfile as sf,numpy as np
x,q=sf.read(sys.argv[1]);x=x.mean(1);r=lambda a:round(float(20*np.log10(np.sqrt((a**2).mean()))),1)
print('start',r(x[:q//2]),'end',r(x[-q//2:]),[r(x[-q//2+i*q//10:][:q//10]) for i in range(5)],[r(x[i*q//10:][:q//10]) for i in range(5)])
n=int(.4*q); a,b=r(x[:n]),r(x[-n:]); print('SEAM .4 s:',a,b,'jump',round(abs(a-b),1),'PASS' if abs(a-b)<=2 else 'FAIL')
