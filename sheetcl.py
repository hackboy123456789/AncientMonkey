from PIL import Image; import glob
g=sorted(glob.glob('/home/user/fox1/cl/*.png')); o=Image.new('RGB',(3*640,2*524))
for i,x in enumerate(g[:6]): o.paste(Image.open(x).convert('RGB').resize((638,520)),((i%3)*640,(i//3)*524))
o.save('/tmp/claude-0/s/066324154002/scratchpad/z.jpg',quality=93)
