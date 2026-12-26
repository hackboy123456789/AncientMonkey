"""still.py <folder>: which frames of a half-speed draft hardly move"""
import glob,sys,cv2,numpy as np,motioncheck as m
r=m.flow(cv2.imread(q) for q in sorted(glob.glob(sys.argv[1]+'/v_*.png'))); s=[2*int(k) for k in np.where(r<5)[0]]; g=[]
for x in s:
    if g and x-g[-1][1]<=4: g[-1][1]=x
    else: g.append([x,x])
print(len(r),round(100*len(s)/len(r),1),g)
