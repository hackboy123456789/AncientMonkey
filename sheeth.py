from PIL import Image; import glob,sys
g=sorted(glob.glob('/home/user/fox1/'+(sys.argv[1] if len(sys.argv)>1 else 'h1')+'/v_*.png')); n=len(g); c=min(5,n); r=(n+c-1)//c; W,Hh=400,711
o=Image.new('RGB',(c*W,r*Hh))
for i,x in enumerate(g): o.paste(Image.open(x).convert('RGB').resize((W-3,Hh-3)),((i%c)*W,(i//c)*Hh))
o.save('/tmp/claude-0/s/066324154002/scratchpad/z.jpg',quality=93)
