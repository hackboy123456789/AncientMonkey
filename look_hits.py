import json,glob,sys
tag=sys.argv[1] if len(sys.argv)>1 else ''
D={}
for p in glob.glob(f'look/hits_{tag}[0-9]*.json'): D.update({int(k):v for k,v in json.load(open(p)).items()})
W=[(w[0],w[1]*24) for w in json.load(open('story3_tl.json'))['words']]
wd=lambda f:([w for w,t in W if t<=f] or ['-'])[-1]
for nm in ('fox in croc','croc in fox','teeth in fox','beetle in fox','croc in tree','fox in tree'):
    r=[(f,*v[nm]) for f,v in sorted(D.items()) if nm in v]; print(f'== {nm}: {len(r)} of {len(D)}'); g=[]
    for q in r:
        if g and q[0]-g[-1][-1][0]<=8: g[-1].append(q)
        else: g.append([q])
    for x in g: m=max(x,key=lambda q:q[1]); print(f'  {x[0][0]}-{x[-1][0]} ({wd(x[0][0])}..{wd(x[-1][0])}) deepest {m[1]} at {m[0]} pts {m[2]} {m[3]}')
