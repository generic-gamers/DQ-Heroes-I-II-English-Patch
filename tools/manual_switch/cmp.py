import sys
from PIL import Image
# cmp.py out.png k:x0,y0,x1,y1 ...
I=[]
for s in sys.argv[2:]:
    k,b=s.split(':'); b=tuple(map(int,b.split(',')))
    for d in('en','out'): I.append(Image.open(f'{d}/{k}.png').convert('RGB').crop(b))
W=max(i.width for i in I); S=Image.new('RGB',(W,sum(i.height+4 for i in I)),'blue'); y=0
for i in I: S.paste(i,(0,y)); y+=i.height+4
S.save(sys.argv[1]); print(S.size)
