"""Draft 4 pictures: s71 (draft 3) with the new ones of s74 on top -> s75"""
import os,glob
have={int(os.path.basename(p)[2:-4]) for p in glob.glob('s74/v_*.png') if os.path.getsize(p)}
os.makedirs('s75',exist_ok=True)
for f in range(1151):
    d=f's75/v_{f:04d}.png'
    if os.path.lexists(d): os.remove(d)
    os.link((f's74/v_{f:04d}.png' if f in have else f's71/v_{f:04d}.png'),d)
want=set(range(0,101))|set(range(328,437))|set(range(560,607))|set(range(1122,1151)); print('new',len(have),'missing',len(want-have))
