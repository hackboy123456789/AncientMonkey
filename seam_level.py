"""loudness of the first and the last half second (the loop seam)"""
import soundfile as sf,numpy as np
x,q=sf.read('/home/user/fox1/audio/full3.wav');x=x.mean(1);r=lambda a:round(float(20*np.log10(np.sqrt((a**2).mean()))),1)
print('start',r(x[:q//2]),'end',r(x[-q//2:]),[r(x[-q//2+i*q//10:][:q//10]) for i in range(5)],[r(x[i*q//10:][:q//10]) for i in range(5)])
